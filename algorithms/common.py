# -*- coding: utf-8 -*-
"""Utilitas bersama untuk perhitungan SPL secara eksak."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Literal

Number = Fraction
SolutionStatus = Literal["unique", "none", "infinite"]


@dataclass
class SolveResult:
    """Hasil lengkap penyelesaian sistem persamaan linear."""

    method: str
    status: SolutionStatus
    solution: list[Number] | None
    steps: list[dict]
    message: str
    rank_a: int
    rank_augmented: int
    determinant: Number
    pivot_columns: list[int]
    final_matrix: list[list[Number]]
    free_columns: list[int] = field(default_factory=list)
    parametric_solution: dict[int, dict] = field(default_factory=dict)
    verification: list[dict] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return self.status == "unique"


def parse_number(value: str | int | float | Fraction) -> Number:
    """Mengubah input menjadi Fraction secara eksak.

    Mendukung bilangan bulat, desimal (titik/koma), dan pecahan seperti 1/3.
    """
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        # str(float) menghindari membawa artefak representasi biner ke Fraction.
        return Fraction(str(value))

    text = str(value).strip()
    if not text:
        raise ValueError("Nilai belum diisi.")

    # Mendukung format desimal Indonesia, misalnya 1,5.
    if "," in text and "." not in text:
        text = text.replace(",", ".")

    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(
            "Gunakan bilangan bulat, desimal, atau pecahan valid seperti 2, -1.5, 1,5, atau 3/4."
        ) from exc


def clone_matrix(matrix: list[list[Number]]) -> list[list[Number]]:
    return [row[:] for row in matrix]


def clean_fraction(value: Number) -> Number:
    """Fraction sudah eksak; fungsi ini menjaga API tetap eksplisit."""
    return Fraction(value)


def determinant(A: list[list[Number]]) -> Number:
    """Menghitung determinan matriks persegi dengan eliminasi eksak."""
    n = len(A)
    if n == 0:
        return Fraction(1)

    M = clone_matrix(A)
    det = Fraction(1)
    sign = 1

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda row: abs(M[row][col]))
        if M[pivot_row][col] == 0:
            return Fraction(0)

        if pivot_row != col:
            M[col], M[pivot_row] = M[pivot_row], M[col]
            sign *= -1

        pivot = M[col][col]
        det *= pivot

        for row in range(col + 1, n):
            if M[row][col] == 0:
                continue
            factor = M[row][col] / pivot
            for j in range(col + 1, n):
                M[row][j] -= factor * M[col][j]
            M[row][col] = Fraction(0)

    return det * sign


def matrix_ranks(augmented: list[list[Number]], variable_count: int) -> tuple[int, int]:
    """Menghitung rank(A) dan rank([A|b]) dari bentuk eselon/RREF."""
    rank_a = 0
    rank_aug = 0
    for row in augmented:
        coef_nonzero = any(value != 0 for value in row[:variable_count])
        aug_nonzero = coef_nonzero or row[variable_count] != 0
        rank_a += int(coef_nonzero)
        rank_aug += int(aug_nonzero)
    return rank_a, rank_aug


def classify_system(rank_a: int, rank_augmented: int, variable_count: int) -> SolutionStatus:
    """Klasifikasi berdasarkan Teorema Rouché–Capelli."""
    if rank_a < rank_augmented:
        return "none"
    if rank_a < variable_count:
        return "infinite"
    return "unique"


def to_rref(augmented: list[list[Number]], variable_count: int) -> tuple[list[list[Number]], list[int]]:
    """Mengubah salinan matriks augmented menjadi RREF tanpa pencatatan langkah."""
    M = clone_matrix(augmented)
    rows = len(M)
    pivot_row = 0
    pivot_columns: list[int] = []

    for col in range(variable_count):
        candidates = [row for row in range(pivot_row, rows) if M[row][col] != 0]
        if not candidates:
            continue

        selected = max(candidates, key=lambda row: abs(M[row][col]))
        if selected != pivot_row:
            M[pivot_row], M[selected] = M[selected], M[pivot_row]

        pivot = M[pivot_row][col]
        M[pivot_row] = [value / pivot for value in M[pivot_row]]

        for row in range(rows):
            if row == pivot_row or M[row][col] == 0:
                continue
            factor = M[row][col]
            M[row] = [
                M[row][j] - factor * M[pivot_row][j]
                for j in range(variable_count + 1)
            ]

        pivot_columns.append(col)
        pivot_row += 1
        if pivot_row == rows:
            break

    return M, pivot_columns


def build_parametric_solution(
    rref: list[list[Number]], pivot_columns: list[int], variable_count: int
) -> tuple[list[int], dict[int, dict]]:
    """Membangun representasi solusi parametrik dari RREF."""
    free_columns = [col for col in range(variable_count) if col not in pivot_columns]
    parameter_for_column = {col: f"t{index + 1}" for index, col in enumerate(free_columns)}
    solution: dict[int, dict] = {}

    for col in free_columns:
        solution[col] = {
            "constant": Fraction(0),
            "parameters": {parameter_for_column[col]: Fraction(1)},
        }

    for row, pivot_col in enumerate(pivot_columns):
        parameters: dict[str, Number] = {}
        for free_col in free_columns:
            coefficient = -rref[row][free_col]
            if coefficient != 0:
                parameters[parameter_for_column[free_col]] = coefficient
        solution[pivot_col] = {
            "constant": rref[row][variable_count],
            "parameters": parameters,
        }

    return free_columns, solution


def verify_solution(
    A: list[list[Number]], b: list[Number], solution: list[Number]
) -> list[dict]:
    """Memverifikasi setiap persamaan menggunakan aritmetika rasional eksak."""
    rows: list[dict] = []
    for index, (coefficients, expected) in enumerate(zip(A, b)):
        terms = [coefficient * value for coefficient, value in zip(coefficients, solution)]
        actual = sum(terms, Fraction(0))
        rows.append(
            {
                "equation": index + 1,
                "coefficients": coefficients[:],
                "terms": terms,
                "actual": actual,
                "expected": expected,
                "residual": actual - expected,
                "valid": actual == expected,
            }
        )
    return rows


def status_message(status: SolutionStatus, rank_a: int, rank_aug: int, n: int) -> str:
    if status == "unique":
        return (
            f"Sistem memiliki satu solusi unik karena rank(A) = rank([A|b]) = {n}, "
            "sama dengan jumlah variabel."
        )
    if status == "none":
        return (
            f"Sistem tidak memiliki solusi karena rank(A) = {rank_a} lebih kecil daripada "
            f"rank([A|b]) = {rank_aug}."
        )
    return (
        f"Sistem memiliki tak hingga banyak solusi karena rank(A) = rank([A|b]) = {rank_a} "
        f"lebih kecil daripada jumlah variabel ({n})."
    )
