import json
import subprocess
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent.parent
FYP_DIR = WORKSPACE / "fyp" / "02_Presentation_and_Pitch"
JSON_FILE = FYP_DIR / "benchmark_papers_data.json"
HTML_OUTPUT = FYP_DIR / "canva_lit_review_slides.html"
PDF_OUTPUT = FYP_DIR / "canva_lit_review_slides.pdf"
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Load benchmark data
with open(JSON_FILE, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

papers_by_key = {}
for p in raw_data:
    topic_lower = p["topic"].lower()
    if "beyond rules" in topic_lower:
        papers_by_key["masood"] = p
    elif "large language model for vulnerability detection" in topic_lower:
        papers_by_key["zhou"] = p
    elif "autocoderover" in topic_lower:
        papers_by_key["zhang"] = p
    elif "migrating software systems" in topic_lower:
        papers_by_key["sedghpour"] = p
    elif "framework for migrating" in topic_lower:
        papers_by_key["hasan"] = p
    elif "examining zero-shot" in topic_lower:
        papers_by_key["pearce_2023"] = p
    elif "vulrepair" in topic_lower:
        papers_by_key["fu_vulrepair"] = p
    elif "linevul" in topic_lower:
        papers_by_key["fu_linevul"] = p
    elif "asleep at the keyboard" in topic_lower:
        papers_by_key["pearce_2022"] = p
    elif "why crypto-detectors fail" in topic_lower:
        papers_by_key["ami"] = p

# 10 Landmark Peer-Reviewed Papers Sorted LATEST FIRST (2025 to 2022)
all_10_papers = [
    {
        "no": "1",
        "year": "2025",
        "title_clean": "Beyond Rules: How Large Language Models Are Redefining Cryptographic Misuse Detection",
        "authors": "Masood, M. & Vargas Martin, C.",
        "venue": "SECRYPT 2025",
        "badge": "MAIN ANCHOR BASELINE",
        "data": papers_by_key["masood"]
    },
    {
        "no": "2",
        "year": "2025",
        "title_clean": "Large Language Model for Vulnerability Detection and Repair: Literature Review and Roadmap",
        "authors": "Zhou, X. et al.",
        "venue": "ACM CSUR 2025",
        "badge": "SOTA APR ROADMAP",
        "data": papers_by_key["zhou"]
    },
    {
        "no": "3",
        "year": "2024",
        "title_clean": "AutoCodeRover: Autonomous Program Improvement",
        "authors": "Zhang, Y., Ruan, H., Fan, L., Roychoudhury, A.",
        "venue": "ISSTA 2024",
        "badge": "MULTI-AGENT APR",
        "data": papers_by_key["zhang"]
    },
    {
        "no": "4",
        "year": "2024",
        "title_clean": "Migrating Software Systems Toward Post-Quantum Cryptography — A Systematic Literature Review",
        "authors": "Sedghpour, M.S. et al.",
        "venue": "ACM CSUR 2024",
        "badge": "PQC SLR BENCHMARK",
        "data": papers_by_key["sedghpour"]
    },
    {
        "no": "5",
        "year": "2024",
        "title_clean": "A Framework for Migrating to Post-Quantum Cryptography: Security Dependency Analysis",
        "authors": "Hasan, M., Scherer, M., et al.",
        "venue": "IEEE Access 2024",
        "badge": "PQC DEPENDENCY",
        "data": papers_by_key["hasan"]
    },
    {
        "no": "6",
        "year": "2023",
        "title_clean": "Examining Zero-Shot Vulnerability Repair with Large Language Models",
        "authors": "Pearce, H., Tan, B., et al.",
        "venue": "IEEE S&P 2023",
        "badge": "ZERO-SHOT APR",
        "data": papers_by_key["pearce_2023"]
    },
    {
        "no": "7",
        "year": "2022",
        "title_clean": "VulRepair: A T5-Based Automated Software Vulnerability Repair",
        "authors": "Fu, M., Tantithamthavorn, C., Le, T., et al.",
        "venue": "ESEC/FSE 2022",
        "badge": "TRANSFORMER APR",
        "data": papers_by_key["fu_vulrepair"]
    },
    {
        "no": "8",
        "year": "2022",
        "title_clean": "LineVul: A Transformer-based Line-Level Vulnerability Prediction",
        "authors": "Fu, M. & Tantithamthavorn, C.",
        "venue": "MSR 2022",
        "badge": "LINE-LEVEL PREDICTION",
        "data": papers_by_key["fu_linevul"]
    },
    {
        "no": "9",
        "year": "2022",
        "title_clean": "Asleep at the Keyboard? Assessing the Security of GitHub Copilot's Code Contributions",
        "authors": "Pearce, H., Ahmad, B., Tan, B., et al.",
        "venue": "IEEE S&P 2022",
        "badge": "COPILOT INSECURITY",
        "data": papers_by_key["pearce_2022"]
    },
    {
        "no": "10",
        "year": "2022",
        "title_clean": "Why Crypto-detectors Fail: A Systematic Evaluation of Cryptographic Misuse Detection Techniques",
        "authors": "Ami, A.S., Cooper, N., Kafle, K., et al.",
        "venue": "IEEE S&P 2022",
        "badge": "STATIC SCANNER FLAWS",
        "data": papers_by_key["ami"]
    }
]

# 3 Slides: Part 1/3 (3 papers), Part 2/3 (3 papers), Part 3/3 (4 papers)
slides_config = [
    {
        "part": "1/3",
        "title": "LITERATURE REVIEW (PAPERS 1, 2 & 3 — 2025–2024)",
        "subtitle": "SYSTEMATIC BENCHMARK ANALYSIS — FRONTIER LLM ANCHOR, APR ROADMAP & MULTI-AGENT REPAIR",
        "rows": all_10_papers[0:3]
    },
    {
        "part": "2/3",
        "title": "LITERATURE REVIEW (PAPERS 4, 5 & 6 — 2024–2023)",
        "subtitle": "SYSTEMATIC BENCHMARK ANALYSIS — PQC MIGRATION ROADMAP, DEPENDENCY MAPPING & ZERO-SHOT APR",
        "rows": all_10_papers[3:6]
    },
    {
        "part": "3/3",
        "title": "LITERATURE REVIEW (PAPERS 7, 8, 9 & 10 — 2022)",
        "subtitle": "SYSTEMATIC BENCHMARK ANALYSIS — TRANSFORMER REPAIR, LINE PREDICTION, COPILOT & DETECTOR FLAWS",
        "rows": all_10_papers[6:10]
    }
]

html_slides = []

for s in slides_config:
    table_rows = []
    num_rows = len(s["rows"])
    is_3rows = (num_rows == 3)
    slide_class = "slide-3rows" if is_3rows else "slide-4rows"

    for r in s["rows"]:
        d = r["data"]
        badge_html = ""
        if r.get("badge"):
            badge_bg = "#1e3a8a" if "MAIN" in r["badge"] else "#0284c7"
            badge_html = f'<div class="topic-badge" style="display: inline-block; margin-top: 3px; background: {badge_bg}; color: #ffffff; font-weight: bold; text-transform: uppercase;">{r["badge"]}</div>'
        
        row_bg = "#f0fdf4" if r.get("no") == "1" else "#ffffff"

        # Topic HTML
        topic_html = f"""
        <div class="topic-title">{r["title_clean"]}</div>
        <div class="topic-authors">{r["authors"]}</div>
        <div class="topic-venue">{r["venue"]}</div>
        {badge_html}
        """

        # Clean Future Work & Research Gaps (NO "Resolved by Our System" box)
        future_col_html = d.get("future", "").strip()

        table_rows.append(f"""
        <tr style="background: {row_bg};">
            <td style="text-align: center; vertical-align: middle;">
                <div class="num-badge">{r["no"]}</div>
                <div class="yr-badge">{r["year"]}</div>
            </td>
            <td>{topic_html}</td>
            <td>{d.get("problem", "")}</td>
            <td>{d.get("algo", "")}</td>
            <td>{d.get("dataset", "")}</td>
            <td>{d.get("tools", "")}</td>
            <td>{d.get("metrics", "")}</td>
            <td>{d.get("results", "")}</td>
            <td>{future_col_html}</td>
        </tr>
        """)

    slide_html = f"""
    <div class="slide {slide_class}">
        <!-- Top Badge matching Canva Pill Badge -->
        <div class="badge">LITERATURE REVIEW (PART {s["part"]})</div>

        <!-- Header -->
        <div class="header">
            <div class="slide-title">{s["title"]}</div>
            <div class="slide-subtitle">{s["subtitle"]}</div>
            <div class="divider"></div>
        </div>

        <!-- Master 9-Column Table -->
        <div class="table-container">
            <table>
                <thead>
                    <tr>
                        <th style="width: 4.8%;">No &amp; Year</th>
                        <th style="width: 14.0%;">Paper, Authors &amp; Venue</th>
                        <th style="width: 14.5%;">Problem &amp; Objectives</th>
                        <th style="width: 13.5%;">Algorithm &amp; Methodology</th>
                        <th style="width: 10.0%;">Datasets</th>
                        <th style="width: 8.2%;">Tools</th>
                        <th style="width: 10.0%;">Performance Metrics</th>
                        <th style="width: 12.5%;">Empirical Results</th>
                        <th style="width: 12.5%;">Future Work &amp; Research Gaps</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(table_rows)}
                </tbody>
            </table>
        </div>
    </div>
    """
    html_slides.append(slide_html)

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Canva Literature Review Slides</title>
<style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400;1,600&display=swap');

    @page {{
        size: 1440pt 810pt;
        margin: 0;
    }}

    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
    }}

    body {{
        font-family: 'Montserrat', sans-serif;
        background: #0f172a;
        margin: 0;
        padding: 0;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
    }}

    .slide {{
        width: 1440pt;
        height: 810pt;
        background: #ffffff;
        position: relative;
        overflow: hidden;
        page-break-after: always;
        padding: 15pt 24pt 15pt 24pt;
        display: flex;
        flex-direction: column;
    }}

    /* Pill Badge matching Canva template */
    .badge {{
        display: inline-block;
        padding: 2.5px 10px;
        background: #e2e8f0;
        color: #0f172a;
        font-size: 8.0pt;
        font-weight: 700;
        letter-spacing: 1.0px;
        border-radius: 20px;
        text-transform: uppercase;
        margin-bottom: 3pt;
        width: fit-content;
    }}

    .header {{
        margin-bottom: 3pt;
    }}

    .slide-title {{
        font-size: 18.5pt;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: -0.5px;
        line-height: 1.12;
    }}

    .slide-subtitle {{
        font-size: 8.8pt;
        font-weight: 600;
        color: #475569;
        margin-top: 1.5pt;
        letter-spacing: 0.2px;
    }}

    .divider {{
        width: 100%;
        height: 1.5px;
        background: #cbd5e1;
        margin-top: 3pt;
    }}

    /* Table Container & Sizing - Maximizes space with safe margins */
    .table-container {{
        height: 692pt;
        display: flex;
        flex-direction: column;
        margin-top: 4pt;
    }}

    table {{
        width: 100%;
        height: 692pt;
        border-collapse: separate;
        border-spacing: 0;
        border: 1.5px solid #cbd5e1;
        border-radius: 6px;
        overflow: hidden;
        table-layout: fixed;
    }}

    thead {{
        background: #0f172a;
    }}

    thead tr {{
        background: #0f172a;
    }}

    th {{
        color: #ffffff;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        text-align: left;
        border-right: 1px solid #334155;
        vertical-align: middle;
    }}

    th:last-child {{
        border-right: none;
    }}

    tbody {{
        height: 100%;
    }}

    td {{
        color: #334155;
        border-top: 1px solid #e2e8f0;
        border-right: 1px solid #e2e8f0;
        vertical-align: top;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }}

    td:last-child {{
        border-right: none;
    }}

    td strong {{
        color: #0f172a;
        font-weight: 700;
    }}

    /* 3-Row Slides Styling (Calibrated: fills slide with zero clipping) */
    .slide-3rows thead tr {{
        height: 32pt;
    }}
    .slide-3rows th {{
        font-size: 9.0pt;
        padding: 6pt 8pt;
        font-weight: 800;
    }}
    .slide-3rows tbody tr {{
        height: 215pt !important;
    }}
    .slide-3rows td {{
        font-size: 8.7pt !important;
        line-height: 1.38 !important;
        padding: 7pt 7.5pt !important;
    }}
    .slide-3rows .num-badge {{
        font-size: 28pt !important;
        font-weight: 900 !important;
        color: #1e3a8a;
    }}
    .slide-3rows .yr-badge {{
        font-size: 11.0pt !important;
        font-weight: 700 !important;
        color: #64748b;
        margin-top: 3px;
    }}
    .slide-3rows .topic-title {{
        font-weight: 800;
        color: #0f172a;
        font-size: 9.8pt !important;
        line-height: 1.25 !important;
        margin-bottom: 4px;
    }}
    .slide-3rows .topic-authors {{
        color: #2563eb;
        font-size: 8.8pt !important;
        font-weight: 600;
        margin-bottom: 3px;
    }}
    .slide-3rows .topic-venue {{
        color: #64748b;
        font-size: 8.2pt !important;
        font-style: italic;
        margin-bottom: 4px;
    }}
    .slide-3rows .topic-badge {{
        font-size: 7.5pt !important;
        padding: 2.5px 7px !important;
        border-radius: 3px;
    }}
    .slide-3rows td p {{
        margin-bottom: 5px !important;
    }}
    .slide-3rows td p:last-child {{
        margin-bottom: 0;
    }}
    .slide-3rows td ul {{
        margin-left: 14px;
        margin-bottom: 4px;
    }}
    .slide-3rows td li {{
        margin-bottom: 3px;
    }}

    /* 4-Row Slide Styling (Calibrated for 4 papers: fills height with comfortable margin) */
    .slide-4rows thead tr {{
        height: 30pt;
    }}
    .slide-4rows th {{
        font-size: 8.4pt;
        padding: 5pt 7pt;
        font-weight: 800;
    }}
    .slide-4rows tbody tr {{
        height: 162pt !important;
    }}
    .slide-4rows td {{
        font-size: 7.8pt !important;
        line-height: 1.30 !important;
        padding: 5.5pt 6.5pt !important;
    }}
    .slide-4rows .num-badge {{
        font-size: 22pt !important;
        font-weight: 900 !important;
        color: #1e3a8a;
    }}
    .slide-4rows .yr-badge {{
        font-size: 9.5pt !important;
        font-weight: 700 !important;
        color: #64748b;
        margin-top: 2px;
    }}
    .slide-4rows .topic-title {{
        font-weight: 800;
        color: #0f172a;
        font-size: 8.5pt !important;
        line-height: 1.20 !important;
        margin-bottom: 3px;
    }}
    .slide-4rows .topic-authors {{
        color: #2563eb;
        font-size: 7.8pt !important;
        font-weight: 600;
        margin-bottom: 2px;
    }}
    .slide-4rows .topic-venue {{
        color: #64748b;
        font-size: 7.2pt !important;
        font-style: italic;
        margin-bottom: 3px;
    }}
    .slide-4rows .topic-badge {{
        font-size: 6.8pt !important;
        padding: 2px 6px !important;
        border-radius: 3px;
    }}
    .slide-4rows td p {{
        margin-bottom: 3.5px !important;
    }}
    .slide-4rows td p:last-child {{
        margin-bottom: 0;
    }}
    .slide-4rows td ul {{
        margin-left: 12px;
        margin-bottom: 3px;
    }}
    .slide-4rows td li {{
        margin-bottom: 2px;
    }}
</style>
</head>
<body>
{"".join(html_slides)}
</body>
</html>
"""

with open(HTML_OUTPUT, "w", encoding="utf-8") as f:
    f.write(full_html)

print(f"[SUCCESS] Wrote HTML slides to: {HTML_OUTPUT}")

# Compile HTML to PDF via headless Edge
cmd = [
    EDGE_EXE,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={PDF_OUTPUT}",
    str(HTML_OUTPUT)
]

print("[RUNNING] Compiling PDF via Edge...")
subprocess.run(cmd, check=True)
print(f"[SUCCESS] PDF Generated at: {PDF_OUTPUT} ({PDF_OUTPUT.stat().st_size} bytes)")
