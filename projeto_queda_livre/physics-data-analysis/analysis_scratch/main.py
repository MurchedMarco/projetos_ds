"""Pipeline principal do Track B (implementação manual sem bibliotecas externas)."""

from __future__ import annotations

import argparse
from pathlib import Path

from plot import generate_fit_svg
from read_data import load_measurements
from regression import fit_quadratic
from stats import mean, r_squared, rmse, std_dev


def run_pipeline(
    csv_path: Path,
    output_svg: Path,
    block_filter: str | None = None,
) -> None:
    """Executa leitura, estatísticas, regressão quadrática manual e geração de SVG."""
    measurements = load_measurements(csv_path, block_filter=block_filter)
    if not measurements:
        raise ValueError("Nenhuma medição válida encontrada após leitura/filtragem.")

    t_vals = [m.t for m in measurements]
    h_vals = [m.h for m in measurements]

    fit = fit_quadratic(t_vals, h_vals)
    res_mean = mean(fit.residuals)
    res_std = std_dev(fit.residuals, ddof=1)
    fit_rmse = rmse(h_vals, fit.predictions)
    fit_r2 = r_squared(h_vals, fit.predictions)

    scope_label = block_filter if block_filter else "Todos os blocos"
    svg_title = f"Ajuste Quadrático Manual ({scope_label}, n={len(measurements)})"
    svg_path = generate_fit_svg(
        t_values=t_vals,
        h_values=h_vals,
        c0=fit.c0,
        v0=fit.v0,
        c2=fit.c2,
        output_path=output_svg,
        title=svg_title,
    )

    print(f"Escopo           : {scope_label} (n={len(measurements)})")
    print(f"c0 (m)           : {fit.c0:.6f}")
    print(f"v0 = c1 (m/s)    : {fit.v0:.6f}")
    print(f"c2 (m/s^2)       : {fit.c2:.6f}")
    print(f"g_B = 2*c2 (m/s^2): {fit.acceleration:.6f}")
    print(f"RMSE (m)         : {fit_rmse:.6f} ({fit_rmse * 1000:.3f} mm)")
    print(f"R^2              : {fit_r2:.6f}")
    print(f"Média resíduos   : {res_mean:.3e} m | DP resíduos: {res_std:.6f} m")
    print(f"Proxy condic.     : {fit.condition_estimate:.2f}")
    print(f"SVG salvo em     : {svg_path}")


def main() -> None:
    """Configura argumentos de linha de comando e executa o pipeline."""
    base_dir = Path(__file__).resolve().parent
    default_csv = base_dir.parent / "data" / "raw" / "free_fall_measurements.csv"
    default_out = base_dir / "figures" / "fit_quadratic.svg"

    parser = argparse.ArgumentParser(
        description="Executa o pipeline manual de regressão quadrática (Track B)."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=default_csv,
        help="Caminho para o arquivo CSV de medições.",
    )
    parser.add_argument(
        "--block",
        type=str,
        default=None,
        help="Filtra por bloco experimental (ex.: 'Block 1' ou 'Block 2').",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=default_out,
        help="Caminho de saída do gráfico SVG.",
    )
    args = parser.parse_args()
    run_pipeline(csv_path=args.csv, output_svg=args.out, block_filter=args.block)


if __name__ == "__main__":
    main()