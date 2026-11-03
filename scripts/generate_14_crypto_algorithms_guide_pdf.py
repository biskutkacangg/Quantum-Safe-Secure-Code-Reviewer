# ============================================================
# scripts/generate_14_crypto_algorithms_guide_pdf.py
# Generates a publication-grade, beautiful study guide PDF:
# "14 CRYPTOGRAPHIC ALGORITHMS: QUANTUM BREACH & PQC PATCH STUDY GUIDE"
# Project: Post-Quantum Cryptography-Based Secure Code Review Tool
# Designed for crystal-clear reading, intuitive math, and zero clutter.
# ============================================================

import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
WORKSPACE = SCRIPTS_DIR.parent
FYP_DIR = WORKSPACE / "fyp"
OUTPUT_DIR = FYP_DIR / "04_Notes_and_Audits"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HTML_DIR = FYP_DIR / "html_templates"
HTML_DIR.mkdir(parents=True, exist_ok=True)

HTML_FILE = HTML_DIR / "FYP_14_Algorithms_Quantum_Breakdown_and_PQC_Patch_Study_Guide.html"
PDF_FILE = OUTPUT_DIR / "FYP_14_Algorithms_Quantum_Breakdown_and_PQC_Patch_Study_Guide.pdf"

DOWNLOADS_DIR = Path.home() / "Downloads"
DOWNLOADS_FYP_DIR = DOWNLOADS_DIR / "fyp"
DOWNLOADS_FYP_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADS_FYP_PDF = DOWNLOADS_FYP_DIR / "FYP_14_Algorithms_Quantum_Breakdown_and_PQC_Patch_Study_Guide.pdf"

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

