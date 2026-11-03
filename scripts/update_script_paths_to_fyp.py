# ============================================================
# scripts/update_script_paths_to_fyp.py
# Replaces all obsolete 'reports' references in python scripts
# with organized subdirectories under 'fyp/'
# ============================================================

import re
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent

# Mapping of script file to its target fyp subfolder and clean output filename
SCRIPT_TARGETS = {
    "generate_proposal_pdf.py": {
        "subfolder": "01_Proposals_and_Architecture",
        "output_pdf": "FYP_Proposal_Hackathon_Quantum_Safe_Reviewer.pdf",
        "html_file": "FYP_Proposal_Hackathon_Quantum_Safe_Reviewer.html"
    },
    "generate_framework_and_architecture_pdf.py": {
        "subfolder": "01_Proposals_and_Architecture",
        "output_pdf": "FYP_System_Framework_and_Architecture_Dossier.pdf",
        "html_file": "FYP_System_Framework_and_Architecture_Dossier.html"
    },
    "generate_proposal_defense_slides_pdf.py": {
        "subfolder": "02_Presentation_and_Pitch",
        "output_pdf": "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pdf",
        "html_file": "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.html"
    },
    "generate_proposal_defense_slides_pptx.py": {
        "subfolder": "02_Presentation_and_Pitch",
        "output_pdf": "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx",
    },
    "generate_lecturer_presentation_pdf.py": {
        "subfolder": "02_Presentation_and_Pitch",
        "output_pdf": "FYP_Presentation_Deck_PQC_System_Architecture_and_AST_DeepDive.pdf",
        "html_file": "FYP_Presentation_Deck_PQC_System_Architecture_and_AST_DeepDive.html"
    },
    "generate_presentation_script_companion_pdf.py": {
        "subfolder": "02_Presentation_and_Pitch",
        "output_pdf": "FYP_Presentation_Master_Script_and_Companion_Guide.pdf",
        "html_file": "FYP_Presentation_Master_Script_and_Companion_Guide.html"
    },
    "generate_pitch_deck_pdf.py": {
        "subfolder": "02_Presentation_and_Pitch",
        "output_pdf": "FYP_Pitch_Deck_and_Presentation_Script_Quantum_Safe_Reviewer.pdf",
        "html_file": "FYP_Pitch_Deck_and_Presentation_Script_Quantum_Safe_Reviewer.html"
    },
    "generate_poster_pdf.py": {
        "subfolder": "02_Presentation_and_Pitch",
        "output_pdf": "FYP_Digital_Poster_Quantum_Safe_Agent.pdf",
        "html_file": "FYP_Digital_Poster_Quantum_Safe_Agent.html",
        "output_img": "FYP_Digital_Poster_Quantum_Safe_Agent.jpg"
    },
    "generate_main_paper_comparison_dossier_pdf.py": {
        "subfolder": "03_Literature_and_Benchmarks",
        "output_pdf": "FYP_Main_Paper_vs_Proposed_Project_Comparative_Dossier.pdf",
        "html_file": "FYP_Main_Paper_vs_Proposed_Project_Comparative_Dossier.html"
    },
    "generate_papers_comparison_pdf.py": {
        "subfolder": "03_Literature_and_Benchmarks",
        "output_pdf": "FYP_PQC_Comparative_Literature_Benchmark_Table.pdf",
        "html_file": "FYP_PQC_Comparative_Literature_Benchmark_Table.html"
    },
    "generate_catalog_pdf.py": {
        "subfolder": "03_Literature_and_Benchmarks",
        "output_pdf": "FYP_PQC_Vulnerabilities_and_Replacements_Catalog.pdf",
        "html_file": "FYP_PQC_Vulnerabilities_and_Replacements_Catalog.html"
    },
    "generate_nota_ringkas_pdf.py": {
        "subfolder": "04_Notes_and_Audits",
        "output_pdf": "FYP_Nota_Ringkas_All_Terms_and_Coding.pdf",
        "html_file": "FYP_Nota_Ringkas_All_Terms_and_Coding.html"
    }
}

for script_name, target in SCRIPT_TARGETS.items():
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        continue

    content = script_path.read_text(encoding="utf-8")

    # Replace path definitions
    # 1. Update REPORTS_DIR and HTML_DIR
    subfolder = target["subfolder"]
    out_file = target["output_pdf"]
    
    # We replace pattern:
    # REPORTS_DIR = WORKSPACE / "reports"
    # ...
    # PDF_FILE = ...
    
    # Simple regex substitutions:
    content = content.replace('REPORTS_DIR = WORKSPACE / "reports"', f'FYP_DIR = WORKSPACE / "fyp"\nOUTPUT_DIR = FYP_DIR / "{subfolder}"\nOUTPUT_DIR.mkdir(parents=True, exist_ok=True)')
    content = content.replace('REPORTS_DIR.mkdir(parents=True, exist_ok=True)', '')
    content = content.replace('HTML_DIR = REPORTS_DIR / "html"', 'HTML_DIR = FYP_DIR / "html_templates"')
    content = content.replace('HTML_DIR    = REPORTS_DIR / "html"', 'HTML_DIR    = FYP_DIR / "html_templates"')
    
    # Replace PDF_FILE target
    if "output_pdf" in target:
        content = re.sub(r'PDF_FILE\s*=\s*(?:REPORTS_DIR|OUTPUT_DIR)\s*/\s*["\'][^"\']+["\']', f'PDF_FILE = OUTPUT_DIR / "{out_file}"', content)
    if "output_pdf" in target and out_file.endswith(".pptx"):
        content = re.sub(r'PPTX_FILE\s*=\s*(?:REPORTS_DIR|OUTPUT_DIR)\s*/\s*["\'][^"\']+["\']', f'PPTX_FILE = OUTPUT_DIR / "{out_file}"', content)
    if "output_img" in target:
        content = re.sub(r'POSTER_IMG\s*=\s*(?:REPORTS_DIR|OUTPUT_DIR)\s*/\s*["\'][^"\']+["\']', f'POSTER_IMG = OUTPUT_DIR / "{target["output_img"]}"', content)
    if "html_file" in target:
        content = re.sub(r'HTML_FILE\s*=\s*HTML_DIR\s*/\s*["\'][^"\']+["\']', f'HTML_FILE = HTML_DIR / "{target["html_file"]}"', content)

    # Ensure downloads target is fyp
    content = re.sub(r'Path\.home\(\)\s*/\s*["\']Downloads["\']\s*/\s*["\'][^"\']+["\']', f'Path.home() / "Downloads" / "fyp" / "{out_file}"', content)

    script_path.write_text(content, encoding="utf-8")
    print(f"[UPDATED] {script_name} -> fyp/{subfolder}/{out_file}")

# Update generate_all_reports.py
all_reports_path = SCRIPTS_DIR / "generate_all_reports.py"
if all_reports_path.exists():
    c = all_reports_path.read_text(encoding="utf-8")
    c = c.replace('REPORTS_DIR = WORKSPACE / "reports"', 'FYP_DIR = WORKSPACE / "fyp"')
    c = c.replace('REPORTS_DIR.mkdir(parents=True, exist_ok=True)', '')
    c = c.replace('HTML_DIR = REPORTS_DIR / "html"', 'HTML_DIR = FYP_DIR / "html_templates"')
    c = c.replace('REPORTS_DIR', 'FYP_DIR')
    c = c.replace('into reports/ and', 'into organized subfolders in fyp/ and')
    all_reports_path.write_text(c, encoding="utf-8")
    print("[UPDATED] generate_all_reports.py")

print("[COMPLETED] All script destinations successfully re-routed to fyp/")
