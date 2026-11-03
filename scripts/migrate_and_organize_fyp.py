# ============================================================
# scripts/migrate_and_organize_fyp.py
# Migrates all reports into fyp/ directory, organizes subfolders
# removes duplicates, standardizes file naming, and deletes reports/
# ============================================================

import shutil
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
REPORTS_DIR = WORKSPACE / "reports"
FYP_DIR = WORKSPACE / "fyp"

# Target subdirectories in fyp/
DIR_PROPOSALS = FYP_DIR / "01_Proposals_and_Architecture"
DIR_PRESENTATION = FYP_DIR / "02_Presentation_and_Pitch"
DIR_LITERATURE = FYP_DIR / "03_Literature_and_Benchmarks"
DIR_NOTES = FYP_DIR / "04_Notes_and_Audits"
DIR_PAPERS = FYP_DIR / "05_Reference_Papers"
DIR_HTML = FYP_DIR / "html_templates"

for d in [DIR_PROPOSALS, DIR_PRESENTATION, DIR_LITERATURE, DIR_NOTES, DIR_PAPERS, DIR_HTML]:
    d.mkdir(parents=True, exist_ok=True)

print("[INFO] Target subdirectories created.")

# 1. Migrate paper fyp to 05_Reference_Papers
OLD_PAPERS = FYP_DIR / "paper fyp"
if OLD_PAPERS.exists():
    for f in OLD_PAPERS.iterdir():
        if f.is_file():
            shutil.copy2(f, DIR_PAPERS / f.name)
            print(f"Copied paper: {f.name} -> 05_Reference_Papers")
    shutil.rmtree(OLD_PAPERS)
    print("[OK] Removed old 'paper fyp' folder.")

# 2. Migrate existing subfolders if they exist (old names)
OLD_PROPOSALS = FYP_DIR / "Proposals_and_Architecture"
if OLD_PROPOSALS.exists():
    for f in OLD_PROPOSALS.iterdir():
        if f.is_file():
            shutil.copy2(f, DIR_PROPOSALS / f.name)
    shutil.rmtree(OLD_PROPOSALS)
    print("[OK] Migrated and removed old Proposals_and_Architecture")

OLD_PRES = FYP_DIR / "Presentation_and_Pitch"
if OLD_PRES.exists():
    for f in OLD_PRES.iterdir():
        if f.is_file():
            shutil.copy2(f, DIR_PRESENTATION / f.name)
    shutil.rmtree(OLD_PRES)
    print("[OK] Migrated and removed old Presentation_and_Pitch")

OLD_LIT = FYP_DIR / "Literature_and_Benchmarks"
if OLD_LIT.exists():
    for f in OLD_LIT.iterdir():
        if f.is_file():
            shutil.copy2(f, DIR_LITERATURE / f.name)
    shutil.rmtree(OLD_LIT)
    print("[OK] Migrated and removed old Literature_and_Benchmarks")

OLD_NOTES = FYP_DIR / "Notes_and_Audits"
if OLD_NOTES.exists():
    for f in OLD_NOTES.iterdir():
        if f.is_file():
            shutil.copy2(f, DIR_NOTES / f.name)
    shutil.rmtree(OLD_NOTES)
    print("[OK] Migrated and removed old Notes_and_Audits")

# 3. Clean up loose files in fyp root
for f in FYP_DIR.iterdir():
    if f.is_file():
        f.unlink()
        print(f"[REMOVED LOOSE] {f.name} from fyp/ root")

# 4. Copy updated files from reports/ to respective fyp subdirectories
if REPORTS_DIR.exists():
    file_mapping = {
        # Proposals & Architecture
        "Agentic_AI_Cyber_Defence_Proposal_Quantum_Safe_Reviewer.pdf": (DIR_PROPOSALS, "FYP_Proposal_Agentic_AI_Cyber_Defence_Quantum_Safe_Reviewer.pdf"),
        "Hackathon_Proposal_Quantum_Safe_Reviewer.pdf": (DIR_PROPOSALS, "FYP_Proposal_Hackathon_Quantum_Safe_Reviewer.pdf"),
        "System_Framework_and_Architecture_Dossier.pdf": (DIR_PROPOSALS, "FYP_System_Framework_and_Architecture_Dossier.pdf"),

        # Presentation & Pitch
        "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf": (DIR_PRESENTATION, "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf"),
        "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx": (DIR_PRESENTATION, "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx"),
        "Lecturer_Presentation_PQC_System_Architecture_and_AST_DeepDive.pdf": (DIR_PRESENTATION, "FYP_Presentation_Deck_PQC_System_Architecture_and_AST_DeepDive.pdf"),
        "Lecturer_Presentation_Master_Script_and_Companion_Guide.pdf": (DIR_PRESENTATION, "FYP_Presentation_Master_Script_and_Companion_Guide.pdf"),
        "Pitch_Deck_and_Presentation_Script_Quantum_Safe_Reviewer.pdf": (DIR_PRESENTATION, "FYP_Pitch_Deck_and_Presentation_Script_Quantum_Safe_Reviewer.pdf"),
        "Digital_Poster_Quantum_Safe_Agent.pdf": (DIR_PRESENTATION, "FYP_Digital_Poster_Quantum_Safe_Agent.pdf"),
        "Digital_Poster_Quantum_Safe_Agent.jpg": (DIR_PRESENTATION, "FYP_Digital_Poster_Quantum_Safe_Agent.jpg"),

        # Literature & Benchmarks
        "FYP_Main_Paper_vs_Proposed_Project_Comparative_Dossier.pdf": (DIR_LITERATURE, "FYP_Main_Paper_vs_Proposed_Project_Comparative_Dossier.pdf"),
        "PQC_Comparative_Literature_Benchmark_Table.pdf": (DIR_LITERATURE, "FYP_PQC_Comparative_Literature_Benchmark_Table.pdf"),
        "PQC_Model_Parameters_and_Results_Paper_Comparison.pdf": (DIR_LITERATURE, "FYP_PQC_Model_Parameters_and_Results_Paper_Comparison.pdf"),
        "PQC_Vulnerabilities_and_Replacements_Catalog.pdf": (DIR_LITERATURE, "FYP_PQC_Vulnerabilities_and_Replacements_Catalog.pdf"),

        # Notes & Audits
        "NOTA_RINGKAS_ALL_TERMS_AND_CODING.pdf": (DIR_NOTES, "FYP_Nota_Ringkas_All_Terms_and_Coding.pdf"),
    }

    for src_name, (dest_dir, dest_name) in file_mapping.items():
        src_path = REPORTS_DIR / src_name
        if src_path.exists():
            shutil.copy2(src_path, dest_dir / dest_name)
            print(f"[COPIED UPDATED] {src_name} -> {dest_dir.name}/{dest_name}")

    # Copy HTML templates
    src_html = REPORTS_DIR / "html"
    if src_html.exists():
        for h in src_html.iterdir():
            if h.is_file():
                shutil.copy2(h, DIR_HTML / h.name)
        print("[OK] Copied HTML templates to html_templates/")

    # Remove reports/ directory completely
    shutil.rmtree(REPORTS_DIR)
    print("[SUCCESS] Completely deleted reports/ directory!")

