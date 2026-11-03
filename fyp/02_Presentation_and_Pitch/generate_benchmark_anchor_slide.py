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

HTML_PATH = FYP_DIR / "canva_benchmark_anchor_slide.html"
PDF_PATH = FYP_DIR / "canva_benchmark_anchor_slide.pdf"
PNG_PATH = FYP_DIR / "canva_benchmark_anchor_slide.png"

SLIDE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Main Benchmark Anchor - Masood &amp; Vargas Martin (SECRYPT 2025)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
  @page {
    size: 1440pt 810pt;
    margin: 0;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }

  body {
    width: 1440pt;
    height: 810pt;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    background: #f8fafc;
    padding: 24pt 36pt 20pt 36pt;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
    color: #0f172a;
  }

  /* Slide Header */
  .header-group {
    margin-bottom: 2pt;
  }

  .badge-category {
    display: inline-block;
    padding: 3.5pt 12pt;
    background: #e0f2fe;
    color: #0369a1;
    border-radius: 20pt;
    font-size: 8.4pt;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 4pt;
  }

  .slide-title {
    font-size: 24pt;
    font-weight: 900;
    color: #0f172a;
    letter-spacing: -0.02em;
    line-height: 1.15;
  }

  .slide-subtitle {
    font-size: 10.5pt;
    font-weight: 600;
    color: #475569;
    margin-top: 3pt;
  }

  .meta-strip {
    margin-top: 7pt;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8pt;
    padding: 6.5pt 16pt;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }

  .meta-strip-text {
    font-size: 9.0pt;
    color: #334155;
  }

  .meta-strip-text strong {
    color: #0f172a;
    font-weight: 700;
  }

  .meta-strip-badge {
    background: #0f172a;
    color: #ffffff;
    font-size: 8.0pt;
    font-weight: 800;
    letter-spacing: 0.06em;
    padding: 3.5pt 11pt;
    border-radius: 4pt;
    text-transform: uppercase;
  }

  /* 3 Main Pillar Cards */
  .pillar-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20pt;
    flex: 1;
    margin-top: 12pt;
    margin-bottom: 12pt;
  }

  .pillar-card {
    background: #ffffff;
    border: 1.5px solid #e2e8f0;
    border-radius: 14pt;
    padding: 20pt 20pt 18pt 20pt;
    box-shadow: 0 4pt 16pt rgba(15, 23, 42, 0.04);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .card-header-area {
    margin-bottom: 12pt;
  }

  .pillar-badge {
    display: inline-block;
    padding: 3.5pt 10pt;
    border-radius: 5pt;
    font-size: 7.8pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    width: fit-content;
    margin-bottom: 6pt;
  }

  .pillar-title {
    font-size: 16.5pt;
    font-weight: 900;
    color: #0f172a;
    letter-spacing: -0.01em;
    line-height: 1.2;
  }

  /* Stat Hero Box */
  .stat-hero {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 10pt;
    padding: 12pt 16pt 10pt 16pt;
    margin-bottom: 14pt;
    display: flex;
    flex-direction: column;
  }

  .stat-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .stat-col {
    display: flex;
    flex-direction: column;
  }

  .stat-tag {
    font-size: 7.2pt;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 3pt;
  }

  .stat-val-base {
    font-size: 27pt;
    font-weight: 900;
    color: #ef4444;
    line-height: 1;
    letter-spacing: -0.02em;
  }

  .stat-val-target {
    font-size: 27pt;
    font-weight: 900;
    color: #10b981;
    line-height: 1;
    letter-spacing: -0.02em;
    text-align: right;
  }

  .stat-arrow {
    font-size: 22pt;
    font-weight: 900;
    color: #94a3b8;
  }

  .stat-sublabel {
    font-size: 8.0pt;
    font-weight: 600;
    color: #64748b;
    margin-top: 7pt;
    text-align: center;
    border-top: 1px dashed #e2e8f0;
    padding-top: 5pt;
  }

  /* Calm Problem & Solution Blocks - Flex filled for perfect balance */
  .card-body-blocks {
    display: flex;
    flex-direction: column;
    gap: 12pt;
    flex: 1;
    margin-bottom: 14pt;
  }

  .block-problem {
    background: #fff5f5;
    border-left: 4.5px solid #ef4444;
    border-radius: 8pt;
    padding: 14pt 16pt;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .block-problem-tag {
    font-size: 8.0pt;
    font-weight: 800;
    color: #dc2626;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6pt;
  }

  .block-problem-text {
    font-size: 9.4pt;
    color: #334155;
    line-height: 1.55;
  }

  .block-solution {
    background: #f0fdf4;
    border-left: 4.5px solid #10b981;
    border-radius: 8pt;
    padding: 14pt 16pt;
    flex: 1.2;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .block-solution-tag {
    font-size: 8.0pt;
    font-weight: 800;
    color: #059669;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6pt;
  }

  .block-solution-text {
    font-size: 9.4pt;
    color: #334155;
    line-height: 1.55;
  }

  .block-solution-text strong {
    color: #065f46;
    font-weight: 800;
  }

  /* Mechanism items inside card */
  .mechanism-list {
    margin-top: 7pt;
    padding-left: 15pt;
    font-size: 9.0pt;
    color: #475569;
    line-height: 1.5;
  }

  .mechanism-list li {
    margin-bottom: 3.5pt;
  }

  .mechanism-list li strong {
    color: #0f172a;
  }

  /* Card Target Pill */
  .pillar-footer-pill {
    background: #f1f5f9;
    color: #1e293b;
    font-size: 8.6pt;
    font-weight: 700;
    padding: 8pt 14pt;
    border-radius: 7pt;
    text-align: center;
    border: 1px solid #e2e8f0;
  }

  /* Bottom Strategic Bar */
  .bottom-summary-bar {
    background: #0f172a;
    border-radius: 9pt;
    padding: 10pt 20pt;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #ffffff;
    box-shadow: 0 4pt 12pt rgba(15, 23, 42, 0.1);
  }

  .summary-left {
    display: flex;
    align-items: center;
    gap: 14pt;
  }

  .summary-badge {
    background: #0284c7;
    color: #ffffff;
    font-size: 7.8pt;
    font-weight: 800;
    letter-spacing: 0.08em;
    padding: 4pt 10pt;
    border-radius: 4pt;
    text-transform: uppercase;
  }

  .summary-text {
    font-size: 9.4pt;
    font-weight: 500;
    color: #e2e8f0;
  }

  .summary-text strong {
    color: #38bdf8;
    font-weight: 700;
  }

  .summary-right {
    font-size: 8.4pt;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #94a3b8;
    text-transform: uppercase;
  }

  code {
    font-family: Consolas, Monaco, monospace;
    font-size: 8.6pt;
    background: #fee2e2;
    color: #991b1b;
    padding: 1.5pt 4.5pt;
    border-radius: 3pt;
  }
</style>
</head>
<body>

  <!-- Header -->
  <div class="header-group">
    <div class="badge-category">PRIMARY BENCHMARK ANCHOR &bull; SECRYPT 2025</div>
    <div class="slide-title">Main Benchmark Anchor: Masood &amp; Vargas Martin (SECRYPT 2025)</div>
    <div class="slide-subtitle">Resolving 3 Core State-of-the-Art (SOTA) Gaps via Hybrid Architecture: AST Parser + LangGraph + NIST Standards</div>
    
    <div class="meta-strip">
      <div class="meta-strip-text">
        <strong>Paper:</strong> Beyond Rules: How Large Language Models Are Redefining Cryptographic Misuse Detection &bull; 
        <strong>Authors:</strong> Z. Masood &amp; C. Vargas Martin (SECRYPT 2025) &bull; 
        <strong>Models Evaluated:</strong> GPT-4o-mini, Claude 3.5 Haiku, Llama 3, Gemini 1.5 Flash
      </div>
      <div class="meta-strip-badge">SECRYPT 2025 BASELINE &rarr; OUR TARGETS</div>
    </div>
  </div>

  <!-- 3 Main Pillar Cards -->
  <div class="pillar-grid">
    
    <!-- Pillar 1: False Alarm -->
    <div class="pillar-card" style="border-top: 5px solid #ef4444;">
      <div class="card-header-area">
        <span class="pillar-badge" style="background: #fee2e2; color: #dc2626;">GAP 1 &bull; NOISE &amp; ALERT FATIGUE</span>
        <div class="pillar-title">Eliminating False Alarms (FPR)</div>
      </div>

      <!-- Stat Hero -->
      <div class="stat-hero">
        <div class="stat-row">
          <div class="stat-col">
            <span class="stat-tag" style="color: #dc2626;">MASOOD 2025 (RAW LLMs)</span>
            <span class="stat-val-base">28.4% <span style="font-size: 11pt; font-weight: 700; color: #64748b;">FPR</span></span>
          </div>
          <div class="stat-arrow">&rarr;</div>
          <div class="stat-col" style="text-align: right;">
            <span class="stat-tag" style="color: #059669;">OUR TARGET (SOTA)</span>
            <span class="stat-val-target">&lt; 10% <span style="font-size: 11pt; font-weight: 700; color: #059669;">FPR</span></span>
          </div>
        </div>
        <div class="stat-sublabel">OWASP Benchmark False Positive Rate (Alert Fatigue)</div>
      </div>

      <!-- Problem & Solution Blocks -->
      <div class="card-body-blocks">
        <div class="block-problem">
          <div class="block-problem-tag">⚠️ Masood 2025 Finding (The Problem)</div>
          <div class="block-problem-text">
            Standard LLMs evaluate source code as raw linear text. Developer comments like <code>// do not use RSA</code> trigger severe false alarms across real projects (28.4% FPR).
          </div>
        </div>

        <div class="block-solution">
          <div class="block-solution-tag">🛡️ Our Architectural Solution</div>
          <div class="block-solution-text">
            We employ <strong>Deterministic AST Parsing</strong> to physically strip comments and dead-code strings before AI analysis, ensuring reviews focus strictly on executable code.
            <ul class="mechanism-list">
              <li><strong>AST Pre-filter:</strong> Strips comments &amp; dead-code AST nodes before LLM prompt.</li>
              <li><strong>Semantic Context:</strong> Delivers strictly executable call-sites for zero noise.</li>
            </ul>
          </div>
        </div>
      </div>

      <div class="pillar-footer-pill">
        🎯 <strong>Delivers Target:</strong> Expected Result 03.1 (&lt; 10% FPR)
      </div>
    </div>

    <!-- Pillar 2: Compilation -->
    <div class="pillar-card" style="border-top: 5px solid #f59e0b;">
      <div class="card-header-area">
        <span class="pillar-badge" style="background: #fef3c7; color: #d97706;">GAP 2 &bull; REPAIR COMPILATION</span>
        <div class="pillar-title">Guaranteeing Compilable Patches</div>
      </div>

      <!-- Stat Hero -->
      <div class="stat-hero">
        <div class="stat-row">
          <div class="stat-col">
            <span class="stat-tag" style="color: #dc2626;">MASOOD 2025 (SINGLE-TURN)</span>
            <span class="stat-val-base">68% <span style="font-size: 11pt; font-weight: 700; color: #64748b;">FAIL</span></span>
          </div>
          <div class="stat-arrow">&rarr;</div>
          <div class="stat-col" style="text-align: right;">
            <span class="stat-tag" style="color: #059669;">OUR TARGET (SOTA)</span>
            <span class="stat-val-target">&gt; 70% <span style="font-size: 11pt; font-weight: 700; color: #059669;">PASS</span></span>
          </div>
        </div>
        <div class="stat-sublabel">AI Patch Compilation Pass Rate (Self-Healing Loop)</div>
      </div>

      <!-- Problem & Solution Blocks -->
      <div class="card-body-blocks">
        <div class="block-problem">
          <div class="block-problem-tag">⚠️ Masood 2025 Finding (The Problem)</div>
          <div class="block-problem-text">
            Single-turn LLM prompting frequently hallucinates non-existent library methods and syntax errors. 68% of generated cryptographic patches failed basic compiler checks.
          </div>
        </div>

        <div class="block-solution">
          <div class="block-solution-tag">🛡️ Our Architectural Solution</div>
          <div class="block-solution-text">
            We integrate a <strong>5-Node LangGraph Self-Healing Loop</strong> that validates patches against the compiler AST, automatically feeding error traces back until code compiles.
            <ul class="mechanism-list">
              <li><strong>Compiler AST Check:</strong> Validates generated code syntax &amp; type contracts.</li>
              <li><strong>Self-Healing Feedback:</strong> Iteratively corrects compile errors up to 3 turns.</li>
            </ul>
          </div>
        </div>
      </div>

      <div class="pillar-footer-pill">
        🎯 <strong>Delivers Target:</strong> Expected Result 03.2 (&gt; 70% Compilation)
      </div>
    </div>

    <!-- Pillar 3: PQC Standards -->
    <div class="pillar-card" style="border-top: 5px solid #8b5cf6;">
      <div class="card-header-area">
        <span class="pillar-badge" style="background: #ede9fe; color: #7c3aed;">GAP 3 &bull; POST-QUANTUM STANDARDS</span>
        <div class="pillar-title">Enforcing NIST PQC Standards</div>
      </div>

      <!-- Stat Hero -->
      <div class="stat-hero">
        <div class="stat-row">
          <div class="stat-col">
            <span class="stat-tag" style="color: #7c3aed;">MASOOD 2025 (CLASSICAL ONLY)</span>
            <span class="stat-val-base">0.0% <span style="font-size: 11pt; font-weight: 700; color: #64748b;">PQC</span></span>
          </div>
          <div class="stat-arrow">&rarr;</div>
          <div class="stat-col" style="text-align: right;">
            <span class="stat-tag" style="color: #059669;">OUR TARGET (NIST)</span>
            <span class="stat-val-target">100% <span style="font-size: 11pt; font-weight: 700; color: #059669;">NIST</span></span>
          </div>
        </div>
        <div class="stat-sublabel">Official NIST FIPS 203 (ML-KEM) &amp; FIPS 204 (ML-DSA)</div>
      </div>

      <!-- Problem & Solution Blocks -->
      <div class="card-body-blocks">
        <div class="block-problem">
          <div class="block-problem-tag">⚠️ Masood 2025 Finding (The Problem)</div>
          <div class="block-problem-text">
            Masood tested strictly classical ciphers (RSA, DES, MD5). Frontier LLMs possess 0% PQC awareness and suggest outdated classical algorithms instead of quantum-safe standards.
          </div>
        </div>

        <div class="block-solution">
          <div class="block-solution-tag">🛡️ Our Architectural Solution</div>
          <div class="block-solution-text">
            We enforce official <strong>NIST Post-Quantum Cryptographic Templates</strong> (ML-KEM &amp; ML-DSA via liboqs), governed by mandatory Human-in-the-Loop developer review gates.
            <ul class="mechanism-list">
              <li><strong>NIST Templates:</strong> Replaces RSA-2048 with ML-KEM-768 &amp; ECDSA with ML-DSA-65.</li>
              <li><strong>Zero-Trust Gate:</strong> Mandatory human approval &amp; SHA-256 Merkle audit logs.</li>
            </ul>
          </div>
        </div>
      </div>

      <div class="pillar-footer-pill">
        🎯 <strong>Delivers Target:</strong> Expected Result 03.3 &amp; ER 01 (100% NIST)
      </div>
    </div>

  </div>

  <!-- Bottom Strategic Bar -->
  <div class="bottom-summary-bar">
    <div class="summary-left">
      <span class="summary-badge">STRATEGIC IMPACT</span>
      <span class="summary-text">
        Directly operationalizing <strong>Masood's Chapter 6 (Future Work)</strong> recommendations: Uniting <strong>compiler AST precision</strong> with <strong>generative AI reasoning</strong> under NIST quantum standards.
      </span>
    </div>
    <div class="summary-right">SLIDE 6 (EXPECTED RESULTS) &rarr; FYP IMPLEMENTATION</div>
  </div>

</body>
</html>
"""

def main():
    print("[1/3] Writing canva_benchmark_anchor_slide.html...")
    HTML_PATH.write_text(SLIDE_HTML, encoding="utf-8")
    print(f" -> Wrote {HTML_PATH}")

    print("[2/3] Compiling to PDF via Microsoft Edge headless...")
    cmd = [
        EDGE_EXE,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        str(HTML_PATH)
    ]
    subprocess.run(cmd, check=True)
    print(f" -> Generated {PDF_PATH} ({PDF_PATH.stat().st_size} bytes)")

    print("[3/3] Exporting High-Res PNG via PyMuPDF...")
    doc = pymupdf.open(PDF_PATH)
    pix = doc[0].get_pixmap(dpi=200)
    pix.save(PNG_PATH)
    print(f" -> Exported {PNG_PATH} ({pix.width}x{pix.height})")

    # Copy to Downloads
    for src in [PDF_PATH, PNG_PATH]:
        dest = DOWNLOADS_DIR / src.name
        shutil.copy2(src, dest)
        print(f" -> Copied {src.name} to {dest}")

    print("\n[SUCCESS] Main Benchmark Anchor Slide generated successfully!")

if __name__ == "__main__":
    main()
