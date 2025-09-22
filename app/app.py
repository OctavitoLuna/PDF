from __future__ import annotations
import os, io, zipfile
from typing import Dict, List
import streamlit as st

from preview import render_thumbnails
from pdf_core import export_with_changes
from state import ensure_state, visible_index_map
from ranges import validate_ranges
from ui import inject_styles, thumbnail

# ---------- PAGE SETUP ----------
st.set_page_config(page_title="PDF Toolkit", page_icon="📄", layout="wide")
inject_styles()
st.title("📄 PDF Toolkit — Girar, Dividir y Exportar")

# ---------- SIDEBAR: CARGA PDF ---------
with st.sidebar:
    st.header("Paso 1: Cargar PDF")
    uploaded = st.file_uploader("Selecciona un PDF", type=["pdf"])
    if uploaded is not None:
        st.session_state.pdf_bytes = uploaded.read()
        st.session_state.base_name = uploaded.name
        # mantén rotaciones/rangos si quieres; vaciamos resultados para que no confunda
        st.session_state.generated_outputs = []

ensure_state()

if not st.session_state.pdf_bytes:
    st.info("Sube un PDF para empezar.")
    st.stop()

pdf_bytes = st.session_state.pdf_bytes
rotations: Dict[int, int] = st.session_state.rotations
deleted: set[int] = st.session_state.deleted
ranges: List[Dict] = st.session_state.ranges

# ---------- PASO 2: PREVIEW / ROTAR / ELIMINAR ----------
st.header("Paso 2: Vista previa y rotación por página")

thumbs = render_thumbnails(pdf_bytes, rotations, max_width=260)

# Mapa de índices visibles (original -> visible pos 1-based)
n_total = len(thumbs)
visible_orig_indexes = [i for i in range(n_total) if i not in deleted]   # lista de índices originales que están visibles
# Diccionario para lookup rápido original->visible_position (1-based)
orig_to_visible = {orig: pos+1 for pos, orig in enumerate(visible_orig_indexes)}

# Selector de tamaño (antes “Densidad”)
size_label = st.radio("Tamaño de miniaturas", ["Automático", "Pequeñas", "Medianas", "Grandes"], horizontal=True)
if size_label == "Pequeñas":
    cols_per_row = 4
elif size_label == "Medianas":
    cols_per_row = 3
elif size_label == "Grandes":
    cols_per_row = 2
else:
    cols_per_row = 4 if len(thumbs) >= 8 else (3 if len(thumbs) >= 4 else 2)

rows = (len(thumbs) + cols_per_row - 1) // cols_per_row
for r in range(rows):
    cols = st.columns(cols_per_row, gap="medium")
    for c in range(cols_per_row):
        i = r * cols_per_row + c
        if i >= len(thumbs): 
            continue
        with cols[c]:
            # Si no está eliminada -> mostrar número VISUAL (visible 1-based)
            if i not in deleted:
                vis_num = orig_to_visible[i]  # 1-based visible position
                caption = f"Página {vis_num}"
            else:
                # Eliminada: mantenemos su número original y el badge (eliminada)
                caption = f"Página {i+1} (eliminada)"
            # Render custom con overlay rojo si está eliminada
            thumbnail(thumbs[i], caption, deleted=(i in deleted))

            # Controles
            b1, b2, b3, b4 = st.columns(4)
            with b1:
                if st.button("⟲ -90°", key=f"rotl_{i}"):
                    rotations[i] = rotations.get(i, 0) - 90
                    st.rerun()
            with b2:
                if st.button("⟳ +90°", key=f"rotr_{i}"):
                    rotations[i] = rotations.get(i, 0) + 90
                    st.rerun()
            with b3:
                if st.button("↺ Reset", key=f"res_{i}"):
                    if i in rotations:
                        rotations.pop(i)
                        st.rerun()
            with b4:
                lab = "🗑️" if i not in deleted else "↩️"
                if st.button(lab, key=f"del_{i}"):
                    if i in deleted:
                        deleted.remove(i)   # al restaurar, recupera su lugar original; visible_num se recalcula
                    else:
                        deleted.add(i)
                    st.rerun()

# Recalcular visibles tras interacción
visible_orig_indexes = [i for i in range(n_total) if i not in deleted]
n_visible = len(visible_orig_indexes)
st.markdown(f"**Páginas totales:** {n_total}  |  **Visibles:** {n_visible}  |  **Eliminadas:** {n_total - n_visible}")

