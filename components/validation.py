# -*- coding: utf-8 -*-
"""Validasi input matriks."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from algorithms.common import parse_number


@dataclass
class MatrixValidation:
    valid: bool
    complete: bool
    A: list[list[Fraction]] = field(default_factory=list)
    b: list[Fraction] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def validate_matrix(matrix: list[list[str]], expected_size: int | None = None) -> MatrixValidation:
    if not matrix:
        return MatrixValidation(False, False, errors=["Matriks belum tersedia."])

    n = expected_size or len(matrix)
    if len(matrix) != n or any(len(row) != n + 1 for row in matrix):
        return MatrixValidation(
            False,
            False,
            errors=[f"Struktur matriks harus berukuran {n} × {n + 1} termasuk kolom konstanta."],
        )

    A: list[list[Fraction]] = []
    b: list[Fraction] = []
    errors: list[str] = []
    complete = True

    for row_index, row in enumerate(matrix):
        parsed_row: list[Fraction] = []
        for col_index, raw_value in enumerate(row):
            if raw_value is None or str(raw_value).strip() == "":
                complete = False
                errors.append(
                    f"Baris {row_index + 1}, kolom "
                    f"{'b' if col_index == n else f'x{col_index + 1}'} belum diisi."
                )
                continue

            try:
                parsed = parse_number(raw_value)
            except ValueError as exc:
                errors.append(
                    f"Baris {row_index + 1}, kolom "
                    f"{'b' if col_index == n else f'x{col_index + 1}'}: {exc}"
                )
                continue

            if col_index < n:
                parsed_row.append(parsed)
            else:
                b.append(parsed)

        if len(parsed_row) == n:
            A.append(parsed_row)

    valid = complete and not errors and len(A) == n and len(b) == n
    return MatrixValidation(valid, complete, A=A if valid else [], b=b if valid else [], errors=errors)


def check_matrix_ready(matrix: list[list[str]]) -> bool:
    return validate_matrix(matrix).valid
