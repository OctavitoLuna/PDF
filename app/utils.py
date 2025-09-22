from __future__ import annotations
import re
from datetime import datetime
from typing import List, Tuple

Range = Tuple[int, int]

def parse_ranges(s: str, max_pages: int) -> List[Range]:
    """
    Convierte '1-3,5,8-10' en [(1,3),(5,5),(8,10)]. Valida límites 1..max_pages.
    Fusiona solapamientos y ordena.
    """
    s = s.strip()
    if not s:
        return []
    parts = [p.strip() for p in s.split(",") if p.strip()]
    ranges: List[Range] = []
    for part in parts:
        if "-" in part:
            a, b = part.split("-", 1)
            a, b = int(a), int(b)
        else:
            a = b = int(part)
        if a < 1 or b < 1 or a > max_pages or b > max_pages:
            raise ValueError(f"Rango fuera de límites: {part} (1..{max_pages})")
        if a > b:
            a, b = b, a
        ranges.append((a, b))

    ranges.sort()
    merged: List[Range] = []
    for start, end in ranges:
        if not merged or start > merged[-1][1] + 1:
            merged.append((start, end))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
    return merged

def format_name(template: str, base_name: str, idx: int, start: int, end: int) -> str:
    """
    Rellena variables de nombre. Soporta: {base}, {index}, {start}, {end}, {date}
    """
    date = datetime.now().strftime("%Y%m%d-%H%M%S")
    safe_base = re.sub(r'[^A-Za-z0-9_\-\.]+', "_", base_name)
    name = template.format(base=safe_base, index=idx, start=start, end=end, date=date)
    if not name.lower().endswith(".pdf"):
        name += ".pdf"
    return name
