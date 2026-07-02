# -*- coding: utf-8 -*-
"""Pengelolaan session state aplikasi."""

import streamlit as st


def empty_matrix(size: int) -> list[list[str]]:
    return [["" for _ in range(size + 1)] for _ in range(size)]


def initialize_state() -> None:
    defaults = {
        "matrix_size": 2,
        "method": "Eliminasi Gauss",
        "matrix": empty_matrix(2),
        "calculated": False,
        "result": None,
        "reset_cnt": 0,
        "display_precision": 6,
        "display_mode": "Pecahan + desimal",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def invalidate_result() -> None:
    """Menghapus hasil lama saat input atau metode berubah."""
    st.session_state.calculated = False
    st.session_state.result = None


def replace_matrix(matrix: list[list[str]], size: int | None = None) -> None:
    if size is None:
        size = len(matrix)
    st.session_state.matrix_size = size
    st.session_state.matrix = matrix
    st.session_state.reset_cnt = st.session_state.get("reset_cnt", 0) + 1
    invalidate_result()


def reset_application() -> None:
    st.session_state.matrix_size = 2
    st.session_state.method = "Eliminasi Gauss"
    st.session_state.matrix = empty_matrix(2)
    st.session_state.reset_cnt = st.session_state.get("reset_cnt", 0) + 1
    invalidate_result()
