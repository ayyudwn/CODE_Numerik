# -*- coding: utf-8 -*-
"""The Eliminators — aplikasi penyelesaian SPL berbasis Streamlit."""

from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="The Eliminators - Exact Linear Equation Solver",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from components.state import initialize_state

initialize_state()


def load_css() -> None:
    css_path = Path(__file__).parent / "assets" / "style.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


load_css()

from components.header import render_header
from components.matrix_input import (
    handle_calculation,
    render_augmented_preview_section,
    render_matrix_input_section,
)
from components.result import render_results_section
from components.sidebar import render_sidebar
from components.summary import render_summary
from components.validation import validate_matrix

render_header()
st.markdown("<div class='top-spacer'></div>", unsafe_allow_html=True)

left_col, center_col, right_col = st.columns([1.05, 2.7, 1.05], gap="large")

with left_col:
    with st.container(border=True):
        render_sidebar()

with center_col:
    with st.container(border=True):
        render_matrix_input_section()

    with st.container(border=True):
        render_augmented_preview_section()

    validation = validate_matrix(
        st.session_state.get("matrix", []), st.session_state.get("matrix_size", 2)
    )
    if st.button(
        "▶ Hitung Penyelesaian",
        key="solve_btn",
        use_container_width=True,
        type="primary",
        disabled=not validation.valid,
    ):
        handle_calculation()

    if not validation.valid:
        st.caption("Tombol hitung akan aktif setelah seluruh input terisi dengan angka yang valid.")

    render_results_section()

with right_col:
    with st.container(border=True):
        render_summary()

    st.markdown(
        """
        <div class="accuracy-card">
            <div class="accuracy-title">🎯 Ketepatan Perhitungan</div>
            <p>Angka dihitung sebagai <b>pecahan rasional eksak</b>. Desimal hanya digunakan untuk tampilan, bukan sebagai dasar operasi eliminasi.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
