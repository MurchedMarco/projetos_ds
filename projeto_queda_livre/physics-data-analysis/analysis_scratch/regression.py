"""Regressão polinomial quadrática por mínimos quadrados (sem dependências externas)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

Matrix3x3 = list[list[float]]
Vector3 = list[float]


@dataclass(frozen=True)
class QuadraticFitResult:
    """Resultado do ajuste h(t) = c0 + v0*t + c2*t^2.

    Como h(t) = c0 + v0*t + (1/2)*a*t^2, temos c2 = a / 2 e a = 2 * c2.
    """

    c0: float
    v0: float
    c2: float
    acceleration: float
    predictions: list[float]
    residuals: list[float]
    condition_estimate: float


def build_normal_equations_3x3(
    t_values: Sequence[float], h_values: Sequence[float]
) -> tuple[Matrix3x3, Vector3]:
    """Monta as equações normais (X^T X) beta = X^T h para base [1, t, t^2]."""
    n = len(t_values)
    if n != len(h_values):
        raise ValueError("t_values e h_values devem ter o mesmo tamanho.")
    if n < 3:
        raise ValueError(
            "São necessários ao menos 3 pontos para ajustar um polinômio quadrático."
        )

    s0 = float(n)
    s1 = 0.0
    s2 = 0.0
    s3 = 0.0
    s4 = 0.0

    b0 = 0.0
    b1 = 0.0
    b2 = 0.0

    for t_raw, h_raw in zip(t_values, h_values):
        t = float(t_raw)
        h = float(h_raw)
        t2 = t * t
        t3 = t2 * t
        t4 = t2 * t2

        s1 += t
        s2 += t2
        s3 += t3
        s4 += t4

        b0 += h
        b1 += t * h
        b2 += t2 * h

    normal_matrix: Matrix3x3 = [
        [s0, s1, s2],
        [s1, s2, s3],
        [s2, s3, s4],
    ]
    rhs: Vector3 = [b0, b1, b2]
    return normal_matrix, rhs


def determinant_3x3(m: Matrix3x3) -> float:
    """Calcula o determinante de uma matriz 3x3 por regra de Sarrus / cofatores."""
    a, b, c = m[0]
    d, e, f = m[1]
    g, h, i = m[2]

    return (
        a * (e * i - f * h)
        - b * (d * i - f * g)
        + c * (d * h - e * g)
    )


def _max_abs_entry(m: Matrix3x3) -> float:
    """Retorna o maior valor absoluto da matriz (proxy simples de escala/norma)."""
    return max(abs(val) for row in m for val in row)


def solve_linear_system_3x3(
    matrix: Matrix3x3,
    rhs: Vector3,
    rel_tol: float = 1e-13,
) -> tuple[Vector3, float]:
    """Resolve A x = b para sistema 3x3 via eliminação gaussiana com pivoteamento parcial.

    Retorna `(solucao, ratio_singularidade)` onde o segundo valor é um proxy de
    sensibilidade numérica baseado na menor razão relativa de pivô.
    """
    if len(matrix) != 3 or any(len(row) != 3 for row in matrix) or len(rhs) != 3:
        raise ValueError("O sistema linear deve ter dimensão exata 3x3.")

    aug = [
        [float(matrix[i][0]), float(matrix[i][1]), float(matrix[i][2]), float(rhs[i])]
        for i in range(3)
    ]
    scale = _max_abs_entry(matrix)
    if scale == 0.0:
        raise ValueError("Matriz nula: sistema singular sem solução única.")

    min_pivot_ratio = float("inf")

    for col in range(3):
        pivot_row = max(range(col, 3), key=lambda r: abs(aug[r][col]))
        pivot_val = aug[pivot_row][col]
        pivot_ratio = abs(pivot_val) / scale

        if pivot_ratio < min_pivot_ratio:
            min_pivot_ratio = pivot_ratio

        if abs(pivot_val) <= rel_tol * scale:
            raise ValueError(
                "Matriz singular ou mal-condicionada além da tolerância "
                f"(pivô={pivot_val:.3e}, escala={scale:.3e})."
            )

        if pivot_row != col:
            aug[col], aug[pivot_row] = aug[pivot_row], aug[col]

        pivot_val = aug[col][col]
        for row in range(col + 1, 3):
            factor = aug[row][col] / pivot_val
            aug[row][col] = 0.0
            for k in range(col + 1, 4):
                aug[row][k] -= factor * aug[col][k]

    solution = [0.0, 0.0, 0.0]
    for row in range(2, -1, -1):
        diag = aug[row][row]
        if abs(diag) <= rel_tol * scale:
            raise ValueError("Pivot diagonal nulo na substituição retroativa.")
        acc = aug[row][3]
        for col in range(row + 1, 3):
            acc -= aug[row][col] * solution[col]
        solution[row] = acc / diag

    cond_proxy = (1.0 / min_pivot_ratio) if min_pivot_ratio > 0.0 else float("inf")
    return solution, cond_proxy


def fit_quadratic(
    t_values: Sequence[float],
    h_values: Sequence[float],
    rel_tol: float = 1e-13,
) -> QuadraticFitResult:
    """Ajusta h(t) = c0 + v0*t + c2*t^2 por mínimos quadrados sem bibliotecas."""
    normal_matrix, rhs = build_normal_equations_3x3(t_values, h_values)
    coeffs, cond_proxy = solve_linear_system_3x3(
        normal_matrix, rhs, rel_tol=rel_tol
    )
    c0, v0, c2 = coeffs
    acceleration = 2.0 * c2

    predictions = [
        c0 + v0 * float(t) + c2 * (float(t) * float(t)) for t in t_values
    ]
    residuals = [
        float(h) - pred for h, pred in zip(h_values, predictions)
    ]

    return QuadraticFitResult(
        c0=c0,
        v0=v0,
        c2=c2,
        acceleration=acceleration,
        predictions=predictions,
        residuals=residuals,
        condition_estimate=cond_proxy,
    )