# app/ui.py
from __future__ import annotations
import base64
import streamlit as st

PRIMARY_BG = "#0f1f1a"
PRIMARY_ACCENT = "#4aa287"
DANGER = "#da4453"
TEXT = "#e9f2ef"
TEXT_SOFT = "#b9c9c3"

def inject_styles():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&display=swap');
    html, body, [class^="css"]  {{
      font-family: 'Poppins', system-ui, -apple-system, Segoe UI, Roboto, sans-serif !important;
    }}
    .stApp {{
      background: linear-gradient(135deg, #1d3d34 0%, {PRIMARY_BG} 100%);
      color: {TEXT};
    }}
    .section {{
      background: rgba(255,255,255,0.04);
      border: 1px solid rgba(255,255,255,0.08);
      border-radius: 16px;
      padding: 16px;
    }}
    .caption-dim {{
      color: {TEXT_SOFT};
      font-size: 13px;
    }}
    .stButton>button {{
      border-radius: 12px;
      padding: 10px 16px;
      border: 0;
      font-weight: 600;
    }}
    .primary-btn > button {{
      background: {PRIMARY_ACCENT}!important;
      color:#0e1a16!important;
    }}
    .danger-btn > button  {{
      background: {DANGER}!important;
      color:white!important;
    }}

    /* Miniaturas con overlay rojo cuando están eliminadas */
    .thumb-wrap {{
      position: relative;
      border-radius: 14px;
      overflow: hidden;
      border: 1px solid rgba(255,255,255,0.08);
    }}
    .thumb-img {{
      width: 100%;
      height: auto;
      display: block;
    }}
    .thumb-wrap.deleted {{
      border-color: {DANGER};
      box-shadow: 0 0 0 2px rgba(218,68,83,0.35);
    }}
    .thumb-wrap.deleted::after {{
      content: "";
      position: absolute;
      inset: 0;
      background: linear-gradient(to bottom, rgba(218,68,83,0.22), rgba(218,68,83,0.10));
      pointer-events: none;
    }}
    .thumb-cap {{
      text-align:center;
      color: {TEXT_SOFT};
      font-size: 13px;
      margin-top: 6px;
    }}

    .footer {{
      text-align:center;
      color:{TEXT_SOFT};
      margin-top: 24px;
      padding-top: 12px;
      border-top: 1px solid rgba(255,255,255,0.12);
    }}
    </style>
    """, unsafe_allow_html=True)

def thumbnail(img_bytes: bytes, caption: str, deleted: bool = False):
    """Renderiza una miniatura con HTML para poder aplicar estilos (incl. overlay rojo si eliminada)."""
    b64 = base64.b64encode(img_bytes).decode("ascii")
    cls = "thumb-wrap deleted" if deleted else "thumb-wrap"
    st.markdown(
        f"""
        <div class="{cls}">
          <img class="thumb-img" src="data:image/png;base64,{b64}" />
        </div>
        <div class="thumb-cap">{caption}</div>
        """,
        unsafe_allow_html=True,
    )
