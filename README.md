
# PDF Toolkit — Girar, Dividir y Exportar

Herramienta visual para **rotar páginas**, **eliminar/restaurar**, **dividir por rangos** y **exportar** uno o varios PDFs (incluye descarga en ZIP). Interfaz oscura, minimalista y **responsive**.

---

## 1) Requisitos

- **Windows 10/11** (probado).  
  *(En macOS/Linux también funciona en modo desarrollo; el `.exe` es específico de Windows.)*
- **Python 3.10+** (recomendado 3.11 o 3.12)
- **Git** (opcional)
- **Navegador** (Chrome/Edge/Firefox)

---

## 2) Estructura del proyecto

```
PDF/
├─ app/
│  ├─ app.py            # app Streamlit (UI/flujo principal)
│  ├─ ui.py             # estilos y componentes de UI
│  ├─ pdf_core.py       # core de exportación (rotaciones, rangos, ZIP, etc.)
│  ├─ preview.py        # thumbnails/previas de páginas
│  ├─ state.py          # estado (rotations, deleted, ranges)
│  └─ ranges.py         # validaciones de rangos
├─ exports/             # (se crea) PDFs generados en ejecución dev
├─ requirements.txt     # dependencias
└─ main.py              # punto de entrada para PyInstaller
```

---

## 3) Crear y activar el entorno virtual

### Windows (PowerShell)

```powershell
# 1) Crear venv
python -m venv .venv

# 2) Activar venv
.\.venv\Scripts\Activate.ps1
```

> Para desactivar más tarde: `deactivate`

### macOS / Linux (bash/zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

## 4) Instalar dependencias

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

**Principales librerías**
- `streamlit` – interfaz web.
- `pymupdf` (módulo `fitz`) – render/lectura de PDF para vistas previas.
- `pypdf` – rotar, extraer y escribir PDFs.
- `Pillow` – utilidades de imagen.
- *(opcional para build)* `pyinstaller`.

---

## 5) Ejecutar en modo desarrollo

Con el venv **activo**:

```powershell
streamlit run app/app.py
```

- La app abrirá en `http://localhost:8501`.  
- Si el navegador no se abre, entra manualmente a `http://127.0.0.1:8501`.

---

## 6) Uso paso a paso

1) **Cargar PDF**  
   Panel izquierdo → “Selecciona un PDF”.  
2) **Vista previa y edición**  
   - Rotar con **⟲ -90°** / **⟳ +90°** o **↺ Reset**.  
   - Eliminar/restaurar con **🗑️/↩️**.  
3) **Rangos de división (sobre páginas visibles)**  
   - “➕ Añadir rango”.  
   - Define **Inicio** y **Fin** y el **Nombre (.pdf)** por salida.  
   - Puedes borrar un rango con **❌**.  
4) **Exportar**  
   - Botón **“🗜️ Generar y descargar TODO en ZIP”**.  
   - Luego aparecen botones de descarga **individual** y un **ZIP** con todas las salidas.

---

## 7) Crear el ejecutable `.exe` (Windows)

### 7.1 Instalar PyInstaller

```powershell
pip install pyinstaller
```

### 7.2 Limpiar builds previos

```powershell
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
Remove-Item -Force PDFToolkit.spec -ErrorAction SilentlyContinue
```

### 7.3 Compilar en **una sola línea**

```powershell
pyinstaller --noconsole --onefile `
  --name "PDFToolkit" `
  --add-data "app;app" `
  --add-data "exports;exports" `
  --hidden-import fitz `
  --hidden-import pymupdf `
  --hidden-import pypdf `
  --collect-all streamlit `
  main.py
```

- El `.exe` queda en **`dist/PDFToolkit.exe`**.
- Si quieres ver logs en vivo, usa `--console`.

### 7.4 Ejecutar el `.exe`

- Doble clic a `dist/PDFToolkit.exe`.
- Se levanta un servidor local en `http://127.0.0.1:8501`.

---

## 8) Script de build (opcional)

Crea `build.ps1` en la raíz para automatizar:

```powershell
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
```

Ejecuta:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.build.ps1
```

---

## 9) Problemas comunes

- **El navegador no abre solo** → entra manual a `http://127.0.0.1:8501`.  
- **Puerto ocupado** → `streamlit run app/app.py --server.port=8502`.  
- **“No package metadata…”** → añade `--collect-all streamlit`.  
- **No se generan PDFs** → revisa que definiste al menos un rango válido y haya páginas visibles.

---

## 10) Créditos

- Hecho por **Octavio Luna**.  
- Implementación en **Streamlit** con **PyMuPDF** y **PyPDF**.  
- Interfaz oscura y responsive.
