import shutil
from pathlib import Path
import pymupdf
from pptx import Presentation
from pptx.util import Inches

WORKSPACE = Path(__file__).resolve().parent.parent.parent
FYP_DIR = WORKSPACE / "fyp" / "02_Presentation_and_Pitch"
TARGET_PDF = FYP_DIR / "PQC Secure Code Review canva proposal defense.pdf"
BACKUP_PDF = FYP_DIR / "PQC Secure Code Review canva proposal defense.pdf.bak"
LIT_PDF = FYP_DIR / "canva_lit_review_slides.pdf"

DOWNLOADS_DIR = Path.home() / "Downloads"
DOWNLOADS_PDF = DOWNLOADS_DIR / "PQC Secure Code Review canva proposal defense.pdf"
DOWNLOADS_FYP_DIR = DOWNLOADS_DIR / "fyp"
DOWNLOADS_FYP_DIR.mkdir(parents=True, exist_ok=True)

PNG_DIR = FYP_DIR / "canva_lit_review_slides_png"
PNG_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADS_PNG_DIR = DOWNLOADS_FYP_DIR / "canva_lit_review_slides_png"
DOWNLOADS_PNG_DIR.mkdir(parents=True, exist_ok=True)

PPTX_OUTPUT = FYP_DIR / "canva_lit_review_slides.pptx"
DOWNLOADS_PPTX = DOWNLOADS_FYP_DIR / "canva_lit_review_slides.pptx"

# 1. Clean previous PNGs in dirs
for p in PNG_DIR.glob("*.png"):
    p.unlink()
for p in DOWNLOADS_PNG_DIR.glob("*.png"):
    p.unlink()

# 2. Open clean original backup template
source_pdf = BACKUP_PDF if BACKUP_PDF.exists() else TARGET_PDF
orig_doc = pymupdf.open(source_pdf)
lit_doc = pymupdf.open(LIT_PDF)

print(f"[INFO] Source original has {len(orig_doc)} pages. Literature doc has {len(lit_doc)} pages.")

# 3. Modify Slide 2 (Introduction & Project Background) - Simplified, natural-flowing paragraphs
doc_for_slides = pymupdf.open(source_pdf)
p2 = doc_for_slides[1]

# 3a. Paper citations on the left (matching Slide 3 style)
author_citations = [
    (118, 235, 375, 267, "Sedghpour et al., 2024 · Hasan et al., 2024"),
    (118, 345, 375, 377, "Hasan et al., 2024 · White House NSM-10"),
    (127, 511, 375, 543, "Masood & Vargas Martin, 2025 · Zhang et al., 2024"),
    (136, 680, 375, 712, "Pearce et al., 2022 · NSA CNSA 2.0")
]

for x1, y1, x2, y2, cit in author_citations:
    rect = pymupdf.Rect(x1, y1, x2, y2)
    p2.draw_rect(rect, color=(0.7, 0.8, 0.92), fill=(0.94, 0.97, 1.0), width=0.8)
    p2.insert_text((x1 + 8, y1 + 11), "PAPER CITATIONS", fontsize=6.8, fontname="hebo", color=(0.05, 0.45, 0.8))
    p2.insert_text((x1 + 8, y1 + 23), cit, fontsize=8.8, fontname="hebo", color=(0.12, 0.22, 0.38))