MAIN_TITLE = "THE 14 CRYPTOGRAPHIC ALGORITHMS"
SUB_TITLE = "Comprehensive Study Companion: Mathematical Breaches Under Quantum Attack & NIST PQC Migration Patches"

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{MAIN_TITLE} — PQC Study Companion</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">
<style>
  @page {{
    size: A4 portrait;
    margin: 8mm 10mm 8mm 10mm;
  }}

  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
    margin: 0;
    padding: 0;
  }}

  body {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #0f172a;
    background: #ffffff;
    line-height: 1.35;
    font-size: 7.8pt;
  }}

  .page-container {{
    height: 280mm;
    max-height: 280mm;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
  }}

  .page-container:last-child {{
    page-break-after: avoid;
  }}

  .page-content {{
    flex-grow: 1;
  }}

  /* ── Header ── */
  .header-bar {{
    border-bottom: 2.5px solid #2563eb;
    padding-bottom: 4px;
    margin-bottom: 6px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}

  .title-block h1 {{
    font-size: 13.0pt;
    color: #1e1b4b;
    font-weight: 900;
    letter-spacing: -0.02em;
    line-height: 1.15;
  }}

  .title-block .subtitle {{
    font-size: 7.0pt;
    color: #2563eb;
    font-weight: 700;
    margin-top: 1px;
  }}

  .meta-box {{
    text-align: right;
    font-size: 6.6pt;
    color: #64748b;
    line-height: 1.3;
    white-space: nowrap;
  }}

  /* ── Overview Banner ── */
  .banner {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #3b82f6;
    padding: 5px 8px;
    border-radius: 4px;
    margin-bottom: 6px;
    font-size: 7.1pt;
  }}

  .banner-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-top: 3px;
  }}

  .banner-box {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    padding: 4px 6px;
    border-radius: 3px;
  }}

  /* ── Group Header ── */
  .group-title {{
    background: #1e293b;
    color: #ffffff;
    font-size: 7.4pt;
    font-weight: 800;
    padding: 3px 7px;
    border-radius: 3px;
    margin-top: 4px;
    margin-bottom: 6px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}

  .group-title span.tag {{
    background: #2563eb;
    color: #ffffff;
    font-size: 6.2pt;
    padding: 1.5px 5px;
    border-radius: 2px;
  }}

  /* ── Algorithm Card ── */
  .algo-card {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    margin-bottom: 6px;
    page-break-inside: avoid;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02);
  }}

  .algo-header {{
    background: #f1f5f9;
    padding: 3.5px 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #e2e8f0;
  }}

  .algo-name {{
    font-size: 8.3pt;
    font-weight: 800;
    color: #0f172a;
    display: flex;
    align-items: center;
    gap: 5px;
  }}

  .algo-num {{
    background: #2563eb;
    color: #ffffff;
    font-size: 6.4pt;
    font-weight: 800;
    padding: 1px 4.5px;
    border-radius: 3px;
  }}

  .badge-row {{
    display: flex;
    gap: 4px;
  }}

  .badge {{
    font-size: 6.0pt;
    font-weight: 700;
    padding: 1px 4.5px;
    border-radius: 2px;
    text-transform: uppercase;
  }}

  .badge-red {{ background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }}
  .badge-amber {{ background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }}
  .badge-blue {{ background: #dbeafe; color: #1e40af; border: 1px solid #bfdbfe; }}
  .badge-green {{ background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; }}

  .algo-body {{
    padding: 5px 8px;
  }}

  .analogy-bar {{
    background: #f8fafc;
    border-left: 3px solid #64748b;
    padding: 2.5px 6px;
    font-size: 6.9pt;
    color: #334155;
    margin-bottom: 4px;
    border-radius: 0 3px 3px 0;
  }}

  .algo-cols {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
  }}

  .info-pane {{
    border-radius: 3px;
    padding: 4px 6px;
  }}

  .pane-red {{
    background: #fff8f8;
    border: 1px solid #fecaca;
    border-left: 3px solid #dc2626;
  }}

  .pane-green {{
    background: #f4fbf6;
    border: 1px solid #bbf7d0;
    border-left: 3px solid #16a34a;
  }}

  .pane-title {{
    font-size: 7.0pt;
    font-weight: 800;
    margin-bottom: 2px;
    display: flex;
    align-items: center;
    gap: 4px;
  }}

  .pane-red .pane-title {{ color: #991b1b; }}
  .pane-green .pane-title {{ color: #14532d; }}

  p.desc {{
    font-size: 6.8pt;
    line-height: 1.32;
    color: #334155;
    margin-bottom: 2px;
  }}

  /* ── Clean Math Block (Normal text flow, no flex gaps) ── */
  .math-block {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 3px;
    padding: 3.5px 6px;
    margin-top: 2px;
    font-size: 6.7pt;
    line-height: 1.36;
  }}

  .math-row {{
    display: block;
    margin-bottom: 2.5px;
    color: #1e293b;
  }}

  .math-row:last-child {{
    margin-bottom: 0;
  }}

  .math-lbl {{
    font-weight: 800;
    color: #334155;
    margin-right: 3px;
  }}

  .math-nowrap {{
    white-space: nowrap;
    font-weight: 700;
  }}

  .math-hl {{
    color: #b91c1c;
    font-weight: 700;
  }}

  .math-pqc {{
    color: #15803d;
    font-weight: 700;
  }}

  /* ── Footer ── */
  .footer {{
    border-top: 1px solid #cbd5e1;
    padding-top: 3px;
    margin-top: 4px;
    font-size: 6.4pt;
    color: #64748b;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}

  /* ── Table Styling ── */
  table.matrix-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 6.2pt;
    margin-top: 3px;
    table-layout: fixed;
  }}

  table.matrix-table th {{
    background: #f1f5f9;
    padding: 3px 4px;
    font-weight: 800;
    color: #1e293b;
    text-align: left;
    border-bottom: 1.5px solid #0f172a;
  }}

  table.matrix-table td {{
    padding: 2.5px 4px;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
    line-height: 1.25;
  }}

  /* ── Q&A Card ── */
  .qa-card {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #8b5cf6;
    border-radius: 4px;
    padding: 4px 7px;
    margin-bottom: 4px;
  }}

  .qa-q {{
    font-weight: 800;
    color: #4c1d95;
    font-size: 6.9pt;
    margin-bottom: 1px;
  }}

  .qa-a {{
    color: #334155;
    font-size: 6.7pt;
    line-height: 1.32;
  }}
</style>
</head>
<body>

  <!-- ====================================================================== -->
  <!-- PAGE 1: INTRO BLUEPRINT + ASYMMETRIC KEY EXCHANGE (01, 02, 03)        -->
  <!-- ====================================================================== -->
  <div class="page-container">
    <div class="page-content">

      <div class="header-bar">
        <div class="title-block">
          <h1>14 CRYPTOGRAPHIC ALGORITHMS: QUANTUM BREACH &amp; REPAIR</h1>
          <div class="subtitle">Study Guide: Mathematical Weaknesses Under Quantum Attacks &amp; NIST PQC Standards</div>
        </div>
        <div class="meta-box">
          <strong>Study Companion &bull; FYP 2026/2027</strong><br>
          Post-Quantum Cryptography Secure Code Reviewer<br>
          Page 1 of 5
        </div>
      </div>

      <div class="banner">
        <strong>THE TWO QUANTUM WEAPONS IN SIMPLE TERMS:</strong>
        <div class="banner-grid">
          <div class="banner-box">
            <strong style="color:#dc2626;">1. Shor's Algorithm (1994) &bull; Complete Collapse of Asymmetric Math</strong>
            <p class="desc" style="margin-top:1px;">
              <strong>How it works simply:</strong> Discovers hidden repeating wave rhythms (period finding) in numbers via Quantum Fourier Transform (QFT). Solves factoring and discrete logarithms in seconds. Completely breaks <strong>RSA, DH, ECDH, ECDSA, DSA, EdDSA, ECC</strong>.
            </p>
          </div>
          <div class="banner-box">
            <strong style="color:#d97706;">2. Grover's Algorithm (1996) &bull; Quadratic Halving of Key Search</strong>
            <p class="desc" style="margin-top:1px;">
              <strong>How it works simply:</strong> Boosts quantum amplitude to search an unsorted list in <em>&radic;N</em> steps. Effectively halves bit security: <strong>AES-128 drops to 64-bit</strong> (insecure), but <strong>AES-256 drops to 128-bit</strong> (still physically unbreakable).
            </p>
          </div>
        </div>
      </div>

      <div class="group-title">
        <span>Group 1: Asymmetric Key Exchange &bull; Broken by Shor's Period-Finding</span>
        <span class="tag">Standard Replacement: NIST FIPS 203 (ML-KEM-768)</span>
      </div>

      <!-- 01. RSA -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">01</span> RSA (Rivest-Shamir-Adleman)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; SHOR FACTORING</span>
            <span class="badge badge-blue">Key Exchange &amp; Encrypt</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> Think of RSA like a lock made by multiplying two secret prime numbers (<span class="math-nowrap">N = p &times; q</span>). Multiplying them is easy, but factoring <em>N</em> back into <em>p</em> and <em>q</em> takes billions of years on classical computers.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Shor's Algorithm Cracks It</div>
              <p class="desc">RSA powers have a repeating remainder: <span class="math-nowrap">f(x) = a<sup>x</sup> mod N</span>.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Quantum Superposition:</span> Shor puts powers into quantum superposition to test all powers simultaneously.</div>
                <div class="math-row"><span class="math-lbl">2. Period Found:</span> QFT locks onto repeating rhythm <span class="math-hl">r</span> where <span class="math-nowrap math-hl">a<sup>r</sup> &equiv; 1 (mod N)</span> in seconds.</div>
                <div class="math-row"><span class="math-lbl">3. Primes Stolen:</span> Fast GCD calculation splits <span class="math-nowrap">p, q = gcd(a<sup>r/2</sup> &plusmn; 1, N)</span>, revealing the private key <em>d</em>!</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 203 (ML-KEM-768) Patches It</div>
              <p class="desc">Replaces whole numbers with high-dimensional 768D polynomial lattices.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. 768D Lattice:</span> Uses polynomial lattice equation: <span class="math-pqc math-nowrap">t = A &middot; s + e (mod q)</span>. Matrix <em>A</em> is public.</div>
                <div class="math-row"><span class="math-lbl">2. Noise Shield:</span> Secret is vector <em>s</em>. Crucially, <em>e</em> is small random error/noise added to every point.</div>
                <div class="math-row"><span class="math-lbl">3. Why Shor Fails:</span> The random noise <em>e</em> wipes out any repeating wave pattern! Shor's QFT has zero rhythm to lock onto.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 02. DH -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">02</span> DH (Diffie-Hellman Key Exchange)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; SHOR DISCRETE LOG</span>
            <span class="badge badge-blue">Key Exchange</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> Two people agree on a shared secret color in public by mixing paints. Classically, an eavesdropper cannot unmix the combined color to recover the private secret exponent.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Shor's Algorithm Cracks It</div>
              <p class="desc">Relies on Discrete Log in <em>Z<sub>p</sub>*</em>: given <span class="math-nowrap">A = g<sup>a</sup> mod p</span>, find exponent <em>a</em>.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. 2D Quantum Wave:</span> Tests function <span class="math-nowrap">f(x<sub>1</sub>, x<sub>2</sub>) = g<sup>x<sub>1</sub></sup> &middot; A<sup>-x<sub>2</sub></sup> mod p</span> across quantum registers.</div>
                <div class="math-row"><span class="math-lbl">2. Period Ratio:</span> Whenever <span class="math-nowrap math-hl">x<sub>1</sub> = a &middot; x<sub>2</sub></span>, <em>f</em> equals 1. QFT extracts the secret ratio instantly.</div>
                <div class="math-row"><span class="math-lbl">3. Exponent Found:</span> Private exponent <span class="math-hl">a</span> is computed in polynomial time <span class="math-nowrap">O((log p)³)</span>.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 203 (ML-KEM-768) Patches It</div>
              <p class="desc">Switches to lattice Key Encapsulation Mechanism (KEM).</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Encapsulate:</span> Alice creates ciphertext: <span class="math-pqc math-nowrap">u = A<sup>T</sup> &middot; r + e<sub>1</sub></span>, <span class="math-pqc math-nowrap">v = t<sup>T</sup> &middot; r + e<sub>2</sub> + Key</span>.</div>
                <div class="math-row"><span class="math-lbl">2. Decapsulate:</span> Bob recovers key using secret vector: <span class="math-pqc math-nowrap">Key = v - s<sup>T</sup> &middot; u</span> (error noise is rounded away).</div>
                <div class="math-row"><span class="math-lbl">3. Security Proof:</span> Breaking this requires solving the Shortest Vector Problem (SVP) in 768 dimensions.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 03. ECDH -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">03</span> ECDH (Elliptic Curve Diffie-Hellman)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; SHOR ON CURVES</span>
            <span class="badge badge-blue">Key Exchange</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> Modern replacement for DH used in WhatsApp and TLS 1.3. Bounces a ball across an algebraic curve. Alice publishes point <span class="math-nowrap">Q<sub>A</sub> = d<sub>A</sub> &middot; G</span>. Classically, counting the bounces is impossible.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Shor's Algorithm Cracks It</div>
              <p class="desc">Curve points form a finite cyclic group: <span class="math-nowrap">y² = x³ + ax + b</span>.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Periodic Group:</span> Bouncing points on elliptic curves forms a finite cyclic group <span class="math-nowrap">(E(F<sub>p</sub>), +)</span>.</div>
                <div class="math-row"><span class="math-lbl">2. Quantum Collapse:</span> Shor evaluates <span class="math-nowrap">x<sub>1</sub>G + x<sub>2</sub>Q<sub>A</sub></span> and extracts private scalar <span class="math-hl math-nowrap">d<sub>A</sub></span> in ~2,330 qubits.</div>
                <div class="math-row"><span class="math-lbl">3. High Vulnerability:</span> Small 256-bit curve keys require fewer qubits to break than 2048-bit RSA!</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 203 (ML-KEM-768) Patches It</div>
              <p class="desc">Leaves continuous 2D curves and enters a 768-dimensional discrete lattice.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Quantum Proof:</span> Verified IND-CCA2 security against active quantum adversaries.</div>
                <div class="math-row"><span class="math-lbl">2. Python &amp; Java:</span> Drop-in synthesized migration using <code>liboqs-python</code> and Bouncy Castle PQC.</div>
                <div class="math-row"><span class="math-lbl">3. Trade-off:</span> Public key expands from 64 bytes (ECDH) to 1,184 bytes (ML-KEM-768).</div>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
    <div class="footer">
      <span>PQC Secure Code Reviewer &bull; Study Guide</span>
      <span>Algorithms 01 &ndash; 03 of 14: Asymmetric Key Exchange</span>
      <span>Page 1 of 5</span>
    </div>
  </div>

  <!-- ====================================================================== -->
  <!-- PAGE 2: DIGITAL SIGNATURES & UNIVERSAL FORGERY (04, 05, 06, 07)       -->
  <!-- ====================================================================== -->
  <div class="page-container">
    <div class="page-content">

      <div class="header-bar">
        <div class="title-block">
          <h1>14 CRYPTOGRAPHIC ALGORITHMS: QUANTUM BREACH &amp; REPAIR</h1>
          <div class="subtitle">Section 2: Digital Signatures &bull; Universal Forgery Risks &amp; Lattice Verification</div>
        </div>
        <div class="meta-box">
          <strong>Study Companion &bull; FYP 2026/2027</strong><br>
          Digital Signatures &amp; Authentication<br>
          Page 2 of 5
        </div>
      </div>

      <div class="banner">
        <strong>WHY DIGITAL SIGNATURE BREACHES ARE CATASTROPHIC:</strong>
        <p class="desc" style="margin-top:1px;">
          When Shor's algorithm cracks a digital signature, it does not just read one message. It <strong>extracts the private signing key <em>d</em> directly from the public key</strong>. The quantum attacker can now sign malware, forge bank transactions, and issue counterfeit TLS certificates that every device on earth will accept as 100% genuine (Universal Forgery).
        </p>
      </div>

      <div class="group-title">
        <span>Group 2: Digital Signatures &bull; Broken by Shor's Hidden Subgroup Solver</span>
        <span class="tag">Standard Replacement: NIST FIPS 204 (ML-DSA-65)</span>
      </div>

      <!-- 04. ECDSA -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">04</span> ECDSA (Elliptic Curve Digital Signature Algorithm)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; SIGNATURE FORGERY</span>
            <span class="badge badge-blue">Digital Signature</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> The digital wax seal used in Bitcoin, Apple Pay, and code signing. Proves author identity using private key <em>d</em> with public point <span class="math-nowrap">Q = d &middot; G</span>.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Shor's Algorithm Cracks It</div>
              <p class="desc">Public key is <span class="math-nowrap">Q = d &middot; G</span>. Signature pair is <em>(r, s)</em>.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Target Public Key:</span> Shor's algorithm targets public key point <span class="math-nowrap">Q = d &middot; G</span> directly.</div>
                <div class="math-row"><span class="math-lbl">2. Private Key Theft:</span> Extracts secret signing scalar <span class="math-hl">d</span> in polynomial time <span class="math-nowrap">O((log n)³)</span>.</div>
                <div class="math-row"><span class="math-lbl">3. Universal Forgery:</span> Attacker can sign malicious software updates; every device will verify it as authentic!</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 204 (ML-DSA-65) Patches It</div>
              <p class="desc">Replaced by Module Short Integer Solution (M-SIS) with aborts.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Lattice Verification:</span> Checks vector length <span class="math-pqc math-nowrap">||z|| &lt; &gamma;<sub>1</sub></span> and verifies hash <span class="math-pqc math-nowrap">w<sub>1</sub> = HighBits(Az - ct)</span>.</div>
                <div class="math-row"><span class="math-lbl">2. Rejection Sampling:</span> Aborts if response vector <em>z</em> leaks any statistical trace of private key <em>s</em>.</div>
                <div class="math-row"><span class="math-lbl">3. Hardness:</span> Forgery requires solving Module Short Integer Solution (M-SIS) in 1,000+ dimensions.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 05. DSA -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">05</span> DSA (Digital Signature Algorithm)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; SHOR DISCRETE LOG</span>
            <span class="badge badge-blue">Digital Signature</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> The original 1994 US Government FIPS 186 signature standard. Uses prime numbers and modular arithmetic (<span class="math-nowrap">y = g<sup>x</sup> mod p</span>).
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Shor's Algorithm Cracks It</div>
              <p class="desc">Public key is <span class="math-nowrap">y = g<sup>x</sup> mod p</span>. Private key is secret exponent <em>x</em>.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Discrete Logarithm:</span> Public key is <span class="math-nowrap">y = g<sup>x</sup> mod p</span>. Private key is secret exponent <em>x</em>.</div>
                <div class="math-row"><span class="math-lbl">2. Shor's Solution:</span> Shor's QFT solves <span class="math-hl math-nowrap">x = log<sub>g</sub> y mod p</span> in polynomial time.</div>
                <div class="math-row"><span class="math-lbl">3. Forgery:</span> With <em>x</em> known, valid signatures <span class="math-nowrap">s = k<sup>-1</sup>(H(m) + xr)</span> are forged effortlessly.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 204 (ML-DSA-65) Patches It</div>
              <p class="desc">Upgrades 1D modular math to polynomial ring matrices.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Java / Python Fix:</span> Replaces <code>SHA256withDSA</code> with Bouncy Castle <code>ML-DSA-65</code>.</div>
                <div class="math-row"><span class="math-lbl">2. Security Level:</span> Meets NIST Security Category 3 (equivalent to 192-bit quantum-safe security).</div>
                <div class="math-row"><span class="math-lbl">3. Signature Size:</span> Signature expands from 48 bytes (DSA) to 3,309 bytes (ML-DSA-65).</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 06. EdDSA -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">06</span> EdDSA (Edwards-curve Digital Signature, e.g., Ed25519)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; CURVE DISCRETE LOG</span>
            <span class="badge badge-blue">Digital Signature</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> Modern, bulletproof signature used in OpenSSH and TLS 1.3. Immune to classical side-channel timing attacks, but still built on a circular curve group!
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Shor's Algorithm Cracks It</div>
              <p class="desc">Uses Twisted Edwards curve <span class="math-nowrap">-x² + y² = 1 - dx²y²</span>. Public key is <span class="math-nowrap">A = s &middot; B</span>.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Side-Channel Trap:</span> Classical constant-time code provides <strong>zero defense against quantum Shor</strong>!</div>
                <div class="math-row"><span class="math-lbl">2. Cyclic Point Group:</span> Twisted Edwards curve points still form a cyclic group of prime order <em>l</em>.</div>
                <div class="math-row"><span class="math-lbl">3. Private Key Stolen:</span> Shor's period-finding solves <span class="math-hl math-nowrap">A = s &middot; B</span>, extracting private scalar <em>s</em>.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 204 (ML-DSA-65) Patches It</div>
              <p class="desc">Migrates signing to ML-DSA-65, preserving deterministic execution.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Deterministic Nonce:</span> Generates pseudo-random mask via SHAKE-256 to stop leakage.</div>
                <div class="math-row"><span class="math-lbl">2. National Mandate:</span> Mandated by US CNSA 2.0 for all government software by 2030.</div>
                <div class="math-row"><span class="math-lbl">3. Agility:</span> Code reviewer synthesizes clean replacement for <code>ed25519.SigningKey</code>.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 07. ECC -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">07</span> ECC (Generic Elliptic Curve Cryptography)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; HIDDEN SUBGROUP</span>
            <span class="badge badge-blue">Generic Curve Ops</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> Umbrella term for any generic curve (secp256r1, prime256v1, brainpool) used for hybrid encryption (ECIES) or key generation in codebases.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Shor's Algorithm Cracks It</div>
              <p class="desc">The Hidden Subgroup Problem (HSP) is solved for ALL finite abelian groups.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Group Structure:</span> Every elliptic curve group <em>E(F<sub>q</sub>)</em> is isomorphic to cyclic groups.</div>
                <div class="math-row"><span class="math-lbl">2. Universal Flaw:</span> No curve choice, field size, or twisting can escape Shor's HSP solver.</div>
                <div class="math-row"><span class="math-lbl">3. Complete Purge:</span> All generic ECC key generation must be detected and upgraded.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; Contextual Patch (ML-KEM-768 or ML-DSA-65)</div>
              <p class="desc">Our tool checks AST context to determine exact cryptographic intent.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. If Key Agreement:</span> Routes migration to <strong>ML-KEM-768</strong> (NIST FIPS 203).</div>
                <div class="math-row"><span class="math-lbl">2. If Digital Signing:</span> Routes migration to <strong>ML-DSA-65</strong> (NIST FIPS 204).</div>
                <div class="math-row"><span class="math-lbl">3. AST Visitor:</span> Deterministic AST traversal inspects parent method calls to choose correct fix.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
    <div class="footer">
      <span>PQC Secure Code Reviewer &bull; Study Guide</span>
      <span>Algorithms 04 &ndash; 07 of 14: Digital Signatures &amp; Authentication</span>
      <span>Page 2 of 5</span>
    </div>
  </div>

  <!-- ====================================================================== -->
  <!-- PAGE 3: SYMMETRIC BLOCK CIPHERS & COLLISION PITFALLS (08, 09, 10, 11)   -->
  <!-- ====================================================================== -->
  <div class="page-container">
    <div class="page-content">

      <div class="header-bar">
        <div class="title-block">
          <h1>14 CRYPTOGRAPHIC ALGORITHMS: QUANTUM BREACH &amp; REPAIR</h1>
          <div class="subtitle">Section 3: Symmetric Block Ciphers &bull; Grover Halving &amp; 64-Bit Collision Pitfalls</div>
        </div>
        <div class="meta-box">
          <strong>Study Companion &bull; FYP 2026/2027</strong><br>
          Symmetric Block Ciphers<br>
          Page 3 of 5
        </div>
      </div>

      <div class="banner">
        <strong>THE TWO DIFFERENT ATTACK TYPES ON SYMMETRIC CIPHERS:</strong>
        <div class="banner-grid">
          <div class="banner-box">
            <strong style="color:#d97706;">1. Quantum Key Halving (Grover's &radic;N)</strong>
            <p class="desc" style="margin-top:1px;">
              Grover speeds up key search from <em>2<sup>K</sup></em> to <em>2<sup>K/2</sup></em>. 56-bit DES drops to 28-bit (cracked in milliseconds!). 128-bit AES drops to 64-bit (vulnerable to nation-states). 256-bit AES drops to 128-bit (completely safe).
            </p>
          </div>
          <div class="banner-box">
            <strong style="color:#dc2626;">2. Small Block Birthday Collisions (Sweet32)</strong>
            <p class="desc" style="margin-top:1px;">
              Ciphers with 64-bit blocks (DES, 3DES, Blowfish) collide after encrypting only <em>2<sup>32</sup></em> blocks (32 GB). In CBC mode, this collision leaks plaintext bytes without needing any quantum computer!
            </p>
          </div>
        </div>
      </div>

      <div class="group-title">
        <span>Group 3: Symmetric Block Ciphers &bull; Quantum Halving &amp; Block Collisions</span>
        <span class="tag">Standard Replacement: AES-256-GCM (NIST SP 800-38D)</span>
      </div>

      <!-- 08. AES-128 -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">08</span> AES-128 (Advanced Encryption Standard &ndash; 128-bit)</div>
          <div class="badge-row">
            <span class="badge badge-amber">MEDIUM &bull; GROVER HALVING</span>
            <span class="badge badge-blue">Symmetric Block</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> The standard vault lock used everywhere. Classical computers must test 2<sup>128</sup> combinations (impossible). Grover's algorithm acts like a quantum metal detector.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Grover's Algorithm Weakens It</div>
              <p class="desc">Key search space is <span class="math-nowrap">2<sup>128</sup></span>. Grover rotates quantum states.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Grover Halving:</span> Amplitude amplification searches keys in <span class="math-hl math-nowrap">&radic;(2<sup>128</sup>) = 2<sup>64</sup></span> operations.</div>
                <div class="math-row"><span class="math-lbl">2. Risk Level:</span> 2<sup>64</sup> calculations is within reach of nation-state distributed supercomputing grids.</div>
                <div class="math-row"><span class="math-lbl">3. Deprecated:</span> Deprecated for post-quantum data by NSA CNSA 2.0 and NIST guidelines.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST SP 800-38D (AES-256-GCM) Patches It</div>
              <p class="desc">Doubles key length to 256 bits with Galois Counter Mode (GCM).</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Quantum Floor:</span> Grover cuts 256 bits to <span class="math-pqc">&radic;(2<sup>256</sup>) = 2<sup>128</sup></span> (unbreakable forever).</div>
                <div class="math-row"><span class="math-lbl">2. Authentication:</span> GCM adds a 128-bit authentication tag, stopping tampering.</div>
                <div class="math-row"><span class="math-lbl">3. Zero Cost:</span> Hardware AES-NI instructions execute at full bus speeds.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 09. DES -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">09</span> DES (Data Encryption Standard)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; INSTANT COLLAPSE</span>
            <span class="badge badge-blue">Symmetric Block</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> 1977 IBM cipher using a 16-round Feistel network with a tiny 56-bit key. Classically broken in 1999 in 22 hours. In quantum, it is instantly crushed.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Quantum Grover's Algorithm Cracks It</div>
              <p class="desc">Tiny 56-bit key and obsolete 64-bit Feistel block design.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Quantum Collapse:</span> Grover cuts 56-bit search down to <span class="math-hl math-nowrap">&radic;(2<sup>56</sup>) = 2<sup>28</sup></span> operations.</div>
                <div class="math-row"><span class="math-lbl">2. Cracked Instantly:</span> 2<sup>28</sup> is only 268 million operations &mdash; cracked in <strong>&lt; 0.05 seconds</strong>!</div>
                <div class="math-row"><span class="math-lbl">3. Double Weakness:</span> Small 64-bit blocks also suffer Sweet32 collision attacks.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST SP 800-38D (AES-256-GCM) Patches It</div>
              <p class="desc">Replaces Feistel cipher with 128-bit block SPN and 256-bit key.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Key Expansion:</span> Key space expands by <span class="math-pqc">2<sup>200</sup> times</span>.</div>
                <div class="math-row"><span class="math-lbl">2. Remediation:</span> Code reviewer rewrites <code>DES.new()</code> to <code>AES.new(MODE_GCM)</code>.</div>
                <div class="math-row"><span class="math-lbl">3. Speed Boost:</span> Executes 10&times; faster than software DES emulation on modern CPUs.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 10. 3DES -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">10</span> 3DES (Triple-DES / DESede)</div>
          <div class="badge-row">
            <span class="badge badge-red">HIGH &bull; SWEET32 + GROVER</span>
            <span class="badge badge-blue">Symmetric Block</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> Legacy banking cipher running DES 3 times: <span class="math-nowrap">C = E<sub>K1</sub>(D<sub>K2</sub>(E<sub>K3</sub>(P)))</span>. Provides only 112 effective key bits due to meet-in-the-middle attacks.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Grover &amp; Sweet32 Break It</div>
              <p class="desc">112-bit effective key with legacy 64-bit block size.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Grover Key Halving:</span> Cuts 112-bit effective key to <span class="math-hl math-nowrap">&radic;(2<sup>112</sup>) = 2<sup>56</sup></span> (as weak as DES!).</div>
                <div class="math-row"><span class="math-lbl">2. Sweet32 Flaw:</span> 64-bit blocks collide after 2<sup>32</sup> blocks (32 GB), leaking plaintext bytes in CBC.</div>
                <div class="math-row"><span class="math-lbl">3. NIST Disallowed:</span> Formally banned by NIST SP 800-131A since 2023.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST SP 800-38D (AES-256-GCM) Patches It</div>
              <p class="desc">Completely replaces 64-bit blocks with 128-bit blocks and authenticated GCM.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Birthday Bound:</span> Pushes collision threshold from 32 GB to over 2<sup>64</sup> blocks.</div>
                <div class="math-row"><span class="math-lbl">2. Automated Fix:</span> Replaces Java <code>Cipher.getInstance("DESede/CBC/...")</code>.</div>
                <div class="math-row"><span class="math-lbl">3. Latency:</span> Reduces encryption overhead by up to 80% in high-volume services.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 11. Blowfish -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">11</span> Blowfish</div>
          <div class="badge-row">
            <span class="badge badge-red">HIGH &bull; 64-BIT BLOCK COLLISION</span>
            <span class="badge badge-blue">Symmetric Block</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> 1993 cipher with keys up to 448 bits, popular in OpenVPN and password vaults. Even with huge keys, it is fatally trapped by its 64-bit block size!
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Birthday Collision (Sweet32) Breaks It</div>
              <p class="desc">64-bit block encrypts 8 bytes at a time in CBC mode.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Birthday Bound:</span> After encrypting 2<sup>32</sup> blocks, ciphertext blocks collide: <span class="math-hl math-nowrap">C<sub>i</sub> = C<sub>j</sub></span>.</div>
                <div class="math-row"><span class="math-lbl">2. Plaintext Leak:</span> CBC math yields: <span class="math-nowrap">P<sub>i</sub> &oplus; P<sub>j</sub> = C<sub>i-1</sub> &oplus; C<sub>j-1</sub></span> (leaks HTTP cookies!).</div>
                <div class="math-row"><span class="math-lbl">3. CVE-2016-2183:</span> Real-world Sweet32 exploit demonstrated recovering secret session tokens.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST SP 800-38D (AES-256-GCM) Patches It</div>
              <p class="desc">Replaces 64-bit block cipher with modern 128-bit block authenticated AES.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Safe Volume:</span> Safely encrypts up to 2<sup>39</sup> bytes under a single key.</div>
                <div class="math-row"><span class="math-lbl">2. PCI-DSS 4.0:</span> Satisfies modern banking security mandates.</div>
                <div class="math-row"><span class="math-lbl">3. AST Patch:</span> Migrates Python <code>Blowfish.new(key)</code> to <code>AES.new(key, MODE_GCM)</code>.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
    <div class="footer">
      <span>PQC Secure Code Reviewer &bull; Study Guide</span>
      <span>Algorithms 08 &ndash; 11 of 14: Symmetric Block Ciphers</span>
      <span>Page 3 of 5</span>
    </div>
  </div>

  <!-- ====================================================================== -->
  <!-- PAGE 4: STREAM CIPHER, HASH FUNCTIONS & DEVELOPER RULES (12, 13, 14)   -->
  <!-- ====================================================================== -->
  <div class="page-container">
    <div class="page-content">

      <div class="header-bar">
        <div class="title-block">
          <h1>14 CRYPTOGRAPHIC ALGORITHMS: QUANTUM BREACH &amp; REPAIR</h1>
          <div class="subtitle">Section 4: Stream Ciphers, Cryptographic Hash Functions &amp; PQC Migration Checklist</div>
        </div>
        <div class="meta-box">
          <strong>Study Companion &bull; FYP 2026/2027</strong><br>
          Stream Ciphers &amp; Hashing<br>
          Page 4 of 5
        </div>
      </div>

      <div class="banner">
        <strong>HASH FUNCTIONS &amp; STREAM CIPHERS UNDER QUANTUM ATTACK:</strong>
        <p class="desc" style="margin-top:1px;">
          For hash functions, Grover reduces <em>preimage</em> search to <em>&radic;N</em>, while the <strong>Brassard-H&oslash;yer-Tapp (BHT) algorithm</strong> finds <em>collisions</em> in <em>O(N<sup>1/3</sup>)</em> quantum queries. For stream ciphers, key-scheduling flaws produce statistical biases that quantum computers exploit to recover internal state registers.
        </p>
      </div>

      <div class="group-title">
        <span>Group 4: Stream Ciphers &amp; Hash Functions &bull; Statistical Bias &amp; Collisions</span>
        <span class="tag">Standards: ChaCha20-Poly1305 &bull; NIST FIPS 202 (SHA-3 / SHA-512)</span>
      </div>

      <!-- 12. RC4 -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">12</span> RC4 (Rivest Cipher 4 / ARCFOUR)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; STATISTICAL BIAS</span>
            <span class="badge badge-blue">Stream Cipher</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> Ultra-fast byte stream cipher designed in 1987. Once protected 50% of TLS and Wi-Fi WEP. Generates a pseudo-random keystream by shuffling a 256-byte deck.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Statistical Biases &amp; Grover Break It</div>
              <p class="desc">Key Scheduling Algorithm (KSA) does not shuffle randomly enough.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. 2nd Byte Bias:</span> Probability of keystream byte 2 being zero is <span class="math-hl math-nowrap">2/256</span> (double expected rate!).</div>
                <div class="math-row"><span class="math-lbl">2. Key Leakage:</span> Early keystream bytes leak secret key bytes; cracked Wi-Fi WEP in 5 minutes.</div>
                <div class="math-row"><span class="math-lbl">3. Quantum Speedup:</span> Grover accelerates reconstructing the 256-byte internal state array.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; Replacement: ChaCha20-Poly1305 (RFC 8439) or AES-256-GCM</div>
              <p class="desc">Upgrades to modern authenticated stream cipher with zero statistical bias.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Quarter-Round:</span> 20 rounds of Add-Rotate-Xor eliminate all keystream correlation.</div>
                <div class="math-row"><span class="math-lbl">2. Poly1305 MAC:</span> Adds 128-bit one-time authenticator tag for integrity.</div>
                <div class="math-row"><span class="math-lbl">3. Remediation:</span> Automatically replaces <code>Crypto.Cipher.ARC4</code>.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 13. MD5 -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">13</span> MD5 (Message Digest 5)</div>
          <div class="badge-row">
            <span class="badge badge-red">CRITICAL &bull; COLLISION COLLAPSE</span>
            <span class="badge badge-blue">Cryptographic Hash</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> 128-bit hash function from 1991. Takes any input and generates a 32-character digital fingerprint. Widely misused for passwords and file integrity.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Wang Differential Attacks &amp; Quantum BHT Break It</div>
              <p class="desc">128-bit Merkle-Damg&aring;rd construction is completely broken.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Classical Collision:</span> Wang et al. synthesized identical collision hashes in <em>2<sup>39</sup></em> operations.</div>
                <div class="math-row"><span class="math-lbl">2. Quantum BHT:</span> Quantum BHT algorithm finds collisions in <span class="math-hl math-nowrap">O(2<sup>128/3</sup>) = 2<sup>42.6</sup></span> queries.</div>
                <div class="math-row"><span class="math-lbl">3. Preimage Cut:</span> Grover cuts finding the original input from 2<sup>128</sup> to <span class="math-hl math-nowrap">2<sup>64</sup></span> operations.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 202 (SHA-3-256 / SHA-512) Patches It</div>
              <p class="desc">Upgrades to NIST FIPS 202 Sponge Construction (Keccak-<em>f</em>[1600]).</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Sponge Security:</span> Eliminates all Merkle-Damg&aring;rd length-extension vulnerabilities.</div>
                <div class="math-row"><span class="math-lbl">2. Quantum Margin:</span> 128-bit quantum collision resistance and 256-bit classical resistance.</div>
                <div class="math-row"><span class="math-lbl">3. AST Drop-in:</span> Replaces <code>hashlib.md5()</code> with <code>hashlib.sha3_256()</code>.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 14. SHA-1 -->
      <div class="algo-card">
        <div class="algo-header">
          <div class="algo-name"><span class="algo-num">14</span> SHA-1 (Secure Hash Algorithm 1)</div>
          <div class="badge-row">
            <span class="badge badge-red">HIGH &bull; SHATTERED COLLISION</span>
            <span class="badge badge-blue">Cryptographic Hash</span>
          </div>
        </div>
        <div class="algo-body">
          <div class="analogy-bar">
            <strong>Simple Analogy:</strong> 160-bit hash published by NSA in 1995. Historically used in Git commit trees, SSL certificates, and PGP signatures. Broken by Google in 2017.
          </div>
          <div class="algo-cols">
            <div class="info-pane pane-red">
              <div class="pane-title">&times; How Google SHAttered &amp; Quantum BHT Break It</div>
              <p class="desc">160-bit Merkle-Damg&aring;rd hash suffers from differential path flaws.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Google SHAttered:</span> Created two distinct PDF files with the exact same SHA-1 hash in 2<sup>63</sup> steps.</div>
                <div class="math-row"><span class="math-lbl">2. Quantum BHT:</span> Quantum search finds collisions in <span class="math-hl math-nowrap">O(2<sup>160/3</sup>) &approx; 2<sup>53.3</sup></span> queries.</div>
                <div class="math-row"><span class="math-lbl">3. Preimage Loss:</span> Grover reduces preimage inversion from 2<sup>160</sup> to <span class="math-hl math-nowrap">2<sup>80</sup></span> operations.</div>
              </div>
            </div>
            <div class="info-pane pane-green">
              <div class="pane-title">&check; How NIST FIPS 202 (SHA-3-256 / SHA-512) Patches It</div>
              <p class="desc">Migrates digests to SHA-3-256 or SHA-512, restoring collision security.</p>
              <div class="math-block">
                <div class="math-row"><span class="math-lbl">1. Permutation:</span> 24 rounds of state permutation over a 1600-bit internal state.</div>
                <div class="math-row"><span class="math-lbl">2. Git Future:</span> Fully aligned with Git modern object format migration.</div>
                <div class="math-row"><span class="math-lbl">3. Auto Patch:</span> Replaces <code>hashlib.sha1()</code> and Java <code>MessageDigest.getInstance("SHA-1")</code>.</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Developer Checklist Box -->
      <div class="banner" style="background:#eff6ff; border-left:4px solid #2563eb; margin-top:4px;">
        <strong style="color:#1e40af;">THE 3 GOLDEN RULES OF POST-QUANTUM CODE REVIEW:</strong>
        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:6px; margin-top:2px; font-size:6.7pt;">
          <div style="background:#fff; padding:3px 5px; border-radius:3px; border:1px solid #bfdbfe;">
            <strong>Rule 1: Asymmetric Math</strong><br>
            If it does key exchange &rarr; <strong>ML-KEM-768</strong>.<br>
            If it signs/authenticates &rarr; <strong>ML-DSA-65</strong>.<br>
            <em>(No prime or curve math survives Shor!)</em>
          </div>
          <div style="background:#fff; padding:3px 5px; border-radius:3px; border:1px solid #bfdbfe;">
            <strong>Rule 2: Symmetric Vaults</strong><br>
            Double all key sizes to <strong>256-bit</strong>.<br>
            Always use <strong>AES-256-GCM</strong>.<br>
            <em>(Purges 64-bit blocks &amp; halts Grover!)</em>
          </div>
          <div style="background:#fff; padding:3px 5px; border-radius:3px; border:1px solid #bfdbfe;">
            <strong>Rule 3: Hashing &amp; Passwords</strong><br>
            Use <strong>SHA-3-256 / SHA-512</strong>.<br>
            For passwords, use <strong>Argon2id</strong>.<br>
            <em>(Destroys BHT &amp; length-extension!)</em>
          </div>
        </div>
      </div>

    </div>
    <div class="footer">
      <span>PQC Secure Code Reviewer &bull; Study Guide</span>
      <span>Algorithms 12 &ndash; 14 of 14: Stream Ciphers &amp; Hash Functions</span>
      <span>Page 4 of 5</span>
    </div>
  </div>

  <!-- ====================================================================== -->
  <!-- PAGE 5: MASTER 14-ALGORITHM MATRIX & PROPOSAL DEFENSE PREP             -->
  <!-- ====================================================================== -->
  <div class="page-container">
    <div class="page-content">

      <div class="header-bar">
        <div class="title-block">
          <h1>14 CRYPTOGRAPHIC ALGORITHMS: QUANTUM BREACH &amp; REPAIR</h1>
          <div class="subtitle">Section 5: Master Reference Matrix &amp; Proposal Defense Q&amp;A Cheat Sheet</div>
        </div>
        <div class="meta-box">
          <strong>Study Companion &bull; FYP 2026/2027</strong><br>
          Master Taxonomy &amp; Defense Prep<br>
          Page 5 of 5
        </div>
      </div>

      <div class="group-title">
        <span>Master Reference: The 14 Cryptographic Algorithms at a Glance</span>
        <span class="tag">Ground-Truth Taxonomy in pqc_agent/tools.py</span>
      </div>

      <table class="matrix-table">
        <thead>
          <tr>
            <th style="width:4%; text-align:center;">#</th>
            <th style="width:11%;">Algorithm</th>
            <th style="width:12%;">Category</th>
            <th style="width:19%;">Classical Math Lock</th>
            <th style="width:18%;">Quantum Weapon</th>
            <th style="width:16%;">Why It Collapses</th>
            <th style="width:20%;">Official NIST PQC Patch</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td style="text-align:center; font-weight:bold;">01</td>
            <td><strong>RSA</strong></td>
            <td>Key Exchange / Enc</td>
            <td>Factoring (<em>N = p &times; q</em>)</td>
            <td>Shor's Period-Finding</td>
            <td>QFT finds period <em>r</em> &rarr; factors <em>N</em></td>
            <td><strong style="color:#15803d;">ML-KEM-768 (FIPS 203)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">02</td>
            <td><strong>DH</strong></td>
            <td>Key Exchange</td>
            <td>Discrete Log in <em>Z<sub>p</sub>*</em></td>
            <td>Shor's Discrete Log</td>
            <td>2D wave QFT extracts exponent <em>a</em></td>
            <td><strong style="color:#15803d;">ML-KEM-768 (FIPS 203)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">03</td>
            <td><strong>ECDH</strong></td>
            <td>Key Exchange</td>
            <td>Curve Point Multiply</td>
            <td>Shor on Abelian Groups</td>
            <td>Solves point <em>Q = dG</em> in ~2,330 qubits</td>
            <td><strong style="color:#15803d;">ML-KEM-768 (FIPS 203)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">04</td>
            <td><strong>ECDSA</strong></td>
            <td>Digital Signature</td>
            <td>Scalar Multiplication</td>
            <td>Shor's Key Extraction</td>
            <td>Recovers private <em>d</em> from public <em>Q</em></td>
            <td><strong style="color:#15803d;">ML-DSA-65 (FIPS 204)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">05</td>
            <td><strong>DSA</strong></td>
            <td>Digital Signature</td>
            <td>Modular Exponentiation</td>
            <td>Shor's Discrete Log</td>
            <td>Solves <em>x = log<sub>g</sub> y mod p</em></td>
            <td><strong style="color:#15803d;">ML-DSA-65 (FIPS 204)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">06</td>
            <td><strong>EdDSA</strong></td>
            <td>Digital Signature</td>
            <td>Twisted Edwards Curve</td>
            <td>Shor's Group Solver</td>
            <td>Cyclic point group solved under QFT</td>
            <td><strong style="color:#15803d;">ML-DSA-65 (FIPS 204)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">07</td>
            <td><strong>ECC</strong></td>
            <td>Generic Curve Ops</td>
            <td>Hidden Subgroup Problem</td>
            <td>Shor's HSP Solver</td>
            <td>All finite abelian groups collapsed</td>
            <td><strong style="color:#15803d;">ML-KEM / ML-DSA</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">08</td>
            <td><strong>AES-128</strong></td>
            <td>Symmetric Block</td>
            <td>10-Round SPN (2<sup>128</sup> keys)</td>
            <td>Grover Amplitude Search</td>
            <td>Halves bits: 2<sup>128</sup> &rarr; 2<sup>64</sup> (risky)</td>
            <td><strong style="color:#1e40af;">AES-256-GCM (SP 800-38D)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">09</td>
            <td><strong>DES</strong></td>
            <td>Symmetric Block</td>
            <td>16-Round Feistel (56-bit)</td>
            <td>Grover + Deep Crack</td>
            <td>Cuts to 2<sup>28</sup> (cracks in &lt;0.05s)</td>
            <td><strong style="color:#1e40af;">AES-256-GCM</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">10</td>
            <td><strong>3DES</strong></td>
            <td>Symmetric Block</td>
            <td>3&times; DES (112-bit eff.)</td>
            <td>Grover + Sweet32</td>
            <td>Cuts to 2<sup>56</sup>; 64-bit blocks collide</td>
            <td><strong style="color:#1e40af;">AES-256-GCM</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">11</td>
            <td><strong>Blowfish</strong></td>
            <td>Symmetric Block</td>
            <td>Variable key (64-bit block)</td>
            <td>Sweet32 Birthday Attack</td>
            <td>Collides at 2<sup>32</sup> blocks; leaks data</td>
            <td><strong style="color:#1e40af;">AES-256-GCM</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">12</td>
            <td><strong>RC4</strong></td>
            <td>Stream Cipher</td>
            <td>256-Byte Permutation</td>
            <td>Keystream Statistical Bias</td>
            <td>Byte 2 bias (2/256); state cracked</td>
            <td><strong style="color:#1e40af;">AES-256-GCM / ChaCha20</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">13</td>
            <td><strong>MD5</strong></td>
            <td>Cryptographic Hash</td>
            <td>128-Bit Merkle-Damg&aring;rd</td>
            <td>Wang Attack + Grover BHT</td>
            <td>Quantum collision in 2<sup>42.6</sup> steps</td>
            <td><strong style="color:#9333ea;">SHA-3-256 / SHA-512 (FIPS 202)</strong></td>
          </tr>
          <tr>
            <td style="text-align:center; font-weight:bold;">14</td>
            <td><strong>SHA-1</strong></td>
            <td>Cryptographic Hash</td>
            <td>160-Bit Merkle-Damg&aring;rd</td>
            <td>Google SHAttered + BHT</td>
            <td>Quantum collision in 2<sup>53.3</sup> steps</td>
            <td><strong style="color:#9333ea;">SHA-3-256 / SHA-512 (FIPS 202)</strong></td>
          </tr>
        </tbody>
      </table>

      <!-- Proposal Defense Panel Q&A Cheat Sheet -->
      <div class="group-title" style="margin-top:6px;">
        <span>FYP Proposal Defense: Top 3 Panel Questions &amp; How to Answer Confidently</span>
        <span class="tag">High-Impact Defense Prep</span>
      </div>

      <div class="qa-card">
        <div class="qa-q">Q1: "Why can't we just make RSA or ECC keys bigger (e.g., RSA-8192 or ECC-521) instead of using PQC?"</div>
        <div class="qa-a">
          <strong>Model Answer:</strong> "Because Shor's algorithm solves factoring and discrete logs in <em>polynomial time</em> <em>O((log N)³)</em>. Increasing the key size only increases quantum computation by a small fraction. An 8192-bit RSA key would only take a quantum computer a few minutes longer to crack, while making classical mobile devices painfully slow. Lattices (ML-KEM) change the fundamental math problem so Shor's wave detection cannot work at all."
        </div>
      </div>

      <div class="qa-card">
        <div class="qa-q">Q2: "Why do we replace AES-128 with AES-256 if Grover only halves the key size?"</div>
        <div class="qa-a">
          <strong>Model Answer:</strong> "Grover reduces the effective search space from 2<sup>128</sup> to 2<sup>64</sup> operations. A nation-state adversary with thousands of quantum-assisted supercomputers could reach 2<sup>64</sup>. But when we upgrade to AES-256, Grover halves it to 2<sup>128</sup>. Trying 2<sup>128</sup> keys would require more energy than boiling the earth's oceans, making AES-256 permanently safe against any quantum attack."
        </div>
      </div>

      <div class="qa-card">
        <div class="qa-q">Q3: "What is the biggest operational challenge when migrating code from ECDSA to ML-DSA?"</div>
        <div class="qa-a">
          <strong>Model Answer:</strong> "The primary challenge is <em>signature expansion overhead</em>. An ECDSA signature is only 64 bytes, whereas an ML-DSA-65 signature is 3,309 bytes (over 50 times larger). In network protocols and embedded hardware, this requires packet re-fragmentation and buffer adjustments, which is why our automated code reviewer also validates memory buffer allocations."
        </div>
      </div>

    </div>
    <div class="footer">
      <span>PQC Secure Code Reviewer &bull; Study Guide</span>
      <span>Master Reference Matrix &amp; Proposal Defense Q&amp;A</span>
      <span>Page 5 of 5</span>
    </div>
  </div>

</body>
</html>
"""

HTML_FILE.write_text(html_content, encoding="utf-8")
print(f"[OK] Generated Study Guide HTML: {HTML_FILE}")

cmd = [
    EDGE_EXE,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={PDF_FILE}",
    str(HTML_FILE.resolve()),
]

print(f"[RUNNING] Compiling 5-Page Publication Study Guide PDF via Microsoft Edge headless...")
result = subprocess.run(cmd, capture_output=True, text=True)

if PDF_FILE.exists() and PDF_FILE.stat().st_size > 0:
    size_kb = PDF_FILE.stat().st_size / 1024
    print(f"[SUCCESS] PDF Generated: {PDF_FILE} ({size_kb:.1f} KB)")
    try:
        shutil.copy2(PDF_FILE, DOWNLOADS_FYP_PDF)
        print(f"[COPIED] Copied to Downloads/fyp: {DOWNLOADS_FYP_PDF}")
    except Exception as e:
        print(f"[WARN] Could not copy to Downloads/fyp: {e}")

    pdf_bytes = PDF_FILE.read_bytes()
    page_matches = re.findall(rb"/Type\s*/Page\b", pdf_bytes)
    page_count = len(page_matches)
    print(f"[INFO] Verified Page Count: {page_count} page(s)")
else:
    print(f"[ERROR] Failed to generate PDF: {result.stderr}")
    sys.exit(1)