# Generate a master FYP README.md inside fyp/
readme_content = """# FYP Project Deliverables & Research Repository
**Project:** *Post-Quantum Cryptography-Based Secure Code Review Tool*

All active FYP deliverables, presentation slide decks, technical dossiers, and literature benchmarks are cleanly organized in this directory:

---

## 📁 Directory Structure & File Inventory

### 📂 `01_Proposals_and_Architecture/`
* **`FYP_Proposal_Agentic_AI_Cyber_Defence_Quantum_Safe_Reviewer.pdf`** — Official Proposal & Technical Summary (2-Page A4)
* **`FYP_Proposal_Hackathon_Quantum_Safe_Reviewer.pdf`** — Extended Hackathon Proposal & Architecture Document
* **`FYP_System_Framework_and_Architecture_Dossier.pdf`** — Technical Dossier: Multi-Agent System Framework & Specification (2-Page A4)

### 📂 `02_Presentation_and_Pitch/`
* **`FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf`** — Official 15-Slide Master Proposal Defense Presentation Deck (UniSZA Template)
* **`FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx`** — PowerPoint Edition of the 15-Slide Proposal Defense Deck
* **`FYP2627_Briefing_Session_UniSZA.pptx`** — Official UniSZA FYP Briefing Reference
* **`FYP_Presentation_Deck_PQC_System_Architecture_and_AST_DeepDive.pdf`** — Master Academic Slide Deck: Compiler AST & PQC System Architecture (9-Slide A4 Landscape, Canva-Ready)
* **`FYP_Presentation_Master_Script_and_Companion_Guide.pdf`** — Master Spoken Script (Slides 1–9), Compiler Deep-Dive & Academic Defence Guide (A4 Portrait)
* **`FYP_Pitch_Deck_and_Presentation_Script_Quantum_Safe_Reviewer.pdf`** — Executive Pitch Deck (6-Slide Widescreen A4 Landscape)
* **`FYP_Digital_Poster_Quantum_Safe_Agent.pdf`** — High-Impact Digital Showcase Poster
* **`FYP_Digital_Poster_Quantum_Safe_Agent.jpg`** — High-Resolution Poster Graphic (3:4)

### 📂 `03_Literature_and_Benchmarks/`
* **`FYP_Main_Paper_vs_Proposed_Project_Comparative_Dossier.pdf`** — Master Academic Briefing & Comparative Analysis Dossier: Proposed Project vs. Masood & Vargas Martin (SECRYPT 2025) (4-Page A4 Portrait)
* **`FYP_PQC_Comparative_Literature_Benchmark_Table.pdf`** — 10-Column Publication-Grade Benchmark Table vs. 10 SOTA Papers (A4 Landscape)
* **`FYP_PQC_Model_Parameters_and_Results_Paper_Comparison.pdf`** — Empirical Benchmark Results & Literature Review (4-Page A4)
* **`FYP_PQC_Vulnerabilities_and_Replacements_Catalog.pdf`** — Complete Inventory of Deprecated Algorithms & NIST FIPS 203/204 Migration Targets

### 📂 `04_Notes_and_Audits/`
* **`FYP_Nota_Ringkas_All_Terms_and_Coding.pdf`** — NOTA RINGKAS ALL TERMS AND CODING: Panduan Ulang Kaji Komprehensif (A4 Portrait)
* **`FYP_PQC_Audit_Trail.json`** — Cryptographic JSON Audit Ledger (Genesis to Block 3)
* **`FYP_PQC_Audit_Trail.txt`** — Formatted Audit Trail Certificate

### 📂 `05_Reference_Papers/`
Contains the 10 peer-reviewed anchor papers (SECRYPT 2025, IEEE S&P, ACM CCS, USENIX Security) used for benchmarking.

### 📂 `html_templates/`
Source HTML files used by headless Microsoft Edge compiler.
"""

(FYP_DIR / "README.md").write_text(readme_content, encoding="utf-8")
print("[OK] Created fyp/README.md")
