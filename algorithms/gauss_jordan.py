# -*- coding: utf-8 -*-
"""Eliminasi Gauss-Jordan eksak dengan partial pivoting."""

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
    verify_solution,
)


def solve_gauss_jordan(A, b) -> SolveResult:
    """Menyelesaikan Ax=b dengan Gauss-Jordan hingga bentuk RREF."""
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
        if pivot != 1:
            M[pivot_row] = [value / pivot for value in M[pivot_row]]
            steps.append(
                {
                    "title": f"Langkah {step_number}",
                    "phase": "Normalisasi Pivot",
                    "description": f"Membuat pivot pada R{pivot_row + 1} bernilai 1.",
                    "operation": f"R{pivot_row + 1} ← R{pivot_row + 1} / ({pivot})",
                    "matrix": clone_matrix(M),
                    "highlight_rows": [pivot_row],
                }
            )
            step_number += 1

        pivot_columns.append(col)

        for row in range(n):
            if row == pivot_row or M[row][col] == 0:
                continue

            factor = M[row][col]
            M[row] = [
                M[row][j] - factor * M[pivot_row][j]
                for j in range(n + 1)
            ]

            steps.append(
                {
                    "title": f"Langkah {step_number}",
                    "phase": "Eliminasi Kolom Pivot",
                    "description": (
                        f"Membuat elemen pada R{row + 1}, kolom x{col + 1} menjadi nol."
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
            "title": "Bentuk Eselon Baris Terreduksi",
            "phase": "Hasil Akhir Gauss-Jordan",
            "description": "Matriks telah berada pada Reduced Row Echelon Form (RREF).",
            "operation": "RREF([A|b])",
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
        for row, col in enumerate(pivot_columns):
            solution[col] = M[row][n]
        verification = verify_solution(original_a, original_b, solution)
    elif status == "infinite":
        free_columns, parametric_solution = build_parametric_solution(M, pivot_columns, n)

    return SolveResult(
        method="Eliminasi Gauss-Jordan",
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