# 3b. 4 Simplified Paragraphs on the right - preserving original Canva continuous paragraph format
slide2_rows = [
    {
        "bg_rect": pymupdf.Rect(375, 155, 1335, 290),
        "bg_col": (222/255, 250/255, 245/255),
        "text_rect": pymupdf.Rect(385, 168, 1325, 280),
        "text": (
            "Advancements in quantum computing pose a severe existential threat to modern digital security. "
            "When Cryptographically Relevant Quantum Computers (CRQCs) arrive, Shor's Algorithm will easily "
            "break foundational public-key cryptography - including RSA, DSA, and ECC. This leaves standard "
            "encryption protecting our banking, web traffic, and digital infrastructure completely vulnerable to instant decryption."
        )
    },
    {
        "bg_rect": pymupdf.Rect(375, 295, 1335, 458),
        "bg_col": (1.0, 1.0, 1.0),
        "text_rect": pymupdf.Rect(385, 312, 1325, 445),
        "text": (
            "This threat is urgent today because adversaries are actively executing 'Harvest Now, Decrypt Later' "
            "(HNDL) attacks. Threat actors are systematically intercepting and archiving encrypted enterprise "
            "data right now. Once quantum computers mature, all these historic archives will be decrypted retroactively, "
            "destroying long-term confidentiality across government, banking, and healthcare."
        )
    },
    {
        "bg_rect": pymupdf.Rect(375, 462, 1335, 625),
        "bg_col": (222/255, 250/255, 245/255),
        "text_rect": pymupdf.Rect(385, 478, 1325, 615),
        "text": (
            "This project solves these challenges by developing a Post-Quantum Cryptography Secure Code Review Tool. "
            "By uniting deterministic Abstract Syntax Tree (AST) code analysis with multi-step LLM reasoning, "
            "the tool automatically scans repositories for quantum-vulnerable algorithms (CWE-327) without false alarms, "
            "and generates verified migration patches following official NIST standards (FIPS 203 ML-KEM and FIPS 204 ML-DSA)."
        )
    },
    {
        "bg_rect": pymupdf.Rect(390, 630, 1335, 785),
        "bg_col": (1.0, 1.0, 1.0),
        "text_rect": pymupdf.Rect(400, 646, 1325, 775),
        "text": (
            "To ensure safe and reliable migration under mandatory government deadlines (such as NSM-10 and CNSA 2.0), "
            "the system enforces strict Human-in-the-Loop developer governance. Instead of trusting AI blindly, "
            "every fix must pass automated compiler AST validation and developer review, guaranteeing that generated "
            "quantum-safe patches compile successfully and work safely in production."
        )
    }
]

for r in slide2_rows:
    p2.draw_rect(r["bg_rect"], color=r["bg_col"], fill=r["bg_col"])
    p2.insert_textbox(r["text_rect"], r["text"], fontsize=17.5, fontname="helv", color=(0.10, 0.18, 0.28), lineheight=1.38)

# 3c. Modify Slide 3 (Problem Statement) - P1 title, SAST full name in P2, P3 AI Broken Patches & Subtitle
p3 = doc_for_slides[2]
slide_bg = (7/255, 17/255, 31/255)
card_bg_s3 = (0.0706, 0.2275, 0.3882)
teal_color = (0.153, 0.827, 0.761)
body_color_s3 = (223/255, 250/255, 246/255)

# Subtitle update: Aligned with the 3 problem cards (Threat, Tooling, AI Insecurity)
p3.draw_rect(pymupdf.Rect(70, 102, 650, 132), color=slide_bg, fill=slide_bg)
p3.insert_text(
    (72.0, 123.45),
    "Triangulated evidence: quantum threat, tooling failure, and AI code insecurity.",
    fontsize=18.0,
    fontname="helv",
    color=teal_color
)

# Card 1 (P1): Replace "Obsolescence" with "Vulnerability" and "hoarded" with "stored"
p3.draw_rect(pymupdf.Rect(95, 240, 440, 315), color=card_bg_s3, fill=card_bg_s3)
p3.insert_textbox(
    pymupdf.Rect(97.5, 245, 440, 315),
    "Quantum Vulnerability\n& HNDL Threat",
    fontsize=26.5,
    fontname="hebo",
    color=(1, 1, 1),
    lineheight=1.15
)

p3.draw_rect(pymupdf.Rect(95, 340, 440, 475), color=card_bg_s3, fill=card_bg_s3)
p1_body = (
    "Quantum computing breaks classical cryptography; stored encrypted data "
    "risks future confidentiality and authenticity."
)
p3.insert_textbox(
    pymupdf.Rect(97.5, 351.65, 440, 475),
    p1_body,
    fontsize=18.0,
    fontname="helv",
    color=body_color_s3,
    lineheight=1.35
)

