# -*- coding: utf-8 -*-
"""Panel pengaturan aplikasi."""

import streamlit as st

from components.state import empty_matrix, invalidate_result, replace_matrix, reset_application


EXAMPLES = {
    "Pilih contoh…": None,
    "Solusi unik 3×3": [
        ["1", "1", "1", "6"],
        ["1", "2", "-1", "2"],
        ["2", "1", "2", "10"],
    ],
    "Perlu pertukaran pivot 3×3": [
        ["0", "2", "1", "4"],
        ["1", "-1", "2", "3"],
        ["2", "1", "-1", "1"],
    ],
    "Tidak memiliki solusi 2×2": [
        ["1", "1", "2"],
        ["2", "2", "5"],
    ],
    "Tak hingga banyak solusi 2×2": [
        ["1", "1", "2"],
        ["2", "2", "4"],
    ],
    "Input pecahan 2×2": [
        ["1/2", "1/3", "5/6"],
        ["2/3", "-1/4", "5/12"],
    ],
}


def resize_matrix(old_matrix: list[list[str]], new_size: int) -> list[list[str]]:
    new_matrix = empty_matrix(new_size)
    if not old_matrix:
        return new_matrix

    old_rows = len(old_matrix)
    old_variable_count = len(old_matrix[0]) - 1 if old_rows else 0

    for row in range(min(old_rows, new_size)):
        for col in range(min(old_variable_count, new_size)):
            new_matrix[row][col] = old_matrix[row][col]
        new_matrix[row][new_size] = old_matrix[row][old_variable_count]

    return new_matrix


def render_sidebar() -> None:
    st.markdown("<div class='section-title'>⚙️ PENGATURAN</div>", unsafe_allow_html=True)

    current_size = st.session_state.get("matrix_size", 2)
    sizes = [2, 3, 4, 5, 6]
    new_size = st.selectbox(
        "Ukuran sistem (n × n)",
        sizes,
        index=sizes.index(current_size),
        key="matrix_size_selectbox",
        help="Jumlah persamaan sama dengan jumlah variabel.",
    )

    if new_size != current_size:
        st.session_state.matrix_size = new_size
        st.session_state.matrix = resize_matrix(st.session_state.get("matrix", []), new_size)
        st.session_state.reset_cnt += 1
        invalidate_result()
        st.rerun()

    methods = ["Eliminasi Gauss", "Eliminasi Gauss-Jordan"]
    current_method = st.session_state.get("method", methods[0])
    new_method = st.radio(
        "Metode penyelesaian",
        methods,
        index=methods.index(current_method),
        key="method_radio",
    )
    if new_method != current_method:
        st.session_state.method = new_method
        invalidate_result()
        st.rerun()

    st.markdown("<div class='sidebar-divider'></div>", unsafe_allow_html=True)
    st.markdown("**Tampilan angka**")

    display_modes = ["Pecahan + desimal", "Desimal"]
    current_mode = st.session_state.get("display_mode", display_modes[0])
    selected_mode = st.selectbox(
        "Format hasil",
        display_modes,
        index=display_modes.index(current_mode),
        label_visibility="collapsed",
    )
    if selected_mode != current_mode:
        st.session_state.display_mode = selected_mode
        st.rerun()

    precisions = [4, 6, 8, 10]
    current_precision = st.session_state.get("display_precision", 6)
    selected_precision = st.selectbox(
        "Digit desimal",
        precisions,
        index=precisions.index(current_precision),
        format_func=lambda value: f"{value} digit desimal",
    )
    if selected_precision != current_precision:
        st.session_state.display_precision = selected_precision
        st.rerun()

    st.markdown("<div class='sidebar-divider'></div>", unsafe_allow_html=True)
    selected_example = st.selectbox("Contoh pengujian", list(EXAMPLES.keys()))
    if st.button("Muat Contoh", use_container_width=True, disabled=EXAMPLES[selected_example] is None):
        example = EXAMPLES[selected_example]
        replace_matrix([row[:] for row in example], len(example))
        st.rerun()

    control_col_1, control_col_2 = st.columns(2)
    with control_col_1:
        if st.button("Kosongkan", use_container_width=True):
            replace_matrix(empty_matrix(st.session_state.matrix_size))
            st.rerun()
    with control_col_2:
        if st.button("Reset", key="reset_btn", use_container_width=True):
            reset_application()
            st.rerun()

    st.markdown(
        """
        <div class="instructions-card">
            <div class="instructions-header">ⓘ <span class="instructions-title">Petunjuk</span></div>
            <ul class="instructions-list">
                <li>Masukkan koefisien setiap variabel dan konstanta <b>b</b>.</li>
                <li>Gunakan format <b>3/4</b> untuk hasil pecahan yang eksak.</li>
                <li>Pilih metode, lalu klik <b>Hitung Penyelesaian</b>.</li>
                <li>Periksa tab ringkasan, langkah, dan verifikasi.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
