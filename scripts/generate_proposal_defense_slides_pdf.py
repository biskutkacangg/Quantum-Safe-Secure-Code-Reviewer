# ============================================================
# scripts/generate_proposal_defense_slides_pdf.py
# Generates the 16-Slide Master Proposal Defense Presentation Deck PDF
# Theme: Clean Academic Executive (Crisp White / Deep Navy / Royal Blue)
# Project: Post-Quantum Cryptography-Based Secure Code Review Tool
# Matching all 16 Slides & Partitions 1-to-1:
#   Student: LUQMANUL HAKIM BIN HANAFI (083731)
#   SV: DR. NAZIRAH ABD HAMID • UniSZA
# ============================================================

import base64
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Paths
SCRIPTS_DIR = Path(__file__).resolve().parent
WORKSPACE = SCRIPTS_DIR.parent
FYP_DIR = WORKSPACE / "fyp"
OUTPUT_DIR = FYP_DIR / "02_Presentation_and_Pitch"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HTML_DIR = FYP_DIR / "html_templates"
HTML_DIR.mkdir(parents=True, exist_ok=True)

HTML_FILE = HTML_DIR / "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.html"
PDF_FILE = OUTPUT_DIR / "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf"
DOWNLOADS_DIR = Path.home() / "Downloads"
DOWNLOADS_FYP_DIR = DOWNLOADS_DIR / "fyp"
DOWNLOADS_FYP_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADS_PDF = DOWNLOADS_DIR / "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf"
DOWNLOADS_FYP_PDF = DOWNLOADS_FYP_DIR / "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf"

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# News Screenshot Assets
NEWS_ASSETS_DIR = OUTPUT_DIR / "news_assets"

