# -*- coding: utf-8 -*-
"""Eliminasi Gauss eksak dengan partial pivoting dan pencatatan langkah."""

from __future__ import annotations

from fractions import Fraction

from algorithms.common import (
    SolveResult,
    build_parametric_solution,
    classify_system,
    clone_matrix,
    determinant,
    matrix_ranks,
    status_message,
    to_rref,
    verify_solution,
)


def solve_gauss(A, b) -> SolveResult:
    """Menyelesaikan Ax=b dengan Eliminasi Gauss.

    Tahap utama: partial pivoting -> eliminasi maju -> substitusi balik.
    Semua operasi memakai ``fractions.Fraction`` agar hasil rasional tetap eksak.
    """
    n = len(A)
    original_a = [[Fraction(value) for value in row] for row in A]
    original_b = [Fraction(value) for value in b]
    M = [original_a[i][:] + [original_b[i]] for i in range(n)]

    steps: list[dict] = [
        {
            "title": "Matriks Awal",
            "phase": "Persiapan",
            "description": "Membentuk matriks augmented [A|b] dari sistem persamaan linear.",
            "operation": "[A|b]",
            "matrix": clone_matrix(M),
            "highlight_rows": [],
        }
    ]

    pivot_row = 0
    pivot_columns: list[int] = []
    step_number = 1

    for col in range(n):
        candidates = [row for row in range(pivot_row, n) if M[row][col] != 0]
        if not candidates:
            continue

        selected = max(candidates, key=lambda row: abs(M[row][col]))
        if selected != pivot_row:
            M[pivot_row], M[selected] = M[selected], M[pivot_row]
            steps.append(
                {
                    "title": f"Langkah {step_number}",
                    "phase": "Partial Pivoting",
                    "description": (
                        f"Menukar R{pivot_row + 1} dengan R{selected + 1} agar nilai mutlak pivot "
                        "pada kolom ini paling besar."
                    ),
                    "operation": f"R{pivot_row + 1} ↔ R{selected + 1}",
                    "matrix": clone_matrix(M),
                    "highlight_rows": [pivot_row, selected],
                }
            )
            step_number += 1

        pivot = M[pivot_row][col]
        pivot_columns.append(col)

        for row in range(pivot_row + 1, n):
            if M[row][col] == 0:
                continue

            factor = M[row][col] / pivot
            for j in range(col, n + 1):
                M[row][j] -= factor * M[pivot_row][j]
            M[row][col] = Fraction(0)

            steps.append(
                {
                    "title": f"Langkah {step_number}",
                    "phase": "Eliminasi Maju",
                    "description": (
                        f"Menghilangkan elemen pada baris {row + 1}, kolom x{col + 1} "
                        "menggunakan baris pivot."
                    ),
                    "operation": f"R{row + 1} ← R{row + 1} − ({factor})R{pivot_row + 1}",
                    "matrix": clone_matrix(M),
                    "highlight_rows": [row],
                }
            )
            step_number += 1

        pivot_row += 1
        if pivot_row == n:
            break

    rank_a, rank_aug = matrix_ranks(M, n)
    status = classify_system(rank_a, rank_aug, n)
    det = determinant(original_a)

    steps.append(
        {
            "title": "Bentuk Eselon Baris",
            "phase": "Hasil Eliminasi Maju",
            "description": "Matriks telah berada pada bentuk eselon baris (REF).",
            "operation": "REF([A|b])",
            "matrix": clone_matrix(M),
            "highlight_rows": [],
        }
    )

    solution = None
    free_columns: list[int] = []
    parametric_solution: dict[int, dict] = {}
    verification: list[dict] = []

    if status == "unique":
        solution = [Fraction(0) for _ in range(n)]

        for row in range(len(pivot_columns) - 1, -1, -1):
            col = pivot_columns[row]
            known_sum = sum(
                (M[row][j] * solution[j] for j in range(col + 1, n)),
                Fraction(0),
            )
            numerator = M[row][n] - known_sum
            solution[col] = numerator / M[row][col]

            steps.append(
                {
                    "title": f"Substitusi Balik x{col + 1}",
                    "phase": "Substitusi Balik",
                    "description": (
                        f"Menghitung x{col + 1} dari persamaan pada R{row + 1} setelah variabel "
                        "di sebelah kanannya diketahui."
                    ),
                    "operation": (
                        f"x{col + 1} = ({M[row][n]} − {known_sum}) / {M[row][col]} "
                        f"= {solution[col]}"
                    ),
                    "matrix": clone_matrix(M),
                    "highlight_rows": [row],
                }
            )

        verification = verify_solution(original_a, original_b, solution)
    elif status == "infinite":
        rref, rref_pivots = to_rref(M, n)
        free_columns, parametric_solution = build_parametric_solution(rref, rref_pivots, n)

    return SolveResult(
        method="Eliminasi Gauss",
        status=status,
        solution=solution,
        steps=steps,
        message=status_message(status, rank_a, rank_aug, n),
        rank_a=rank_a,
        rank_augmented=rank_aug,
        determinant=det,
        pivot_columns=pivot_columns,
        final_matrix=clone_matrix(M),
        free_columns=free_columns,
        parametric_solution=parametric_solution,
        verification=verification,
    )
