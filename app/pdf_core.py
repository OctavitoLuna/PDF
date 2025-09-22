from __future__ import annotations
from typing import List, Tuple, Dict, Iterable
from io import BytesIO
from pypdf import PdfReader, PdfWriter

def _normalize_rot(deg: int) -> int:
    # Normaliza a 0/90/180/270
    return ((deg // 90) % 4) * 90

def export_with_changes(
    pdf_bytes: bytes,
    rotations_deg: Dict[int, int],
    deleted_pages: Iterable[int],
    ranges_visible_1based: List[Tuple[int, int, str]],
    base_name: str,
) -> List[Tuple[str, bytes]]:
    """
    Aplica:
      - Rotación por página (índices **originales** 0-based en 'rotations_deg')
      - Eliminación de páginas (índices **originales** 0-based en 'deleted_pages')
      - División por rangos **sobre el documento VISIBLE** (1-based) con nombres por rango
    Devuelve: [(filename, pdf_bytes), ...]
    """
    reader = PdfReader(BytesIO(pdf_bytes))
    n = len(reader.pages)

    deleted_set = set(int(i) for i in deleted_pages if 0 <= int(i) < n)

    # Mapa de índices visibles -> índices originales
    visible_idx_to_orig = [i for i in range(n) if i not in deleted_set]
    n_visible = len(visible_idx_to_orig)

    # Normaliza rotaciones
    norm_rot: Dict[int, int] = {i: _normalize_rot(deg) for i, deg in rotations_deg.items()}

    outputs: List[Tuple[str, bytes]] = []

    for (start_vis, end_vis, out_name) in ranges_visible_1based:
        # clamp y asegurar orden
        s1 = max(1, min(int(start_vis), n_visible))
        e1 = max(1, min(int(end_vis),   n_visible))
        if s1 > e1:
            s1, e1 = e1, s1

        # Convertir visibles(1-based) -> originales(0-based)
        s_vis0 = s1 - 1
        e_vis0 = e1 - 1
        writer = PdfWriter()

        for vis_pos in range(s_vis0, e_vis0 + 1):
            orig_idx = visible_idx_to_orig[vis_pos]
            page = reader.pages[orig_idx]
            deg = norm_rot.get(orig_idx, 0)
            if deg != 0:
                page.rotate(deg)  # pypdf 4.x API
            writer.add_page(page)

        out_buf = BytesIO()
        writer.write(out_buf)

        filename = out_name
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        outputs.append((filename, out_buf.getvalue()))

    return outputs
