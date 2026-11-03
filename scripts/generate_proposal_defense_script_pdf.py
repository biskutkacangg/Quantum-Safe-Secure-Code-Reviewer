# ============================================================
# scripts/generate_proposal_defense_script_pdf.py
# Spoken Presentation Script & Defense Coaching Guide (PDF)
# Project: Quantum-Safe Secure Code Reviewer for Agentic DevSecOps
# University: Universiti Sultan Zainal Abidin (UniSZA)
# ============================================================

import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
WORKSPACE = SCRIPTS_DIR.parent
FYP_DIR = WORKSPACE / "fyp"
OUTPUT_DIR = FYP_DIR / "02_Presentation_and_Pitch"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HTML_DIR = FYP_DIR / "html_templates"
HTML_DIR.mkdir(parents=True, exist_ok=True)

HTML_FILE = HTML_DIR / "FYP_Proposal_Defense_Spoken_Presentation_Script.html"
PDF_FILE = OUTPUT_DIR / "FYP_Proposal_Defense_Spoken_Presentation_Script.pdf"
DOWNLOADS_PDF = Path.home() / "Downloads" / "FYP_Proposal_Defense_Spoken_Presentation_Script.pdf"
DOWNLOADS_FYP_PDF = Path.home() / "Downloads" / "fyp" / "FYP_Proposal_Defense_Spoken_Presentation_Script.pdf"
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