st.divider()

# ---------- PASO 3: RANGOS INTERACTIVOS ----------
st.header("Paso 3: Definir rangos de división (interactivo)")
st.caption("Trabajas sobre las **páginas visibles** (1-based). Si eliminas/recuperas páginas, la numeración se adapta.")

c_add, c_clear, _ = st.columns([1,1,6])
with c_add:
    if st.button("➕ Añadir rango", key="add_range", use_container_width=True):
        ranges.append({"start": 1, "end": max(1, n_visible), "name": f"parte{len(ranges)+1}.pdf"})
        st.rerun()
with c_clear:
    if ranges and st.button("🗑️ Borrar todos", key="wipe_ranges", use_container_width=True):
        ranges.clear(); st.rerun()

errors = validate_ranges(ranges, n_visible)
for idx, item in enumerate(ranges):
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([1,1,3,1])
        with c1:
            s = st.number_input("Inicio", min_value=1, max_value=max(1,n_visible),
                                value=min(max(1,int(item.get("start",1))), max(1,n_visible)),
                                step=1, key=f"r_start_{idx}")
        with c2:
            e = st.number_input("Fin", min_value=1, max_value=max(1,n_visible),
                                value=min(max(1,int(item.get("end",1))), max(1,n_visible)),
                                step=1, key=f"r_end_{idx}")
        with c3:
            nm = st.text_input("Nombre (.pdf)", value=item.get("name", f"parte{idx+1}.pdf"), key=f"r_name_{idx}")
        with c4:
            st.write("")
            if st.button("❌", key=f"r_del_{idx}"):
                ranges.pop(idx); st.rerun()
        item["start"], item["end"], item["name"] = int(s), int(e), (nm.strip() or f"parte{idx+1}.pdf")

errors = validate_ranges(ranges, n_visible)
if errors:
    for msg in errors: st.error(msg)
elif not ranges:
    st.info("Aún no definiste rangos.")
else:
    st.success(f"{len(ranges)} rango(s) definidos sobre {n_visible} página(s) visibles.")

st.divider()

# ---------- PASO 4: EXPORTAR (ZIP único + descargas persistentes) ----------
st.header("Paso 4: Exportar")
export_dir = os.path.join(os.path.dirname(__file__), "..", "exports")
os.makedirs(export_dir, exist_ok=True)

if ranges:
    st.subheader("Resumen de salidas")
    for item in ranges:
        st.write(f"- **{item['name']}** ← páginas visibles **{item['start']}–{item['end']}**")

do_zip = st.button("🗜️ Generar y descargar TODO en ZIP", key="gen_zip", use_container_width=True)
if do_zip:
    if errors:
        st.error("Corrige los errores en los rangos antes de exportar.")
    elif not ranges:
        st.error("Debes definir al menos un rango.")
    elif n_visible == 0:
        st.error("No hay páginas visibles (todas eliminadas).")
    else:
        with st.spinner("Generando PDFs..."):
            tuple_ranges = [(int(d["start"]), int(d["end"]), d["name"]) for d in ranges]
            outputs = export_with_changes(
                pdf_bytes=pdf_bytes,
                rotations_deg=rotations,
                deleted_pages=deleted,
                ranges_visible_1based=tuple_ranges,
                base_name=os.path.splitext(st.session_state.get("base_name","documento"))[0],
            )
            st.session_state.generated_outputs = outputs
            for fname, data in outputs:
                with open(os.path.join(export_dir, fname), "wb") as f:
                    f.write(data)

# Descargas persistentes
outputs = st.session_state.generated_outputs
if outputs:
    st.success(f"Generados {len(outputs)} archivo(s). Descarga individual o ZIP:")
    for fname, data in outputs:
        st.download_button(
            label=f"⬇️ Descargar {fname}",
            data=data,
            file_name=fname,
            mime="application/pdf",
            key=f"dl_{fname}",
        )
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as z:
        for fname, data in outputs:
            z.writestr(fname, data)
    st.download_button(
        "⬇️ Descargar ZIP (todos)",
        data=zbuf.getvalue(),
        file_name=f"{os.path.splitext(st.session_state.get('base_name','documento'))[0]}_salidas.zip",
        mime="application/zip",
        key="dl_zip_ready",
    )

# ---------- FOOTER ----------
st.markdown('<div class="footer">Hecho por <strong>Octavio Luna</strong></div>', unsafe_allow_html=True)
