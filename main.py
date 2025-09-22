# main.py  — launcher robusto para Streamlit empaquetado
from __future__ import annotations

import os
import sys
from pathlib import Path

# --- imports "sentinela" para que PyInstaller incluya pypdf ---
import pypdf
from pypdf import PdfReader, PdfWriter
# --------------------------------------------------------------

def main():
    BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)).resolve()
    APP_FILE = str(BASE / "app" / "app.py")
    (BASE / "exports").mkdir(exist_ok=True)
    os.chdir(BASE)

    import streamlit.web.cli as stcli
    sys.argv = [
        "streamlit", "run", APP_FILE,
        "--server.headless=false",           # <— abre el navegador
        "--browser.gatherUsageStats=false",
        "--server.address=127.0.0.1",
        "--global.developmentMode=false",
        "--server.port=8501",
    ]
    sys.exit(stcli.main())

if __name__ == "__main__":
    main()