# Card 2 (P2): Keep title, write full name of SAST at the start of the body text
p3.draw_rect(pymupdf.Rect(525, 240, 875, 315), color=card_bg_s3, fill=card_bg_s3)
p3.draw_rect(pymupdf.Rect(525, 340, 875, 520), color=card_bg_s3, fill=card_bg_s3)

p3.insert_textbox(
    pymupdf.Rect(529.5, 245, 875, 315),
    "SAST Tool Blindness\n& Alert Fatigue",
    fontsize=26.5,
    fontname="hebo",
    color=(1, 1, 1),
    lineheight=1.15
)

p2_body = (
    "Static Application Security Testing (SAST) tools rely on rigid "
    "regex rules that trigger excessive false alarms on comments, "
    "while remaining blind to post-quantum standards and incapable of "
    "automated remediation."
)
p3.insert_textbox(
    pymupdf.Rect(529.5, 351.65, 865, 520),
    p2_body,
    fontsize=18.0,
    fontname="helv",
    color=body_color_s3,
    lineheight=1.35
)

# Card 3 (P3): AI Insecurity & Broken Patches (resolving audit trail orphan concept)
p3.draw_rect(pymupdf.Rect(955, 240, 1310, 315), color=card_bg_s3, fill=card_bg_s3)
p3.draw_rect(pymupdf.Rect(955, 340, 1320, 520), color=card_bg_s3, fill=card_bg_s3)

p3.insert_textbox(
    pymupdf.Rect(961.5, 245, 1310, 315),
    "Generative AI Insecurity\n& Broken Patches",
    fontsize=26.5,
    fontname="hebo",
    color=(1, 1, 1),
    lineheight=1.15
)

p3_body = (
    "Generalist AI assistants frequently hallucinate invalid cryptographic "
    "APIs and synthesize uncompilable patches, lacking compiler AST verification "
    "and automated self-healing repair loops."
)
p3.insert_textbox(
    pymupdf.Rect(961.5, 351.65, 1315, 520),
    p3_body,
    fontsize=18.0,
    fontname="helv",
    color=body_color_s3,
    lineheight=1.35
)

# 4. Modify Slide 4 (Project Objectives) without premature numbers for proposal defense
p4 = doc_for_slides[3]

p4.draw_rect(pymupdf.Rect(88, 318, 445, 355), color=(1, 1, 1), fill=(1, 1, 1))
p4.draw_rect(pymupdf.Rect(88, 375, 445, 635), color=(1, 1, 1), fill=(1, 1, 1))

p4.insert_text((90, 345), "STUDY", fontsize=25.5, fontname="hebo", color=(0.06, 0.12, 0.20))
o1_text = (
    "To study the vulnerabilities of classical cryptography "
    "against quantum threats, the new post-quantum security "
    "standards, and the limitations of current tools in detecting "
    "insecure code."
)
p4.insert_textbox(
    pymupdf.Rect(90, 381, 440, 620),
    o1_text,
    fontsize=18.5,
    fontname="helv",
    color=(0.06, 0.12, 0.20),
    lineheight=1.35
)

# Cover old O2 body and title
p4.draw_rect(pymupdf.Rect(528, 318, 885, 355), color=(1, 1, 1), fill=(1, 1, 1))
p4.draw_rect(pymupdf.Rect(528, 375, 885, 635), color=(1, 1, 1), fill=(1, 1, 1))

p4.insert_text((530, 345), "DEVELOP & IMPLEMENT", fontsize=23.0, fontname="hebo", color=(0.06, 0.12, 0.20))
o2_text = (
    "To develop and implement a hybrid secure code review tool combining "
    "deterministic AST parsing to eliminate false alarms, multi-step AI reasoning "
    "for automated NIST post-quantum patch synthesis, and a Human-in-the-Loop "
    "approval gate."
)
p4.insert_textbox(
    pymupdf.Rect(530, 381, 880, 620),
    o2_text,
    fontsize=18.0,
    fontname="helv",
    color=(0.06, 0.12, 0.20),
    lineheight=1.38
)

# Cover old O3 body (keep TEST & EVALUATE title)
p4.draw_rect(pymupdf.Rect(970, 375, 1325, 635), color=(1, 1, 1), fill=(1, 1, 1))