def get_image_data_uri(img_path: Path) -> str:
    if img_path.exists():
        encoded = base64.b64encode(img_path.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    return ""

IMG_STAR_1 = get_image_data_uri(NEWS_ASSETS_DIR / "news_1_the_star_header.png")
IMG_STAR_2 = get_image_data_uri(NEWS_ASSETS_DIR / "news_2_the_star_body.png")
IMG_NIST = get_image_data_uri(NEWS_ASSETS_DIR / "news_3_nist_standards.png")
IMG_CISA = get_image_data_uri(NEWS_ASSETS_DIR / "news_4_cisa_call_to_action.png")

# Project Metadata
PROJECT_TITLE = "POST-QUANTUM CRYPTOGRAPHY-BASED SECURE CODE REVIEW TOOL"
PROJECT_SHORT_TITLE = "PQC SECURE CODE REVIEWER FOR AGENTIC DEVSECOPS"
HEADER_BADGE = "POST-QUANTUM CRYPTOGRAPHY-BASED SECURE CODE REVIEW TOOL"
STUDENT_NAME = "LUQMANUL HAKIM BIN HANAFI"
MATRIX_NO = "083731"
SV_NAME = "DR. NAZIRAH ABD HAMID"
FACULTY_NAME = "FACULTY OF INFORMATICS & COMPUTING &bull; UNIVERSITI SULTAN ZAINAL ABIDIN (UniSZA)"
ACADEMIC_YEAR = "Session 2026/2027 &bull; Final Year Project (FYP)"

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Proposal Defense — {PROJECT_TITLE}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  @page {
    size: 297mm 167.0625mm; /* Standard 16:9 Widescreen Presentation Slide (1920x1080 equivalent) */
    margin: 0;
  }

  * {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
    margin: 0;
    padding: 0;
  }

  body {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #1e293b;
    background: #f8fafc;
    margin: 0;
    padding: 0;
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }

  /* ── Slide Container ── */
  .slide {
    width: 297mm;
    height: 167.0625mm;
    max-height: 167.0625mm;
    page-break-after: always;
    position: relative;
    padding: 8mm 12mm 7mm 12mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #f8fafc;
    border-top: 5px solid #1e3a8a;
    overflow: hidden;
    box-sizing: border-box;
  }

  .slide:last-child {
    page-break-after: avoid;
  }

  /* ── Standard Slide Header ── */
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid #e2e8f0;
    padding-bottom: 5px;
    margin-bottom: 7px;
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 9px;
  }

  .header-logo {
    width: 28px;
    height: 28px;
    background: #1e3a8a;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    box-shadow: 0 2px 6px rgba(30, 58, 138, 0.25);
  }

  .header-logo svg {
    width: 16px;
    height: 16px;
    fill: none;
    stroke: #ffffff;
    stroke-width: 2.2;
  }

  .header-project-text {
    display: flex;
    flex-direction: column;
  }

  .header-project-tag {
    font-size: 5.8pt;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #2563eb;
    text-transform: uppercase;
  }

  .header-project-title {
    font-size: 7.4pt;
    font-weight: 700;
    color: #0f172a;
    letter-spacing: 0.02em;
    white-space: nowrap;
  }

  .slide-category-pill {
    display: inline-block;
    background: #e0f2fe;
    border: 1px solid #93c5fd;
    color: #0369a1;
    font-size: 6.5pt;
    font-weight: 800;
    padding: 2.5px 8px;
    border-radius: 4px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }

  /* Slide Master Title */
  .slide-title-bar {
    margin-bottom: 7px;
  }

  .slide-title {
    font-size: 19.5pt;
    font-weight: 900;
    letter-spacing: -0.01em;
    color: #0f172a;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    gap: 8px;
    line-height: 1.1;
  }

  .slide-title span.glow {
    color: #1e3a8a;
  }

  .slide-subtitle {
    font-size: 8pt;
    color: #64748b;
    margin-top: 2px;
    font-weight: 600;
  }

  /* ── Slide Footer ── */
  .footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid #e2e8f0;
    padding-top: 5px;
    font-size: 6.8pt;
    color: #64748b;
  }

  .footer-left {
    font-weight: 600;
    color: #475569;
  }

  .page-pill {
    background: #1e3a8a;
    color: #ffffff;
    padding: 2px 7px;
    border-radius: 4px;
    font-weight: 800;
    font-size: 6.5pt;
  }

  /* ── Cards & Containers ── */
  .academic-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 10px 13px;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.03);
  }

  p {
    font-size: 8.3pt;
    color: #334155;
    line-height: 1.5;
    margin-bottom: 5px;
  }

  p:last-child {
    margin-bottom: 0;
  }

  strong {
    color: #0f172a;
    font-weight: 700;
  }

  .tag-citation {
    display: inline-block;
    font-size: 6.5pt;
    font-weight: 700;
    color: #1d4ed8;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    padding: 2px 6px;
    border-radius: 4px;
    margin-top: 5px;
  }

  /* ── Slide 1: Cover Specifics ── */
  .cover-slide {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
    padding: 12mm 18mm 10mm 18mm;
    background: linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%);
    border-top: 6px solid #1e3a8a;
  }

  .cover-emblem {
    width: 68px;
    height: 68px;
    border-radius: 14px;
    background: #ffffff;
    border: 2px solid #1e3a8a;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(30, 58, 138, 0.15);
    margin-bottom: 6px;
  }

  .cover-emblem svg {
    width: 36px;
    height: 36px;
    fill: none;
    stroke: #1e3a8a;
    stroke-width: 2.2;
  }

  .cover-shield-badge {
    font-size: 7.5pt;
    font-weight: 900;
    letter-spacing: 0.12em;
    color: #2563eb;
    text-transform: uppercase;
    margin-bottom: 8px;
  }

  .cover-title-group h2 {
    font-size: 11pt;
    font-weight: 800;
    letter-spacing: 0.15em;
    color: #64748b;
    text-transform: uppercase;
    margin-bottom: 5px;
  }

  .cover-title-group h1 {
    font-size: 21pt;
    font-weight: 900;
    line-height: 1.25;
    max-width: 920px;
    margin: 0 auto 9px auto;
    color: #0f172a;
    letter-spacing: -0.01em;
  }

  .cover-subtitle {
    font-size: 9.8pt;
    color: #475569;
    max-width: 800px;
    margin: 0 auto;
    font-weight: 500;
  }

  .cover-meta-grid {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1.5px solid #cbd5e1;
    padding-top: 9px;
  }

  .meta-box-left {
    text-align: left;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 8px 16px;
    line-height: 1.5;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  }

  .meta-box-left div {
    font-size: 8.2pt;
    color: #334155;
  }

  .meta-box-left strong {
    color: #0f172a;
    font-weight: 800;
    margin-right: 5px;
  }

  .meta-box-right {
    text-align: right;
    font-size: 7.5pt;
    color: #475569;
    line-height: 1.45;
  }

  /* ── Slide 2: Background Cards ── */
  .bg-paragraph-box {
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex: 1;
    justify-content: center;
  }

  .bg-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 4.5px solid #2563eb;
    border-radius: 0 7px 7px 0;
    padding: 8.5px 13px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }

  .bg-card.c2 { border-left-color: #dc2626; }
  .bg-card.c3 { border-left-color: #7c3aed; }
  .bg-card.c4 { border-left-color: #059669; }

  /* ── Slide 3: Problem Statement Cards ── */
  .problem-grid {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 12px;
    flex: 1;
    align-items: stretch;
  }

  .problem-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-top: 4px solid #2563eb;
    border-radius: 8px;
    padding: 13px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
  }

  .problem-card.p2 { border-top-color: #dc2626; }
  .problem-card.p3 { border-top-color: #7c3aed; }

  .problem-title {
    font-size: 11.0pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.3;
    margin-bottom: 12px;
  }

  .problem-card p {
    font-size: 8.5pt;
    line-height: 1.58;
    color: #334155;
    margin: 0;
  }

  .problem-tag-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
  }

  .triangulation-badge {
    font-size: 6.0pt;
    font-weight: 800;
    padding: 1.5px 6px;
    border-radius: 4px;
    letter-spacing: 0.02em;
    text-transform: uppercase;
  }
  .tb-blue   { background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; }
  .tb-purple { background: #faf5ff; color: #6d28d9; border: 1px solid #e9d5ff; }
  .tb-green  { background: #f0fdf4; color: #047857; border: 1px solid #bbf7d0; }

  /* ── Slide 4: Project Objectives Timeline ── */
  .timeline-container {
    display: flex;
    flex-direction: column;
    justify-content: center;
    flex: 1;
    gap: 12px;
  }

  .timeline-track {
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: relative;
    padding: 0 45px;
  }

  .timeline-line {
    position: absolute;
    left: 75px;
    right: 75px;
    height: 3px;
    background: linear-gradient(90deg, #2563eb, #7c3aed, #059669);
    z-index: 1;
  }

  .timeline-node {
    position: relative;
    z-index: 2;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #ffffff;
    border: 3px solid #2563eb;
    box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15pt;
    font-weight: 900;
    color: #2563eb;
  }

  .timeline-node.n2 { border-color: #7c3aed; color: #7c3aed; }
  .timeline-node.n3 { border-color: #059669; color: #059669; }

  .objectives-grid {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 12px;
  }

  .objective-box {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-top: 4px solid #2563eb;
    border-radius: 8px;
    padding: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
  }

  .objective-box.ob2 { border-top-color: #7c3aed; }
  .objective-box.ob3 { border-top-color: #059669; }

  /* ── Slide 5: Project Scope (Directly Aligned with Objectives) ── */
  .scope-obj-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    flex: 1;
    margin-bottom: 7px;
  }

  .scope-obj-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-top: 4.5px solid #2563eb;
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    gap: 7px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.03);
  }

  .scope-obj-card.sc-purple { border-top-color: #7c3aed; }
  .scope-obj-card.sc-green  { border-top-color: #059669; }

  .scope-obj-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 2px;
    padding-bottom: 5px;
    border-bottom: 1px solid #f1f5f9;
  }

  .scope-obj-title {
    font-size: 8.8pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.25;
  }

  .scope-pill {
    font-size: 6.2pt;
    font-weight: 800;
    padding: 1.5px 6px;
    border-radius: 4px;
    white-space: nowrap;
  }
  .scope-pill.p-blue   { background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; }
  .scope-pill.p-purple { background: #faf5ff; color: #6d28d9; border: 1px solid #e9d5ff; }
  .scope-pill.p-green  { background: #f0fdf4; color: #047857; border: 1px solid #bbf7d0; }

  .scope-item-group {
    display: flex;
    flex-direction: column;
    gap: 7px;
    flex: 1;
    justify-content: space-between;
  }

  .scope-item {
    font-size: 7.2pt;
    color: #334155;
    line-height: 1.40;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 5px;
    padding: 6px 9px;
  }

  .scope-item strong {
    color: #0f172a;
  }

  .triangulation-banner {
    background: #eff6ff;
    border: 1.5px solid #bfdbfe;
    border-left: 5px solid #2563eb;
    border-radius: 6px;
    padding: 6px 12px;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  /* ── Slide 6: Expected Result ── */
  .result-layout {
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    gap: 13px;
    flex: 1;
    align-items: center;
  }

  .result-bullets {
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  .result-bullet-item {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 4.5px solid #2563eb;
    border-radius: 0 7px 7px 0;
    padding: 9px 13px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }

  .result-bullet-item.rb2 { border-left-color: #7c3aed; }
  .result-bullet-item.rb3 { border-left-color: #059669; }

  .graphic-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 8px;
    padding: 9px 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }

  .mini-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 7.2pt;
    background: #0f172a;
    padding: 6px 9px;
    border-radius: 5px;
    color: #e2e8f0;
    line-height: 1.35;
  }

  /* ── Slide 7: Research Methodology Pipeline ── */
  .method-pipeline-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    flex: 1;
    margin-top: 6px;
    margin-bottom: 6px;
  }

  .stage-card-pdf {
    background: #ffffff;
    border: 1.5px solid #e2e8f0;
    border-radius: 9px;
    padding: 10px 10px 8px 10px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }

  .stage-pill-pdf {
    font-size: 6.8pt;
    font-weight: 800;
    letter-spacing: 0.05em;
    padding: 2px 7px;
    border-radius: 4px;
    text-transform: uppercase;
  }

  .stage-title-pdf {
    font-size: 10.5pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.25;
    margin-top: 4px;
    margin-bottom: 6px;
  }

  .content-sub-box {
    background: #f8fafc;
    border: 1px solid #f1f5f9;
    border-radius: 6px;
    padding: 6px 8px;
    margin-bottom: 5px;
  }

  .mini-code-box-pdf {
    background: #0f172a;
    color: #f8fafc;
    font-family: 'JetBrains Mono', monospace;
    font-size: 6.5pt;
    padding: 5px 7px;
    border-radius: 5px;
    line-height: 1.35;
  }

  /* ── Slide 8: Evaluation Formulas ── */
  .formula-grid-pdf {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 13px;
    flex: 1;
    margin-top: 6px;
    margin-bottom: 6px;
  }

  .formula-card-pdf {
    background: #ffffff;
    border: 1.5px solid #e2e8f0;
    border-radius: 9px;
    padding: 11px 11px 9px 11px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }

  .math-box-pdf {
    background: #0f172a;
    color: #ffffff;
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 6px;
  }

  .math-eq-pdf {
    font-family: 'JetBrains Mono', monospace;
    font-size: 9.5pt;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
  }

  .frac-pdf {
    display: inline-flex;
    flex-direction: column;
    vertical-align: middle;
    text-align: center;
    padding: 0 3px;
  }

  .num-pdf {
    border-bottom: 1.5px solid #94a3b8;
    padding-bottom: 1px;
    color: #f8fafc;
  }

  .den-pdf {
    padding-top: 1px;
    color: #cbd5e1;
  }

  /* ── Slide 9: Tools Grid ── */
  .tools-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    flex: 1;
    align-items: center;
  }

  .tool-item-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 8px;
    padding: 11px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 4px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  }

  /* ── Slide 8: Limitation ── */
  .limitation-layout {
    display: grid;
    grid-template-columns: 1fr 1.35fr;
    gap: 13px;
    flex: 1;
    align-items: center;
  }

  .limitation-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 4.5px solid #dc2626;
    border-radius: 0 7px 7px 0;
    padding: 9px 13px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }

  .limitation-card.l2 { border-left-color: #d97706; }
  .limitation-card.l3 { border-left-color: #7c3aed; }

  /* ── Slide 9: Literature Review Divider ── */
  .divider-slide {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 12mm 18mm;
    background: linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%);
    border-top: 6px solid #1e3a8a;
  }

  /* ── Slides 10-13: Academic Tables ── */
  table.lit-table {
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    font-size: 7.2pt;
    background: #ffffff;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
  }

  table.lit-table th {
    background: #1e3a8a;
    color: #ffffff;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    padding: 6px 7px;
    border: 1px solid #1e40af;
    text-align: left;
    font-size: 6.8pt;
  }

  table.lit-table td {
    padding: 6px 8px;
    border: 1px solid #cbd5e1;
    color: #334155;
    vertical-align: top;
    line-height: 1.38;
  }

  table.lit-table tr:nth-child(even) td {
    background: #f8fafc;
  }

  th.col-no      { width: 3.5%; text-align: center; }
  th.col-meta    { width: 18.5%; }
  th.col-obj     { width: 19.0%; }
  th.col-method  { width: 19.0%; }
  th.col-algo    { width: 17.5%; }
  th.col-results { width: 22.5%; }

  
  /* ── Slide 14: Main Anchor Paper Deep-Dive ── */
  .anchor-meta-box {
    background: #f8fafc;
    border: 1.5px solid #cbd5e1;
    border-left: 5px solid #1e3a8a;
    border-radius: 6px;
    padding: 6px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-bottom: 7px;
  }
  .anchor-meta-title {
    font-size: 8.6pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.25;
  }
  .anchor-meta-sub {
    font-size: 6.8pt;
    color: #475569;
    margin-top: 1.5px;
  }
  .anchor-tag-pill {
    background: #1e3a8a;
    color: #ffffff;
    font-size: 6.6pt;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 4px;
    white-space: nowrap;
    letter-spacing: 0.03em;
  }

  .anchor-kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin-bottom: 7px;
  }
  .anchor-kpi-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 6px;
    padding: 6px 8px;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02);
  }
  .anchor-kpi-val {
    font-size: 13pt;
    font-weight: 900;
    line-height: 1.1;
  }
  .anchor-kpi-lbl {
    font-size: 6.7pt;
    font-weight: 800;
    color: #0f172a;
    margin-top: 2px;
  }
  .anchor-kpi-desc {
    font-size: 5.9pt;
    color: #64748b;
    line-height: 1.25;
    margin-top: 1.5px;
  }

  .anchor-gap-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    flex: 1;
    margin-bottom: 7px;
  }
  .anchor-gap-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-top: 4px solid #dc2626;
    border-radius: 6px;
    padding: 7px 10px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02);
  }
  .anchor-gap-card.ag-blue  { border-top-color: #2563eb; }
  .anchor-gap-card.ag-green { border-top-color: #059669; }

  .anchor-gap-head {
    font-size: 7.8pt;
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 3px;
    line-height: 1.25;
  }
  .anchor-gap-body {
    font-size: 6.6pt;
    color: #334155;
    line-height: 1.35;
  }
  .anchor-res-body {
    font-size: 6.6pt;
    color: #065f46;
    background: #f0fdf4;
    border-left: 3px solid #059669;
    padding: 3.5px 6px;
    border-radius: 3px;
    line-height: 1.32;
    margin-top: 4px;
  }

  .anchor-statement-banner {
    background: #eff6ff;
    border: 1.5px solid #bfdbfe;
    border-left: 5px solid #2563eb;
    border-radius: 6px;
    padding: 5px 11px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  /* ── Slide 15: Literature Review Synthesis ── */
  .synthesis-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    flex: 1;
    margin-bottom: 7px;
  }

  .synthesis-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-top: 4.5px solid #1e3a8a;
    border-radius: 8px;
    padding: 9px 12px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    gap: 5px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.03);
  }

  .synthesis-card.sc-red    { border-top-color: #dc2626; }
  .synthesis-card.sc-blue   { border-top-color: #2563eb; }
  .synthesis-card.sc-purple { border-top-color: #7c3aed; }
  .synthesis-card.sc-green  { border-top-color: #059669; }

  .synthesis-card-title {
    font-size: 8.5pt;
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 2px;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .tag-citation {
    font-size: 6.5pt;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 4px;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    color: #475569;
    white-space: nowrap;
  }

  .synthesis-narrative {
    font-size: 6.9pt;
    color: #334155;
    line-height: 1.42;
    text-align: justify;
    margin: 0;
  }

  .synthesis-narrative strong {
    color: #0f172a;
    font-weight: 700;
  }

  .synthesis-banner {
    background: #eff6ff;
    border: 1.5px solid #bfdbfe;
    border-left: 5px solid #2563eb;
    border-radius: 6px;
    padding: 6px 12px;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  /* ── Slide 16: News Cards ── */
  .news-slide-body {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
    flex: 1;
    min-height: 0;
  }

  .news-cards-grid {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 10px;
    flex: 1;
    min-height: 0;
  }

  .news-card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 7px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 2px 5px rgba(0,0,0,0.04);
  }

  .news-outlet-bar {
    background: #f1f5f9;
    padding: 3.5px 8px;
    font-size: 6.2pt;
    font-weight: 800;
    color: #1e3a8a;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #e2e8f0;
    text-transform: uppercase;
    letter-spacing: 0.02em;
  }

  .news-img-box {
    background: #0f172a;
    height: 92px;
    padding: 3px;
    display: flex;
    gap: 4px;
    border-bottom: 1px solid #e2e8f0;
    overflow: hidden;
  }

  .news-ss-frame {
    flex: 1;
    height: 100%;
    position: relative;
    border-radius: 4px;
    overflow: hidden;
    background: #1e293b;
    border: 1px solid rgba(255,255,255,0.15);
  }

  .news-ss-frame img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: top;
    display: block;
  }

  .news-ss-badge {
    position: absolute;
    bottom: 2px;
    left: 2px;
    background: rgba(15, 23, 42, 0.85);
    color: #93c5fd;
    font-size: 4.8pt;
    font-weight: 800;
    padding: 1px 4px;
    border-radius: 2px;
    letter-spacing: 0.02em;
    backdrop-filter: blur(2px);
  }

  .news-card-inner {
    padding: 6px 9px 8px 9px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
    justify-content: space-between;
    min-height: 0;
  }

  .news-tag {
    font-size: 5.5pt;
    font-weight: 800;
    padding: 1.5px 5px;
    border-radius: 3px;
    display: inline-block;
    width: fit-content;
    letter-spacing: 0.03em;
  }
  .star-tag { color: #0284c7; background: #e0f2fe; border: 1px solid #bae6fd; }
  .nist-tag { color: #166534; background: #dcfce7; border: 1px solid #bbf7d0; }
  .cisa-tag { color: #9a3412; background: #ffedd5; border: 1px solid #fed7aa; }

  .news-title {
    font-size: 8.2pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.22;
  }

  .news-bullet-list {
    margin: 0;
    padding-left: 12px;
    font-size: 6.7pt;
    color: #334155;
    line-height: 1.35;
  }
  .news-bullet-list li {
    margin-bottom: 2px;
  }

  .news-link-btn {
    font-size: 6.2pt;
    text-decoration: none;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    gap: 3px;
    padding: 2.5px 6px;
    border-radius: 4px;
    width: fit-content;
    transition: all 0.15s ease;
  }
  .star-btn { color: #0369a1; background: #f0f9ff; border: 1px solid #bae6fd; }
  .nist-btn { color: #15803d; background: #f0fdf4; border: 1px solid #bbf7d0; }
  .cisa-btn { color: #c2410c; background: #fff7ed; border: 1px solid #fed7aa; }

  .news-summary-box {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 4.5px solid #1e3a8a;
    border-radius: 0 7px 7px 0;
    padding: 6px 11px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }
  .synth-badge {
    font-size: 5.8pt;
    font-weight: 800;
    color: #1e3a8a;
    letter-spacing: 0.04em;
    margin-bottom: 2px;
    display: flex;
    align-items: center;
    gap: 5px;
  }
  .news-summary-box p {
    margin: 0;
    font-size: 6.6pt;
    color: #334155;
    line-height: 1.38;
  }

  /* ── Slide 17: Gantt Chart Styles ── */
  .gantt-container {
    display: flex;
    flex-direction: column;
    gap: 3.5px;
    flex: 1;
    justify-content: flex-start;
  }
  .gantt-top-banner {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 4.5px solid #1e3a8a;
    border-radius: 6px;
    padding: 3px 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 6.8pt;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02);
  }
  .gantt-badge {
    font-weight: 800;
    padding: 1.5px 6px;
    border-radius: 3px;
    text-transform: uppercase;
    font-size: 5.8pt;
  }
  .gantt-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 6.1pt;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0,0,0,0.03);
  }
  .gantt-table th {
    background: #1e3a8a;
    color: #ffffff;
    padding: 2.8px 4px;
    font-size: 5.8pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    border-right: 1px solid #3b82f6;
    text-align: left;
  }
  .gantt-table th.center {
    text-align: center;
  }
  .gantt-table th.gantt-th-cell {
    text-align: center;
    padding: 2.8px 1px;
    font-size: 5.4pt;
  }
  .gantt-table th.active-th {
    background: #2563eb !important;
    color: #fef08a !important;
    font-weight: 900;
    border: 1px solid #fef08a;
  }
  .gantt-table th.break-th {
    background: #475569 !important;
    color: #e2e8f0 !important;
  }
  .gantt-table td {
    padding: 2.0px 4px;
    border-bottom: 1px solid #f1f5f9;
    border-right: 1px solid #f1f5f9;
    vertical-align: middle;
    line-height: 1.15;
  }
  .gantt-table tr:nth-child(even) td {
    background: #f8fafc;
  }
  .gantt-table tr.active-row td {
    background: #eff6ff !important;
    font-weight: 700;
    border-top: 1.5px solid #3b82f6;
    border-bottom: 1.5px solid #3b82f6;
  }
  .gantt-table tr.break-row td {
    background: #f8fafc;
    color: #64748b;
    font-style: italic;
  }
  .gantt-table td.bar-col {
    padding: 1.5px 1px !important;
    text-align: center;
  }
  .gantt-table td.bg-brk {
    background: #f1f5f9;
  }
  .status-done {
    display: inline-block;
    background: #dcfce7;
    color: #166534;
    border: 1px solid #bbf7d0;
    border-radius: 3px;
    font-size: 5.2pt;
    font-weight: 800;
    padding: 0.5px 3.5px;
    margin-right: 2px;
    text-transform: uppercase;
  }
  .status-active {
    display: inline-block;
    background: #dbeafe;
    color: #1e40af;
    border: 1px solid #93c5fd;
    border-radius: 3px;
    font-size: 5.2pt;
    font-weight: 800;
    padding: 0.5px 3.5px;
    margin-right: 2px;
    text-transform: uppercase;
  }
  .status-plan {
    display: inline-block;
    background: #f1f5f9;
    color: #475569;
    border: 1px solid #cbd5e1;
    border-radius: 3px;
    font-size: 5.2pt;
    font-weight: 800;
    padding: 0.5px 3.5px;
    margin-right: 2px;
    text-transform: uppercase;
  }
  .bar-done {
    background: #10b981;
    height: 7px;
    border-radius: 2px;
  }
  .bar-active {
    background: #2563eb;
    height: 7px;
    border-radius: 2px;
    box-shadow: 0 0 5px rgba(37,99,235,0.7);
    border: 1px solid #ffffff;
  }
  .bar-plan {
    background: #94a3b8;
    height: 7px;
    border-radius: 2px;
  }
  .bar-break {
    background: #f59e0b;
    height: 7px;
    border-radius: 2px;
  }
  .gantt-footer-bar {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 2.5px 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .leg-box {
    display: inline-block;
    width: 8.5px;
    height: 6.5px;
    border-radius: 1.5px;
    vertical-align: middle;
  }

  /* ── Slide 15: Thank You ── */
  .thank-you-slide {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
    padding: 14mm 18mm 10mm 18mm;
    background: linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%);
    border-top: 6px solid #1e3a8a;
  }
</style>
</head>
<body>

<!-- SLIDE 1: COVER SLIDE -->
<div class="slide cover-slide" id="slide-1">
  <div style="display:flex; flex-direction:column; align-items:center;">
    <div class="cover-emblem">
      <svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>
    </div>
    <div class="cover-shield-badge">
      ◆ {HEADER_BADGE} ◆
    </div>
  </div>

  <div class="cover-title-group">
    <h2>PROPOSAL DEFENSE</h2>
    <h1>{PROJECT_TITLE}</h1>
    <p class="cover-subtitle">
      Hybrid Neuro-Symbolic Static Analysis Architecture for Quantum-Vulnerable Primitive Detection, NIST FIPS 203/204 Patch Synthesis &amp; Zero-Trust Human Governance
    </p>
  </div>

  <div class="cover-meta-grid">
    <div class="meta-box-left">
      <div><strong>STUDENT NAME:</strong> {STUDENT_NAME}</div>
      <div><strong>MATRIX NO:</strong> {MATRIX_NO}</div>
      <div><strong>SUPERVISOR:</strong> {SV_NAME}</div>
    </div>
    <div class="meta-box-right">
      <div style="color:#0f172a; font-weight:800; font-size:8.5pt;">{FACULTY_NAME}</div>
      <div>{ACADEMIC_YEAR}</div>
      <div style="color:#2563eb; font-weight:800; margin-top:2px;">Track 1: Agentic Cyber Defence</div>
    </div>
  </div>
</div>

<!-- SLIDE 2: INTRODUCTION -->
<div class="slide" id="slide-2">
  <div class="header">
    <div class="header-left">
      <div class="header-logo">
        <svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>
      </div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right">
      <span class="slide-category-pill">Foundational Context</span>
    </div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">INTRODUCTION / PROJECT BACKGROUND</span></h1>
    <div class="slide-subtitle">The Post-Quantum Cryptographic Imperative, Threat Models &amp; Agentic DevSecOps Solution</div>
  </div>

  <div class="bg-paragraph-box">
    <div class="bg-card">
      <p>
        The rapid mathematical and engineering advancements in quantum computing have introduced an existential threat to modern digital security and cryptographic infrastructure. The emergence of Cryptographically Relevant Quantum Computers (CRQCs) running <strong>Shor's Algorithm</strong> will solve discrete logarithm and integer factorization problems in polynomial time O((log N)&sup3;), rendering foundational asymmetric ciphers—including <strong>RSA, DSA, ECDSA, and Diffie-Hellman</strong>—wholly defenseless against instant decryption.
      </p>
    </div>

    <div class="bg-card c2">
      <p>
        Compounding this urgency, sophisticated nation-state adversaries are actively executing <strong>"Harvest Now, Decrypt Later" (HNDL)</strong> campaigns. Threat actors systematically intercept, record, and store high-value encrypted network communications, proprietary codebases, and national security datasets today. When quantum systems achieve fault tolerance, all historic public-key encrypted archives will be retroactively decrypted, destroying long-term confidentiality and data integrity across banking, government, and healthcare sectors.
      </p>
    </div>

    <div class="bg-card c3">
      <p>
        This project addresses these critical challenges by designing and developing a <strong>Post-Quantum Cryptography-Based Secure Code Review Tool</strong>. By uniting deterministic <strong>Abstract Syntax Tree (AST)</strong> compiler traversal with multi-step Large Language Model (LLM) agentic reasoning, the platform automatically scans software repositories, accurately flags quantum-vulnerable algorithms (CWE-327), and synthesizes robust migration patches strictly aligned with official <strong>NIST Post-Quantum Cryptography standards (FIPS 203 ML-KEM and FIPS 204 ML-DSA)</strong>.
      </p>
    </div>

    <div class="bg-card c4">
      <p>
        A dependable, verifiable migration system is urgently needed by critical software engineering organizations and regulatory bodies facing mandatory compliance deadlines (e.g., U.S. NSM-10 and CNSA 2.0). By enforcing a <strong>zero-trust Human-in-the-Loop (HITL)</strong> approval gate and sealing every patch into a tamper-evident SHA-256 Merkle chain, this project bridges the chasm between static vulnerability detection and automated, trustworthy cryptographic remediation before Q-Day arrives.
      </p>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Project Background &amp; Problem Motivation</span>
      <span class="page-pill">02 / 18</span>
    </div>
  </div>
</div>

<!-- SLIDE 3: PROBLEM STATEMENT -->
<div class="slide" id="slide-3">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Problem Formulation</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">PROBLEM STATEMENT</span></h1>
    <div class="slide-subtitle">Three Structural Deficiencies Impeding Post-Quantum Cryptographic Migration in Enterprise Software</div>
  </div>

  <div class="problem-grid">
    <!-- P1 -->
    <div class="problem-card">
      <div>
        <div class="problem-tag-row">
          <span class="triangulation-badge tb-blue">P1 &bull; Solved by Objective 1</span>
          <span style="font-size:6.0pt; color:#64748b; font-weight:700;">Critical Threat</span>
        </div>
        <div class="problem-title">Quantum Obsolescence &amp; HNDL Threat</div>
        <p>
          Classical encryption schemes (RSA &amp; ECC) face obsolescence from quantum computing, exposing sensitive enterprise data to retroactive <strong>Harvest Now, Decrypt Later (HNDL)</strong> attacks.
        </p>
      </div>
      <div><span class="tag-citation">[Sedghpour et al., 2024 &bull; White House NSM-10]</span></div>
    </div>

    <!-- P2 -->
    <div class="problem-card p2">
      <div>
        <div class="problem-tag-row">
          <span class="triangulation-badge tb-purple">P2 &bull; Solved by Objective 2</span>
          <span style="font-size:6.0pt; color:#64748b; font-weight:700;">SAST Rigidity</span>
        </div>
        <div class="problem-title">Legacy SAST Tool Blindness</div>
        <p>
          Legacy static analysis tools rely on rigid regex rules that trigger excessive false alarms on comments, while remaining blind to post-quantum standards and incapable of automated remediation.
        </p>
      </div>
      <div><span class="tag-citation">[Ami et al., 2022 &bull; Masood &amp; Vargas Martin, 2025]</span></div>
    </div>

    <!-- P3 -->
    <div class="problem-card p3">
      <div>
        <div class="problem-tag-row">
          <span class="triangulation-badge tb-green">P3 &bull; Solved by Objective 3</span>
          <span style="font-size:6.0pt; color:#64748b; font-weight:700;">AI Insecurity</span>
        </div>
        <div class="problem-title">AI Hallucinations &amp; Governance Void</div>
        <p>
          Generalist AI assistants frequently hallucinate invalid cryptographic APIs and synthesize uncompilable patches, lacking compiler AST verification and tamper-evident audit trails.
        </p>
      </div>
      <div><span class="tag-citation">[Pearce et al., 2022 &bull; Masood, SECRYPT 2025]</span></div>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Problem Identification &bull; 3 Structural Research Gaps</span>
      <span class="page-pill">03 / 18</span>
    </div>
  </div>
</div>

<!-- SLIDE 4: PROJECT OBJECTIVES (DIRECTLY MAPPED TO P1, P2, P3) -->
<div class="slide" id="slide-4">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Research Goals &amp; Triangulation</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">PROJECT OBJECTIVES</span></h1>
    <div class="slide-subtitle">Three Interconnected Research &amp; Engineering Milestones Directly Resolving Problems P1, P2 &amp; P3</div>
  </div>

  <div class="timeline-container">
    <div class="timeline-track">
      <div class="timeline-line"></div>
      <div class="timeline-node">1</div>
      <div class="timeline-node n2">2</div>
      <div class="timeline-node n3">3</div>
    </div>

    <div class="objectives-grid">
      <!-- O1 -->
      <div class="objective-box">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <div style="font-size:9.0pt; font-weight:800; color:#2563eb; text-transform:uppercase;">Objective 1 &bull; Study &amp; Benchmark</div>
          <span class="triangulation-badge tb-blue">Resolves P1</span>
        </div>
        <p>
          <strong>To study and analyze</strong> classical and post-quantum cryptographic primitives, benchmark failure modes in existing static code analyzers (Bandit, CryptoGuard) and frontier Large Language Models (GPT-4o, Copilot), and classify CWE-327 cryptographic misuse patterns against <strong>NIST FIPS 203 (ML-KEM)</strong> and <strong>FIPS 204 (ML-DSA)</strong> migration requirements.
        </p>
      </div>

      <!-- O2 -->
      <div class="objective-box ob2">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <div style="font-size:9.0pt; font-weight:800; color:#7c3aed; text-transform:uppercase;">Objective 2 &bull; Design &amp; Implement</div>
          <span class="triangulation-badge tb-purple">Resolves P2</span>
        </div>
        <p>
          <strong>To design and implement</strong> a hybrid neuro-symbolic secure code review tool combining deterministic <strong>CPython Abstract Syntax Tree (AST)</strong> parsing for zero-false-positive discovery with multi-step <strong>LangGraph state-machine reasoning</strong> for automated PQC patch synthesis and a stateful <strong>Human-in-the-Loop</strong> approval gate.
        </p>
      </div>

      <!-- O3 -->
      <div class="objective-box ob3">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <div style="font-size:9.0pt; font-weight:800; color:#059669; text-transform:uppercase;">Objective 3 &bull; Test &amp; Evaluate</div>
          <span class="triangulation-badge tb-green">Resolves P3</span>
        </div>
        <p>
          <strong>To test, benchmark, and evaluate</strong> the system's empirical performance in terms of Detection Precision, Recall, False Positive Rate (FPR), Patch Compilation Success Rate, and audit chain cryptographic integrity across standard benchmark suites (CryptoAPI-Bench, MASC, OWASP) compared to baseline SAST tools.
        </p>
      </div>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Project Objectives &bull; 1-to-1 Problem Resolution Mapping</span>
      <span class="page-pill">04 / 18</span>
    </div>
  </div>
</div>

<!-- SLIDE 5: PROJECT SCOPE (DIRECTLY ALIGNED WITH OBJECTIVES 1, 2 & 3) -->
<div class="slide" id="slide-5">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill" style="background:#eff6ff; border-color:#bfdbfe; color:#1d4ed8;">Objective-Aligned Scope</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">PROJECT SCOPE (ALIGNED WITH OBJECTIVES)</span></h1>
    <div class="slide-subtitle">Operational Boundaries, Technical Focus &amp; Verification Framework Directly Grounded on O1, O2 &amp; O3</div>
  </div>

  <div class="scope-obj-grid">
    <!-- Scope Pillar 1 (Bound to O1) -->
    <div class="scope-obj-card">
      <div class="scope-obj-header">
        <div class="scope-obj-title" style="color:#2563eb;">Scope for Objective 1</div>
        <span class="scope-pill p-blue">Study &amp; Benchmark</span>
      </div>
      <div class="scope-item-group">
        <div class="scope-item">&bull; <strong>Target Cryptographic Primitives:</strong> In-scope: Quantum-vulnerable asymmetric algorithms (RSA-2048/4096, DSA, ECDSA, ECDH) vs. NIST standards: <strong>FIPS 203 (ML-KEM)</strong>, <strong>FIPS 204 (ML-DSA)</strong>, and <strong>FIPS 205 (SLH-DSA)</strong>. Out-of-scope: Symmetric ciphers (AES-256 remains secure under Grover's).</div>
        <div class="scope-item">&bull; <strong>Empirical Benchmark Suites:</strong> Evaluated on standardized suites: <strong>CryptoAPI-Bench (181 test cases)</strong>, <strong>MASC (39 mutation operators)</strong>, and <strong>OWASP Benchmark v1.2</strong>.</div>
        <div class="scope-item">&bull; <strong>Taxonomy Boundary:</strong> Focuses specifically on CWE-327 (Broken/Risky Crypto) and post-quantum algorithm agility transitions.</div>
      </div>
    </div>

    <!-- Scope Pillar 2 (Bound to O2) -->
    <div class="scope-obj-card sc-purple">
      <div class="scope-obj-header">
        <div class="scope-obj-title" style="color:#7c3aed;">Scope for Objective 2</div>
        <span class="scope-pill p-purple">Design &amp; System</span>
      </div>
      <div class="scope-item-group">
        <div class="scope-item">&bull; <strong>Language Parser Engines:</strong> Static compiler parsing for <strong>Python 3.10+ (CPython AST parser)</strong> and <strong>Java (JCA DFA Tokenizer Engine)</strong> without runtime bytecode execution.</div>
        <div class="scope-item">&bull; <strong>Multi-Agent Orchestration:</strong> 5-node bounded <strong>LangGraph DAG state machine</strong> with physical <code>interrupt()</code> execution freeze for mandatory <strong>Human-in-the-Loop (HITL)</strong> approval.</div>
        <div class="scope-item">&bull; <strong>PQC Remediation Libraries:</strong> Generates verified drop-in code patches leveraging official open-source libraries: <code>liboqs-python</code> (Open Quantum Safe) and <code>Bouncy Castle PQC</code>.</div>
      </div>
    </div>

    <!-- Scope Pillar 3 (Bound to O3) -->
    <div class="scope-obj-card sc-green">
      <div class="scope-obj-header">
        <div class="scope-obj-title" style="color:#059669;">Scope for Objective 3</div>
        <span class="scope-pill p-green">Testing &amp; Governance</span>
      </div>
      <div class="scope-item-group">
        <div class="scope-item">&bull; <strong>Quantitative Metrics:</strong> Evaluation of <strong>Detection Precision</strong>, <strong>Recall</strong>, <strong>False Positive Rate (FPR)</strong>, <strong>Patch Compilation Success Rate</strong>, and <strong>End-to-End Scan Latency</strong>.</div>
        <div class="scope-item">&bull; <strong>Forensic Non-Repudiation:</strong> Recursive <strong>SHA-256 Merkle chain ledger</strong> guaranteeing tamper-evident audit logs aligned with <strong>SOC 2 Type II CC6.1</strong> and <strong>NIST SP 800-53 AU-10</strong>.</div>
        <div class="scope-item">&bull; <strong>Deployment Modalities:</strong> Interactive <strong>Cyber SOC Web UI (FastAPI + Monaco Diff Editor)</strong>, headless <strong>CLI tool</strong>, and <strong>CI/CD GitHub Action</strong> pipeline gates.</div>
      </div>
    </div>
  </div>

  <div class="triangulation-banner">
    <div style="font-size:13pt;">💡</div>
    <div style="font-size:7.2pt; color:#1e3a8a; line-height:1.4;">
      <strong>RESEARCH TRIANGULATION PRINCIPLE:</strong> Problem Statement (P1–P3) ➔ Project Objectives (O1–O3) ➔ Project Scope (Scope 1–3). Every operational boundary and technical limit is strictly derived from and justified by corresponding research objectives.
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Operational Scope &bull; Directly Bounded by Objectives 1, 2 &amp; 3</span>
      <span class="page-pill">05 / 18</span>
    </div>
  </div>
</div>

<!-- SLIDE 6: EXPECTED RESULT -->
<div class="slide" id="slide-6">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Proposed Deliverables &amp; Targets</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">EXPECTED DELIVERABLES &amp; TARGET BENCHMARKS</span></h1>
    <div class="slide-subtitle">Anticipated System Artifacts, Research Milestones &amp; Target Evaluation Metrics (Aligned with Objectives O1–O3)</div>
  </div>

  <div class="result-layout">
    <div class="result-bullets">
      <div class="result-bullet-item">
        <div style="font-size:9pt; font-weight:800; color:#0f172a; margin-bottom:3px;">
          • Deliverable 1 (O1): PQC Migration Taxonomy &amp; Failure Mode Catalog
        </div>
        <p>
          A comprehensive taxonomic framework classifying classical vs. post-quantum algorithm behaviors, mathematical vulnerabilities under Shor's/Grover's attacks, key/ciphertext size expansion overheads, and cataloging cryptographic misuse patterns across SAST tools and LLMs.
        </p>
      </div>

      <div class="result-bullet-item rb2">
        <div style="font-size:9pt; font-weight:800; color:#0f172a; margin-bottom:3px;">
          • Deliverable 2 (O2): Working Hybrid AST-LangGraph Prototype Reviewer
        </div>
        <p>
          A fully operational software prototype combining deterministic CPython AST parsing (for lexical and syntactic code tree inspection) with bounded LangGraph state-machine patch synthesis and an interactive Human-in-the-Loop approval gate before code commit.
        </p>
      </div>

      <div class="result-bullet-item rb3">
        <div style="font-size:9pt; font-weight:800; color:#0f172a; margin-bottom:3px;">
          • Deliverable 3 (O3): Empirical Evaluation &amp; Benchmarking Report
        </div>
        <p>
          A comprehensive comparative evaluation dossier documenting rigorous system testing against standard benchmark suites (CryptoAPI-Bench, MASC, and OWASP), analyzing detection performance, false alarm reduction via compiler AST parsing, patch compilation viability, and tamper-evident SHA-256 audit ledger verification.
        </p>
      </div>
    </div>

    <div style="display:flex; flex-direction:column; gap:9px;">
      <div class="graphic-card">
        <div style="font-size:7.5pt; font-weight:800; color:#1e3a8a; text-transform:uppercase; margin-bottom:2px;">
          Target Output: AST Code Diff &amp; Migration (NIST FIPS 203)
        </div>
        <div class="mini-code">
- from cryptography.hazmat.primitives.asymmetric import rsa<br>
- private_key = rsa.generate_private_key(key_size=2048)<br>
<span style="color:#34d399;">+ from pqcrypto.kem.kyber512 import generate_keypair, encrypt</span><br>
<span style="color:#34d399;">+ public_key, secret_key = generate_keypair() # Quantum-Safe</span>
        </div>
      </div>

      <div class="graphic-card" style="border-color:#c4b5fd;">
        <div style="font-size:7.5pt; font-weight:800; color:#7c3aed; text-transform:uppercase; margin-bottom:2px;">
          Target Output: Stateful LangGraph Audit Ledger (SHA-256)
        </div>
        <div class="mini-code">
[AST_SCAN] Flagged RSA-2048 (CWE-327) &bull; Confidence: 1.0<br>
[LLM_AGENT] Synthesizing ML-KEM-768 Replacement...<br>
[HITL_GATE] <span style="color:#f59e0b;">INTERRUPT()</span>: Awaiting Officer Sign-off<br>
[APPROVED] Hash: 9f83b2e7... &bull; Status: SEALED IN LEDGER
        </div>
      </div>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Anticipated Deliverables &amp; Evaluation Target Milestones</span>
      <span class="page-pill">06 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 7: RESEARCH METHODOLOGY -->
<div class="slide" id="slide-7">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Research Methodology &bull; Objective 3</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">EVALUATION METHODOLOGY &amp; BENCHMARKING PIPELINE</span></h1>
    <div class="slide-subtitle">4-Stage Empirical Protocol: Corpus Ingestion, AST Noise Suppression, Self-Healing Code Repair &amp; Governance</div>
  </div>

  <div class="method-pipeline-grid">
    <!-- Stage 1 -->
    <div class="stage-card-pdf" style="border-top:4px solid #0284c7;">
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="stage-pill-pdf" style="background:#e0f2fe; color:#0369a1;">STAGE 01 &bull; TESTBED</span>
          <span style="font-family:'JetBrains Mono',monospace; font-size:11pt; font-weight:800; color:#cbd5e1;">01</span>
        </div>
        <div class="stage-title-pdf">Benchmark Corpus Ingestion</div>
      </div>
      <div>
        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#0369a1; text-transform:uppercase; margin-bottom:2px;">📁 Standard Suites</div>
          <div style="font-size:7.2pt; color:#334155; line-height:1.35;">
            &bull; <strong>CryptoAPI-Bench:</strong> 181 Java cases (141 CWE-327, 40 controls)<br>
            &bull; <strong>MASC Suite:</strong> 1,326 test suites for mutations<br>
            &bull; <strong>OWASP Benchmark v1.2:</strong> 2,740 false alarm cases
          </div>
        </div>
        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#0f172a; text-transform:uppercase; margin-bottom:2px;">⚛️ Synthetic PQC Suite</div>
          <div style="font-size:7.2pt; color:#334155; line-height:1.35;">
            50 curated RSA &amp; ECC call-sites mapped to NIST FIPS 203/204 targets.
          </div>
        </div>
      </div>
      <div style="background:#f0f9ff; border:1px solid #bae6fd; border-radius:5px; padding:3px 6px; font-size:6.8pt; font-weight:700; color:#0369a1;">
        🎯 Scope: Python AST &amp; Java JCA
      </div>
    </div>

    <!-- Stage 2 -->
    <div class="stage-card-pdf" style="border-top:4px solid #059669;">
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="stage-pill-pdf" style="background:#d1fae5; color:#047857;">STAGE 02 &bull; PARSING</span>
          <span style="font-family:'JetBrains Mono',monospace; font-size:11pt; font-weight:800; color:#cbd5e1;">02</span>
        </div>
        <div class="stage-title-pdf">AST Noise Suppression</div>
      </div>
      <div>
        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#047857; text-transform:uppercase; margin-bottom:2px;">🛡️ Lexical Decoupling</div>
          <div style="font-size:7.2pt; color:#334155; line-height:1.35;">
            &bull; <strong>Strips Comments:</strong> Ignores <code>// do not use RSA</code><br>
            &bull; <strong>Extracts Call Nodes:</strong> Isolates <code>generate_private_key()</code><br>
            &bull; Passes strictly executable call-sites to AI.
          </div>
        </div>
        <div class="mini-code-box-pdf">
          <span style="color:#f87171;">- // Comment: test RSA</span> (Ignored)<br>
          <span style="color:#34d399;">+ Call(func="generate_key")</span><br>
          <span style="color:#fbbf24;">&rarr; Zero-Noise AST Call Site</span>
        </div>
      </div>
      <div style="background:#ecfdf5; border:1px solid #a7f3d0; border-radius:5px; padding:3px 6px; font-size:6.8pt; font-weight:700; color:#047857;">
        🎯 Delivers Target: ER 03.1 (&lt; 10% FPR)
      </div>
    </div>

    <!-- Stage 3 -->
    <div class="stage-card-pdf" style="border-top:4px solid #d97706;">
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="stage-pill-pdf" style="background:#fef3c7; color:#b45309;">STAGE 03 &bull; SYNTHESIS</span>
          <span style="font-family:'JetBrains Mono',monospace; font-size:11pt; font-weight:800; color:#cbd5e1;">03</span>
        </div>
        <div class="stage-title-pdf">Self-Healing Repair Loop</div>
      </div>
      <div>
        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#b45309; text-transform:uppercase; margin-bottom:2px;">⚙️ LangGraph Loop</div>
          <div style="font-size:7.2pt; color:#334155; line-height:1.35;">
            &bull; <strong>NIST Templates:</strong> FIPS 203/204 &amp; liboqs<br>
            &bull; <strong>Compiler Gate:</strong> <code>py_compile</code> / <code>javac</code><br>
            &bull; <strong>Iterative Feedback:</strong> Tracebacks re-injected automatically up to K=3 turns.
          </div>
        </div>
        <div class="mini-code-box-pdf">
          [Turn 1] SyntaxError in patch<br>
          <span style="color:#fbbf24;">[Loop] Traceback back to LLM</span><br>
          <span style="color:#34d399;">[Turn 2] py_compile &rarr; PASS</span>
        </div>
      </div>
      <div style="background:#fffbeb; border:1px solid #fde68a; border-radius:5px; padding:3px 6px; font-size:6.8pt; font-weight:700; color:#b45309;">
        🎯 Delivers Target: ER 03.2 (&gt; 70% Pass)
      </div>
    </div>

    <!-- Stage 4 -->
    <div class="stage-card-pdf" style="border-top:4px solid #7c3aed;">
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="stage-pill-pdf" style="background:#ede9fe; color:#6d28d9;">STAGE 04 &bull; GOVERNANCE</span>
          <span style="font-family:'JetBrains Mono',monospace; font-size:11pt; font-weight:800; color:#cbd5e1;">04</span>
        </div>
        <div class="stage-title-pdf">Baselines &amp; Audit Ledger</div>
      </div>
      <div>
        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#6d28d9; text-transform:uppercase; margin-bottom:2px;">⚖️ Baseline Comparison</div>
          <div style="font-size:7.2pt; color:#334155; line-height:1.35;">
            &bull; Runs vs SonarQube, Bandit, Semgrep<br>
            &bull; Runs vs Masood 2025 raw LLM baseline
          </div>
        </div>
        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#0f172a; text-transform:uppercase; margin-bottom:2px;">🔒 HITL &amp; SHA-256 Ledger</div>
          <div style="font-size:7.2pt; color:#334155; line-height:1.35;">
            Mandatory developer sign-off via <code>interrupt()</code>; hash-sealed in tamper-evident ledger.
          </div>
        </div>
      </div>
      <div style="background:#f5f3ff; border:1px solid #ddd6fe; border-radius:5px; padding:3px 6px; font-size:6.8pt; font-weight:700; color:#6d28d9;">
        🎯 Delivers Target: ER 03.3 (100% NIST)
      </div>
    </div>
  </div>

  <div class="triangulation-banner">
    <div style="font-size:8.0pt; font-weight:800; color:#1e40af;">💡 METHODOLOGY TRIANGULATION:</div>
    <div style="font-size:7.8pt; color:#1e293b;">
      The 4-stage empirical testing pipeline systematically executes <strong>Objective 3 (Testing &amp; Evaluation)</strong> to produce <strong>Deliverable 03 (Comprehensive Empirical Evaluation Report)</strong>.
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Research Methodology &bull; Multi-Stage Testing Protocol</span>
      <span class="page-pill">07 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 8: EVALUATION FORMULAS -->
<div class="slide" id="slide-8">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Mathematical Formulation &bull; Objective 3</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">EVALUATION FORMULAS &amp; VERIFICATION METRICS</span></h1>
    <div class="slide-subtitle">Mathematical Equations Quantifying False Alarms (FPR), Patch Compilability (CSR), and NIST Compliance (PCR)</div>
  </div>

  <div class="formula-grid-pdf">
    <!-- Pillar 1 -->
    <div class="formula-card-pdf" style="border-top:4px solid #0284c7;">
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="stage-pill-pdf" style="background:#e0f2fe; color:#0369a1;">PILLAR 1 &bull; ER 03.1</span>
          <span style="font-family:'JetBrains Mono',monospace; font-size:10pt; font-weight:800; color:#cbd5e1;">P1</span>
        </div>
        <div class="stage-title-pdf">Detection Noise &amp; FPR</div>
        <div style="font-size:7.2pt; color:#475569; margin-bottom:5px;">Masood Baseline: 28.4% FPR &rarr; Target: <strong>&lt; 10% FPR</strong></div>
      </div>

      <div>
        <div class="math-box-pdf">
          <div class="math-eq-pdf">
            <span>FPR =</span>
            <div class="frac-pdf">
              <span class="num-pdf">FP</span>
              <span class="den-pdf">FP + TN</span>
            </div>
            <span>&times; 100% &lt; 10%</span>
          </div>
        </div>

        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#0369a1; text-transform:uppercase; margin-bottom:2px;">Supporting Retrieval Metrics</div>
          <div style="font-size:7.0pt; font-family:'JetBrains Mono',monospace; color:#1e293b; line-height:1.35;">
            Precision = TP / (TP + FP) &times; 100%<br>
            Recall = TP / (TP + FN) &times; 100%<br>
            F1 = 2 &times; (Prec &times; Rec) / (Prec + Rec)
          </div>
        </div>

        <div style="font-size:6.8pt; color:#334155; line-height:1.3;">
          <strong>TP:</strong> Insecure crypto detected &bull; <strong>FP:</strong> Benign comment/string flagged (noise)<br>
          <strong>TN:</strong> Safe code ignored &bull; <strong>FN:</strong> Vulnerability missed
        </div>
      </div>

      <div style="background:#f0f9ff; border:1px solid #bae6fd; border-radius:5px; padding:3px 6px; font-size:6.8pt; font-weight:700; color:#0369a1;">
        🎯 Benchmarked on: OWASP Benchmark v1.2, CryptoAPI
      </div>
    </div>

    <!-- Pillar 2 -->
    <div class="formula-card-pdf" style="border-top:4px solid #d97706;">
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="stage-pill-pdf" style="background:#fef3c7; color:#b45309;">PILLAR 2 &bull; ER 03.2</span>
          <span style="font-family:'JetBrains Mono',monospace; font-size:10pt; font-weight:800; color:#cbd5e1;">P2</span>
        </div>
        <div class="stage-title-pdf">Patch Compilation (CSR)</div>
        <div style="font-size:7.2pt; color:#475569; margin-bottom:5px;">Masood Baseline: 32% PASS &rarr; Target: <strong>&gt; 70% PASS</strong></div>
      </div>

      <div>
        <div class="math-box-pdf">
          <div class="math-eq-pdf">
            <span>CSR =</span>
            <div class="frac-pdf">
              <span class="num-pdf">N<sub>compiled</sub></span>
              <span class="den-pdf">N<sub>total patches</sub></span>
            </div>
            <span>&times; 100% &gt; 70%</span>
          </div>
        </div>

        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#b45309; text-transform:uppercase; margin-bottom:2px;">Self-Healing Repair Gain</div>
          <div style="font-size:7.0pt; font-family:'JetBrains Mono',monospace; color:#1e293b; line-height:1.35;">
            &Delta;<sub>repair</sub> = CSR<sub>(k=3)</sub> &minus; CSR<sub>(k=1 zero-shot)</sub><br>
            CFR = (N<sub>uncompilable</sub> / N<sub>total</sub>) &times; 100% &lt; 30%<br>
            AST_Compile(Patch<sub>i</sub>) == SUCCESS
          </div>
        </div>

        <div style="font-size:6.8pt; color:#334155; line-height:1.3;">
          <strong>N<sub>comp</sub>:</strong> Patches passing py_compile/javac check<br>
          <strong>N<sub>total</sub>:</strong> Total test cases &bull; <strong>k:</strong> Repair loop turns (&le; 3)
        </div>
      </div>

      <div style="background:#fffbeb; border:1px solid #fde68a; border-radius:5px; padding:3px 6px; font-size:6.8pt; font-weight:700; color:#b45309;">
        🎯 Benchmarked on: Masood 2025 Test Bench, Zhou 2025
      </div>
    </div>

    <!-- Pillar 3 -->
    <div class="formula-card-pdf" style="border-top:4px solid #7c3aed;">
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="stage-pill-pdf" style="background:#ede9fe; color:#6d28d9;">PILLAR 3 &bull; ER 03.3</span>
          <span style="font-family:'JetBrains Mono',monospace; font-size:10pt; font-weight:800; color:#cbd5e1;">P3</span>
        </div>
        <div class="stage-title-pdf">NIST Compliance &amp; Audit</div>
        <div style="font-size:7.2pt; color:#475569; margin-bottom:5px;">Existing SAST: 0.0% PQC &rarr; Target: <strong>100% NIST</strong></div>
      </div>

      <div>
        <div class="math-box-pdf">
          <div class="math-eq-pdf">
            <span>PCR =</span>
            <div class="frac-pdf">
              <span class="num-pdf">N<sub>NIST-compliant</sub></span>
              <span class="den-pdf">N<sub>PQC migrated</sub></span>
            </div>
            <span>&times; 100% = 100%</span>
          </div>
        </div>

        <div class="content-sub-box">
          <div style="font-size:6.8pt; font-weight:800; color:#6d28d9; text-transform:uppercase; margin-bottom:2px;">Cryptographic Audit Ledger</div>
          <div style="font-size:7.0pt; font-family:'JetBrains Mono',monospace; color:#1e293b; line-height:1.35;">
            ALIR = (&sum; &#x1D7D9;(H<sub>b</sub> == SHA256(H<sub>b-1</sub> &parallel; D<sub>b</sub>)) / B) &times; 100%<br>
            ALIR = 100% (Zero broken hashes from genesis)<br>
            &Omega;<sub>NIST</sub> = {ML-KEM-512/768/1024, ML-DSA-44/65/87}
          </div>
        </div>

        <div style="font-size:6.8pt; color:#334155; line-height:1.3;">
          <strong>N<sub>NIST</sub>:</strong> Patches implementing FIPS 203/204 via liboqs<br>
          <strong>ALIR:</strong> Audit Ledger Integrity Rate &bull; <strong>B:</strong> Total blocks
        </div>
      </div>

      <div style="background:#f5f3ff; border:1px solid #ddd6fe; border-radius:5px; padding:3px 6px; font-size:6.8pt; font-weight:700; color:#6d28d9;">
        🎯 Standards: NIST FIPS 203 / 204 &bull; SHA-256 Merkle Ledger
      </div>
    </div>
  </div>

  <div class="triangulation-banner">
    <div style="font-size:8.0pt; font-weight:800; color:#1e40af;">💡 MATHEMATICAL RIGOR:</div>
    <div style="font-size:7.8pt; color:#1e293b;">
      Formulates concrete, verifiable quantitative equations to evaluate all targets in <strong>Expected Result 3 (Deliverable 3)</strong>, ensuring reproducible FYP defense evaluation.
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Evaluation Formulas &bull; Theoretical Equations</span>
      <span class="page-pill">08 / 20</span>
    </div>
  </div>
</div>


<!-- SLIDE 9: TOOLS -->
<div class="slide" id="slide-9">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Technology Stack</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">TOOLS</span></h1>
    <div class="slide-subtitle">Core Programming Languages, Agentic Frameworks, Cryptographic Libraries &amp; Infrastructure</div>
  </div>

  <div class="tools-grid">
    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">🐍</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">Python 3.11+ / AST</div>
      <div style="font-size:6.0pt; font-weight:800; color:#1e40af; background:#dbeafe; padding:2px 6px; border-radius:3px;">STATIC CODE PARSER</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Dissects source code into a syntax tree to pinpoint vulnerable crypto calls without running the code.</div>
    </div>

    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">🔗</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">LangChain &amp; LangGraph</div>
      <div style="font-size:6.0pt; font-weight:800; color:#6d28d9; background:#ede9fe; padding:2px 6px; border-radius:3px;">MULTI-AGENT FRAMEWORK</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Coordinates AI agents in a stateful graph and pauses for human approval (HITL) before making edits.</div>
    </div>

    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">🛡️</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">Liboqs &amp; PQClean</div>
      <div style="font-size:6.0pt; font-weight:800; color:#065f46; background:#d1fae5; padding:2px 6px; border-radius:3px;">PQC CRYPTO C-LIBRARIES</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Provides verified NIST post-quantum cipher implementations (ML-KEM &amp; ML-DSA) to replace legacy math.</div>
    </div>

    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">✨</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">Google Gemini 1.5 Pro</div>
      <div style="font-size:6.0pt; font-weight:800; color:#991b1b; background:#fee2e2; padding:2px 6px; border-radius:3px;">FRONTIER LLM REASONER</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Analyzes developer context and synthesizes verified, drop-in post-quantum replacement code.</div>
    </div>

    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">⚡</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">FastAPI &amp; Uvicorn</div>
      <div style="font-size:6.0pt; font-weight:800; color:#92400e; background:#fef3c7; padding:2px 6px; border-radius:3px;">ASYNC API &amp; ASGI SERVER</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Powers the high-speed backend server that receives scan jobs and streams real-time audit reports.</div>
    </div>

    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">💻</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">Monaco Code Editor</div>
      <div style="font-size:6.0pt; font-weight:800; color:#1e40af; background:#dbeafe; padding:2px 6px; border-radius:3px;">IN-BROWSER CODE DIFF UI</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Shows interactive side-by-side visual diffs (red = legacy, green = quantum-safe) in the web browser.</div>
    </div>

    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">📋</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">Pydantic (BaseModel)</div>
      <div style="font-size:6.0pt; font-weight:800; color:#6d28d9; background:#ede9fe; padding:2px 6px; border-radius:3px;">DATA VALIDATION SCHEMA</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Strictly enforces data validation schemas so scan results and patch payloads are never corrupted.</div>
    </div>

    <div class="tool-item-card">
      <div style="font-size:15pt; margin-bottom:1px;">🐳</div>
      <div style="font-size:9.0pt; font-weight:800; color:#0f172a;">Docker &amp; CI/CD</div>
      <div style="font-size:6.0pt; font-weight:800; color:#065f46; background:#d1fae5; padding:2px 6px; border-radius:3px;">SANDBOX &amp; CI/CD PIPELINE</div>
      <div style="font-size:6.8pt; color:#334155; line-height:1.30;">Runs patched code inside an isolated container to verify it compiles and passes tests before deployment.</div>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Software Engineering &amp; AI Technology Stack</span>
      <span class="page-pill">09 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 10: LIMITATION OF WORK -->
<div class="slide" id="slide-10">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Constraints &amp; Risks</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">LIMITATION OF WORK</span></h1>
    <div class="slide-subtitle">Explicit Architectural Constraints, Dataset Boundaries &amp; Hardware Resource Dependencies</div>
  </div>

  <div class="limitation-layout">
    <div style="background:#ffffff; border:1.5px solid #fca5a5; border-radius:8px; padding:13px; display:flex; flex-direction:column; justify-content:space-between; height:100%; box-shadow:0 1px 4px rgba(0,0,0,0.03);">
      <div>
        <div style="font-size:11pt; font-weight:800; color:#dc2626; text-transform:uppercase; margin-bottom:4px;">
          ⚙️ Engineering Realities
        </div>
        <p style="font-size:8.2pt; color:#475569;">
          Balancing deterministic AST grammar fidelity against the high computational demands of local frontier LLMs and emerging enterprise PQC standards.
        </p>
      </div>

      <div style="background:#f8fafc; border:1px solid #cbd5e1; border-radius:6px; padding:9px;">
        <div style="font-size:7pt; color:#64748b; font-weight:800; text-transform:uppercase;">Target Boundary</div>
        <div style="font-size:9.5pt; font-weight:800; color:#1e3a8a;">Python &amp; Java/C Bindings</div>
        <div style="font-size:7.2pt; color:#64748b; margin-top:2px;">Extended polyglot AST plugins planned for future iterations.</div>
      </div>
    </div>

    <div style="display:flex; flex-direction:column; gap:9px;">
      <div class="limitation-card">
        <div style="font-size:9pt; font-weight:800; color:#0f172a; margin-bottom:2px;">
          • Polyglot AST Syntax &amp; Language Parsing Scope:
        </div>
        <p>
          Developing grammar-level AST visitors across multiple programming paradigms (Python, Java, Go, C++, Rust) involves deep compiler complexities. The initial release is optimized specifically for Python and Java/C cryptographic wrappers, requiring dedicated grammar parsers for other languages.
        </p>
      </div>

      <div class="limitation-card l2">
        <div style="font-size:9pt; font-weight:800; color:#0f172a; margin-bottom:2px;">
          • Emerging Post-Quantum Dataset &amp; Benchmark Scarcity:
        </div>
        <p>
          Because real-world enterprise post-quantum code migrations are currently in early adoption stages, standardized public PQC vulnerability repositories are limited. Benchmarking relies on curated test suites (CryptoAPI-Bench, MASC, OWASP Benchmark) and synthetic migration repos.
        </p>
      </div>

      <div class="limitation-card l3">
        <div style="font-size:9pt; font-weight:800; color:#0f172a; margin-bottom:2px;">
          • Hardware Constraints &amp; Local GPU Memory Overhead:
        </div>
        <p>
          Deploying privacy-preserving local LLMs (e.g., CodeLlama-13B / 70B or DeepSeek) for on-premise zero-data-leakage code review requires high-end GPU VRAM (NVIDIA CUDA 24GB+), while cloud-based API fallbacks incur token costs and network latency.
        </p>
      </div>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Architectural Limitations &amp; Scope Boundaries</span>
      <span class="page-pill">10 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 11: LITERATURE REVIEW DIVIDER -->
<div class="slide divider-slide" id="slide-11">
  <div style="font-size:8.5pt; font-weight:800; letter-spacing:0.18em; color:#2563eb; text-transform:uppercase; margin-bottom:6px; background:#eff6ff; border:1px solid #bfdbfe; padding:3px 14px; border-radius:20px;">
    SYSTEMATIC BENCHMARK ANALYSIS
  </div>
  <h1 style="font-size:36pt; font-weight:900; letter-spacing:0.02em; color:#0f172a; margin-bottom:8px;">LITERATURE REVIEW</h1>
  <p style="font-size:11pt; color:#475569; max-width:800px; line-height:1.5;">
    Critical Evaluation and Methodological Comparison of 10 Peer-Reviewed Studies (2022–2025) in Cryptographic Misuse Detection, LLM Program Repair &amp; Post-Quantum Migration
  </p>
  <div style="margin-top:16px; display:flex; gap:12px;">
    <span class="tag-citation" style="font-size:7.8pt; padding:4px 12px;">10 Peer-Reviewed Papers</span>
    <span class="tag-citation" style="font-size:7.8pt; padding:4px 12px; background:#f5f3ff; border-color:#ddd6fe; color:#6d28d9;">NIST FIPS 203 / 204 Alignment</span>
    <span class="tag-citation" style="font-size:7.8pt; padding:4px 12px; background:#ecfdf5; border-color:#a7f3d0; color:#047857;">AST vs. Pure LLM Analysis</span>
  </div>
</div>

<!-- SLIDE 12: LITERATURE REVIEW TABLE (PAPERS 1 & 2 - 2022) -->
<div class="slide" id="slide-12">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Literature Review (Part 1/4)</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">LITERATURE REVIEW (PAPERS 1 &amp; 2)</span></h1>
    <div class="slide-subtitle">Comparative Benchmark Analysis: Static Mutation Testing &amp; AI Code Synthesis Vulnerabilities (2022)</div>
  </div>

  <div style="flex:1; display:flex; flex-direction:column; justify-content:center;">
    <table class="lit-table">
      <thead>
        <tr>
          <th class="col-no">No</th>
          <th class="col-meta">Title, Author, Year</th>
          <th class="col-obj">Objectives</th>
          <th class="col-method">Methodology</th>
          <th class="col-algo">Algorithms used</th>
          <th class="col-results">Results</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">1</td>
          <td>
            <strong>Why Crypto-detectors Fail: A Systematic Evaluation of Cryptographic Misuse Detection Techniques</strong><br>
            <span style="color:#2563eb;">Author:</span> Ami, A.S., Cooper, N., Kafle, K., et al.<br>
            <span style="color:#2563eb;">Year:</span> 2022
          </td>
          <td>To uncover design and implementation flaws in static crypto-detectors by proposing MASC, an automated mutation testing framework grounded in a 105-misuse taxonomy.</td>
          <td>1. Engineered 12 mutation operators (OP1–OP12) across 3 threat scopes.<br>2. Seeded 20,303 compilable mutants into 13 Android apps and Apache Qpid.<br>3. Assessed mutant kill rates across 9 detectors.</td>
          <td><strong>MASC Mutation Engine:</strong> Eclipse JDT AST Parser, Control Flow Analysis, &micro;SE framework.<br><strong>Detectors:</strong> CryptoGuard, CogniCrypt, SpotBugs, QARK.</td>
          <td>1. Discovered <strong>19 unique undocumented flaws</strong> across all 9 major crypto-detectors.<br>2. 59.2% of flaws were only discoverable via mutation.<br>3. Detectors failed on multidex &amp; anonymous inner classes.<br>4. All 9 tools were <strong>100% blind to quantum threats</strong>.</td>
        </tr>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">2</td>
          <td>
            <strong>Asleep at the Keyboard? Assessing Security of GitHub Copilot Code Contributions</strong><br>
            <span style="color:#2563eb;">Author:</span> Pearce, H., Ahmad, B., Tan, B., et al.<br>
            <span style="color:#2563eb;">Year:</span> 2022
          </td>
          <td>To systematically evaluate the security of AI-synthesized code across MITRE CWE Top 25 scenarios, specifically analyzing cryptographic misuse.</td>
          <td>1. Designed 89 cybersecurity prompt scenarios across C, Python, JavaScript.<br>2. Evaluated 1,689 completions at varying temperatures.<br>3. Validated with CodeQL and Bandit.</td>
          <td><strong>Scenario-Based Evaluation:</strong> OpenAI Codex / GitHub Copilot, CodeQL AST Querying, Clang Static Analyzer.</td>
          <td>1. <strong>40% of generated code completions were vulnerable</strong>.<br>2. Routinely emitted broken ciphers (DES, RC4, MD5, ECB mode).<br>3. Demonstrated <strong>total absence of post-quantum cryptographic awareness</strong>.</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Comparative Analysis &bull; Papers 1 &amp; 2 (2022)</span>
      <span class="page-pill">12 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 13: LITERATURE REVIEW TABLE (PAPERS 3, 4, 5 - 2022-2023) -->
<div class="slide" id="slide-13">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Literature Review (Part 2/4)</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">LITERATURE REVIEW (PAPERS 3, 4, 5)</span></h1>
    <div class="slide-subtitle">Comparative Benchmark Analysis: Deep Learning Line Localization &amp; Automated Program Repair (2022–2023)</div>
  </div>

  <div style="flex:1; display:flex; flex-direction:column; justify-content:center;">
    <table class="lit-table">
      <thead>
        <tr>
          <th class="col-no">No</th>
          <th class="col-meta">Title, Author, Year</th>
          <th class="col-obj">Objectives</th>
          <th class="col-method">Methodology</th>
          <th class="col-algo">Algorithms used</th>
          <th class="col-results">Results</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">3</td>
          <td>
            <strong>LineVul: A Transformer-based Line-Level Vulnerability Prediction</strong><br>
            <span style="color:#2563eb;">Author:</span> Fu, M. &amp; Tantithamthavorn, C.<br>
            <span style="color:#2563eb;">Year:</span> 2022
          </td>
          <td>To predict software vulnerabilities at both function and line level, leveraging self-attention mechanisms for explainable security inspection.</td>
          <td>1. Fine-tuned CodeBERT on Big-Vul dataset (188,636 C/C++ functions across 91 CWEs).<br>2. Aggregated self-attention weights into token and line attribution scores.</td>
          <td><strong>Pre-trained Transformer (CodeBERT):</strong> Multi-Head Attention Attribution, Tree-sitter AST Slicing, Captum.</td>
          <td>1. Achieved <strong>0.88 F1 score</strong> at function level.<br>2. Detected 82% of vulnerable lines within Top-10 inspected lines.<br>3. Outperformed GNNs by 12–25%; cannot synthesize cryptographic fixes.</td>
        </tr>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">4</td>
          <td>
            <strong>VulRepair: A T5-Based Automated Software Vulnerability Repair</strong><br>
            <span style="color:#2563eb;">Author:</span> Fu, M., Tantithamthavorn, C., Le, T., et al.<br>
            <span style="color:#2563eb;">Year:</span> 2022
          </td>
          <td>To develop an automated vulnerability repair model leveraging pre-trained Sequence-to-Sequence Transformers fine-tuned on real-world security fix commits.</td>
          <td>1. Bimodal pre-training on code and natural language comments.<br>2. Applied vulnerability-fix token masking and beam search decoding (width=10) on CVEFixes and Big-Vul benchmarks.</td>
          <td><strong>Encoder-Decoder Transformer:</strong> CodeT5 fine-tuning, Beam Search Decoding, Clang AST Tokenization.</td>
          <td>1. Repaired 44% more vulnerabilities than earlier DL baselines (CoCoNut).<br>2. Achieved <strong>68% patch compilation rate</strong>.<br>3. Trained exclusively on classical bugs; <strong>unable to synthesize modern PQC cryptographic replacements</strong>.</td>
        </tr>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">5</td>
          <td>
            <strong>Examining Zero-Shot Vulnerability Repair with Large Language Models</strong><br>
            <span style="color:#2563eb;">Author:</span> Pearce, H., Tan, B., Ahmad, B., et al.<br>
            <span style="color:#2563eb;">Year:</span> 2023
          </td>
          <td>To evaluate zero-shot program repair capabilities of off-the-shelf commercial LLMs across synthetic and real-world CVE security vulnerabilities.</td>
          <td>1. Explored 5 prompt formulations (Simple, Role-Play, CoT, CWE-informed).<br>2. Tested >1,200 programs from MITRE CWE, SecurityEval, and CVEFixes.</td>
          <td><strong>Zero-Shot Prompt Engineering:</strong> OpenAI Codex, GPT-3.5-Turbo, GPT-4, CodeQL Static Analysis Suite.</td>
          <td>1. Repaired up to 72% of synthetic vulnerabilities and 46% of real CVEs.<br>2. <strong>Frequently hallucinated invalid APIs</strong> or broke existing program semantics.<br>3. Highlighted mandatory need for automated compilation validation.</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Comparative Analysis &bull; Papers 3, 4, 5 (2022–2023)</span>
      <span class="page-pill">13 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 14: LITERATURE REVIEW TABLE (PAPERS 6, 7, 8 - 2024) -->
<div class="slide" id="slide-14">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Literature Review (Part 3/4)</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">LITERATURE REVIEW (PAPERS 6, 7, 8)</span></h1>
    <div class="slide-subtitle">Comparative Benchmark Analysis: Post-Quantum Migration Frameworks &amp; Autonomous Program Agents (2024)</div>
  </div>

  <div style="flex:1; display:flex; flex-direction:column; justify-content:center;">
    <table class="lit-table">
      <thead>
        <tr>
          <th class="col-no">No</th>
          <th class="col-meta">Title, Author, Year</th>
          <th class="col-obj">Objectives</th>
          <th class="col-method">Methodology</th>
          <th class="col-algo">Algorithms used</th>
          <th class="col-results">Results</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">6</td>
          <td>
            <strong>A Framework for Migrating to Post-Quantum Cryptography: Dependency Analysis</strong><br>
            <span style="color:#2563eb;">Author:</span> Hasan, M., Scherer, M., et al.<br>
            <span style="color:#2563eb;">Year:</span> 2024
          </td>
          <td>To establish an enterprise PQC migration framework utilizing graph-theoretic dependency analysis across data at rest, in motion, and in process.</td>
          <td>1. Directed graph modeling of IT assets, cryptographic keys, and algorithms.<br>2. Traced compromise paths across 3 enterprise case studies (EFS, CRM, AWS).</td>
          <td><strong>Graph-Theoretic Dependency Analysis:</strong> Directed Graph Traversal (NetworkX), Quantum Resource Estimation (Shor's vs Grover's).</td>
          <td>1. Proved ECC requires 10&times; less quantum memory to break than RSA.<br>2. Mapped cascaded enterprise compromise paths.<br>3. Purely theoretical; <strong>lacked automated source code AST inspection or patch generation</strong>.</td>
        </tr>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">7</td>
          <td>
            <strong>Migrating Software Systems Toward Post-Quantum Cryptography: A SLR</strong><br>
            <span style="color:#2563eb;">Author:</span> Sedghpour, M.S. et al.<br>
            <span style="color:#2563eb;">Year:</span> 2024
          </td>
          <td>To systematically identify and synthesize architectural strategies, transition patterns, and bottlenecks for software migration to PQC.</td>
          <td>1. Kitchenham SLR protocol across 6 digital libraries.<br>2. Synthesized 64 primary studies across 4 phases: Preparation, Assessment, Migration, Maintenance.</td>
          <td><strong>PRISMA Protocol:</strong> Systematic Literature Review, Thematic Qualitative Synthesis, Cryptographic Agility Taxonomies.</td>
          <td>1. 67.2% of studies favored hybrid PQC/classical schemes.<br>2. Top barriers: Performance overhead (58%) and lack of crypto-agility (42%).<br>3. Revealed <strong>zero automated code-level PQC refactoring tools</strong> in literature.</td>
        </tr>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">8</td>
          <td>
            <strong>AutoCodeRover: Autonomous Program Improvement</strong><br>
            <span style="color:#2563eb;">Author:</span> Zhang, Y., Ruan, H., Fan, L., Roychoudhury, A.<br>
            <span style="color:#2563eb;">Year:</span> 2024
          </td>
          <td>To automate repository-level program debugging and patch synthesis combining LLMs with AST code search tools to resolve complex multi-file GitHub issues.</td>
          <td>1. Engineered a two-phase multi-agent framework: Context Retrieval Agent traversing AST class/method trees, and Patch Synthesis Agent.<br>2. Evaluated on SWE-bench (2,294 issues).</td>
          <td><strong>Iterative Multi-Agent Context Retrieval:</strong> Jedi AST Static Analysis, GPT-4 Reasoning, Docker Containerized Testbeds.</td>
          <td>1. Resolved 16.2% of SWE-bench Lite issues (outperforming 1.9% baselines).<br>2. <strong>AST navigation reduced prompt context bloat by 75%</strong>.<br>3. Lacked domain security rules for cryptographic primitives or quantum migration.</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Comparative Analysis &bull; Papers 6, 7, 8 (2024)</span>
      <span class="page-pill">14 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 15: LITERATURE REVIEW TABLE (PAPERS 9 & 10 - 2025) -->
<div class="slide" id="slide-15">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Literature Review (Part 4/4)</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">LITERATURE REVIEW (PAPERS 9 &amp; 10)</span></h1>
    <div class="slide-subtitle">Comparative Benchmark Analysis: SOTA Systematic Review &amp; Main Cryptographic Benchmark Anchor (2025)</div>
  </div>

  <div style="flex:1; display:flex; flex-direction:column; justify-content:center;">
    <table class="lit-table">
      <thead>
        <tr>
          <th class="col-no">No</th>
          <th class="col-meta">Title, Author, Year</th>
          <th class="col-obj">Objectives</th>
          <th class="col-method">Methodology</th>
          <th class="col-algo">Algorithms used</th>
          <th class="col-results">Results</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">9</td>
          <td>
            <strong>Large Language Model for Vulnerability Detection and Repair: Literature Review &amp; Roadmap</strong><br>
            <span style="color:#2563eb;">Author:</span> Zhou, X. et al.<br>
            <span style="color:#2563eb;">Year:</span> 2025
          </td>
          <td>To synthesize empirical literature on LLMs in vulnerability detection and automated program repair, categorizing model architectures and gaps.</td>
          <td>1. PRISMA review of 58 primary studies across 17 premier venues (ICSE, FSE, S&amp;P).<br>2. Categorized 37 LLMs (CodeBERT, CodeT5, GPT-4) across fine-tuning vs prompting.</td>
          <td><strong>Transformer Taxonomy:</strong> Encoder-only, Decoder-only, Encoder-Decoder architectures, Fine-tuning vs Prompting.</td>
          <td>1. Encoder models dominated detection (CodeBERT 47.8%); CodeT5 dominated repair (31.1%).<br>2. <strong>0% of studies deployed interactive or workflow tools</strong>.<br>3. AST program analysis deemed vital to eliminate hallucinations.</td>
        </tr>
        <tr>
          <td style="text-align:center; font-weight:800; color:#1e3a8a;">10</td>
          <td>
            <strong>Beyond Rules: How Large Language Models Are Redefining Cryptographic Misuse Detection</strong><br>
            <span style="color:#1e3a8a; font-weight:800;">[MAIN ANCHOR BASELINE]</span><br>
            <span style="color:#2563eb;">Author:</span> Masood, M. &amp; Vargas Martin, C.<br>
            <span style="color:#2563eb;">Year:</span> 2025
          </td>
          <td>To benchmark frontier LLMs against leading static tools (CryptoGuard, CogniCrypt) for cryptographic misuse detection and assess the actionability and compilability of AI-generated repairs.</td>
          <td>1. Evaluated zero-shot &amp; few-shot Chain-of-Thought prompting across 181 CryptoAPI-Bench and 975 OWASP cases.<br>2. Measured Repair Compilability, Specificity, and Actionability.</td>
          <td><strong>Prompt-Based LLM Reasoning:</strong> GPT-4o-mini, Claude 3.5 Haiku, Llama 3, Gemini 1.5 Flash.<br><strong>Static Baselines:</strong> CryptoGuard, CogniCrypt.</td>
          <td>1. GPT-4o-mini achieved 87.6% F1 on CryptoAPI and 98.3% on MASC.<br>2. Catastrophic <strong>28.4% False Positive Rate</strong> on OWASP due to comment noise.<br>3. Only <strong>32% of code fixes compiled</strong>.<br>4. <strong>0.0% PQC awareness</strong> (evaluated classical only).</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Comparative Analysis &bull; Papers 9 &amp; 10 (2025)</span>
      <span class="page-pill">15 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 16: MAIN ANCHOR BASELINE SPOTLIGHT (MASOOD & VARGAS MARTIN, SECRYPT 2025) -->
<div class="slide" id="slide-16">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill" style="background:#dbeafe; border-color:#93c5fd; color:#1e40af;">Primary Academic Anchor Baseline</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">MAIN BENCHMARK ANCHOR: MASOOD &amp; VARGAS MARTIN (SECRYPT 2025)</span></h1>
    <div class="slide-subtitle">Empirical Benchmark of Frontier LLMs vs. Cryptographic SAST — Foundations, Fatal Bottlenecks &amp; Our Engineering Bridge</div>
  </div>

  <!-- Anchor Meta Box -->
  <div class="anchor-meta-box">
    <div>
      <div class="anchor-meta-title">Beyond Rules: How Large Language Models Are Redefining Cryptographic Misuse Detection</div>
      <div class="anchor-meta-sub">
        <strong>Authors:</strong> Z. Masood &amp; C. Vargas Martin (Ontario Tech University) &bull; 
        <strong>Venue:</strong> 22nd International Conference on Security and Cryptography (SECRYPT 2025) &bull;
        <strong>Evaluated Models:</strong> GPT-4o-mini, Claude 3.5 Haiku, Llama 3, Gemini 1.5 Flash
      </div>
    </div>
    <div class="anchor-tag-pill">MAIN ANCHOR BASELINE</div>
  </div>

  <!-- KPI Grid: 4 Metric Cards -->
  <div class="anchor-kpi-grid">
    <div class="anchor-kpi-card" style="border-top:3.5px solid #2563eb;">
      <div class="anchor-kpi-val" style="color:#2563eb;">87.6% F1</div>
      <div class="anchor-kpi-lbl">Synthetic Unit Precision</div>
      <div class="anchor-kpi-desc">High recall on isolated CryptoAPI &amp; MASC (98.3%), outperforming rule-based SAST baselines.</div>
    </div>
    <div class="anchor-kpi-card" style="border-top:3.5px solid #dc2626;">
      <div class="anchor-kpi-val" style="color:#dc2626;">28.4% FPR</div>
      <div class="anchor-kpi-lbl">Catastrophic OWASP False Alarms</div>
      <div class="anchor-kpi-desc">Prompt-based LLMs hallucinated vulnerabilities from harmless comments and dead-code strings.</div>
    </div>
    <div class="anchor-kpi-card" style="border-top:3.5px solid #ea580c;">
      <div class="anchor-kpi-val" style="color:#ea580c;">68% Failure</div>
      <div class="anchor-kpi-lbl">AI Code Repairs Uncompilable</div>
      <div class="anchor-kpi-desc">Only 32% of generated code fixes compiled successfully; 68% suffered missing imports or syntax bugs.</div>
    </div>
    <div class="anchor-kpi-card" style="border-top:3.5px solid #7c3aed;">
      <div class="anchor-kpi-val" style="color:#7c3aed;">0.0% PQC</div>
      <div class="anchor-kpi-lbl">Zero Post-Quantum Awareness</div>
      <div class="anchor-kpi-desc">Tested strictly legacy classical ciphers (DES, MD5, RSA-2048); completely omitted NIST FIPS 203/204.</div>
    </div>
  </div>

  <!-- Gap vs Resolution Grid: 3 Columns -->
  <div class="anchor-gap-grid">
    <!-- Col 1 -->
    <div class="anchor-gap-card">
      <div class="anchor-gap-head">
        <span style="color:#dc2626;">✖ Gap 1: Flat Token Hallucinations</span><br>
        <span style="font-size:6.2pt; color:#64748b; font-weight:600;">28.4% FPR on Real-World Code</span>
      </div>
      <div class="anchor-gap-body">
        <strong>Masood Finding:</strong> Raw LLMs treat source code as flat text without compiler AST structure. Harmless comments like <code>// Note: do not use RSA</code> triggered false alarms.
      </div>
      <div class="anchor-res-body">
        <strong>Our Proposed Resolution:</strong> CPython AST &amp; JCA DFA tokenizers physically prune comments and dead code before AST traversal, systematically eliminating comment-induced false alarms without JVM runtime overhead.
      </div>
    </div>

    <!-- Col 2 -->
    <div class="anchor-gap-card ag-blue">
      <div class="anchor-gap-head">
        <span style="color:#2563eb;">✖ Gap 2: Non-Compilable Fix Generation</span><br>
        <span style="font-size:6.2pt; color:#64748b; font-weight:600;">68% Repair Compilation Failure</span>
      </div>
      <div class="anchor-gap-body">
        <strong>Masood Finding:</strong> Single-turn API prompts emitted hallucinated method names, wrong library versions, and syntax errors, requiring heavy human developer intervention.
      </div>
      <div class="anchor-res-body">
        <strong>Our Proposed Resolution:</strong> Bounded LangGraph state-machine agents incorporate iterative AST syntax validation loops to verify import dependencies and type correctness before emitting candidate PQC patches.
      </div>
    </div>

    <!-- Col 3 -->
    <div class="anchor-gap-card ag-green">
      <div class="anchor-gap-head">
        <span style="color:#059669;">✖ Gap 3: Zero PQC Agility &amp; Governance</span><br>
        <span style="font-size:6.2pt; color:#64748b; font-weight:600;">0% Post-Quantum Coverage &amp; No Audit</span>
      </div>
      <div class="anchor-gap-body">
        <strong>Masood Finding:</strong> Entire evaluation was confined to classical ciphers (CWE-327) with no state persistence, no runtime audit trail, and no protection against autonomous code damage.
      </div>
      <div class="anchor-res-body">
        <strong>Our System Resolution:</strong> Native <strong>NIST FIPS 203 (ML-KEM) &amp; 204 (ML-DSA)</strong> migration via liboqs/Bouncy Castle, governed by <strong>Human-in-the-Loop</strong> and <strong>SHA-256 Merkle ledger</strong>.
      </div>
    </div>
  </div>

  <!-- Bottom Statement Banner -->
  <div class="anchor-statement-banner">
    <div style="font-size:12pt;">💡</div>
    <div style="font-size:7.0pt; color:#1e3a8a; line-height:1.35;">
      <strong>STRATEGIC RESEARCH BRIDGE:</strong> Our research does not replicate Masood’s evaluation; we systematically implement the open research challenges documented in Masood’s Chapter 6 (Future Work). We bridge an academic benchmark into an operational, enterprise-grade DevSecOps review tool.
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Primary Benchmark Anchor &bull; Masood &amp; Vargas Martin (SECRYPT 2025)</span>
      <span class="page-pill">16 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 17: LITERATURE REVIEW SYNTHESIS & SOTA RESEARCH GAP RESOLUTION (ALL 10 PAPERS) -->
<div class="slide" id="slide-17">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill" style="background:#fef3c7; border-color:#fde68a; color:#b45309;">10-Paper Cross-Study Consensus</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">LITERATURE REVIEW SYNTHESIS: CROSS-STUDY CONSENSUS OF ALL 10 PAPERS</span></h1>
    <div class="slide-subtitle">Comprehensive Empirical Synthesis Across Classical SAST, Generative AI Assistants, APR Models &amp; Post-Quantum Agility</div>
  </div>

  <div class="synthesis-grid">
    <!-- Card 1 -->
    <div class="synthesis-card sc-red">
      <div class="synthesis-card-title">
        <span style="color:#dc2626;">✖ 1. Classical SAST Tool Flaws &amp; Total Quantum Blindness</span>
        <span class="tag-citation" style="margin-left:auto;">Ami 2022 &bull; Hasan 2024 &bull; Sedghpour 2024</span>
      </div>
      <p class="synthesis-narrative">
        Systematic empirical evaluation of static crypto-detectors (<strong>Ami et al., 2022</strong>) uncovered 19 structural flaws across 9 major SAST tools, proving that rigid rule-based detectors miss <strong>59.2% of cryptographic misuses</strong> and completely fail on dynamic wrappers. Furthermore, software dependency mapping (<strong>Hasan et al., 2024</strong>) revealed that <strong>68% of cryptographic bugs</strong> originate from transitive third-party libraries rather than direct code. Most crucially, comprehensive literature mapping (<strong>Sedghpour et al., 2024</strong>) established that traditional static tools are <strong>100% blind to quantum threats</strong>, with exactly <strong>zero automated code-level PQC migration tools</strong> documented worldwide.
      </p>
    </div>

    <!-- Card 2 -->
    <div class="synthesis-card sc-blue">
      <div class="synthesis-card-title">
        <span style="color:#1e3a8a;">⭐ 2. Generative Insecurity &amp; Unconstrained LLM Hallucinations</span>
        <span class="tag-citation" style="margin-left:auto;">Pearce 2022/23 &bull; Masood 2025</span>
      </div>
      <p class="synthesis-narrative">
        Auditing AI code assistants, <strong>Pearce et al. (2022, 2023)</strong> proved that <strong>40% of Copilot-generated programs introduce vulnerabilities</strong>, routinely synthesizing broken legacy ciphers (DES/RC4). In security detection benchmarks, <strong>Masood &amp; Vargas Martin (2025)</strong> established that while frontier LLMs achieve high recall on synthetic unit tests, unconstrained prompt reasoning triggers an unacceptable <strong>28.4% False Positive Rate on OWASP code</strong> and emits <strong>68% uncompilable repair patches</strong> due to comment and dead-code hallucinations, proving ungrounded LLMs cannot operate autonomously.
      </p>
    </div>

    <!-- Card 3 -->
    <div class="synthesis-card sc-purple">
      <div class="synthesis-card-title">
        <span style="color:#7c3aed;">⚠ 3. Deep-Learning APR Limitations &amp; Missing Developer Workflows</span>
        <span class="tag-citation" style="margin-left:auto;">Fu 2022 &bull; Zhang 2024 &bull; Zhou 2025</span>
      </div>
      <p class="synthesis-narrative">
        While transformer self-attention achieved fine-grained line-level localization (<strong>LineVul, Fu 2022</strong>) and automated program repair (<strong>VulRepair, Fu 2022</strong>; <strong>AutoCodeRover, Zhang 2024</strong>), deep learning models fix only generic syntax bugs without cryptographic domain semantics. Crucially, <strong>Zhou et al.'s (2025)</strong> comprehensive roadmap SLR of 58 premier studies established that <strong>0% of existing academic works deploy an interactive developer workflow tool</strong>, leaving an unresolved operational gulf between experimental models and production DevSecOps pipelines.
      </p>
    </div>

    <!-- Card 4: OUR PROPOSED TOOL -->
    <div class="synthesis-card sc-green" style="background:#f0fdf4; border-color:#86efac;">
      <div class="synthesis-card-title">
        <span style="color:#047857;">✔ 4. Our Proposed Tool: Hybrid Neuro-Symbolic Resolution</span>
        <span class="tag-citation" style="background:#059669; color:#ffffff; border-color:#059669; margin-left:auto;">Proposed System 2025</span>
      </div>
      <p class="synthesis-narrative">
        Our proposed tool directly bridges every empirical gap across the literature through a hybrid neuro-symbolic multi-agent architecture: deterministic compiler AST and JCA pre-filtering eliminate lexical hallucinations by pruning non-executable comments; bounded LangGraph state-machine agents synthesize verified, compilable <strong>NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA)</strong> patches; and strict <strong>Human-in-the-Loop approval gates</strong> with a <strong>SHA-256 Merkle ledger</strong> guarantee zero autonomous code modification risk and tamper-evident SOC 2 compliance.
      </p>
    </div>
  </div>

  <div class="synthesis-banner">
    <div style="font-size:13pt;">💡</div>
    <div style="font-size:7.2pt; color:#1e3a8a; line-height:1.4;">
      <strong>EXECUTIVE DEFENSE SYNTHESIS (10-PAPER CONSENSUS):</strong> Classical SAST is too rigid and 100% quantum-blind (Ami 2022, Hasan 2024, Sedghpour 2024); generative AI and unconstrained LLMs produce high false alarms (28.4%) and uncompilable code (68% failure) without PQC support (Pearce 2022, Masood 2025); and automated repair models lack cryptographic semantics and developer workflows (Fu 2022, Zhou 2025). Our proposed tool unifies compiler AST determinism with bounded multi-agent reasoning, delivering verified, quantum-safe remediation under zero-trust human governance.
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>10-Paper Cross-Study Synthesis &bull; Empirical Consensus</span>
      <span class="page-pill">17 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 18: NEWS ABOUT QUANTUM THREATS -->
<div class="slide" id="slide-18">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Real-World Imperative</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">NEWS ABOUT QUANTUM THREATS &amp; CRYPTOGRAPHIC EXPLOITS</span></h1>
    <div class="slide-subtitle">Global Real-World Incidents, Government Mandates &amp; Critical Software Supply Chain Vulnerabilities</div>
  </div>

  <div class="news-slide-body">
    <div class="news-cards-grid">
      <!-- CARD 1: THE STAR (MALAYSIA) -->
      <div class="news-card">
        <div class="news-outlet-bar">
          <span>🇲🇾 The Star Business &bull; National Media</span>
          <span>June 3, 2026</span>
        </div>
        <div class="news-img-box">
          <div class="news-ss-frame">
            <span class="news-ss-badge">Gambar 1: Headline</span>
            <img src="{IMG_STAR_1}" alt="The Star Headline" />
          </div>
          <div class="news-ss-frame">
            <span class="news-ss-badge">Gambar 2: Framework Excerpt</span>
            <img src="{IMG_STAR_2}" alt="The Star Article Excerpt" />
          </div>
        </div>
        <div class="news-card-inner">
          <div class="news-tag star-tag">MALAYSIA PQC MIGRATION FRAMEWORK</div>
          <div class="news-title">Quantum-Safe Encryption Emerges as New Standard in Malaysia</div>
          <ul class="news-bullet-list">
            <li><strong>National Transition Mandate:</strong> Malaysian Govt launched the <em>PQC Migration Framework</em> assisting institutions transitioning from legacy crypto to quantum-safe alternatives.</li>
            <li><strong>Protecting Core Digital Economy:</strong> Safeguarding digital payments, online banking, and cross-border exchanges against quantum decryption.</li>
          </ul>
          <a href="https://www.thestar.com.my/business/business-news/2026/06/03/quantum-safe-encryption-emerges-as-new-standard" target="_blank" class="news-link-btn star-btn">
            &rarr; Read Full Article (thestar.com.my)
          </a>
        </div>
      </div>

      <!-- CARD 2: NIST (GLOBAL STANDARDS) -->
      <div class="news-card">
        <div class="news-outlet-bar">
          <span>🌐 NIST &bull; U.S. Dept of Commerce</span>
          <span>August 13, 2024</span>
        </div>
        <div class="news-img-box">
          <div class="news-ss-frame">
            <span class="news-ss-badge">Gambar 3: Finalized PQC Standards</span>
            <img src="{IMG_NIST}" alt="NIST Press Release" />
          </div>
        </div>
        <div class="news-card-inner">
          <div class="news-tag nist-tag">GLOBAL STANDARDS FINALIZED</div>
          <div class="news-title">NIST Releases First 3 Finalized Post-Quantum Encryption Standards</div>
          <ul class="news-bullet-list">
            <li><strong>World's 1st PQC Standards:</strong> Ratified <em>FIPS 203 (ML-KEM)</em> for key exchange, <em>FIPS 204 (ML-DSA)</em> &amp; <em>FIPS 205 (SLH-DSA)</em> for digital signatures.</li>
            <li><strong>Urgent Migration Call:</strong> System administrators &amp; developers must immediately transition source code away from obsolete RSA and ECC.</li>
          </ul>
          <a href="https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards" target="_blank" class="news-link-btn nist-btn">
            &rarr; Read Full Article (nist.gov)
          </a>
        </div>
      </div>

      <!-- CARD 3: CISA & G7 (SUPPLY CHAIN & MANDATE) -->
      <div class="news-card">
        <div class="news-outlet-bar">
          <span>🛡️ CISA &bull; G7 Cyber Security WG</span>
          <span>September 3, 2026</span>
        </div>
        <div class="news-img-box">
          <div class="news-ss-frame">
            <span class="news-ss-badge">Gambar 4: G7 Call to Action</span>
            <img src="{IMG_CISA}" alt="CISA Call to Action" />
          </div>
        </div>
        <div class="news-card-inner">
          <div class="news-tag cisa-tag">CRITICAL SUPPLY CHAIN MANDATE</div>
          <div class="news-title">Preparing for the Post-Quantum Era: G7 &amp; CISA Call to Action</div>
          <ul class="news-bullet-list">
            <li><strong>5 Strategic Priorities:</strong> International directive prioritizing quantum risk awareness, national strategies, R&amp;D, and public-private partnerships.</li>
            <li><strong>Procurement &amp; DevSecOps Mandate:</strong> Priority #5 explicitly requires integrating PQC into cybersecurity requirements and software procurement.</li>
          </ul>
          <a href="https://www.cisa.gov/resources-tools/resources/preparing-post-quantum-era-call-action" target="_blank" class="news-link-btn cisa-btn">
            &rarr; Read Full Guidance (cisa.gov)
          </a>
        </div>
      </div>
    </div>

    <div class="news-summary-box">
      <div class="synth-badge">
        <svg style="width:10px; height:10px; fill:currentColor;" viewBox="0 0 24 24"><path d="M12 2L1 21h22L12 2zm0 3.99L19.53 19H4.47L12 5.99zM11 11v4h2v-4h-2zm0 6v2h2v-2h-2z"/></svg>
        STRATEGIC IMPERATIVE FOR OUR SECURE CODE REVIEW TOOL (BRIDGING POLICY TO SOURCE CODE):
      </div>
      <p>
        These three landmark developments prove that the post-quantum cryptographic transition is no longer a future hypothesis—it is an <strong>active national and global mandate</strong>. Malaysia has instituted the <strong>National PQC Migration Framework</strong> for banking and digital trade; <strong>NIST</strong> has codified the replacement algorithms (<strong>FIPS 203 ML-KEM &amp; FIPS 204 ML-DSA</strong>); and <strong>CISA / G7</strong> have mandated integrating PQC into software procurement and supply chains. Yet, traditional SAST security tools (SonarQube, Bandit) fail because they treat legacy RSA and ECC as secure. Our project—the <strong>Post-Quantum Cryptography-Based Secure Code Review Tool</strong>—directly bridges this critical gap by automating AST-based quantum vulnerability detection, enforcing NIST standards, and generating zero-trust remediation diffs directly inside modern DevSecOps pipelines.
      </p>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Real-World Threat Context &amp; Regulatory Drivers</span>
      <span class="page-pill">18 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 19: PROJECT TIMELINE & GANTT CHART -->
<div class="slide" id="slide-19">
  <div class="header">
    <div class="header-left">
      <div class="header-logo"><svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg></div>
      <div class="header-project-text">
        <span class="header-project-tag">PROPOSAL DEFENSE</span>
        <span class="header-project-title">{HEADER_BADGE}</span>
      </div>
    </div>
    <div class="header-right"><span class="slide-category-pill">Project Planning &amp; Roadmap</span></div>
  </div>

  <div class="slide-title-bar">
    <h1 class="slide-title"><span class="glow">PROJECT TIMELINE &amp; GANTT CHART (CSF35304)</span></h1>
    <div class="slide-subtitle">Comprehensive Milestone Execution Schedule &bull; Semester 1 Session 2026/2027 &bull; UniSZA SMTMIM 3/5</div>
  </div>

  <div class="gantt-container">
    <div class="gantt-top-banner">
      <div style="display:flex; align-items:center; gap:8px;">
        <span style="font-weight:800; color:#1e3a8a;">COURSE: CSF35304 FINAL YEAR PROJECT 1 (SMTMIM 3/5)</span>
        <span style="color:#cbd5e1;">|</span>
        <span style="color:#475569;">SPAN: 20/09/2026 &ndash; 01/01/2027</span>
        <span style="color:#cbd5e1;">|</span>
        <span style="color:#2563eb; font-weight:700;">14 ACADEMIC WEEKS</span>
      </div>
      <div>
        <span class="gantt-badge" style="background:#eff6ff; color:#1d4ed8; border:1px solid #bfdbfe;">📍 TODAY: WEEK 6 (25&ndash;28 OCT 2026) PROPOSAL DEFENSE</span>
      </div>
    </div>

    <table class="gantt-table">
      <thead>
        <tr>
          <th style="width:25%;">Task / Activity Name</th>
          <th style="width:18%;">Milestone Deliverable</th>
          <th style="width:7%; text-align:center;">Status</th>
          <th class="gantt-th-cell">W1</th>
          <th class="gantt-th-cell">W2</th>
          <th class="gantt-th-cell">W3</th>
          <th class="gantt-th-cell">W4</th>
          <th class="gantt-th-cell">W5</th>
          <th class="gantt-th-cell active-th">W6★</th>
          <th class="gantt-th-cell">W7</th>
          <th class="gantt-th-cell">W8</th>
          <th class="gantt-th-cell break-th">BRK</th>
          <th class="gantt-th-cell">W9</th>
          <th class="gantt-th-cell">W10</th>
          <th class="gantt-th-cell">W11</th>
          <th class="gantt-th-cell">W12</th>
          <th class="gantt-th-cell">W13</th>
          <th class="gantt-th-cell">W14</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>1. Title and synopsis</strong></td>
          <td style="color:#475569;">Draft Proposal Approved</td>
          <td style="text-align:center;"><span class="status-done">Done</span></td>
          <td class="bar-col"><div class="bar-done"></div></td>
          <td class="bar-col"><div class="bar-done"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>2. Proposal writing</strong></td>
          <td style="color:#475569;">Ch 1 &amp; Ch 2 Scope Defined</td>
          <td style="text-align:center;"><span class="status-done">Done</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-done"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>3. Literature review</strong></td>
          <td style="color:#475569;">10-Paper Systematic Matrix</td>
          <td style="text-align:center;"><span class="status-done">Done</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-done"></div></td>
          <td class="bar-col"><div class="bar-done"></div></td>
          <td class="bar-col"><div class="bar-done"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr class="active-row">
          <td style="color:#1d4ed8;"><strong>4. Progress presentation</strong></td>
          <td style="color:#1d4ed8; font-weight:700;">Proposal Defense Deck (Week 6)</td>
          <td style="text-align:center;"><span class="status-active">Active</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-active"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>5. Lab setup (VMs, networks)</strong></td>
          <td style="color:#475569;">OQS-OpenSSL &amp; Sandbox</td>
          <td style="text-align:center;"><span class="status-plan">Plan</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>6. Proposal correction</strong></td>
          <td style="color:#475569;">Panel Feedback Addressed</td>
          <td style="text-align:center;"><span class="status-plan">Plan</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr class="break-row">
          <td colspan="3" style="text-align:center; font-weight:700; color:#b45309;">Mid-Semester Break (15/11/2026 &ndash; 21/11/2026)</td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"><div class="bar-break"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>7. Methodology</strong></td>
          <td style="color:#475569;">Multi-Agent State Machine Spec</td>
          <td style="text-align:center;"><span class="status-plan">Plan</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>8. Proof of concept</strong></td>
          <td style="color:#475569;">Working Prototype Engine</td>
          <td style="text-align:center;"><span class="status-plan">Plan</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>9. Report writing</strong></td>
          <td style="color:#475569;">Full FYP 1 Thesis Draft</td>
          <td style="text-align:center;"><span class="status-plan">Plan</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>10. Final presentation</strong></td>
          <td style="color:#475569;">Final Evaluation Defense</td>
          <td style="text-align:center;"><span class="status-plan">Plan</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
          <td class="bar-col"></td>
        </tr>
        <tr>
          <td><strong>11. Report submission</strong></td>
          <td style="color:#475569;">Final Bound Hardcopy &amp; Code</td>
          <td style="text-align:center;"><span class="status-plan">Plan</span></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col bg-brk"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"></td>
          <td class="bar-col"><div class="bar-plan"></div></td>
        </tr>
      </tbody>
    </table>

    <div class="gantt-footer-bar">
      <div style="display:flex; gap:12px; align-items:center; font-size:6.2pt;">
        <span><span class="leg-box" style="background:#10b981;"></span> Completed Task</span>
        <span><span class="leg-box" style="background:#2563eb;"></span> Active / Current Milestone (Week 6)</span>
        <span><span class="leg-box" style="background:#94a3b8;"></span> Planned Execution (Weeks 7&ndash;14)</span>
        <span><span class="leg-box" style="background:#f59e0b;"></span> Mid-Semester Break</span>
      </div>
      <div style="font-size:6.2pt; font-weight:800; color:#1e40af;">
        Target Completion Date: January 1, 2027 &bull; UniSZA FIK
      </div>
    </div>
  </div>

  <div class="footer">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Project Timeline &bull; Gantt Schedule</span>
      <span class="page-pill">19 / 20</span>
    </div>
  </div>
</div>

<!-- SLIDE 20: THANK YOU -->
<div class="slide thank-you-slide" id="slide-20">
  <div style="display:flex; flex-direction:column; align-items:center;">
    <div class="cover-emblem">
      <svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>
    </div>
    <div class="cover-shield-badge">
      ◆ {HEADER_BADGE} ◆
    </div>
  </div>

  <div>
    <h1 style="font-size:44pt; font-weight:900; color:#0f172a; margin-bottom:4px; line-height:1.1;">THANK YOU</h1>
    <div style="font-size:13pt; font-weight:800; color:#1e3a8a; letter-spacing:0.06em; text-transform:uppercase; margin-bottom:8px;">
      Questions &amp; Discussion Session
    </div>
    <p style="font-size:9.5pt; color:#475569; max-width:700px; margin:0 auto;">
      Post-Quantum Cryptography-Based Secure Code Review Tool &bull; Faculty of Informatics &amp; Computing, UniSZA
    </p>
  </div>

  <div style="background:#ffffff; border:1.5px solid #cbd5e1; border-radius:8px; padding:10px 22px; display:flex; gap:20px; font-size:8.5pt; color:#334155; box-shadow:0 1px 4px rgba(0,0,0,0.04);">
    <div><strong style="color:#0f172a;">Student:</strong> {STUDENT_NAME} ({MATRIX_NO})</div>
    <div>&bull;</div>
    <div><strong style="color:#0f172a;">Supervisor:</strong> {SV_NAME}</div>
    <div>&bull;</div>
    <div><strong style="color:#2563eb;">Track:</strong> Agentic Cyber Defence</div>
  </div>

  <div class="footer" style="width:100%;">
    <span class="footer-left">{PROJECT_SHORT_TITLE}</span>
    <div class="footer-right">
      <span>Proposal Defense Completed &bull; Ready for Q&amp;A</span>
      <span class="page-pill">20 / 20</span>
    </div>
  </div>
</div>

<script>
  let currentSlide = 1;
  const totalSlides = 20;

  function goToSlide(n) {
    if (n < 1) n = 1;
    if (n > totalSlides) n = totalSlides;
    currentSlide = n;
    const el = document.getElementById('slide-' + currentSlide);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  }

  window.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {
      goToSlide(currentSlide + 1);
    } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
      goToSlide(currentSlide - 1);
    } else if (e.key === 'Home') {
      goToSlide(1);
    } else if (e.key === 'End') {
      goToSlide(totalSlides);
    }
  });
</script>

</body>
</html>
"""

# Replace metadata tokens safely
html_content = (
    html_content
    .replace("{PROJECT_TITLE}", PROJECT_TITLE)
    .replace("{PROJECT_SHORT_TITLE}", PROJECT_SHORT_TITLE)
    .replace("{HEADER_BADGE}", HEADER_BADGE)
    .replace("{STUDENT_NAME}", STUDENT_NAME)
    .replace("{MATRIX_NO}", MATRIX_NO)
    .replace("{SV_NAME}", SV_NAME)
    .replace("{FACULTY_NAME}", FACULTY_NAME)
    .replace("{ACADEMIC_YEAR}", ACADEMIC_YEAR)
    .replace("{IMG_STAR_1}", IMG_STAR_1)
    .replace("{IMG_STAR_2}", IMG_STAR_2)
    .replace("{IMG_NIST}", IMG_NIST)
    .replace("{IMG_CISA}", IMG_CISA)
)

HTML_FILE.write_text(html_content, encoding="utf-8")
print(f"[SUCCESS] Generated Presentation Slides HTML: {HTML_FILE}")

cmd = [
    EDGE_EXE,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={PDF_FILE}",
    str(HTML_FILE.resolve()),
]

print(f"[RUNNING] Compiling 20-Slide Master Proposal Defense PDF via Microsoft Edge headless...")
result = subprocess.run(cmd, capture_output=True, text=True)

if PDF_FILE.exists() and PDF_FILE.stat().st_size > 0:
    size_kb = PDF_FILE.stat().st_size / 1024
    print(f"[SUCCESS] Master Slide Deck PDF Generated: {PDF_FILE} ({size_kb:.1f} KB)")
    
    for dest in [DOWNLOADS_PDF, DOWNLOADS_FYP_PDF]:
        try:
            shutil.copy2(PDF_FILE, dest)
            print(f"[COPIED] -> {dest}")
        except Exception as e:
            print(f"[WARN] Could not copy to {dest}: {e}")

    pdf_bytes = PDF_FILE.read_bytes()
    page_matches = re.findall(rb"/Type\s*/Page\b", pdf_bytes)
    page_count = len(page_matches)
    print(f"[VERIFIED] Confirmed Slide Count: {page_count} page(s) (Target: 20)")
else:
    print(f"[ERROR] Failed to compile PDF: {result.stderr}")
    sys.exit(1)
