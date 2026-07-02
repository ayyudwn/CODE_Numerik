# -*- coding: utf-8 -*-
"""Header dan informasi aplikasi."""

import streamlit as st


@st.dialog("Tentang Aplikasi")
def show_about_dialog() -> None:
    st.markdown(
        """
        ### 🧮 The Eliminators
        Aplikasi pembelajaran untuk menyelesaikan Sistem Persamaan Linear menggunakan **Eliminasi Gauss** dan **Eliminasi Gauss-Jordan**.

        **Cara perhitungan:**
        - **Eliminasi Gauss:** partial pivoting → bentuk eselon baris (REF) → substitusi balik.
        - **Gauss-Jordan:** partial pivoting → normalisasi pivot → bentuk eselon baris terreduksi (RREF).
        - **Ketepatan angka:** operasi internal memakai `fractions.Fraction`, sehingga bilangan bulat, desimal, dan pecahan dihitung sebagai bilangan rasional eksak.
        - **Klasifikasi solusi:** memakai rank matriks berdasarkan Teorema Rouché–Capelli.

        Aplikasi juga menampilkan determinan, langkah operasi baris elementer, solusi parametrik, dan verifikasi kembali ke persamaan awal.
        """
    )


def render_header() -> None:
    col1, col2 = st.columns([4, 1.35], vertical_alignment="center")

    with col1:
        st.markdown(
            """
            <div class="header-left">
                <div class="logo-box">
                    <div class="logo-dot"></div><div class="logo-dot"></div><div class="logo-dot"></div>
                    <div class="logo-dot"></div><div class="logo-dot"></div><div class="logo-dot"></div>
                    <div class="logo-dot"></div><div class="logo-dot"></div><div class="logo-dot"></div>
                </div>
                <div class="header-titles">
                    <div class="header-title">THE ELIMINATORS</div>
                    <div class="header-subtitle">Exact Linear Equation Solver • Gauss & Gauss-Jordan</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        if st.button("ⓘ Tentang", key="about_btn", use_container_width=True):
            show_about_dialog()
