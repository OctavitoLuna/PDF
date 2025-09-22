from __future__ import annotations
import io
from typing import List
import fitz  # PyMuPDF

def render_thumbnails(pdf_bytes: bytes, rotations_deg: dict[int, int], max_width: int = 300) -> List[bytes]:
    """
    Renderiza miniaturas PNG para cada página aplicando rotación visual (no escribe en el PDF).
    rotations_deg: dict de índice 0-based -> grados (múltiplos de 90, pueden ser negativos)
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    thumbs: List[bytes] = []
    for i, page in enumerate(doc):
        rotate = ((rotations_deg.get(i, 0) // 90) * 90) % 360
        mat = fitz.Matrix(1, 1).prerotate(rotate)
        pix = page.get_pixmap(matrix=mat, alpha=False)

        # Reescalar a ancho máximo
        scale = max_width / pix.width if pix.width > max_width else 1.0
        if scale != 1.0:
            mat2 = fitz.Matrix(scale, scale)
            pix = page.get_pixmap(matrix=mat * mat2, alpha=False)

        buf = io.BytesIO(pix.tobytes("png"))
        thumbs.append(buf.getvalue())
    doc.close()
    return thumbs
