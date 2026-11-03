import os
import shutil
import subprocess
from pathlib import Path
import pymupdf

WORKSPACE = Path(__file__).resolve().parent.parent.parent
FYP_DIR = WORKSPACE / "fyp" / "02_Presentation_and_Pitch"
DOWNLOADS_DIR = Path.home() / "Downloads" / "fyp"
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Tasks and week allocations (1-14)
# Types: 'task' (Royal Cobalt Blue), 'milestone' (Vibrant Golden Amber)
GANTT_DATA = [
    {
        "name": "Title and synopsis",
        "weeks": {1: "task", 2: "task"}
    },
    {
        "name": "Proposal writing",
        "weeks": {3: "task"}
    },
    {
        "name": "Literature review",
        "weeks": {4: "task", 5: "task", 6: "task"}
    },
    {
        "name": "Progress presentation",
        "weeks": {6: "milestone"}
    },
    {
        "name": "Lab setup (VMs, networks)",
        "weeks": {7: "task", 8: "task", 9: "task"}
    },
    {
        "name": "Proposal correction",
        "weeks": {8: "task"}
    },
    {
        "name": "Methodology",
        "weeks": {9: "task", 10: "task"}
    },
    {
        "name": "Proof of concept",
        "weeks": {10: "task", 11: "task"}
    },
    {
        "name": "Report writing",
        "weeks": {12: "task", 13: "task"}
    },
    {
        "name": "Final presentation",
        "weeks": {13: "milestone"}
    },
    {
        "name": "Report submission",
        "weeks": {14: "milestone"}
    }
]

def build_table_rows_html():
    rows_html = []
    for item in GANTT_DATA:
        cells = [f'<td class="td-task">{item["name"]}</td>']
        for w in range(1, 15):
            cell_type = item["weeks"].get(w)
            if cell_type == "milestone":
                cells.append('<td class="bar-milestone"></td>')
            elif cell_type == "task":
                cells.append('<td class="bar-task"></td>')
            else:
                cells.append('<td></td>')
        rows_html.append(f'      <tr>\n        {"".join(cells)}\n      </tr>')
    return "\n".join(rows_html)

# 1. Full 16:9 Slide HTML (Sleek Executive DevSecOps Navy & Quantum Gold Theme)
SLIDE_HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>FYP 1 Project Timeline &amp; Gantt Chart</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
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
    width: 1440pt;
    height: 810pt;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    background: #ffffff;
    padding: 24pt 36pt 20pt 36pt;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* Executive Dark Navy & Royal Accent Header Box (No generic orange) */
  .header-box {{
    background: linear-gradient(135deg, #091e3a 0%, #10335e 100%);
    border: 2px solid #2563eb;
    border-radius: 6pt;
    text-align: center;
    padding: 9pt 16pt;
    color: #ffffff;
    margin-bottom: 10pt;
    box-shadow: 0 4px 16px rgba(9, 30, 58, 0.12);
  }}

  .header-box h1 {{
    font-size: 19pt;
    font-weight: 900;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #ffffff;
    line-height: 1.15;
  }}

  .header-box .meta-sub {{
    font-size: 12.5pt;
    font-weight: 800;
    line-height: 1.2;
    margin-top: 3pt;
    color: #60a5fa;
    letter-spacing: 0.04em;
  }}

  .header-box .project-sub {{
    font-size: 10.8pt;
    font-weight: 600;
    line-height: 1.25;
    margin-top: 3.5pt;
    color: #e2e8f0;
  }}

  .header-box .project-sub strong {{
    color: #ffffff;
  }}

  /* Gantt Chart Container */
  .gantt-wrapper {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    margin-bottom: 6pt;
  }}

  table.gantt-table {{
    width: 100%;
    border-collapse: collapse;
    border: 2px solid #091e3a;
    table-layout: fixed;
    background: #ffffff;
    border-radius: 4pt;
    overflow: hidden;
  }}

  th {{
    background: #091e3a; /* Deep Cyber Navy */
    color: #ffffff;
    padding: 8.5pt 3pt;
    font-size: 13pt;
    font-weight: 800;
    text-align: center;
    border-right: 1px solid rgba(255, 255, 255, 0.22);
    letter-spacing: 0.02em;
  }}

  th:last-child {{
    border-right: none;
  }}

  th.th-task {{
    width: 25.5%;
    text-align: left;
    padding-left: 18pt;
  }}

  th.th-week {{
    width: 5.32%;
    font-size: 13.5pt;
  }}

  td {{
    border: 1.2px solid #e2e8f0;
    height: 40pt;
    padding: 0;
    vertical-align: middle;
  }}

  td.td-task {{
    padding-left: 18pt;
    padding-right: 10pt;
    font-size: 13.5pt;
    font-weight: 700;
    color: #0f172a;
    background: #ffffff;
    border-right: 1.8px solid #cbd5e1;
    white-space: nowrap;
  }}

  /* Custom Distinctive Colors: Royal Blue Tasks & Sunset Amber Milestones */
  td.bar-task {{
    background: #2563eb; /* Tech Royal Cobalt Blue */
    border-right: 1px solid rgba(255, 255, 255, 0.35);
  }}

  td.bar-milestone {{
    background: #ea580c; /* High-Visibility Sunset Amber / Mandarin */
    box-shadow: inset 0 0 8px rgba(0, 0, 0, 0.12);
  }}

  /* Footer Legend */
  .gantt-legend {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 8pt;
    font-size: 11pt;
    color: #334155;
    border-top: 1.2px solid #e2e8f0;
  }}

  .legend-items {{
    display: flex;
    gap: 24pt;
    align-items: center;
  }}

  .legend-item {{
    display: flex;
    align-items: center;
    gap: 7pt;
    font-weight: 700;
  }}

  .swatch {{
    width: 24pt;
    height: 14pt;
    border-radius: 3pt;
    display: inline-block;
  }}

  .swatch-task {{
    background: #2563eb;
  }}

  .swatch-milestone {{
    background: #ea580c;
  }}

  .current-indicator {{
    background: #fef3c7;
    border: 1.5px solid #f59e0b;
    color: #92400e;
    padding: 3.5pt 12pt;
    border-radius: 4pt;
    font-weight: 800;
    font-size: 10.5pt;
    display: flex;
    align-items: center;
    gap: 6pt;
  }}