PROJECT_TITLE = "Quantum-Safe Secure Code Reviewer for Agentic DevSecOps"
PROJECT_SUBTITLE = "Hybrid Neuro-Symbolic AST Parsing, NIST FIPS PQC Remediation & Immutable Audit Governance"
STUDENT_NAME = "LUQMANUL HAKIM BIN HANAFI"
MATRIX_NO = "083731"
SV_NAME = "DR. NAZIRAH ABD HAMID"
FACULTY_NAME = "Faculty of Informatics & Computing &bull; Universiti Sultan Zainal Abidin (UniSZA)"

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Spoken Presentation Script — {PROJECT_TITLE}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400;1,6..72,600&display=swap" rel="stylesheet">
<style>
  @page {{
    size: A4 portrait;
    margin: 12mm 14mm 14mm 14mm;
    @bottom-right {{
      content: counter(page);
    }}
  }}

  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  body {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    padding: 0;
    line-height: 1.55;
    font-size: 8.8pt;
  }}

  /* ── Header / Cover Top Banner ── */
  .doc-header {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 12px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}

  .doc-title-block h1 {{
    font-size: 16pt;
    font-weight: 900;
    color: #0f172a;
    margin: 0 0 3px 0;
    letter-spacing: -0.02em;
    line-height: 1.2;
  }}

  .doc-title-block .doc-subtitle {{
    font-size: 9.5pt;
    font-weight: 700;
    color: #2563eb;
    margin: 0 0 4px 0;
  }}

  .doc-meta {{
    font-size: 7.5pt;
    color: #64748b;
    font-weight: 600;
  }}

  .badge-container {{
    display: flex;
    gap: 6px;
    margin-top: 6px;
  }}

  .badge {{
    font-size: 6.8pt;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  .badge-blue {{ background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; }}
  .badge-purple {{ background: #faf5ff; color: #6d28d9; border: 1px solid #e9d5ff; }}
  .badge-green {{ background: #f0fdf4; color: #047857; border: 1px solid #bbf7d0; }}

  /* ── Coaching Manifesto Box ── */
  .coaching-box {{
    background: #f8fafc;
    border: 1.5px solid #cbd5e1;
    border-left: 5px solid #2563eb;
    border-radius: 6px;
    padding: 10px 14px;
    margin-bottom: 18px;
  }}

  .coaching-title {{
    font-size: 9.5pt;
    font-weight: 800;
    color: #1e3a8a;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 6px;
  }}

  .coaching-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 10px;
    margin-top: 8px;
    font-size: 7.6pt;
    color: #334155;
  }}

  .coaching-item strong {{
    color: #0f172a;
    display: block;
    margin-bottom: 2px;
  }}

  /* ── Acronym Master Cheat-Sheet Table ── */
  .table-box {{
    margin-bottom: 22px;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    overflow: hidden;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.6pt;
  }}

  th {{
    background: #0f172a;
    color: #ffffff;
    font-weight: 800;
    text-align: left;
    padding: 6px 10px;
    text-transform: uppercase;
    letter-spacing: 0.03em;
  }}

  td {{
    padding: 5px 10px;
    border-bottom: 1px solid #f1f5f9;
    color: #334155;
    vertical-align: top;
  }}

  tr:nth-child(even) td {{
    background: #f8fafc;
  }}

  td.term {{
    font-weight: 800;
    color: #1d4ed8;
    font-family: 'JetBrains Mono', monospace;
  }}

  /* ── Slide Script Card ── */
  .slide-card {{
    background: #ffffff;
    border: 1.5px solid #e2e8f0;
    border-radius: 8px;
    margin-bottom: 18px;
    page-break-inside: avoid;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    overflow: hidden;
  }}

  .slide-card-header {{
    background: #f8fafc;
    border-bottom: 1.5px solid #e2e8f0;
    padding: 8px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}

  .slide-card-title-group {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}

  .slide-pill {{
    background: #0f172a;
    color: #ffffff;
    font-size: 7.4pt;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 4px;
    letter-spacing: 0.04em;
  }}

  .slide-title-text {{
    font-size: 9.8pt;
    font-weight: 800;
    color: #0f172a;
  }}

  .slide-timing {{
    font-size: 7.2pt;
    font-weight: 700;
    color: #64748b;
    background: #ffffff;
    padding: 2px 7px;
    border-radius: 12px;
    border: 1px solid #cbd5e1;
  }}

  .slide-body {{
    padding: 12px 14px;
  }}

  .visual-cue {{
    font-size: 7.2pt;
    color: #64748b;
    font-style: italic;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 5px;
  }}

  /* Speech Block Typography */
  .speech-content {{
    font-family: 'Newsreader', Georgia, serif;
    font-size: 9.6pt;
    line-height: 1.6;
    color: #1e293b;
    background: #fafaf9;
    border-left: 3.5px solid #2563eb;
    padding: 10px 14px;
    border-radius: 0 6px 6px 0;
    margin-bottom: 10px;
  }}

  .speech-content strong {{
    color: #0f172a;
    font-weight: 700;
    font-family: 'Plus Jakarta Sans', sans-serif;
  }}

  .pause-tag {{
    display: inline-block;
    background: #fee2e2;
    color: #b91c1c;
    font-size: 6.5pt;
    font-weight: 800;
    padding: 1px 4px;
    border-radius: 3px;
    margin: 0 3px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    vertical-align: middle;
  }}

  .acronym-box {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 5px;
    padding: 7px 10px;
    margin-bottom: 8px;
    font-size: 7.4pt;
    color: #1e3a8a;
  }}

  .acronym-box strong {{
    color: #1d4ed8;
  }}

  .viva-tip {{
    background: #fefce8;
    border: 1px solid #fef08a;
    border-radius: 5px;
    padding: 6px 10px;
    font-size: 7.3pt;
    color: #854d0e;
  }}

  .viva-tip strong {{
    color: #a16207;
  }}

  /* Page Break Utilities */
  .page-break {{
    page-break-after: always;
  }}

  .footer-meta {{
    text-align: center;
    font-size: 6.8pt;
    color: #94a3b8;
    margin-top: 15px;
    border-top: 1px solid #e2e8f0;
    padding-top: 6px;
  }}
</style>
</head>
<body>

<!-- ============================================================ -->
<!-- COVER & COACHING PROTOCOL                                    -->
<!-- ============================================================ -->
<div class="doc-header">
  <div class="doc-title-block">
    <div style="font-size:7.5pt; font-weight:800; color:#64748b; letter-spacing:0.06em; text-transform:uppercase; margin-bottom:2px;">
      FYP 1 Proposal Defense &bull; Master Spoken Presentation Script
    </div>
    <h1>{PROJECT_TITLE}</h1>
    <div class="doc-subtitle">{PROJECT_SUBTITLE}</div>
    <div class="doc-meta">
      <strong>Candidate:</strong> {STUDENT_NAME} ({MATRIX_NO}) &bull; 
      <strong>Supervisor:</strong> {SV_NAME} &bull; 
      <strong>Faculty:</strong> {FACULTY_NAME}
    </div>
  </div>
  <div style="text-align:right;">
    <div class="badge-container">
      <span class="badge badge-blue">17 Widescreen Slides</span>
      <span class="badge badge-purple">Spoken English</span>
      <span class="badge badge-green">12–14 Min Target</span>
    </div>
  </div>
</div>

<div class="coaching-box">
  <div class="coaching-title">
    <span>🎯</span> Academic Defense Delivery Rules &bull; Defense Coach Protocol
  </div>
  <div class="coaching-grid">
    <div class="coaching-item">
      <strong>1. The Universal Acronym Rule</strong>
      Never speak an abbreviation alone. State its full academic name followed by a 1-sentence layperson analogy (e.g., <em>"AST, or Abstract Syntax Tree, which is the structural tree that compilers use..."</em>).
    </div>
    <div class="coaching-item">
      <strong>2. Pacing &amp; Inflection</strong>
      Aim for 115 to 125 words per minute. Whenever you see a <span class="pause-tag">[PAUSE]</span> tag, hold your breath for 1 full second to let the panel look at the slide diagram.
    </div>
    <div class="coaching-item">
      <strong>3. Handling Panel Interruptions</strong>
      If an examiner interrupts during your pitch, pause immediately, smile, thank them for the question, answer in 2 crisp sentences, and bridge directly back to your triangulation slide.
    </div>
  </div>
</div>

<div class="table-box">
  <table>
    <thead>
      <tr>
        <th style="width:18%;">Acronym</th>
        <th style="width:34%;">Full Official Term</th>
        <th style="width:48%;">Simple Layperson Explanation (How to Explain to Panel)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="term">HNDL</td>
        <td>Harvest Now, Decrypt Later</td>
        <td>Adversaries steal encrypted traffic today and store it until quantum computers arrive to decrypt it retroactively.</td>
      </tr>
      <tr>
        <td class="term">PQC</td>
        <td>Post-Quantum Cryptography</td>
        <td>New mathematical encryption standards designed to resist attacks from both classical and quantum supercomputers.</td>
      </tr>
      <tr>
        <td class="term">NIST</td>
        <td>National Institute of Standards &amp; Technology</td>
        <td>The primary US federal agency that establishes global mathematical standards for cryptography.</td>
      </tr>
      <tr>
        <td class="term">FIPS (203 / 204)</td>
        <td>Federal Information Processing Standards</td>
        <td>Official regulatory standards: FIPS 203 (ML-KEM for key exchange) and FIPS 204 (ML-DSA for digital signatures).</td>
      </tr>
      <tr>
        <td class="term">SAST</td>
        <td>Static Application Security Testing</td>
        <td>Inspecting source code for security vulnerabilities without executing the binary program.</td>
      </tr>
      <tr>
        <td class="term">AST</td>
        <td>Abstract Syntax Tree</td>
        <td>The hierarchical compiler tree representing program grammar; ignores comments and eliminates text false alarms.</td>
      </tr>
      <tr>
        <td class="term">JCA</td>
        <td>Java Cryptography Architecture</td>
        <td>The standardized factory framework in Java (using <code>getInstance()</code>) for cryptographic implementations.</td>
      </tr>
      <tr>
        <td class="term">LLM</td>
        <td>Large Language Model</td>
        <td>Deep learning models (e.g., GPT, Copilot) trained on massive code corpora to generate or repair program text.</td>
      </tr>
      <tr>
        <td class="term">HITL</td>
        <td>Human-in-the-Loop</td>
        <td>A governance architecture where automated AI actions are frozen until a human engineer inspects and approves them.</td>
      </tr>
      <tr>
        <td class="term">DevSecOps</td>
        <td>Development, Security, and Operations</td>
        <td>Integrating automated security gates directly into every phase of the continuous software delivery lifecycle.</td>
      </tr>
    </tbody>
  </table>
</div>

<div class="page-break"></div>

<!-- ============================================================ -->
<!-- SLIDE-BY-SLIDE SPOKEN SCRIPTS (SLIDES 1 TO 17)                -->
<!-- ============================================================ -->

<!-- SLIDE 1 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 01</span>
      <span class="slide-title-text">Cover Slide &bull; Title &amp; Academic Positioning</span>
    </div>
    <span class="slide-timing">⏱ 45s &bull; ~100 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Academic navy title slide displaying project title, candidate details, supervisor, and UniSZA credentials.</div>
    <div class="speech-content">
      "Good morning to the respected chairperson, honourable panel of examiners, and fellow colleagues. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      My name is <strong>{STUDENT_NAME}</strong>, and today I am privileged to present my Final Year Project proposal, titled: <strong>A Quantum-Safe Secure Code Reviewer for Agentic DevSecOps</strong>, under the supervision of <strong>{SV_NAME}</strong>.
      <br><br>
      In simple terms, we are building an intelligent, automated security reviewer that helps developers scan their source code, pinpoint outdated encryption algorithms that will soon be cracked by quantum computers, and automatically repair that code using newly finalized quantum-resistant standards—while keeping a human engineer firmly in control."
    </div>
    <div class="acronym-box">
      <strong>DevSecOps (Development, Security, and Operations):</strong> An engineering culture where automated security audits are embedded directly into developer pipelines rather than tested at the very end.
    </div>
  </div>
</div>

<!-- SLIDE 2 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 02</span>
      <span class="slide-title-text">Project Background &bull; The Post-Quantum Transition</span>
    </div>
    <span class="slide-timing">⏱ 65s &bull; ~145 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: 4 pillars with Paper Citation Cards: Sedghpour et al. & Hasan et al. (01), Hasan et al. & NSM-10 (02), Masood & Zhang et al. (03), Pearce et al. & CNSA 2.0 (04).</div>
    <div class="speech-content">
      "To understand why this research is urgent, we must examine how digital cryptography is fundamentally transforming today.
      <br><br>
      For four decades, cybersecurity has relied on classical asymmetric cryptography—specifically <strong>RSA</strong> and <strong>ECC</strong>. However, as established in premier literature by <strong>Sedghpour et al. (ACM CSUR 2024)</strong> and <strong>Hasan et al. (IEEE Access 2024)</strong>, quantum algorithms running on Cryptographically Relevant Quantum Computers will solve discrete logarithms and integer factorisation in polynomial time—rendering classical encryption defenseless. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      Furthermore, this is an active present-day threat through <strong>'Harvest Now, Decrypt Later' (HNDL)</strong> campaigns. As modeled by <strong>Hasan et al. (2024)</strong> and mandated by <strong>White House NSM-10</strong>, adversaries are intercepting and storing encrypted data today to decrypt retroactively once quantum hardware matures.
      <br><br>
      To solve this, our proposed system unites deterministic Abstract Syntax Tree inspection with LLM multi-step reasoning, directly addressing the detection challenges highlighted by <strong>Masood &amp; Vargas Martin (SECRYPT 2025)</strong> and the AST search paradigm of <strong>Zhang et al. (ISSTA 2024)</strong>. Finally, to eliminate AI vulnerabilities documented by <strong>Pearce et al. (2022)</strong>, we enforce Human-in-the-Loop developer governance and compiler AST validation compliant with <strong>NSA CNSA 2.0</strong>, ensuring generated quantum-safe patches compile and work safely in production."
    </div>
    <div class="acronym-box">
      <strong>Core FYP Paper Citations:</strong> Sedghpour et al. (2024) &bull; Hasan et al. (2024) &bull; White House NSM-10 &bull; Masood &amp; Vargas Martin (2025) &bull; Zhang et al. (2024) &bull; Pearce et al. (2022) &bull; NSA CNSA 2.0.
    </div>
  </div>
</div>

<!-- SLIDE 3 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 03</span>
      <span class="slide-title-text">Problem Statement &bull; 3 Structural Deficiencies</span>
    </div>
    <span class="slide-timing">⏱ 60s &bull; ~130 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: 3 Problem Cards (P1: Quantum Threat, P2: Legacy SAST Tool Blindness, P3: AI Insecurity).</div>
    <div class="speech-content">
      "In our research, we have identified three critical problems that prevent enterprise software from migrating to quantum safety.
      <br><br>
      <strong>Problem 1 is Quantum Vulnerability and the HNDL Threat:</strong> Classical encryption schemes like RSA and ECC face severe vulnerability from quantum computing, exposing sensitive enterprise data to retroactive Harvest Now, Decrypt Later attacks.
      <br><br>
      <strong>Problem 2 is Legacy SAST Tool Blindness:</strong> Traditional <strong>Static Application Security Testing (SAST)</strong> tools—which scan code without running it—rely on rigid keyword searches and regular expressions. They trigger excessive false alarms on harmless comments, remain completely blind to post-quantum standards, and cannot automate remediation. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      <strong>Problem 3 is AI Insecurity and Broken Patches:</strong> When developers ask general Artificial Intelligence assistants like ChatGPT or Copilot to fix cryptography, the AI frequently hallucinates broken APIs and synthesizes uncompilable code, lacking compiler AST verification and automated repair loops."
    </div>
    <div class="acronym-box">
      <strong>SAST (Static Application Security Testing):</strong> The process of analyzing source code to detect security vulnerabilities without actually executing the program binary.
    </div>
    <div class="viva-tip">
      <strong>Coach's Viva Tip:</strong> Notice that Problem 1, 2, and 3 map directly to Objective 1, 2, and 3 on the very next slide. Point this out with pride!
    </div>
  </div>
</div>

<div class="page-break"></div>

<!-- SLIDE 4 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 04</span>
      <span class="slide-title-text">Project Objectives &bull; 1-to-1 Triangulation</span>
    </div>
    <span class="slide-timing">⏱ 60s &bull; ~135 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Connected timeline showing Objective 1 (Study), Objective 2 (Design & Implement), Objective 3 (Test & Evaluate).</div>
    <div class="speech-content">
      "To resolve these three problems, our project establishes three interconnected research objectives, adhering strictly to the principle of research triangulation.
      <br><br>
      <strong>Objective 1 is to Study:</strong> We will study the vulnerabilities of classical cryptography against quantum threats, the new post-quantum security standards, and the limitations of current tools in detecting insecure code.
      <br><br>
      <strong>Objective 2 is to Develop and Implement:</strong> We will develop and implement a hybrid reviewer combining deterministic <strong>CPython Abstract Syntax Tree (AST)</strong> parsing for zero-false-alarm detection with multi-step <strong>LangGraph</strong> state-machine reasoning for automated PQC patch synthesis, protected by a stateful <strong>Human-in-the-Loop</strong> approval gate. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      <strong>Objective 3 is to Test and Evaluate:</strong> We will test and evaluate the system's empirical performance across standard benchmark suites, specifically evaluating: (1) False Positive Rate (FPR) in cryptographic misuse detection, (2) patch compilation success rate for post-quantum migrations, and (3) Post-Quantum Cryptographic threat awareness and NIST FIPS 203 and 204 compliance."
    </div>
    <div class="acronym-box">
      <strong>Core Triangulation:</strong> Objective 1 (Study &amp; Foundations) &bull; Objective 2 (Design &amp; Implementation) &bull; Objective 3 (Testing &amp; Evaluation across 3 core pillars).
    </div>
  </div>
</div>

<!-- SLIDE 5 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 05</span>
      <span class="slide-title-text">Project Scope &bull; Operational Boundaries</span>
    </div>
    <span class="slide-timing">⏱ 65s &bull; ~145 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: 3 Focused Scope Cards (Scope 1: Cryptography, Scope 2: Language Engine, Scope 3: Benchmarks).</div>
    <div class="speech-content">
      "Slide 5 defines our strict project boundaries across three focused pillars, ensuring research depth and immediate clarity.
      <br><br>
      Under <strong>Scope 1 (Target Cryptography)</strong>, we focus on detecting quantum-vulnerable public-key algorithms—specifically RSA and ECC—in source code and recommending official Post-Quantum replacements compliant with NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA).
      <br><br>
      Under <strong>Scope 2 (Language &amp; Review Engine)</strong>, we focus on Python and Java source code inspection using compiler AST parsing and JCA tokenization to eliminate false positive noise, combined with an agentic review workflow and mandatory Human-in-the-Loop approval before any patch is accepted. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      Under <strong>Scope 3 (Evaluation &amp; Benchmarks)</strong>, we focus on evaluating False Positive Rate (FPR), patch compilation success rate, and NIST PQC compliance across standard benchmark suites: CryptoAPI-Bench, MASC, and OWASP."
    </div>
  </div>
</div>

<!-- SLIDE 6 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 06</span>
      <span class="slide-title-text">Expected Deliverables &bull; Tangible Outcomes</span>
    </div>
    <span class="slide-timing">⏱ 55s &bull; ~120 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: 3 Deliverable cards (Dossier, Working Prototype, Evaluation Report) with target output code boxes.</div>
    <div class="speech-content">
      "Slide 6 outlines the verified deliverables and empirical targets that will be produced upon completion, answering each objective directly.
      <br><br>
      For Objective 1, our deliverable is the <strong>PQC Migration &amp; Vulnerability Guide</strong>—a practical guide that identifies quantum-vulnerable code (RSA and ECC), explains why current scanners fail, and provides clear migration paths to NIST FIPS 203/204 standards.
      <br><br>
      For Objective 2, our deliverable is the <strong>Working Hybrid Code Review Prototype</strong>—a functional tool that scans Python and Java code to eliminate false alarms, automatically synthesizes compilable NIST PQC patches, and enforces human approval. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      For Objective 3, our deliverable is a <strong>Comprehensive Empirical Evaluation Report</strong>, validating our system across standard benchmark suites against community benchmarks: (1) False Positive Rate (FPR) reduction below the 10% SOTA threshold to prevent alert fatigue, (2) evaluating patch compilation success rate against ACM/IEEE standards where over 70% is SOTA and over 85% is production-ready, resolving Masood's 32% baseline, and (3) Post-Quantum Cryptographic compliance resolving the 0.0% PQC awareness gap across literature under NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA) standards."
    </div>
    <div class="viva-tip">
      <strong>Coach's Viva Tip:</strong> Point out to the panel how Deliverables 1, 2, and 3 map in perfect 1-to-1 triangulation to Objectives 1, 2, and 3!
    </div>
  </div>
</div>

<div class="page-break"></div>

<!-- SLIDE 7 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 07</span>
      <span class="slide-title-text">Tools &bull; Technology Stack</span>
    </div>
    <span class="slide-timing">⏱ 50s &bull; ~115 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: 4 columns categorized into Language Engines, AI Orchestration, Crypto Libraries, and Benchmarking/Audit.</div>
    <div class="speech-content">
      "To engineer this solution, we leverage a high-performance, enterprise-grade software stack.
      <br><br>
      For our parsing engine, we use <strong>Python 3.11</strong> and the native CPython <strong>Abstract Syntax Tree (AST)</strong> module. An Abstract Syntax Tree is the hierarchical tree structure that compilers build to understand code syntax; because it ignores comments completely, it eliminates false alarms at the root.
      <br><br>
      For our Artificial Intelligence orchestration, we use <strong>LangGraph</strong>. Unlike standard language models that try to answer everything in one blind attempt, LangGraph is a state-machine framework that coordinates multi-step reasoning, compiler sandboxing, and execution pausing for human approval. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      Our quantum-safe transformations rely on verified libraries: <strong>liboqs-python</strong> from the Open Quantum Safe project, and <strong>Bouncy Castle PQC</strong> for Java."
    </div>
    <div class="acronym-box">
      <strong>LangGraph:</strong> A specialized framework for building stateful, multi-agent AI workflows structured as Directed Acyclic Graphs (DAGs), ensuring AI agents follow strict, predictable business logic.
    </div>
  </div>
</div>

<!-- SLIDE 8 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 08</span>
      <span class="slide-title-text">Limitations of Work &bull; Academic Boundaries</span>
    </div>
    <span class="slide-timing">⏱ 50s &bull; ~115 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: 3 Clean Limitation Cards (01: Python &amp; Java Scope, 02: Real-World PQC Scarcity, 03: Hardware &amp; AI Resources).</div>
    <div class="speech-content">
      "Academic integrity requires us to clearly state the technical boundaries of our project.
      <br><br>
      First is <strong>Python &amp; Java Scope:</strong> The reviewer evaluates Python and Java source code. Supporting additional languages—such as C/C++, Go, or Rust—requires dedicated compiler parsers and is reserved for future work.
      <br><br>
      Second is <strong>Real-World PQC Scarcity:</strong> Because post-quantum migration is brand new across the industry, real-world vulnerable code is scarce. To ensure credible evaluation, we test against three standard cryptographic benchmark suites: CryptoAPI-Bench, MASC, and OWASP. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      Third is <strong>Hardware &amp; AI Resources:</strong> Running private AI models locally requires high-end GPU hardware with 24 gigabytes of VRAM, while using cloud AI models depends on ongoing API costs and active internet connectivity."
    </div>
  </div>
</div>

<!-- SLIDE 9 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 09</span>
      <span class="slide-title-text">Literature Review Overview &bull; 4-Quadrant Research Gap Mapping</span>
    </div>
    <span class="slide-timing">⏱ 45s &bull; ~105 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: 4-Quadrant overview card organizing 10 studies across SAST Blindness, LLM Insecurity, APR Hallucination, and PQC Tooling Void.</div>
    <div class="speech-content">
      "Moving to the Literature Review, we organized 10 landmark peer-reviewed studies published between 2022 and 2025 across leading venues including IEEE S&amp;P, ACM CSUR, ESEC/FSE, and ISSTA.
      <br><br>
      As visualised on Slide 9, our research gap framework maps these studies across four interconnected quadrants:
      First, <strong>Traditional SAST Fragility</strong>; second, <strong>Generative AI Cryptographic Insecurity</strong>; third, <strong>Automated Program Repair Hallucinations</strong>; and fourth, the <strong>Total Absence of Post-Quantum Migration Tooling</strong> in enterprise developer workflows. <span class="pause-tag">[PAUSE]</span>"
    </div>
  </div>
</div>

<!-- SLIDE 10 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 10</span>
      <span class="slide-title-text">Systematic Benchmark Analysis &bull; Section Transition</span>
    </div>
    <span class="slide-timing">⏱ 20s &bull; ~50 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Section title banner introducing the in-depth 9-column comparative benchmark matrix across 10 studies.</div>
    <div class="speech-content">
      "On Slide 10, we begin our comprehensive comparative benchmark table, systematically breaking down every paper across 9 critical dimensions: Problem, Methodology, Datasets, Tools, Performance Metrics, Empirical Results, and direct Gap Resolution by our system."
    </div>
  </div>
</div>

<div class="page-break"></div>

<!-- SLIDE 11 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 11</span>
      <span class="slide-title-text">Literature Review (Part 1/5) &bull; Papers 1 &amp; 2: Static Analysis Limits &amp; AI Insecurity</span>
    </div>
    <span class="slide-timing">⏱ 50s &bull; ~115 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Benchmark table comparing Paper 1 (Ami et al., IEEE S&P 2022) & Paper 2 (Pearce et al., IEEE S&P 2022).</div>
    <div class="speech-content">
      "On Slide 11, Paper 1 by <strong>Ami et al. (IEEE S&P 2022)</strong> evaluated 9 leading static crypto-detectors using mutation testing across 20,303 mutants. They discovered 19 undocumented design flaws, revealing that 59.2% of flaws were only discoverable via mutation, and proved that 100% of existing tools are completely blind to quantum threats.
      <br><br>
      Paper 2 by <strong>Pearce et al. (IEEE S&P 2022)</strong> systematically assessed GitHub Copilot across 89 cybersecurity prompt scenarios. They proved that 40% of AI-synthesized completions were insecure, routinely generating broken classical ciphers like DES, RC4, and MD5 when given ambiguous prompts."
    </div>
  </div>
</div>

<!-- SLIDE 12 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 12</span>
      <span class="slide-title-text">Literature Review (Part 2/5) &bull; Papers 3 &amp; 4: LineVul &amp; VulRepair</span>
    </div>
    <span class="slide-timing">⏱ 50s &bull; ~115 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Benchmark table comparing Paper 3 (LineVul, Fu 2022) & Paper 4 (VulRepair, Fu 2022).</div>
    <div class="speech-content">
      "On Slide 12, Paper 3, <strong>LineVul by Fu &amp; Tantithamthavorn (MSR 2022)</strong>, developed Transformer-based line-level vulnerability prediction using CodeBERT self-attention weights. While achieving an 0.88 F1 score and localizing 82% of vulnerable lines within the top 10 inspected lines, the model requires extensive dataset fine-tuning and cannot synthesize code repairs.
      <br><br>
      Paper 4, <strong>VulRepair by Fu et al. (ESEC/FSE 2022)</strong>, fine-tuned CodeT5 for automated program repair on 8,300 CVE fixes, repairing 44% more bugs than prior models and achieving a 68% compilable patch rate, but possessed zero post-quantum cryptographic awareness."
    </div>
  </div>
</div>

<!-- SLIDE 13 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 13</span>
      <span class="slide-title-text">Literature Review (Part 3/5) &bull; Papers 5 &amp; 6: Zero-Shot APR &amp; Dependency Mapping</span>
    </div>
    <span class="slide-timing">⏱ 50s &bull; ~115 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Benchmark table comparing Paper 5 (Pearce et al., 2023) & Paper 6 (Hasan et al., 2024).</div>
    <div class="speech-content">
      "On Slide 13, Paper 5 by <strong>Pearce et al. (IEEE S&P 2023)</strong> evaluated commercial LLMs for zero-shot vulnerability repair across 1,200 programs. While frontier LLMs repaired up to 72% of synthetic bugs, they frequently hallucinated non-existent APIs and broke program semantics without automated validation.
      <br><br>
      Paper 6 by <strong>Hasan et al. (IEEE Access 2024)</strong> developed graph-theoretic security dependency analysis, proving mathematically that ECC requires 10 times fewer qubits to compromise than RSA, mandating urgent replacement, but remained a purely theoretical framework without source-code AST inspection."
    </div>
  </div>
</div>

<div class="page-break"></div>

<!-- SLIDE 14 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 14</span>
      <span class="slide-title-text">Literature Review (Part 4/5) &bull; Papers 7 &amp; 8: PQC Migration SLR &amp; AutoCodeRover</span>
    </div>
    <span class="slide-timing">⏱ 50s &bull; ~115 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Benchmark table comparing Paper 7 (Sedghpour et al., 2024) & Paper 8 (AutoCodeRover, Zhang et al., 2024).</div>
    <div class="speech-content">
      "On Slide 14, Paper 7 by <strong>Sedghpour et al. (ACM CSUR 2024)</strong> conducted a systematic review of 64 PQC studies, revealing that 58% of migrations face severe bandwidth overheads and identifying a total 0% absence of automated code-level PQC remediation tools in academic literature.
      <br><br>
      Paper 8, <strong>AutoCodeRover by Zhang et al. (ISSTA 2024)</strong>, combined LLMs with AST search tools to resolve 16.2% of SWE-bench issues autonomously, reducing prompt context bloat by 75%, but focused exclusively on general logic bugs without cryptographic security rules."
    </div>
  </div>
</div>

<!-- SLIDE 15 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 15</span>
      <span class="slide-title-text">Literature Review (Part 5/5) &bull; Papers 9 &amp; 10: LLM APR Roadmap &amp; Masood (2025) Anchor</span>
    </div>
    <span class="slide-timing">⏱ 55s &bull; ~125 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Benchmark table comparing Paper 9 (Zhou et al., 2025) & Paper 10 (Masood & Vargas Martin, 2025 Anchor Baseline).</div>
    <div class="speech-content">
      "On Slide 15, Paper 9 by <strong>Zhou et al. (ACM CSUR 2025)</strong> synthesized 58 primary studies, outlining a 2030 roadmap mandating the combination of LLMs with compiler ASTs and multi-agent systems, noting that 0% of existing studies deploy interactive developer tools.
      <br><br>
      Paper 10 by <strong>Masood &amp; Vargas Martin (SECRYPT 2025)</strong> is our primary benchmark anchor. They evaluated frontier LLMs against static tools, finding GPT-4o achieves 87.6% F1 on unit tests, but suffers a <strong>28.4% False Positive Rate</strong> on OWASP due to comments, only 32% of generated fixes compiled, and LLMs possess 0.0% PQC threat awareness."
    </div>
  </div>
</div>

<!-- SLIDE 16 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 16</span>
      <span class="slide-title-text">Main Benchmark Anchor &bull; Masood &amp; Vargas Martin (SECRYPT 2025)</span>
    </div>
    <span class="slide-timing">⏱ 55s &bull; ~120 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Deep-dive visual cards highlighting the 4 empirical failure modes of Masood (2025) and our technical remedies.</div>
    <div class="speech-content">
      "On Slide 16, we provide a dedicated architectural deep dive into our anchor paper, Masood and Vargas Martin (SECRYPT 2025).
      <br><br>
      Masood established four empirical conclusions:
      First, prompt-based LLMs beat rule-based SAST on isolated functions;
      Second, flat token evaluation creates severe false alarms on comments;
      Third, automated repairs suffer a 68% compilation failure rate;
      And fourth, modern LLMs possess 0.0% awareness of post-quantum cryptography. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      Every single architectural component of our FYP—from CPython AST stripping to LangGraph stateful loops and liboqs wrappers—is engineered specifically to resolve these four documented failure modes."
    </div>
  </div>
</div>

<div class="page-break"></div>

<!-- SLIDE 17 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 17</span>
      <span class="slide-title-text">News &amp; Real-World Exploits &bull; Industrial Validation &amp; Urgency</span>
    </div>
    <span class="slide-timing">⏱ 60s &bull; ~130 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Real-world news cards featuring The Star, NIST FIPS 203/204 Releases, and CISA Call to Action.</div>
    <div class="speech-content">
      "To prove that this research addresses an urgent real-world crisis, Slide 17 highlights major industrial developments and government mandates published over the past year.
      <br><br>
      In industrial journalism, <strong>The Star</strong> reported on how global banking and telecommunication networks are accelerating quantum-safe encryption to protect national data infrastructure against impending decryption threats.
      <br><br>
      In global standards, the <strong>National Institute of Standards and Technology (NIST)</strong> officially released its finalized post-quantum standards in August 2024, signaling that the global deprecation of RSA has formally begun. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      And in federal policy, the US <strong>Cybersecurity and Infrastructure Security Agency (CISA)</strong> issued an urgent 'Call to Action,' warning critical infrastructure leaders that software migration takes years—and that waiting until a quantum computer is publicly unveiled will be far too late."
    </div>
  </div>
</div>

<!-- SLIDE 18 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 18</span>
      <span class="slide-title-text">Project Timeline &amp; Gantt Chart &bull; CSF35304 Milestone Roadmap</span>
    </div>
    <span class="slide-timing">⏱ 50s &bull; ~120 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Official UniSZA CSF35304 FYP 1 Gantt Chart Table spanning Weeks 1 to 14, highlighting Week 6 Progress Defense.</div>
    <div class="speech-content">
      "To ensure disciplined execution, Slide 18 presents our project timeline and Gantt chart, adhering strictly to the official UniSZA Faculty of Informatics &amp; Computing schedule for CSF35304.
      <br><br>
      From Weeks 1 to 5, we completed topic formulation, proposal drafting with Dr. Nazirah, literature synthesis across 10 landmark papers, and citation management.
      <br><br>
      Today, at <strong>Week 6</strong>, we achieve our key milestone: the <strong>Proposal Progress Presentation</strong>. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      Following the mid-semester break, Weeks 8 to 11 focus on developing our 5-node LangGraph state machine, AST and JCA parsers, and proof-of-concept prototype. Finally, Weeks 12 to 14 culminate in report drafting, final defense on 23rd December, and final report submission on 1st January 2027."
    </div>
    <div class="viva-tip">
      <strong>Coach's Viva Tip:</strong> Point out Week 6 as the current milestone to reassure the panel that your FYP 1 progress is 100% on schedule according to faculty requirements!
    </div>
  </div>
</div>

<!-- SLIDE 19 -->
<div class="slide-card">
  <div class="slide-card-header">
    <div class="slide-card-title-group">
      <span class="slide-pill">SLIDE 19</span>
      <span class="slide-title-text">Conclusion &bull; Summary of Contributions &amp; Viva Q&amp;A Defense</span>
    </div>
    <span class="slide-timing">⏱ 45s &bull; ~100 words</span>
  </div>
  <div class="slide-body">
    <div class="visual-cue">📺 Screen Visual: Academic conclusion card summarizing core contributions, supervisor acknowledgement, and open Q&A invitation.</div>
    <div class="speech-content">
      "In conclusion, the <strong>Post-Quantum Cryptography-Based Secure Code Review Tool</strong> bridges the critical gap between quantum risk, compiler-level precision, and trusted Artificial Intelligence.
      <br><br>
      By uniting Abstract Syntax Tree parsing to eliminate false alarms, multi-agent reasoning to automate NIST-compliant code repair, and a Human-in-the-Loop Merkle ledger to guarantee audit compliance, this research delivers a timely, practical, and academically grounded defense mechanism for modern software engineering. <span class="pause-tag">[PAUSE]</span>
      <br><br>
      Thank you very much for your time and kind attention. I now welcome any questions, comments, or constructive feedback from the respected panel of examiners."
    </div>
  </div>
</div>



<!-- ============================================================ -->
<!-- EMERGENCY VIVA Q&A REBUTTAL MATRIX                           -->
<!-- ============================================================ -->
<div class="table-box" style="margin-top:20px; page-break-inside:avoid;">
  <div style="background:#0f172a; color:#ffffff; font-weight:800; padding:8px 12px; font-size:8.5pt;">
    🛡️ EMERGENCY VIVA DEFENSE REBUTTAL MATRIX &bull; TOP 5 EXAMINER QUESTIONS
  </div>
  <table>
    <thead>
      <tr>
        <th style="width:25%;">Anticipated Panel Trap</th>
        <th style="width:75%;">Recommended Academic 30-Second Rebuttal</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>"Why use Regex for Java if you criticize Regex in Problem 2?"</strong></td>
        <td><em>"This is an engineering trade-off. Python uses native CPython AST because it is built into the standard library with zero runtime overhead. Java cryptography is strictly standardized by Oracle under the Java Cryptography Architecture (JCA) using predictable factory methods like <code>getInstance('RSA')</code>. Implementing a full Java compiler AST inside a Python backend requires a heavy Java Virtual Machine (JVM) instance, spiking scan latency from under 20 milliseconds to several seconds per file. We pre-filter comments to prevent false alarms, while placing full tree-sitter Java AST integration into Future Work for FYP 2."</em></td>
      </tr>
      <tr>
        <td><strong>"Where is your methodology flowchart or system diagram?"</strong></td>
        <td><em>"Our research methodology follows a 5-node Directed Acyclic Graph (DAG) state machine: Step 1 ingests source code; Step 2 performs deterministic AST parsing; Step 3 prompts the remediation agent with verified NIST PQC standards; Step 4 invokes a compiler validation loop to confirm the patch compiles; and Step 5 pauses execution for a Human-in-the-Loop cryptographic signature recorded onto a SHA-256 Merkle chain ledger."</em></td>
      </tr>
      <tr>
        <td><strong>"Why only Python and Java?"</strong></td>
        <td><em>"Python and Java account for over 70% of enterprise web backends, financial microservices, and cryptographic APIs globally. By proving our hybrid approach across dynamically typed Python and statically typed Java, we validate both dynamic AST parsing and static JCA tokenization before expanding to C++ in post-graduate work."</em></td>
      </tr>
      <tr>
        <td><strong>"How do you stop the AI from hallucinating invalid crypto?"</strong></td>
        <td><em>"We implement two deterministic guardrails: first, our prompt injects strict NIST PQC guidelines restricting the LLM to official NIST FIPS 203 and 204 implementations; second, generated code is executed inside an isolated compiler sandbox. If compilation fails, the error traceback is routed back to the agent in an automated refinement loop until the syntax builds perfectly."</em></td>
      </tr>
      <tr>
        <td><strong>"Why does AES-256 remain quantum-safe?"</strong></td>
        <td><em>"Shor's Algorithm breaks asymmetric algorithms (RSA/ECC) by solving discrete logarithms in polynomial time. For symmetric ciphers, quantum computers must use Grover's Algorithm, which only provides a quadratic speedup (O(sqrt(N))). This effectively reduces a 256-bit key to 128 bits of security, which still requires 2^128 operations—rendering brute force physically impossible under known laws of thermodynamics."</em></td>
      </tr>
    </tbody>
  </table>
</div>

<div class="footer-meta">
  {PROJECT_TITLE} &bull; FYP 1 Proposal Defense Spoken Presentation Script &bull; Universiti Sultan Zainal Abidin (UniSZA) &bull; Page End
</div>

</body>
</html>
"""

HTML_FILE.write_text(html_content, encoding="utf-8")
print(f"[SUCCESS] Generated Spoken Presentation Script HTML: {HTML_FILE}")

cmd = [
    EDGE_EXE,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={PDF_FILE}",
    str(HTML_FILE.resolve()),
]

print(f"[RUNNING] Compiling Master Spoken Presentation Script PDF via Microsoft Edge headless...")
result = subprocess.run(cmd, capture_output=True, text=True)

if PDF_FILE.exists() and PDF_FILE.stat().st_size > 0:
    size_kb = PDF_FILE.stat().st_size / 1024
    print(f"[SUCCESS] Master Script PDF Generated: {PDF_FILE} ({size_kb:.1f} KB)")

    for dest in [DOWNLOADS_PDF, DOWNLOADS_FYP_PDF]:
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PDF_FILE, dest)
            print(f"[COPIED] -> {dest}")
        except Exception as e:
            print(f"[WARN] Could not copy to {dest}: {e}")

    pdf_bytes = PDF_FILE.read_bytes()
    page_matches = re.findall(rb"/Type\s*/Page\b", pdf_bytes)
    page_count = len(page_matches)
    print(f"[VERIFIED] Confirmed Script PDF Page Count: {page_count} page(s)")
else:
    print(f"[ERROR] Failed to compile Script PDF: {result.stderr}")
    sys.exit(1)
