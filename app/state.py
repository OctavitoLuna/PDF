from __future__ import annotations
from typing import Dict, List, Tuple
import streamlit as st

def ensure_state():
    if "pdf_bytes" not in st.session_state:
        st.session_state.pdf_bytes = None
    if "rotations" not in st.session_state:
        st.session_state.rotations: Dict[int, int] = {}
    if "deleted" not in st.session_state:
        st.session_state.deleted: set[int] = set()
    if "ranges" not in st.session_state:
        st.session_state.ranges: List[Dict] = []
    if "generated_outputs" not in st.session_state:
        st.session_state.generated_outputs: List[Tuple[str, bytes]] = []
    if "base_name" not in st.session_state:
        st.session_state.base_name = "documento.pdf"

def visible_index_map(total_pages: int) -> List[int]:
    deleted = st.session_state.deleted
    return [i for i in range(total_pages) if i not in deleted]