</style>
</head>
<body>

  <!-- Executive Header Box -->
  <div class="header-box">
    <h1>TIMELINE &amp; GANTT CHART</h1>
    <div class="meta-sub">CSF35304 &bull; FINAL YEAR PROJECT 1 &bull; SEM 1 2026/2027 &bull; SMTMIM 3/5</div>
    <div class="project-sub">
      <strong>Project:</strong> Quantum-Safe Secure Code Reviewer for Agentic DevSecOps &bull; 
      <strong>Candidate:</strong> Luqmanul Hakim Bin Hanafi (083731) &bull; 
      <strong>Supervisor:</strong> Dr. Nazirah Abd Hamid
    </div>
  </div>

  <!-- 14-Week Custom Gantt Table -->
  <div class="gantt-wrapper">
    <table class="gantt-table">
      <thead>
        <tr>
          <th class="th-task">Task / Week</th>
          <th class="th-week">1</th>
          <th class="th-week">2</th>
          <th class="th-week">3</th>
          <th class="th-week">4</th>
          <th class="th-week">5</th>
          <th class="th-week">6</th>
          <th class="th-week">7</th>
          <th class="th-week">8</th>
          <th class="th-week">9</th>
          <th class="th-week">10</th>
          <th class="th-week">11</th>
          <th class="th-week">12</th>
          <th class="th-week">13</th>
          <th class="th-week">14</th>
        </tr>
      </thead>
      <tbody>
{build_table_rows_html()}
      </tbody>
    </table>
  </div>

  <!-- Legend & Milestone Indicator -->
  <div class="gantt-legend">
    <div class="legend-items">
      <div class="legend-item">
        <span class="swatch swatch-task"></span>
        <span>Project Task Duration (Royal Blue)</span>
      </div>
      <div class="legend-item">
        <span class="swatch swatch-milestone"></span>
        <span>Faculty Milestone / Presentation / Submission (Sunset Amber)</span>
      </div>
    </div>
    <div class="current-indicator">
      <span>📍 CURRENT MILESTONE: Week 6 (Proposal Progress Presentation — 28 Oct 2026)</span>
    </div>
  </div>

