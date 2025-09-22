from __future__ import annotations
from typing import List, Dict

def validate_ranges(ranges: List[Dict], n_visible: int) -> List[str]:
    errors: List[str] = []
    for i, r in enumerate(ranges, start=1):
        s = int(r.get("start", 1))
        e = int(r.get("end", 1))
        name = (r.get("name") or "").strip()
        if s < 1 or e < 1 or s > n_visible or e > n_visible:
            errors.append(f"Rango #{i}: fuera de límites (1..{n_visible}).")
        if s > e:
            errors.append(f"Rango #{i}: inicio no puede ser mayor que fin.")
        if not name.lower().endswith(".pdf"):
            errors.append(f"Rango #{i}: el nombre debe terminar en .pdf")
    return errors
