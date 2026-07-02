# -*- coding: utf-8 -*-
"""Penyajian hasil, langkah, dan verifikasi perhitungan."""

from __future__ import annotations

from html import escape

import streamlit as st

from components.formatting import (
    display_number,
    equation_latex,
    exact_text,
    latex_number,
    matrix_html,
    parametric_expression,
)


METHOD_DETAILS = {
    "Eliminasi Gauss": {
        "alur": "Partial pivoting → eliminasi maju → REF → substitusi balik",
        "hasil_matriks": "Bentuk eselon baris (REF)",
        "cara_solusi": "Nilai variabel diperoleh dari substitusi balik.",
    },
    "Eliminasi Gauss-Jordan": {
        "alur": "Partial pivoting → normalisasi pivot → eliminasi atas dan bawah → RREF",
        "hasil_matriks": "Bentuk eselon baris terreduksi (RREF)",
        "cara_solusi": "Nilai variabel dibaca langsung dari kolom konstanta.",
    },
}


def _result_status_card(result) -> None:
    status_data = {
        "unique": ("✓ Solusi Unik", "status-card-success", "Sistem mempunyai tepat satu penyelesaian."),
        "none": ("✕ Tidak Ada Solusi", "status-card-error", "Sistem tidak konsisten."),
        "infinite": ("∞ Tak Hingga Banyak Solusi", "status-card-warning", "Sistem mempunyai variabel bebas."),
    }
    title, css_class, subtitle = status_data[result.status]
    st.markdown(
        f"""
        <div class="result-status-card {css_class}">
            <div class="result-status-title">{title}</div>
            <div class="result-status-subtitle">{subtitle}</div>
            <div class="result-status-explanation">{escape(result.message)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _method_card(result) -> None:
    details = METHOD_DETAILS[result.method]
    st.markdown(
        f"""
        <div class="method-info-card">
            <div class="method-info-title">Metode yang digunakan: {escape(result.method)}</div>
            <div class="method-info-grid">
                <div><span>Alur</span><b>{escape(details['alur'])}</b></div>
                <div><span>Bentuk akhir</span><b>{escape(details['hasil_matriks'])}</b></div>
                <div><span>Aritmetika</span><b>fractions.Fraction (rasional eksak)</b></div>
                <div><span>Strategi pivot</span><b>Partial pivoting</b></div>
            </div>
            <div class="method-info-note">{escape(details['cara_solusi'])}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _metrics(result, precision: int, mode: str) -> None:
    col1, col2, col3 = st.columns(3)
    col1.metric("rank(A)", result.rank_a)
    col2.metric("rank([A|b])", result.rank_augmented)
    col3.metric("Determinan A", display_number(result.determinant, precision, mode))


def _solution_cards(solution, precision: int, mode: str) -> None:
    cards = ["<div class='solution-grid'>"]
    for index, value in enumerate(solution):
        exact = escape(exact_text(value))
        displayed = escape(display_number(value, precision, mode))
        cards.append(
            f"""
            <div class="result-variable-card">
                <div class="result-variable-name">x<sub>{index + 1}</sub></div>
                <div class="result-variable-value">{displayed}</div>
                <div class="result-variable-exact">Nilai eksak: {exact}</div>
            </div>
            """
        )
    cards.append("</div>")
    st.markdown("".join(cards), unsafe_allow_html=True)


def _parametric_solution(result, precision: int, mode: str) -> None:
    free_vars = ", ".join(f"x{index + 1}" for index in result.free_columns)
    st.info(f"Variabel bebas: {free_vars}. Parameter t₁, t₂, … dapat bernilai sembarang bilangan real.")

    expressions = []
    for variable_index in range(len(result.parametric_solution)):
        expression = result.parametric_solution.get(variable_index)
        if expression is None:
            continue
        rendered = parametric_expression(expression, precision, mode)
        expressions.append(
            f"<div class='parametric-row'><b>x<sub>{variable_index + 1}</sub></b><span>=</span><code>{escape(rendered)}</code></div>"
        )

    st.markdown(
        "<div class='parametric-card'><div class='parametric-title'>Bentuk solusi parametrik</div>"
        + "".join(expressions)
        + "</div>",
        unsafe_allow_html=True,
    )


def _render_overview(result, precision: int, mode: str) -> None:
    _result_status_card(result)
    _method_card(result)
    _metrics(result, precision, mode)

    if result.status == "unique":
        st.markdown("### Solusi akhir")
        _solution_cards(result.solution, precision, mode)
        st.success("Solusi telah diverifikasi secara eksak dan memenuhi seluruh persamaan awal.")
    elif result.status == "infinite":
        _parametric_solution(result, precision, mode)
    else:
        st.error(
            "Pada bentuk eselon ditemukan baris dengan semua koefisien nol tetapi konstanta tidak nol, "
            "yang setara dengan pernyataan mustahil seperti 0 = c (c ≠ 0)."
        )

    st.markdown("### Dasar keputusan matematis")
    if result.status == "unique":
        st.markdown(
            f"- `rank(A) = rank([A|b]) = {result.rank_a}` dan nilainya sama dengan jumlah variabel.\n"
            f"- `det(A) = {display_number(result.determinant, precision, mode)}` sehingga matriks tidak singular."
        )
    elif result.status == "none":
        st.markdown(
            f"- `rank(A) = {result.rank_a}` sedangkan `rank([A|b]) = {result.rank_augmented}`.\n"
            "- Karena kedua rank berbeda, sistem tidak konsisten dan tidak mempunyai solusi."
        )
    else:
        st.markdown(
            f"- `rank(A) = rank([A|b]) = {result.rank_a}` tetapi lebih kecil dari jumlah variabel.\n"
            f"- Terdapat {len(result.free_columns)} variabel bebas, sehingga solusi berjumlah tak hingga."
        )


def _render_steps(result, precision: int, mode: str) -> None:
    st.caption(
        "Setiap langkah menampilkan Operasi Baris Elementer (OBE). Pecahan dipertahankan secara eksak agar tidak terjadi akumulasi galat pembulatan."
    )

    for index, step in enumerate(result.steps):
        title = step.get("title", f"Langkah {index + 1}")
        phase = step.get("phase", "Perhitungan")
        description = step.get("description", "")
        operation = step.get("operation", "")
        expanded = index == 0 or index == len(result.steps) - 1

        with st.expander(f"{index + 1}. {title} — {phase}", expanded=expanded):
            st.markdown(f"**Tujuan:** {description}")
            if operation:
                st.markdown(
                    f"<div class='operation-box'>{escape(operation)}</div>",
                    unsafe_allow_html=True,
                )
            st.markdown(
                matrix_html(
                    step["matrix"],
                    precision=precision,
                    mode=mode,
                    highlight_rows=step.get("highlight_rows", []),
                ),
                unsafe_allow_html=True,
            )


def _render_verification(result, precision: int, mode: str) -> None:
    if result.status != "unique":
        st.info("Verifikasi substitusi numerik tersedia ketika sistem memiliki solusi unik.")
        st.markdown("#### Matriks akhir")
        st.markdown(
            matrix_html(result.final_matrix, precision=precision, mode=mode),
            unsafe_allow_html=True,
        )
        return

    st.markdown("#### Substitusi kembali ke persamaan awal")
    st.caption("Perhitungan berikut dilakukan dengan pecahan eksak. Residual harus bernilai 0.")

    original_a = st.session_state.get("last_matrix", [])
    original_b = st.session_state.get("last_b", [])
    for row_index, verification in enumerate(result.verification):
        with st.container(border=True):
            if row_index < len(original_a):
                st.latex(equation_latex(original_a[row_index], original_b[row_index]))

            term_text = " + ".join(
                f"({display_number(coef, precision, mode)} × {display_number(value, precision, mode)})"
                for coef, value in zip(
                    verification["coefficients"], result.solution
                )
            )
            st.markdown(
                f"**Persamaan {verification['equation']}:** {term_text} "
                f"= **{display_number(verification['actual'], precision, mode)}**"
            )
            expected = display_number(verification["expected"], precision, mode)
            residual = display_number(verification["residual"], precision, mode)
            if verification["valid"]:
                st.success(f"Sesuai dengan b = {expected}; residual = {residual}.")
            else:
                st.error(f"Tidak sesuai dengan b = {expected}; residual = {residual}.")

    all_valid = all(item["valid"] for item in result.verification)
    if all_valid:
        st.markdown(
            "<div class='verification-success'>✓ Semua persamaan terpenuhi secara eksak. Ax = b terverifikasi.</div>",
            unsafe_allow_html=True,
        )


def render_results_section() -> None:
    if not st.session_state.get("calculated", False):
        return

    result = st.session_state.get("result")
    if result is None:
        return

    precision = st.session_state.get("display_precision", 6)
    mode = st.session_state.get("display_mode", "Pecahan + desimal")

    st.markdown("<div class='results-separator'></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-title results-title'>📘 HASIL PENYELESAIAN</div>", unsafe_allow_html=True)

    overview_tab, steps_tab, verification_tab = st.tabs(
        ["Ringkasan & Solusi", "Langkah Perhitungan", "Verifikasi"]
    )
    with overview_tab:
        _render_overview(result, precision, mode)
    with steps_tab:
        _render_steps(result, precision, mode)
    with verification_tab:
        _render_verification(result, precision, mode)
