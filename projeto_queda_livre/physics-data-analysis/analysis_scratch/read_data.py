"""Leitor de dados CSV com biblioteca padrão do Python para o Track B."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Measurement:
    """Representa uma medição válida de queda livre."""

    run_index: int
    block: str
    h: float
    t: float


def load_measurements(
    csv_path: str | Path,
    block_filter: str | None = None,
    strict: bool = False,
) -> list[Measurement]:
    """Lê e valida o CSV de medições sem dependências externas.

    Regras de validação:
    - Colunas obrigatórias: `run_index`, `block`, `h(m)`, `t(s)`.
    - `run_index`: inteiro positivo.
    - `block`: string não vazia (opcionalmente filtrada por `block_filter`).
    - `h` e `t`: números finitos estritamente maiores que zero.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo CSV não encontrado: {path}")

    required_cols = {"run_index", "block", "h(m)", "t(s)"}
    measurements: list[Measurement] = []

    with path.open(mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV vazio ou sem cabeçalho.")

        fieldnames = {name.strip() for name in reader.fieldnames}
        missing = required_cols - fieldnames
        if missing:
            raise ValueError(f"Colunas obrigatórias ausentes: {sorted(missing)}")

        for line_num, raw_row in enumerate(reader, start=2):
            if raw_row is None or all(
                (val is None or str(val).strip() == "") for val in raw_row.values()
            ):
                if strict:
                    raise ValueError(f"Linha {line_num}: linha em branco.")
                continue

            row = {
                (k.strip() if k is not None else ""): (
                    v.strip() if v is not None else ""
                )
                for k, v in raw_row.items()
            }

            try:
                run_index = int(row["run_index"])
                block = row["block"]
                h_val = float(row["h(m)"])
                t_val = float(row["t(s)"])

                if run_index <= 0:
                    raise ValueError("run_index deve ser > 0")
                if not block:
                    raise ValueError("block vazio")
                if not (h_val > 0.0 and h_val < float("inf")):
                    raise ValueError("h(m) deve ser finito e > 0")
                if not (t_val > 0.0 and t_val < float("inf")):
                    raise ValueError("t(s) deve ser finito e > 0")

            except (KeyError, ValueError, TypeError) as exc:
                if strict:
                    raise ValueError(
                        f"Linha {line_num} inválida ({row}): {exc}"
                    ) from exc
                continue

            if block_filter is not None and block != block_filter:
                continue

            measurements.append(
                Measurement(run_index=run_index, block=block, h=h_val, t=t_val)
            )

    return measurements