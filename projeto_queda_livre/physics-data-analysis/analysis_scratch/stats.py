"""Estatísticas descritivas e resíduos implementados com biblioteca padrão."""

from __future__ import annotations

import math
from typing import Sequence


def mean(values: Sequence[float]) -> float:
    """Calcula a média aritmética de uma sequência numérica.

    Levanta ValueError se a sequência estiver vazia.
    """
    n = len(values)
    if n == 0:
        raise ValueError("Não é possível calcular a média de uma sequência vazia.")

    total = 0.0
    for v in values:
        val = float(v)
        if not math.isfinite(val):
            raise ValueError("A sequência contém valor não finito.")
        total += val

    return total / n


def variance(values: Sequence[float], ddof: int = 1) -> float:
    """Calcula a variância com graus de liberdade `ddof` (padrão: ddof=1, amostral).

    Convenção:
    - `ddof=1` (padrão): variância amostral não enviesada, dividindo por (n - 1).
    - `ddof=0`: variância populacional, dividindo por n.
    """
    n = len(values)
    if ddof < 0:
        raise ValueError("ddof deve ser maior ou igual a zero.")
    if n <= ddof:
        raise ValueError(
            f"Quantidade de elementos (n={n}) deve ser maior que ddof={ddof}."
        )

    mu = mean(values)
    sq_diff_sum = 0.0
    for v in values:
        diff = float(v) - mu
        sq_diff_sum += diff * diff

    return sq_diff_sum / (n - ddof)


def std_dev(values: Sequence[float], ddof: int = 1) -> float:
    """Calcula o desvio padrão correspondente à variância com `ddof`."""
    return math.sqrt(variance(values, ddof=ddof))


def compute_residuals(
    observed: Sequence[float], predicted: Sequence[float]
) -> list[float]:
    """Calcula os resíduos na convenção `observed - predicted`."""
    if len(observed) != len(predicted):
        raise ValueError(
            "observed e predicted devem ter o mesmo tamanho: "
            f"{len(observed)} != {len(predicted)}."
        )
    return [float(obs) - float(pred) for obs, pred in zip(observed, predicted)]


def rmse(observed: Sequence[float], predicted: Sequence[float]) -> float:
    """Calcula a raiz do erro quadrático médio (RMSE) entre observado e previsto."""
    residuals = compute_residuals(observed, predicted)
    if not residuals:
        raise ValueError("Não é possível calcular RMSE para lista vazia.")
    mse = sum(r * r for r in residuals) / len(residuals)
    return math.sqrt(mse)


def r_squared(observed: Sequence[float], predicted: Sequence[float]) -> float:
    """Calcula o coeficiente de determinação R² = 1 - SS_res / SS_tot."""
    residuals = compute_residuals(observed, predicted)
    if len(observed) < 2:
        raise ValueError("São necessários ao menos 2 pontos para calcular R².")

    mean_obs = mean(observed)
    ss_tot = sum((float(y) - mean_obs) ** 2 for y in observed)
    if ss_tot == 0.0:
        raise ValueError("Variância total nula (SS_tot = 0); R² indefinido.")

    ss_res = sum(r * r for r in residuals)
    return 1.0 - (ss_res / ss_tot)