o3_text = (
    "To test and evaluate the system's empirical performance across "
    "standard benchmark suites, specifically evaluating: (1) False "
    "Positive Rate (FPR) in cryptographic misuse detection, (2) patch "
    "compilation success rate for post-quantum migrations, and (3) "
    "Post-Quantum Cryptographic (PQC) threat awareness and NIST "
    "FIPS 203/204 compliance."
)
p4.insert_textbox(
    pymupdf.Rect(975, 381, 1320, 620),
    o3_text,
    fontsize=17.5,
    fontname="helv",
    color=(0.06, 0.12, 0.20),
    lineheight=1.35
)

# 5. Modify Slide 5 (Project Scope) - Single clear, intuitive point per card
p5 = doc_for_slides[4]
p5.draw_rect(pymupdf.Rect(74, 220, 460, 665), color=(1, 1, 1), fill=(1, 1, 1))
p5.draw_rect(pymupdf.Rect(506, 220, 892, 665), color=(1, 1, 1), fill=(1, 1, 1))
p5.draw_rect(pymupdf.Rect(938, 220, 1324, 665), color=(1, 1, 1), fill=(1, 1, 1))

# Card 1 (Scope 1)
p5.insert_text((105, 300), "Target Cryptography", fontsize=22.0, fontname="hebo", color=(0.06, 0.12, 0.20))
s1_text = (
    "Focuses on detecting quantum-vulnerable public-key algorithms (RSA and ECC) "
    "in source code and recommending official Post-Quantum replacements: "
    "NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA)."
)
p5.insert_textbox(pymupdf.Rect(105, 335, 435, 620), s1_text, fontsize=19.0, fontname="helv", color=(0.15, 0.25, 0.35), lineheight=1.45)

# Card 2 (Scope 2)
p5.insert_text((535, 300), "Language & Review Engine", fontsize=22.0, fontname="hebo", color=(0.06, 0.12, 0.20))
s2_text = (
    "Focuses on Python and Java source code inspection using compiler "
    "AST parsing and JCA tokenization to eliminate false alarms, combined "
    "with a multi-step review agent and Human-in-the-Loop approval."
)
p5.insert_textbox(pymupdf.Rect(535, 335, 865, 620), s2_text, fontsize=19.0, fontname="helv", color=(0.15, 0.25, 0.35), lineheight=1.45)

# Card 3 (Scope 3)
p5.insert_text((965, 300), "Evaluation & Benchmarks", fontsize=22.0, fontname="hebo", color=(0.06, 0.12, 0.20))
s3_text = (
    "Focuses on evaluating False Positive Rate (FPR), patch compilation "
    "success rate, and NIST PQC compliance across standard benchmark "
    "suites: CryptoAPI-Bench, MASC, and OWASP."
)
p5.insert_textbox(pymupdf.Rect(965, 335, 1295, 620), s3_text, fontsize=19.0, fontname="helv", color=(0.15, 0.25, 0.35), lineheight=1.45)

# 6. Modify Slide 6 (Expected Results 01, 02 & 03) - Simplified, intuitive language for immediate clarity
p6 = doc_for_slides[5]
bg_color_slide6 = (7/255, 17/255, 31/255)

# Deliverable 01 (Simplified: Reference guide of vulnerable patterns & NIST replacements - no taxonomy/catalog)
p6.draw_rect(pymupdf.Rect(20, 195, 630, 375), color=bg_color_slide6, fill=bg_color_slide6)
p6.insert_text((22.5, 225), "01   PQC Migration & Vulnerability Guide", fontsize=18.9, fontname="hebo", color=(1, 1, 1))
er1_text = (
    "A practical guide that identifies quantum-vulnerable code (RSA and ECC), "
    "explains why current scanners fail, and provides clear migration paths to "
    "NIST FIPS 203/204 standards."
)
p6.insert_textbox(pymupdf.Rect(22.5, 242, 620, 370), er1_text, fontsize=17.0, fontname="helv", color=(1, 1, 1), lineheight=1.35)

