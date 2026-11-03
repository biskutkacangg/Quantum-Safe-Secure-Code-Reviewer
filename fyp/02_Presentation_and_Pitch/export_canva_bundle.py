import shutil
from pathlib import Path
import pymupdf
from pptx import Presentation
from pptx.util import Inches

WORKSPACE = Path(__file__).resolve().parent.parent.parent
FYP_DIR = WORKSPACE / "fyp" / "02_Presentation_and_Pitch"
LIT_PDF = FYP_DIR / "canva_lit_review_slides.pdf"

PNG_DIR = FYP_DIR / "canva_lit_review_slides_png"
PNG_DIR.mkdir(parents=True, exist_ok=True)

DOWNLOADS_DIR = Path.home() / "Downloads" / "fyp" / "canva_lit_review_slides_png"
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

PPTX_OUTPUT = FYP_DIR / "canva_lit_review_slides.pptx"
DOWNLOADS_PPTX = Path.home() / "Downloads" / "fyp" / "canva_lit_review_slides.pptx"

# 1. Render high-res PNGs from canva_lit_review_slides.pdf (300 DPI for ultra-crisp Canva import)
doc = pymupdf.open(LIT_PDF)
prs = Presentation()
prs.slide_width = Inches(13.333) # 16:9 widescreen
prs.slide_height = Inches(7.5)

png_paths = []
for i in range(len(doc)):
    page = doc[i]
    pix = page.get_pixmap(dpi=200) # 200 DPI gives ~4000x2250 resolution
    png_name = f"canva_lit_review_slide_part_{i+1}_of_{len(doc)}.png"
    out_png = PNG_DIR / png_name
    pix.save(out_png)
    png_paths.append(out_png)
    shutil.copy2(out_png, DOWNLOADS_DIR / png_name)
    print(f"[PNG] Exported {out_png.name} ({pix.width}x{pix.height})")

    # Add to PPTX
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    slide.shapes.add_picture(str(out_png), 0, 0, width=Inches(13.333), height=Inches(7.5))

prs.save(PPTX_OUTPUT)
shutil.copy2(PPTX_OUTPUT, DOWNLOADS_PPTX)
print(f"[PPTX] Saved companion presentation to: {PPTX_OUTPUT}")
print(f"[PPTX] Copied to Downloads: {DOWNLOADS_PPTX}")
