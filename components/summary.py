# -*- coding: utf-8 -*-
"""Ringkasan status sistem persamaan."""

import streamlit as st

from components.validation import validate_matrix


def render_summary() -> None:
    st.markdown("<div class='section-title'>📊 RINGKASAN</div>", unsafe_allow_html=True)

    size = st.session_state.get("matrix_size", 2)
    method = st.session_state.get("method", "Eliminasi Gauss")
    matrix = st.session_state.get("matrix", [])
    validation = validate_matrix(matrix, size)
    calculated = st.session_state.get("calculated", False)
    result = st.session_state.get("result")

    if calculated and result is not None:
        status_map = {
            "unique": ("Solusi unik", "badge-green"),
            "none": ("Tidak ada solusi", "badge-red"),
            "infinite": ("Tak hingga solusi", "badge-yellow"),
        }
        status_text, status_class = status_map[result.status]
    elif validation.valid:
        status_text, status_class = "Siap dihitung", "badge-green"
    elif validation.complete:
        status_text, status_class = "Input tidak valid", "badge-red"
    else:
        status_text, status_class = "Belum lengkap", "badge-yellow"

    variable_text = ", ".join(f"x<sub>{index + 1}</sub>" for index in range(size))

    st.markdown(
        f"""
        <div class="summary-list">
            <div class="summary-item"><span class="summary-label">Ukuran</span><span class="summary-badge badge-blue">{size} × {size}</span></div>
            <div class="summary-item"><span class="summary-label">Metode</span><span class="summary-badge badge-purple">{method.replace('Eliminasi ', '')}</span></div>
            <div class="summary-item"><span class="summary-label">Variabel</span><span class="summary-badge badge-purple">{variable_text}</span></div>
            <div class="summary-item"><span class="summary-label">Aritmetika</span><span class="summary-badge badge-blue">Rasional eksak</span></div>
            <div class="summary-item"><span class="summary-label">Status</span><span class="summary-badge {status_class}">{status_text}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if calculated and result is not None:
        st.markdown(
            f"""
            <div class="rank-card">
                <div><b>rank(A)</b><span>{result.rank_a}</span></div>
                <div><b>rank([A|b])</b><span>{result.rank_augmented}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="tips-card">
            <div class="tips-header">💡 <span class="tips-title">Dasar Klasifikasi</span></div>
            <div class="tips-content">
                Jenis solusi ditentukan melalui perbandingan <b>rank(A)</b>, <b>rank([A|b])</b>, dan jumlah variabel—bukan hanya dari pesan error program.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
