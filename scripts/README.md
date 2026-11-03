# Automation & Report Generation Scripts
**Project:** *Post-Quantum Cryptography-Based Secure Code Review Tool*

This directory houses the automated compilers for all project deliverables. Each script uses headless Microsoft Edge to render pixel-perfect vector PDFs directly into organized subdirectories under [`fyp/`](../fyp) and automatically synchronizes a copy to the user's `Downloads/fyp/` directory.

---

## ⚡ Active Generator Scripts

| Script | Command | Output Destination (`fyp/`) |
| :--- | :--- | :--- |
| **`generate_all_reports.py`** | `python scripts/generate_all_reports.py` | **1-Click Master Builder:** Compiles all deliverables serially into their categorized `fyp/` subfolders. |
| **`generate_proposal_pdf.py`** | `python scripts/generate_proposal_pdf.py` | `fyp/01_Proposals_and_Architecture/FYP_Proposal_Hackathon_Quantum_Safe_Reviewer.pdf`<br/>*(Official Proposal & Technical Summary — 2-Page A4)* |
| **`generate_framework_and_architecture_pdf.py`** | `python scripts/generate_framework_and_architecture_pdf.py` | `fyp/01_Proposals_and_Architecture/FYP_System_Framework_and_Architecture_Dossier.pdf`<br/>*(System Framework & Multi-Agent Architecture Technical Dossier — 2-Page A4)* |
| **`generate_proposal_defense_slides_pdf.py`** | `python scripts/generate_proposal_defense_slides_pdf.py` | `fyp/02_Presentation_and_Pitch/FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf`<br/>*(15-Slide Master Proposal Defense Slide Deck — UniSZA Layout)* |
| **`generate_proposal_defense_slides_pptx.py`** | `python scripts/generate_proposal_defense_slides_pptx.py` | `fyp/02_Presentation_and_Pitch/FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx`<br/>*(15-Slide Master Proposal Defense Deck — PowerPoint Edition)* |
| **`generate_lecturer_presentation_pdf.py`** | `python scripts/generate_lecturer_presentation_pdf.py` | `fyp/02_Presentation_and_Pitch/FYP_Presentation_Deck_PQC_System_Architecture_and_AST_DeepDive.pdf`<br/>*(Master Academic Presentation Slide Deck: Compiler AST & PQC Architecture — 9-Slide Landscape)* |
| **`generate_presentation_script_companion_pdf.py`** | `python scripts/generate_presentation_script_companion_pdf.py` | `fyp/02_Presentation_and_Pitch/FYP_Presentation_Master_Script_and_Companion_Guide.pdf`<br/>*(Master Spoken Script, Compiler Deep-Dive & Academic Defence Guide — A4 Portrait)* |
| **`generate_pitch_deck_pdf.py`** | `python scripts/generate_pitch_deck_pdf.py` | `fyp/02_Presentation_and_Pitch/FYP_Pitch_Deck_and_Presentation_Script_Quantum_Safe_Reviewer.pdf`<br/>*(Executive Pitch Deck — 6-Slide Widescreen A4 Landscape)* |
| **`generate_poster_pdf.py`** | `python scripts/generate_poster_pdf.py` | `fyp/02_Presentation_and_Pitch/FYP_Digital_Poster_Quantum_Safe_Agent.pdf`<br/>*(High-Impact Digital Showcase Poster — PDF & JPG)* |
| **`generate_main_paper_comparison_dossier_pdf.py`** | `python scripts/generate_main_paper_comparison_dossier_pdf.py` | `fyp/03_Literature_and_Benchmarks/FYP_Main_Paper_vs_Proposed_Project_Comparative_Dossier.pdf`<br/>*(Main Paper Comparative Dossier vs SECRYPT 2025 — 4-Page A4 Portrait Master Academic Dossier for Dr)* |
| **`generate_papers_comparison_pdf.py`** | `python scripts/generate_papers_comparison_pdf.py` | `fyp/03_Literature_and_Benchmarks/FYP_PQC_Comparative_Literature_Benchmark_Table.pdf`<br/>*(10-Column Publication-Grade Benchmark Table vs 10 SOTA Papers — A4 Landscape)* |
| **`generate_catalog_pdf.py`** | `python scripts/generate_catalog_pdf.py` | `fyp/03_Literature_and_Benchmarks/FYP_PQC_Vulnerabilities_and_Replacements_Catalog.pdf`<br/>*(Complete Inventory of Deprecated Algorithms & NIST FIPS 203/204 Targets)* |
| **`generate_nota_ringkas_pdf.py`** | `python scripts/generate_nota_ringkas_pdf.py` | `fyp/04_Notes_and_Audits/FYP_Nota_Ringkas_All_Terms_and_Coding.pdf`<br/>*(NOTA RINGKAS ALL TERMS AND CODING — A4 Portrait Master Study Companion)* |
