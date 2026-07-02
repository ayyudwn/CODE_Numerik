# -*- coding: utf-8 -*-
"""Komponen input dan proses perhitungan matriks."""

from __future__ import annotations

from html import escape

import streamlit as st

from algorithms.common import parse_number
from algorithms.gauss import solve_gauss
from algorithms.gauss_jordan import solve_gauss_jordan
from components.formatting import display_number, equation_latex
from components.state import invalidate_result
from components.validation import validate_matrix


def _preview_value(raw_value: str, precision: int, mode: str) -> tuple[str, str]:
    if raw_value is None or str(raw_value).strip() == "":
        return "—", "preview-empty"
    try:
        value = parse_number(raw_value)
        return display_number(value, precision, mode), ""
    except ValueError:
        return escape(str(raw_value)), "preview-invalid"


def render_augmented_preview(matrix: list[list[str]]) -> str:
    n = len(matrix)
    precision = st.session_state.get("display_precision", 6)
    mode = st.session_state.get("display_mode", "Pecahan + desimal")
    html = ["<div class='matrix-scroll'><table class='augmented-table'>"]

    for row_index in range(n):
        html.append("<tr>")
        html.append(f"<td class='aug-row-hdr'>R{row_index + 1}</td>")

        for col_index in range(n):
            text, extra_class = _preview_value(matrix[row_index][col_index], precision, mode)
            html.append(
                f"<td class='aug-cell-coef {extra_class}'>{escape(text) if not extra_class == 'preview-invalid' else text}</td>"
            )

        html.append("<td class='aug-divider'>|</td>")
        text, extra_class = _preview_value(matrix[row_index][n], precision, mode)
        html.append(
            f"<td class='aug-cell-const {extra_class}'>{escape(text) if not extra_class == 'preview-invalid' else text}</td>"
        )
        html.append("</tr>")

    html.append("</table></div>")
    return "".join(html)


def render_matrix_input_section() -> None:
    size = st.session_state.get("matrix_size", 2)
    reset_cnt = st.session_state.get("reset_cnt", 0)

    if "matrix" not in st.session_state or len(st.session_state.matrix) != size:
        st.session_state.matrix = [["" for _ in range(size + 1)] for _ in range(size)]

    st.markdown("<div class='card-title'>📋 INPUT SISTEM PERSAMAAN</div>", unsafe_allow_html=True)
    st.caption("Masukkan koefisien A dan konstanta b. Input mendukung bilangan bulat, desimal, koma desimal, dan pecahan seperti 3/4.")

    hdr_cols = st.columns([1.45] + [2.0] * size + [2.0])
    hdr_cols[0].write("")
    for col_index in range(size):
        hdr_cols[col_index + 1].markdown(
            f"<div class='matrix-hdr-cell'>x<sub>{col_index + 1}</sub></div>",
            unsafe_allow_html=True,
        )
    hdr_cols[size + 1].markdown(
        "<div class='matrix-hdr-cell b-header'>b</div>", unsafe_allow_html=True
    )

    for row_index in range(size):
        row_cols = st.columns([1.45] + [2.0] * size + [2.0])
        row_cols[0].markdown(
            f"<div class='matrix-row-hdr'>Pers. {row_index + 1}</div>",
            unsafe_allow_html=True,
        )

        for col_index in range(size + 1):
            key = f"cell_{row_index}_{col_index}_{reset_cnt}"
            label = (
                f"Koefisien x{col_index + 1} pada persamaan {row_index + 1}"
                if col_index < size
                else f"Konstanta b pada persamaan {row_index + 1}"
            )
            typed_value = row_cols[col_index + 1].text_input(
                label=label,
                value=st.session_state.matrix[row_index][col_index],
                key=key,
                label_visibility="collapsed",
                placeholder="0",
                on_change=invalidate_result,
            )
            st.session_state.matrix[row_index][col_index] = typed_value


def render_augmented_preview_section() -> None:
    matrix = st.session_state.get("matrix", [])
    validation = validate_matrix(matrix, st.session_state.get("matrix_size", len(matrix)))

    st.markdown("<div class='card-title'>🧮 MATRIKS AUGMENTED [A | b]</div>", unsafe_allow_html=True)
    st.markdown(render_augmented_preview(matrix), unsafe_allow_html=True)

    if validation.valid:
        st.markdown(
            """
            <div class="matrix-status-banner status-valid">
                <span>✓</span><span>Semua nilai valid. Matriks siap dihitung.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("Lihat bentuk sistem persamaan"):
            for coefficients, constant in zip(validation.A, validation.b):
                st.latex(equation_latex(coefficients, constant))
    elif validation.complete:
        st.markdown(
            """
            <div class="matrix-status-banner status-invalid">
                <span>✕</span><span>Ada nilai yang tidak valid. Periksa kembali input berwarna atau pesan di bawah.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for error in validation.errors[:4]:
            st.caption(f"• {error}")
    else:
        st.markdown(
            """
            <div class="matrix-status-banner status-incomplete">
                <span>…</span><span>Lengkapi seluruh sel sebelum melakukan perhitungan.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def handle_calculation() -> bool:
    matrix = st.session_state.get("matrix", [])
    size = st.session_state.get("matrix_size", 2)
    method = st.session_state.get("method", "Eliminasi Gauss")
    validation = validate_matrix(matrix, size)

    if not validation.valid:
        st.session_state.calculated = False
        st.session_state.result = None
        st.error(validation.errors[0] if validation.errors else "Input matriks belum valid.")
        return False

    if method == "Eliminasi Gauss":
        result = solve_gauss(validation.A, validation.b)
    else:
        result = solve_gauss_jordan(validation.A, validation.b)

    st.session_state.calculated = True
    st.session_state.result = result
    st.session_state.last_matrix = [row[:] for row in validation.A]
    st.session_state.last_b = validation.b[:]
    return True
