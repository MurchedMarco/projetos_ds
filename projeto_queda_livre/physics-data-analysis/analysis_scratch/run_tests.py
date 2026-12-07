"""Suíte de testes automatizados com biblioteca padrão para validar o Track B.

Cobre as verificações das etapas 5, 6 e 7:
- Validação de CSV, nulos, linhas inválidas e filtragem por bloco;
- Média manual (listas pequenas, vazias, valores não finitos);
- Variância (ddof=1 vs ddof=0), desvio padrão, resíduos (observed - predicted), RMSE e R²;
- Ajuste quadrático em dados sintéticos y = 5 + 2t - 4.9t^2;
- Casos singulares/mal-condicionados, escalas distintas e tempos deslocados;
- Geração de gráfico SVG de teste e verificação de integridade básica do arquivo.
"""

from __future__ import annotations

import math
import tempfile
from pathlib import Path

from plot import generate_fit_svg
from read_data import load_measurements
from regression import build_normal_equations_3x3, fit_quadratic, solve_linear_system_3x3
from stats import compute_residuals, mean, r_squared, rmse, std_dev, variance


def _resolve_repo_root() -> Path:
    """Localiza a pasta physics-data-analysis independentemente do diretório atual."""
    cwd = Path.cwd()
    candidates = [
        cwd / "physics-data-analysis",
        cwd.parent / "physics-data-analysis",
        cwd.parent.parent / "physics-data-analysis",
        cwd,
    ]
    for candidate in candidates:
        if (candidate / "data" / "raw" / "free_fall_measurements.csv").exists():
            return candidate
    return cwd


def _assert_close(actual: float, expected: float, tol: float = 1e-6, label: str = "") -> None:
    """Verifica proximidade numérica entre dois floats com mensagem descritiva."""
    if not (math.isfinite(actual) and math.isfinite(expected)):
        raise AssertionError(f"[{label}] Valor não finito: actual={actual}, expected={expected}")
    diff = abs(actual - expected)
    if diff > tol:
        raise AssertionError(
            f"[{label}] Diferença {diff:.3e} excede tol={tol:.3e} "
            f"(actual={actual}, expected={expected})"
        )


def test_stats_and_residuals() -> None:
    """Testa média, variância (ddof=1 e ddof=0), resíduos, RMSE e R²."""
    _assert_close(mean([10.0]), 10.0, label="mean_single")
    _assert_close(mean([2.0, 4.0, 6.0, 8.0]), 5.0, label="mean_even")

    try:
        mean([])
        raise AssertionError("mean([]) deveria levantar ValueError")
    except ValueError:
        pass

    sample = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
    _assert_close(variance(sample, ddof=0), 4.0, tol=1e-12, label="var_pop")
    _assert_close(variance(sample, ddof=1), 32.0 / 7.0, tol=1e-12, label="var_sample")
    _assert_close(std_dev(sample, ddof=0), 2.0, tol=1e-12, label="std_pop")

    obs = [10.0, 12.0, 15.0]
    pred = [9.5, 12.5, 14.0]
    res = compute_residuals(obs, pred)
    assert res == [0.5, -0.5, 1.0], f"Resíduos inesperados: {res}"
    _assert_close(rmse(obs, pred), math.sqrt((0.25 + 0.25 + 1.0) / 3.0), tol=1e-12, label="rmse")
    _assert_close(r_squared(obs, obs), 1.0, tol=1e-12, label="r2_perfect")


def test_synthetic_quadratic_and_edge_cases() -> None:
    """Testa recuperação de y = 5 + 2t - 4.9t^2, singularidade, escala e deslocamento temporal."""
    t_vals = [0.05 * i for i in range(1, 21)]  # 0.05 s até 1.00 s
    c0_true, v0_true, c2_true = 5.0, 2.0, -4.9
    y_vals = [c0_true + v0_true * t + c2_true * t * t for t in t_vals]

    fit = fit_quadratic(t_vals, y_vals)
    _assert_close(fit.c0, c0_true, tol=1e-7, label="synth_c0")
    _assert_close(fit.v0, v0_true, tol=1e-7, label="synth_v0")
    _assert_close(fit.c2, c2_true, tol=1e-7, label="synth_c2")
    _assert_close(fit.acceleration, 2.0 * c2_true, tol=1e-7, label="synth_accel")
    _assert_close(rmse(y_vals, fit.predictions), 0.0, tol=1e-9, label="synth_rmse")
    _assert_close(r_squared(y_vals, fit.predictions), 1.0, tol=1e-12, label="synth_r2")

    # Tempo deslocado: t_shifted = t0 + dt
    t0_shift = 12.345
    t_shifted = [t0_shift + t for t in t_vals]
    fit_shifted = fit_quadratic(t_shifted, y_vals)
    _assert_close(rmse(y_vals, fit_shifted.predictions), 0.0, tol=1e-6, label="shifted_rmse")
    _assert_close(r_squared(y_vals, fit_shifted.predictions), 1.0, tol=1e-9, label="shifted_r2")

    # Escalas distintas: multiplicar y por 1000 (ex.: metros -> milímetros)
    y_mm = [1000.0 * y for y in y_vals]
    fit_mm = fit_quadratic(t_vals, y_mm)
    _assert_close(fit_mm.c0, 1000.0 * c0_true, tol=1e-4, label="scale_c0_mm")
    _assert_close(fit_mm.v0, 1000.0 * v0_true, tol=1e-4, label="scale_v0_mm")
    _assert_close(fit_mm.c2, 1000.0 * c2_true, tol=1e-4, label="scale_c2_mm")

    # Caso singular: todos os tempos iguais (coluna constante -> rank < 3)
    singular_matrix, singular_rhs = build_normal_equations_3x3(
        [0.25, 0.25, 0.25, 0.25], [1.0, 2.0, 3.0, 4.0]
    )
    try:
        solve_linear_system_3x3(singular_matrix, singular_rhs)
        raise AssertionError("Sistema singular deveria levantar ValueError")
    except ValueError:
        pass


