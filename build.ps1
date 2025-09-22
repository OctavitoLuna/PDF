# build.ps1
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
Remove-Item -Force PDFToolkit.spec -ErrorAction SilentlyContinue

pyinstaller --noconsole --onefile `
  --name "PDFToolkit" `
  --add-data "app;app" `
  --add-data "exports;exports" `
  --hidden-import fitz `
  --hidden-import pymupdf `
  --hidden-import pypdf `
  --collect-all streamlit `
  main.py