# Deliverable 02 (Simplified: Working hybrid review tool with AST/JCA zero-noise & HITL)
p6.draw_rect(pymupdf.Rect(20, 385, 630, 565), color=bg_color_slide6, fill=bg_color_slide6)
p6.insert_text((22.5, 415), "02   Working Hybrid Code Review Prototype", fontsize=18.9, fontname="hebo", color=(1, 1, 1))
er2_text = (
    "A functional hybrid review tool that scans Python and Java code to "
    "eliminate false alarms, automatically synthesizes compilable NIST PQC "
    "patches, and enforces human approval."
)
p6.insert_textbox(pymupdf.Rect(22.5, 432, 620, 560), er2_text, fontsize=17.0, fontname="helv", color=(1, 1, 1), lineheight=1.35)

# Deliverable 03 (Simplified: Empirical Evaluation Report with 3 clear targets)
p6.draw_rect(pymupdf.Rect(20, 575, 630, 780), color=bg_color_slide6, fill=bg_color_slide6)
p6.insert_text((22.5, 600), "03   Comprehensive Empirical Evaluation Report", fontsize=18.9, fontname="hebo", color=(1, 1, 1))
er3_text = (
    "An empirical evaluation report validating our tool across standard benchmark "
    "datasets (CryptoAPI, MASC, and OWASP). It verifies: (1) false alarm reduction "
    "below 10% FPR (Zhang et al., 2024), (2) high patch compilation success "
    "(> 70% State-of-the-Art / SOTA, outperforming Masood 2025 and benchmarked to Zhou et al., 2025), "
    "and (3) full compliance with official NIST post-quantum standards (FIPS 203 & 204)."
)
p6.insert_textbox(
    pymupdf.Rect(22.5, 615, 620, 765),
    er3_text,
    fontsize=16.0,
    fontname="helv",
    color=(1, 1, 1),
    lineheight=1.32
)

# 7. Modify Slide 8 (Limitation of Work) - Clear, intuitive, and aligned
p8 = doc_for_slides[7]
card_bg = (0.0706, 0.2275, 0.3882)
teal_color = (0.153, 0.827, 0.761)

cards_data_s8 = [
    (
        pymupdf.Rect(72.0, 183.8, 462.0, 648.8),
        "01",
        "Python & Java Scope",
        (
            "The tool focuses on Python and Java source code. Supporting additional "
            "languages (such as C/C++, Go, or Rust) requires separate parsers and is "
            "reserved for future work."
        )
    ),
    (
        pymupdf.Rect(504.0, 183.8, 894.0, 648.8),
        "02",
        "Real-World PQC Scarcity",
        (
            "Because quantum migration is brand new, real-world vulnerable code is "
            "scarce. Testing therefore relies on standard benchmark suites: "
            "CryptoAPI-Bench, MASC, and OWASP."
        )
    ),
    (
        pymupdf.Rect(936.0, 183.8, 1326.0, 648.8),
        "03",
        "Hardware & AI Resources",
        (
            "Running private AI models locally requires high-end GPU hardware "
            "(24GB+ VRAM), while cloud AI models depend on ongoing API costs "
            "and active internet access."
        )
    ),
]

for rect, num, title, body in cards_data_s8:
    p8.draw_rect(rect, color=card_bg, fill=card_bg)
    p8.insert_text((rect.x0 + 25, rect.y0 + 75), num, fontsize=52.0, fontname="hebo", color=teal_color)
    p8.insert_textbox(pymupdf.Rect(rect.x0 + 25, rect.y0 + 95, rect.x1 - 25, rect.y0 + 195), title, fontsize=24.0, fontname="hebo", color=(1, 1, 1), lineheight=1.2)
    p8.insert_textbox(pymupdf.Rect(rect.x0 + 25, rect.y0 + 205, rect.x1 - 25, rect.y1 - 25), body, fontsize=18.5, fontname="helv", color=(0.88, 0.92, 0.96), lineheight=1.4)

# 8. Modify Slide 9 (Literature Review Overview) - Remove "& Taxonomy"
p9 = doc_for_slides[8]
bg_color_s9 = (244/255, 246/255, 250/255)
p9.draw_rect(pymupdf.Rect(65, 40, 1150, 112), color=bg_color_s9, fill=bg_color_s9)
p9.insert_text((72, 98), "Literature Review Overview", fontsize=44.0, fontname="hebo", color=(0.06, 0.12, 0.20))