def test_csv_reader_and_svg_generation() -> None:
    """Testa validação de linhas inválidas no CSV e geração de arquivo SVG."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        csv_file = tmp_path / "sample_measurements.csv"
        csv_file.write_text(
            "\n".join(
                [
                    "run_index,block,h(m),t(s)",
                    "1,Block 1,0.100,0.143",
                    "2,Block 1,0.200,0.202",
                    "3,Block 1,0.300,0.248",
                    "4,Block 2,0.400,0.286",
                    "5,Block 2,-0.500,0.320",  # h inválido (<= 0)
                    "6,Block 2,0.600,nan",    # t inválido
                    "invalid,Block 2,0.700,0.380",  # run_index inválido
                    "",  # linha em branco
                ]
            ),
            encoding="utf-8",
        )

        # Modo não estrito ignora linhas inválidas e mantém 4 registros válidos
        valid_all = load_measurements(csv_file, strict=False)
        assert len(valid_all) == 4, f"Esperado 4 registros válidos, obtido {len(valid_all)}"

        valid_b1 = load_measurements(csv_file, block_filter="Block 1", strict=False)
        assert len(valid_b1) == 3, f"Esperado 3 registros no Block 1, obtido {len(valid_b1)}"

        # Modo estrito deve falhar na linha com h <= 0
        try:
            load_measurements(csv_file, strict=True)
            raise AssertionError("Modo strict=True deveria falhar em linha inválida")
        except ValueError:
            pass

        # Geração e validação estrutural do SVG
        svg_out = tmp_path / "test_fit.svg"
        t_vals = [0.05 * i for i in range(1, 11)]
        h_vals = [0.01 + 0.35 * t + 4.9 * t * t for t in t_vals]
        fit = fit_quadratic(t_vals, h_vals)
        generate_fit_svg(
            t_values=t_vals,
            h_values=h_vals,
            c0=fit.c0,
            v0=fit.v0,
            c2=fit.c2,
            output_path=svg_out,
            title="Teste Sintético SVG",
        )
        assert svg_out.exists(), "Arquivo SVG não foi criado."
        svg_text = svg_out.read_text(encoding="utf-8")
        assert "<svg" in svg_text and "</svg>" in svg_text, "Conteúdo SVG inválido."
        assert "<polyline" in svg_text and "<circle" in svg_text, "Elementos gráficos ausentes no SVG."

        # Teste adicional de integração no CSV real do repositório (se presente)
        repo_root = _resolve_repo_root()
        real_csv = repo_root / "data" / "raw" / "free_fall_measurements.csv"
        if real_csv.exists():
            real_rows = load_measurements(real_csv, strict=True)
            assert len(real_rows) == 119, f"Esperado 119 registros reais, obtido {len(real_rows)}"
            real_svg = tmp_path / "real_fit.svg"
            fit_real = fit_quadratic([r.t for r in real_rows], [r.h for r in real_rows])
            generate_fit_svg(
                t_values=[r.t for r in real_rows],
                h_values=[r.h for r in real_rows],
                c0=fit_real.c0,
                v0=fit_real.v0,
                c2=fit_real.c2,
                output_path=real_svg,
                title="Teste CSV Real",
            )
            assert real_svg.exists()


def main() -> None:
    test_stats_and_residuals()
    test_synthetic_quadratic_and_edge_cases()
    test_csv_reader_and_svg_generation()
    print("✓ Todos os testes da trilha manual (Track B) passaram com sucesso.")


if __name__ == "__main__":
    main()