</body>
</html>
"""

# 2. Standalone Table HTML (Exact 1:1 image replica with custom colors)
STANDALONE_HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>FYP 1 Gantt Chart Table Only</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet">
<style>
  @page {{
    size: 1200px 420px;
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  body {{
    width: 1200px;
    height: 420px;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  table.gantt-table {{
    width: 100%;
    border-collapse: collapse;
    border: 2px solid #091e3a;
    table-layout: fixed;
    background: #ffffff;
  }}

  th {{
    background: #091e3a; /* Deep Cyber Navy */
    color: #ffffff;
    padding: 9px 3px;
    font-size: 13.5px;
    font-weight: 800;
    text-align: center;
    border-right: 1px solid rgba(255, 255, 255, 0.22);
  }}

  th:last-child {{
    border-right: none;
  }}

  th.th-task {{
    width: 25.5%;
    text-align: left;
    padding-left: 16px;
  }}

  th.th-week {{
    width: 5.32%;
    font-size: 13.5px;
  }}

  td {{
    border: 1px solid #e2e8f0;
    height: 31px;
    padding: 0;
    vertical-align: middle;
  }}

  td.td-task {{
    padding-left: 16px;
    padding-right: 8px;
    font-size: 13px;
    font-weight: 700;
    color: #0f172a;
    background: #ffffff;
    border-right: 1.5px solid #cbd5e1;
    white-space: nowrap;
  }}

  td.bar-task {{
    background: #2563eb; /* Royal Cobalt Blue */
    border-right: 1px solid rgba(255, 255, 255, 0.35);
  }}

  td.bar-milestone {{
    background: #ea580c; /* Sunset Amber */
  }}
</style>
</head>
<body>

  <table class="gantt-table">
    <thead>
      <tr>
        <th class="th-task">Task / Week</th>
        <th class="th-week">1</th>
        <th class="th-week">2</th>
        <th class="th-week">3</th>
        <th class="th-week">4</th>
        <th class="th-week">5</th>
        <th class="th-week">6</th>
        <th class="th-week">7</th>
        <th class="th-week">8</th>
        <th class="th-week">9</th>
        <th class="th-week">10</th>
        <th class="th-week">11</th>
        <th class="th-week">12</th>
        <th class="th-week">13</th>
        <th class="th-week">14</th>
      </tr>
    </thead>
    <tbody>
{build_table_rows_html()}
    </tbody>
  </table>

</body>
</html>
"""

def main():
    print("[1/5] Writing HTML files with custom colors...")
    slide_html_path = FYP_DIR / "canva_gantt_slide.html"
    standalone_html_path = FYP_DIR / "canva_gantt_table_standalone.html"
    
    slide_html_path.write_text(SLIDE_HTML_CONTENT, encoding="utf-8")
    standalone_html_path.write_text(STANDALONE_HTML_CONTENT, encoding="utf-8")
    print(f" -> Wrote {slide_html_path}")
    print(f" -> Wrote {standalone_html_path}")

    # Compile Slide PDF via Edge
    print("[2/5] Compiling PDFs via Microsoft Edge headless...")
    slide_pdf_path = FYP_DIR / "canva_gantt_slide.pdf"
    standalone_pdf_path = FYP_DIR / "canva_gantt_table_standalone.pdf"

    for html_p, pdf_p in [(slide_html_path, slide_pdf_path), (standalone_html_path, standalone_pdf_path)]:
        cmd = [
            EDGE_EXE,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_p}",
            str(html_p)
        ]
        subprocess.run(cmd, check=True)
        print(f" -> Generated {pdf_p} ({pdf_p.stat().st_size} bytes)")

    # Render High-Res PNGs via PyMuPDF
    print("[3/5] Exporting High-Res PNGs...")
    # Slide PNG (200 DPI ~4000x2250)
    slide_doc = pymupdf.open(slide_pdf_path)
    slide_pix = slide_doc[0].get_pixmap(dpi=200)
    slide_png_path = FYP_DIR / "canva_gantt_slide.png"
    slide_pix.save(slide_png_path)
    print(f" -> Exported {slide_png_path} ({slide_pix.width}x{slide_pix.height})")

    # Standalone table PNG (300 DPI ultra-sharp)
    standalone_doc = pymupdf.open(standalone_pdf_path)
    standalone_pix = standalone_doc[0].get_pixmap(dpi=300)
    standalone_png_path = FYP_DIR / "gantt_chart_table_only.png"
    standalone_pix.save(standalone_png_path)
    print(f" -> Exported {standalone_png_path} ({standalone_pix.width}x{standalone_pix.height})")

    # Copy to Downloads
    print("[4/5] Copying assets to Downloads folder...")
    for src in [slide_png_path, standalone_png_path, slide_pdf_path]:
        dest = DOWNLOADS_DIR / src.name
        shutil.copy2(src, dest)
        print(f" -> Copied {src.name} to {dest}")

    print("[5/5] Executing apply_canva_deck_updates.py to re-assemble presentation deck...")
    apply_script = FYP_DIR / "apply_canva_deck_updates.py"
    subprocess.run([".venv\\Scripts\\python.exe", str(apply_script)], check=True)

    print("\n[SUCCESS] Custom-colored Gantt chart assets generated, compiled, and deck updated successfully!")

if __name__ == "__main__":
    main()
