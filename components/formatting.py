# -*- coding: utf-8 -*-
"""Pemformatan angka, matriks, dan persamaan."""

from __future__ import annotations

from fractions import Fraction
from html import escape


def exact_text(value: Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def decimal_text(value: Fraction, precision: int = 6) -> str:
    number = float(value)
    if abs(number) < 0.5 * 10 ** (-precision):
        number = 0.0
    rendered = f"{number:.{precision}f}".rstrip("0").rstrip(".")
    return rendered if rendered not in {"", "-0"} else "0"


def display_number(value: Fraction, precision: int = 6, mode: str = "Pecahan + desimal") -> str:
    exact = exact_text(value)
    decimal = decimal_text(value, precision)

    if mode == "Desimal":
        return decimal
    if value.denominator == 1 or exact == decimal:
        return exact

    denominator = value.denominator
    while denominator % 2 == 0:
        denominator //= 2
    while denominator % 5 == 0:
        denominator //= 5
    relation = "=" if denominator == 1 else "≈"
    return f"{exact} {relation} {decimal}"


def compact_number(value: Fraction, precision: int = 6) -> str:
    exact = exact_text(value)
    if len(exact) <= 12:
        return exact
    return decimal_text(value, precision)


def latex_number(value: Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    value = abs(value)
    return f"{sign}\\frac{{{value.numerator}}}{{{value.denominator}}}"


def equation_latex(coefficients: list[Fraction], constant: Fraction) -> str:
    terms: list[str] = []
    for index, coefficient in enumerate(coefficients):
        if coefficient == 0:
            continue

        absolute = abs(coefficient)
        variable = f"x_{{{index + 1}}}"
        magnitude = "" if absolute == 1 else latex_number(absolute)
        term = f"{magnitude}{variable}"

        if not terms:
            terms.append(f"-{term}" if coefficient < 0 else term)
        else:
            terms.append((" - " if coefficient < 0 else " + ") + term)

    left = "".join(terms) if terms else "0"
    return f"{left} = {latex_number(constant)}"


def matrix_html(
    matrix: list[list[Fraction]],
    precision: int = 6,
    mode: str = "Pecahan + desimal",
    table_class: str = "step-augmented-table",
    highlight_rows: list[int] | None = None,
) -> str:
    highlight_rows = highlight_rows or []
    n = len(matrix[0]) - 1 if matrix else 0
    html = [f"<div class='matrix-scroll'><table class='{escape(table_class)}'>"]

    for row_index, row in enumerate(matrix):
        row_class = " class='step-row-highlighted'" if row_index in highlight_rows else ""
        html.append(f"<tr{row_class}>")
        html.append(f"<td class='step-row-hdr'>R{row_index + 1}</td>")
        for col_index in range(n):
            value = escape(display_number(row[col_index], precision, mode))
            html.append(f"<td class='step-cell-coef'>{value}</td>")
        html.append("<td class='step-divider'>|</td>")
        value = escape(display_number(row[n], precision, mode))
        html.append(f"<td class='step-cell-const'>{value}</td>")
        html.append("</tr>")

    html.append("</table></div>")
    return "".join(html)


def parametric_expression(expression: dict, precision: int, mode: str) -> str:
    """Menyusun solusi parametrik dengan koefisien pecahan eksak."""
    constant: Fraction = expression["constant"]
    parameters: dict[str, Fraction] = expression["parameters"]
    parts: list[str] = []

    if constant != 0 or not parameters:
        parts.append(exact_text(constant))

    for parameter, coefficient in parameters.items():
        absolute = abs(coefficient)
        coefficient_text = "" if absolute == 1 else exact_text(absolute)
        term = f"{coefficient_text}{parameter}"

        if not parts:
            parts.append(f"-{term}" if coefficient < 0 else term)
        else:
            parts.append((" − " if coefficient < 0 else " + ") + term)

    return "".join(parts) or "0"
