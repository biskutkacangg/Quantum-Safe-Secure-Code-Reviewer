import shutil
from pathlib import Path
import pymupdf

WORKSPACE = Path(__file__).resolve().parent.parent.parent
FYP_DIR = WORKSPACE / "fyp" / "02_Presentation_and_Pitch"
TARGET_PDF = FYP_DIR / "PQC Secure Code Review canva proposal defense.pdf"
BACKUP_PDF = FYP_DIR / "PQC Secure Code Review canva proposal defense.pdf.bak"
LIT_PDF = FYP_DIR / "canva_lit_review_slides.pdf"

DOWNLOADS_DIR = Path.home() / "Downloads"
DOWNLOADS_PDF = DOWNLOADS_DIR / "PQC Secure Code Review canva proposal defense.pdf"

# 1. Backup if not already backed up
if not BACKUP_PDF.exists():
    shutil.copy2(TARGET_PDF, BACKUP_PDF)
    print(f"[BACKUP] Created backup at {BACKUP_PDF}")

# 2. Open documents
# Always read from backup or current target to get clean 17 pages
source_pdf = BACKUP_PDF if BACKUP_PDF.exists() else TARGET_PDF
orig_doc = pymupdf.open(source_pdf)
lit_doc = pymupdf.open(LIT_PDF)

print(f"[INFO] Source doc has {len(orig_doc)} pages. Literature doc has {len(lit_doc)} pages.")

# 3. Build new spliced document
new_doc = pymupdf.open()

# Pages 1 to 10 (indices 0 to 9)
new_doc.insert_pdf(orig_doc, from_page=0, to_page=9)

# 6 New Literature Review Pages (indices 0 to 5 of lit_doc)
new_doc.insert_pdf(lit_doc, from_page=0, to_page=5)

# Remaining 3 pages: Main Anchor (idx 14), News (idx 15), Thank You (idx 16)
new_doc.insert_pdf(orig_doc, from_page=14, to_page=16)

print(f"[INFO] Spliced document now has {len(new_doc)} pages.")

# 4. Save spliced document
new_doc.save(TARGET_PDF, deflate=True)
print(f"[SUCCESS] Saved updated slide deck to: {TARGET_PDF}")

# 5. Copy to Downloads
shutil.copy2(TARGET_PDF, DOWNLOADS_PDF)
print(f"[COPIED] Copied updated deck to Downloads: {DOWNLOADS_PDF}")