# 9. Load Gantt Chart Slide PDF, Benchmark Anchor Slide PDF, Method & Formula Slides
GANTT_PDF = FYP_DIR / "canva_gantt_slide.pdf"
gantt_doc = pymupdf.open(GANTT_PDF)

ANCHOR_PDF = FYP_DIR / "canva_benchmark_anchor_slide.pdf"
anchor_doc = pymupdf.open(ANCHOR_PDF)

METHOD_PDF = FYP_DIR / "canva_method_slide.pdf"
method_doc = pymupdf.open(METHOD_PDF)

FORMULA_PDF = FYP_DIR / "canva_formula_slide.pdf"
formula_doc = pymupdf.open(FORMULA_PDF)

# 10. Assemble final 21-page deck
new_doc = pymupdf.open()

# Page 1 (Cover)
new_doc.insert_pdf(orig_doc, from_page=0, to_page=0)

# Page 2 (Updated Slide 2 with Paper Citations)
new_doc.insert_pdf(doc_for_slides, from_page=1, to_page=1)

# Page 3 (Updated Slide 3 Problem Statement - Quantum Vulnerability & SAST Full Name)
new_doc.insert_pdf(doc_for_slides, from_page=2, to_page=2)

# Page 4 (Updated Slide 4 with Simplified Objectives & Proposal Mode O3)
new_doc.insert_pdf(doc_for_slides, from_page=3, to_page=3)

# Page 5 (Updated Slide 5 Scope)
new_doc.insert_pdf(doc_for_slides, from_page=4, to_page=4)

# Page 6 (Updated Slide 6 with Aligned Expected Results)
new_doc.insert_pdf(doc_for_slides, from_page=5, to_page=5)

# Page 7 (NEW! Research Methodology - Evaluation & Benchmarking Pipeline - Objective 3 / ER 3)
new_doc.insert_pdf(method_doc, from_page=0, to_page=0)

# Page 8 (NEW! Evaluation Formulas & Verification Metrics - Objective 3 / ER 3)
new_doc.insert_pdf(formula_doc, from_page=0, to_page=0)

# Page 9 (Tech Stack)
new_doc.insert_pdf(orig_doc, from_page=6, to_page=6)

# Page 10 (Updated Slide 8 Limitations of Work)
new_doc.insert_pdf(doc_for_slides, from_page=7, to_page=7)

# Page 11 (Updated Slide 9 Literature Review Overview - No Taxonomy)
new_doc.insert_pdf(doc_for_slides, from_page=8, to_page=8)

# Page 12 (Section Divider)
new_doc.insert_pdf(orig_doc, from_page=9, to_page=9)

# Pages 13 to 15 (The 3 Literature Review Table Slides - 3 per page, latest first)
new_doc.insert_pdf(lit_doc, from_page=0, to_page=len(lit_doc) - 1)

# Page 16 (Main Benchmark Anchor - Masood 2025 - Rebuilt Clean & Aligned)
new_doc.insert_pdf(anchor_doc, from_page=0, to_page=0)

# Page 17 (Quantum Threats & Industry Mandates)
new_doc.insert_pdf(orig_doc, from_page=15, to_page=15)

# Page 18 (Project Timeline & Gantt Chart - Placed directly after Industry Mandates)
new_doc.insert_pdf(gantt_doc, from_page=0, to_page=0)

# Page 19 (Thank You / Questions & Discussion Session)
new_doc.insert_pdf(orig_doc, from_page=16, to_page=16)

print(f"[INFO] New assembled deck has {len(new_doc)} pages.")

# Save final PDF
new_doc.save(TARGET_PDF, deflate=True)
print(f"[SUCCESS] Saved final deck to: {TARGET_PDF}")

# Copy to Downloads
shutil.copy2(TARGET_PDF, DOWNLOADS_PDF)
print(f"[COPIED] Copied final deck to Downloads: {DOWNLOADS_PDF}")

