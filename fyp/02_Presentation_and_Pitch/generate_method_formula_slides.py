import os
import shutil
import subprocess
from pathlib import Path
import pymupdf

WORKSPACE = Path(__file__).resolve().parent.parent.parent
FYP_DIR = WORKSPACE / "fyp" / "02_Presentation_and_Pitch"
DOWNLOADS_DIR = Path.home() / "Downloads" / "fyp"
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

PNG_DIR = FYP_DIR / "canva_lit_review_slides_png"
PNG_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADS_PNG_DIR = DOWNLOADS_DIR / "canva_lit_review_slides_png"
DOWNLOADS_PNG_DIR.mkdir(parents=True, exist_ok=True)

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not Path(EDGE_EXE).exists():
    EDGE_EXE = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"

SLIDES = [
    {
        "name": "Methodology",
        "html": FYP_DIR / "canva_method_slide.html",
        "pdf": FYP_DIR / "canva_method_slide.pdf",
        "png": FYP_DIR / "canva_method_slide.png",
    },
    {
        "name": "Formulas",
        "html": FYP_DIR / "canva_formula_slide.html",
        "pdf": FYP_DIR / "canva_formula_slide.pdf",
        "png": FYP_DIR / "canva_formula_slide.png",
    }
]

def render_slides():
    print("=" * 60)
    print("RENDERING METHOD & FORMULA SLIDES TO PDF & HIGH-RES PNG")
    print("=" * 60)

    for s in SLIDES:
        html_path = s["html"]
        pdf_path = s["pdf"]
        png_path = s["png"]

        print(f"\n[INFO] Rendering {s['name']} slide from {html_path.name}...")
        cmd = [
            EDGE_EXE,
            "--headless",
            "--disable-gpu",
            f"--print-to-pdf={pdf_path}",
            str(html_path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[ERROR] Edge rendering failed: {res.stderr}")
            continue

        print(f"[PDF] Generated: {pdf_path} ({pdf_path.stat().st_size} bytes)")

        # Convert to high-res PNG via pymupdf
        doc = pymupdf.open(pdf_path)
        page = doc[0]
        pix = page.get_pixmap(dpi=200)
        pix.save(png_path)
        print(f"[PNG] Exported: {png_path} ({pix.width}x{pix.height})")

        # Copy to Downloads
        dest_pdf = DOWNLOADS_DIR / pdf_path.name
        dest_png = DOWNLOADS_DIR / png_path.name
        shutil.copy2(pdf_path, dest_pdf)
        shutil.copy2(png_path, dest_png)
        
        # Also copy to PNG directories
        shutil.copy2(png_path, PNG_DIR / png_path.name)
        shutil.copy2(png_path, DOWNLOADS_PNG_DIR / png_path.name)
        print(f"[COPIED] -> {dest_pdf}")
        print(f"[COPIED] -> {dest_png}")

    print("\n[SUCCESS] Method and Formula slides rendered and copied successfully!")

if __name__ == "__main__":
    render_slides()
