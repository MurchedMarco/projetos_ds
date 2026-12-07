"""Gerador de gráfico SVG puro com biblioteca padrão do Python."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence
from xml.sax.saxutils import escape


def _nice_bounds(values: Sequence[float], pad_ratio: float = 0.05) -> tuple[float, float]:
    """Calcula limites (min, max) evitando intervalo degenerado quando min == max."""
    if not values:
        raise ValueError("Não é possível calcular limites para sequência vazia.")

    vmin = min(float(v) for v in values)
    vmax = max(float(v) for v in values)

    if vmin == vmax:
        span = abs(vmin) * pad_ratio if vmin != 0.0 else 1.0
        return vmin - span, vmax + span

    span = vmax - vmin
    return vmin - pad_ratio * span, vmax + pad_ratio * span


def _make_linear_mapper(
    data_min: float, data_max: float, pixel_min: float, pixel_max: float
):
    """Retorna função que mapeia valor do espaço de dados para coordenadas SVG."""
    span = data_max - data_min
    if span == 0.0:
        mid_px = 0.5 * (pixel_min + pixel_max)
        return lambda _: mid_px
    slope = (pixel_max - pixel_min) / span
    return lambda val: pixel_min + (float(val) - data_min) * slope


def generate_fit_svg(
    t_values: Sequence[float],
    h_values: Sequence[float],
    c0: float,
    v0: float,
    c2: float,
    output_path: str | Path,
    title: str = "Ajuste Quadrático Manual: h(t)",
    x_label: str = "Tempo t (s)",
    y_label: str = "Altura h (m)",
    width: int = 800,
    height: int = 500,
) -> Path:
    """Gera um arquivo SVG com pontos experimentais, curva ajustada, eixos e grades."""
    if len(t_values) != len(h_values):
        raise ValueError("t_values e h_values devem ter o mesmo tamanho.")
    if not t_values:
        raise ValueError("Não há pontos para gerar o gráfico SVG.")

    margin_left = 85.0
    margin_right = 35.0
    margin_top = 55.0
    margin_bottom = 70.0

    plot_left = margin_left
    plot_right = width - margin_right
    plot_top = margin_top
    plot_bottom = height - margin_bottom

    if plot_right <= plot_left or plot_bottom <= plot_top:
        raise ValueError("Dimensões do SVG insuficientes para as margens definidas.")

    t_min, t_max = _nice_bounds(t_values, pad_ratio=0.05)

    curve_samples = 120
    curve_t = [
        t_min + (t_max - t_min) * i / (curve_samples - 1)
        for i in range(curve_samples)
    ]
    curve_h = [c0 + v0 * t + c2 * t * t for t in curve_t]

    combined_h = list(h_values) + curve_h
    h_min, h_max = _nice_bounds(combined_h, pad_ratio=0.05)

    x_to_px = _make_linear_mapper(t_min, t_max, plot_left, plot_right)
    # Em SVG, o eixo Y cresce para baixo; invertemos para que h_max fique no topo.
    y_to_px = _make_linear_mapper(h_min, h_max, plot_bottom, plot_top)

    num_ticks = 5
    x_ticks = [
        t_min + (t_max - t_min) * i / (num_ticks - 1) for i in range(num_ticks)
    ]
    y_ticks = [
        h_min + (h_max - h_min) * i / (num_ticks - 1) for i in range(num_ticks)
    ]

    elements: list[str] = []

    # Fundo branco e área de plotagem
    elements.append(
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff" />'
    )
    elements.append(
        f'<rect x="{plot_left:.1f}" y="{plot_top:.1f}" '
        f'width="{plot_right - plot_left:.1f}" height="{plot_bottom - plot_top:.1f}" '
        f'fill="#fafafa" stroke="#333333" stroke-width="1.2" />'
    )

    # Grades e ticks do eixo X
    for xt in x_ticks:
        px = x_to_px(xt)
        elements.append(
            f'<line x1="{px:.2f}" y1="{plot_top:.2f}" '
            f'x2="{px:.2f}" y2="{plot_bottom:.2f}" '
            f'stroke="#e0e0e0" stroke-width="1" stroke-dasharray="3,3" />'
        )
        elements.append(
            f'<line x1="{px:.2f}" y1="{plot_bottom:.2f}" '
            f'x2="{px:.2f}" y2="{plot_bottom + 5:.2f}" '
            f'stroke="#333333" stroke-width="1" />'
        )
        elements.append(
            f'<text x="{px:.2f}" y="{plot_bottom + 20:.2f}" '
            f'text-anchor="middle" font-family="sans-serif" font-size="11" fill="#222222">'
            f"{xt:.4f}</text>"
        )

    # Grades e ticks do eixo Y
    for yt in y_ticks:
        py = y_to_px(yt)
        elements.append(
            f'<line x1="{plot_left:.2f}" y1="{py:.2f}" '
            f'x2="{plot_right:.2f}" y2="{py:.2f}" '
            f'stroke="#e0e0e0" stroke-width="1" stroke-dasharray="3,3" />'
        )
        elements.append(
            f'<line x1="{plot_left - 5:.2f}" y1="{py:.2f}" '
            f'x2="{plot_left:.2f}" y2="{py:.2f}" '
            f'stroke="#333333" stroke-width="1" />'
        )
        elements.append(
            f'<text x="{plot_left - 10:.2f}" y="{py + 4:.2f}" '
            f'text-anchor="end" font-family="sans-serif" font-size="11" fill="#222222">'
            f"{yt:.4f}</text>"
        )

    # Curva quadrática ajustada
    curve_points = " ".join(
        f"{x_to_px(t):.2f},{y_to_px(h):.2f}" for t, h in zip(curve_t, curve_h)
    )
    elements.append(
        f'<polyline fill="none" stroke="#d95f02" stroke-width="2.2" '
        f'points="{curve_points}" />'
    )

    # Pontos experimentais
    for t_val, h_val in zip(t_values, h_values):
        cx = x_to_px(float(t_val))
        cy = y_to_px(float(h_val))
        elements.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="3.5" '
            f'fill="#1b7837" fill-opacity="0.85" stroke="#ffffff" stroke-width="0.7" />'
        )

    # Título e rótulos dos eixos
    mid_x = 0.5 * (plot_left + plot_right)
    mid_y = 0.5 * (plot_top + plot_bottom)
    elements.append(
        f'<text x="{mid_x:.2f}" y="{margin_top - 22:.2f}" '
        f'text-anchor="middle" font-family="sans-serif" font-size="15" '
        f'font-weight="bold" fill="#111111">{escape(title)}</text>'
    )
    elements.append(
        f'<text x="{mid_x:.2f}" y="{height - 15:.2f}" '
        f'text-anchor="middle" font-family="sans-serif" font-size="12" '
        f'fill="#111111">{escape(x_label)}</text>'
    )
    elements.append(
        f'<text x="20" y="{mid_y:.2f}" '
        f'text-anchor="middle" font-family="sans-serif" font-size="12" '
        f'fill="#111111" transform="rotate(-90 20 {mid_y:.2f})">'
        f"{escape(y_label)}</text>"
    )

    # Legenda simples no canto superior esquerdo da área útil
    leg_x = plot_left + 12
    leg_y = plot_top + 14
    elements.append(
        f'<rect x="{leg_x}" y="{leg_y}" width="210" height="44" '
        f'fill="#ffffff" fill-opacity="0.9" stroke="#cccccc" stroke-width="1" />'
    )
    elements.append(
        f'<circle cx="{leg_x + 14}" cy="{leg_y + 14}" r="3.5" fill="#1b7837" />'
    )
    elements.append(
        f'<text x="{leg_x + 26}" y="{leg_y + 18}" font-family="sans-serif" '
        f'font-size="11" fill="#222222">Dados medidos</text>'
    )
    elements.append(
        f'<line x1="{leg_x + 7}" y1="{leg_y + 32}" x2="{leg_x + 21}" y2="{leg_y + 32}" '
        f'stroke="#d95f02" stroke-width="2.2" />'
    )
    elements.append(
        f'<text x="{leg_x + 26}" y="{leg_y + 36}" font-family="sans-serif" '
        f'font-size="11" fill="#222222">Ajuste h(t) = c₀ + v₀t + c₂t²</text>'
    )

    svg_content = "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}">',
            *elements,
            "</svg>",
        ]
    )

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(svg_content, encoding="utf-8")
    return out_file