# 11. Export high-res PNGs and PPTX for companion slides
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Add Method Slide to PPTX
method_png_name = "canva_method_slide.png"
out_method_png = PNG_DIR / method_png_name
if not out_method_png.exists():
    pix = method_doc[0].get_pixmap(dpi=200)
    pix.save(out_method_png)
shutil.copy2(out_method_png, DOWNLOADS_FYP_DIR / method_png_name)
shutil.copy2(out_method_png, DOWNLOADS_PNG_DIR / method_png_name)
method_slide = prs.slides.add_slide(prs.slide_layouts[6])
method_slide.shapes.add_picture(str(out_method_png), 0, 0, width=Inches(13.333), height=Inches(7.5))
print(f"[PNG] Exported Method slide: {out_method_png.name}")

# Add Formula Slide to PPTX
formula_png_name = "canva_formula_slide.png"
out_formula_png = PNG_DIR / formula_png_name
if not out_formula_png.exists():
    pix = formula_doc[0].get_pixmap(dpi=200)
    pix.save(out_formula_png)
shutil.copy2(out_formula_png, DOWNLOADS_FYP_DIR / formula_png_name)
shutil.copy2(out_formula_png, DOWNLOADS_PNG_DIR / formula_png_name)
formula_slide = prs.slides.add_slide(prs.slide_layouts[6])
formula_slide.shapes.add_picture(str(out_formula_png), 0, 0, width=Inches(13.333), height=Inches(7.5))
print(f"[PNG] Exported Formula slide: {out_formula_png.name}")

for i in range(len(lit_doc)):
    page = lit_doc[i]
    pix = page.get_pixmap(dpi=200)
    png_name = f"canva_lit_review_slide_part_{i+1}_of_{len(lit_doc)}.png"
    out_png = PNG_DIR / png_name
    pix.save(out_png)
    shutil.copy2(out_png, DOWNLOADS_PNG_DIR / png_name)
    print(f"[PNG] Exported {out_png.name} ({pix.width}x{pix.height})")

    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    slide.shapes.add_picture(str(out_png), 0, 0, width=Inches(13.333), height=Inches(7.5))

# Also export Gantt slide PNG and add to PPTX
gantt_pix = gantt_doc[0].get_pixmap(dpi=200)
gantt_png_name = "canva_gantt_slide.png"
out_gantt_png = PNG_DIR / gantt_png_name
gantt_pix.save(out_gantt_png)
shutil.copy2(out_gantt_png, DOWNLOADS_FYP_DIR / gantt_png_name)
shutil.copy2(out_gantt_png, DOWNLOADS_PNG_DIR / gantt_png_name)
print(f"[PNG] Exported {out_gantt_png.name} ({gantt_pix.width}x{gantt_pix.height})")

gantt_slide = prs.slides.add_slide(prs.slide_layouts[6])
gantt_slide.shapes.add_picture(str(out_gantt_png), 0, 0, width=Inches(13.333), height=Inches(7.5))

# Also export Benchmark Anchor slide PNG and add to PPTX
anchor_pix = anchor_doc[0].get_pixmap(dpi=200)
anchor_png_name = "canva_benchmark_anchor_slide.png"
out_anchor_png = PNG_DIR / anchor_png_name
anchor_pix.save(out_anchor_png)
shutil.copy2(out_anchor_png, DOWNLOADS_FYP_DIR / anchor_png_name)
shutil.copy2(out_anchor_png, DOWNLOADS_PNG_DIR / anchor_png_name)
print(f"[PNG] Exported {out_anchor_png.name} ({anchor_pix.width}x{anchor_pix.height})")

anchor_slide = prs.slides.add_slide(prs.slide_layouts[6])
anchor_slide.shapes.add_picture(str(out_anchor_png), 0, 0, width=Inches(13.333), height=Inches(7.5))

prs.save(PPTX_OUTPUT)
shutil.copy2(PPTX_OUTPUT, DOWNLOADS_PPTX)
print(f"[PPTX] Saved companion presentation to: {PPTX_OUTPUT}")
print(f"[PPTX] Copied to Downloads: {DOWNLOADS_PPTX}")

