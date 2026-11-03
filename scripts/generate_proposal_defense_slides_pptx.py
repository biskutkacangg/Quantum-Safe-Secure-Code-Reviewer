# ============================================================
# scripts/generate_proposal_defense_slides_pptx.py
# Generates a Publication-Grade, Academic Light Theme Presentation Deck
# Specially crafted for University Lecturers & Canva Import
# Theme: Clean Academic Executive (Crisp White / Deep Navy / Royal Blue)
# Project: Post-Quantum Cryptography-Based Secure Code Review Tool
# Matching all 16 Slides & Partitions 1-to-1
# Student: LUQMANUL HAKIM BIN HANAFI (083731)
# Supervisor: DR. NAZIRAH ABD HAMID • UniSZA
# ============================================================

import os
import shutil
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

SCRIPTS_DIR = Path(__file__).resolve().parent
WORKSPACE = SCRIPTS_DIR.parent
FYP_DIR = WORKSPACE / "fyp"
OUTPUT_DIR = FYP_DIR / "02_Presentation_and_Pitch"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
NEWS_ASSETS_DIR = OUTPUT_DIR / "news_assets"


PPTX_FILE = OUTPUT_DIR / "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx"
DOWNLOADS_DIR = Path.home() / "Downloads"
DOWNLOADS_FYP_DIR = DOWNLOADS_DIR / "fyp"
DOWNLOADS_FYP_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADS_PPTX = DOWNLOADS_DIR / "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx"
DOWNLOADS_FYP_PPTX = DOWNLOADS_FYP_DIR / "FYP_Proposal_Defense_Quantum_Safe_Reviewer_Slides.pptx"

# ── Elegant Academic Light Theme Color Palette ──
SLIDE_BG      = RGBColor(248, 250, 252)   # #f8fafc (Crisp Slate White)
WHITE         = RGBColor(255, 255, 255)   # #ffffff
CARD_BG       = RGBColor(255, 255, 255)   # #ffffff
NAVY_PRIMARY  = RGBColor(15, 23, 42)      # #0f172a (Deep Executive Navy)
BLUE_HEADER   = RGBColor(30, 58, 138)     # #1e3a8a (Royal University Blue)
BLUE_ACCENT   = RGBColor(37, 99, 235)     # #2563eb
CYAN_ACCENT   = RGBColor(2, 132, 199)     # #0284c7
EMERALD_GREEN = RGBColor(5, 150, 105)     # #059669
ROSE_RED      = RGBColor(220, 38, 38)     # #dc2626
AMBER_WARN    = RGBColor(217, 119, 6)     # #d97706
PURPLE_ACCENT = RGBColor(109, 40, 217)    # #6d28d9

TEXT_TITLE    = RGBColor(15, 23, 42)      # #0f172a
TEXT_BODY     = RGBColor(51, 65, 85)      # #334155 (Dark Charcoal for High Contrast)
TEXT_MUTED    = RGBColor(100, 116, 139)   # #64748b
BORDER_LIGHT  = RGBColor(203, 213, 225)   # #cbd5e1
BORDER_BLUE   = RGBColor(147, 197, 253)   # #93c5fd
TABLE_HDR_BG  = RGBColor(30, 58, 138)     # #1e3a8a
TABLE_ALT_BG  = RGBColor(241, 245, 249)   # #f1f5f9

STUDENT_NAME  = "LUQMANUL HAKIM BIN HANAFI"
MATRIX_NO     = "083731"
SV_NAME       = "DR. NAZIRAH ABD HAMID"
FACULTY       = "Faculty of Informatics & Computing • Universiti Sultan Zainal Abidin (UniSZA)"
PROJECT_TITLE = "POST-QUANTUM CRYPTOGRAPHY-BASED SECURE CODE REVIEW TOOL"
SHORT_TITLE   = "PQC SECURE CODE REVIEWER FOR AGENTIC DEVSECOPS"

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = SLIDE_BG
        bg.line.fill.background()
        
        # Subtle Top Navy Accent Stripe
        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.08))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = BLUE_ACCENT
        stripe.line.fill.background()
        return bg

    def add_standard_header(slide, title_text, subtitle_text, category_text, slide_num_str):
        # Header Top Meta
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.25), Inches(8.5), Inches(0.4))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = "PROPOSAL DEFENSE  |  POST-QUANTUM CRYPTOGRAPHY SECURE CODE REVIEW TOOL"
        p.font.size = Pt(8.5)
        p.font.bold = True
        p.font.color.rgb = BLUE_ACCENT

        # Category Pill
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.8), Inches(0.25), Inches(2.7), Inches(0.35))
        pill.fill.solid()
        pill.fill.fore_color.rgb = RGBColor(224, 242, 254) # Light Blue Pill
        pill.line.color.rgb = BORDER_BLUE
        pill.line.width = Pt(1)
        p_pill = pill.text_frame.paragraphs[0]
        p_pill.text = category_text.upper()
        p_pill.alignment = PP_ALIGN.CENTER
        p_pill.font.size = Pt(8)
        p_pill.font.bold = True
        p_pill.font.color.rgb = BLUE_HEADER

        # Main Title & Subtitle
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.65), Inches(11.733), Inches(0.85))
        tf_t = title_box.text_frame
        tf_t.word_wrap = True
        p_t = tf_t.paragraphs[0]
        p_t.text = title_text
        p_t.font.size = Pt(21)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PRIMARY
        
        p_sub = tf_t.add_paragraph()
        p_sub.text = subtitle_text
        p_sub.font.size = Pt(9.5)
        p_sub.font.color.rgb = TEXT_MUTED

        # Footer
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.08), Inches(8.5), Inches(0.3))
        tf_f = footer_box.text_frame
        p_f = tf_f.paragraphs[0]
        p_f.text = f"{SHORT_TITLE}  •  {FACULTY}"
        p_f.font.size = Pt(8)
        p_f.font.color.rgb = TEXT_MUTED

        page_pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.5), Inches(7.05), Inches(1.0), Inches(0.3))
        page_pill.fill.solid()
        page_pill.fill.fore_color.rgb = BLUE_HEADER
        page_pill.line.fill.background()
        p_pg = page_pill.text_frame.paragraphs[0]
        p_pg.text = slide_num_str
        p_pg.alignment = PP_ALIGN.CENTER
        p_pg.font.size = Pt(8.5)
        p_pg.font.bold = True
        p_pg.font.color.rgb = WHITE

    # =========================================================================
    # SLIDE 1: COVER SLIDE (Academic Thesis Defense Clean Layout)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    # University Blue Top Decorative Bar
    top_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.15))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = BLUE_HEADER
    top_bar.line.fill.background()

    # Clean Shield Emblem Badge
    emblem = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.166), Inches(0.85), Inches(1.0), Inches(1.0))
    emblem.fill.solid()
    emblem.fill.fore_color.rgb = WHITE
    emblem.line.color.rgb = BLUE_HEADER
    emblem.line.width = Pt(2)
    p_emb = emblem.text_frame.paragraphs[0]
    p_emb.text = "🛡️"
    p_emb.alignment = PP_ALIGN.CENTER
    p_emb.font.size = Pt(32)

    # Academic Category Tag
    tb_tag = s1.shapes.add_textbox(Inches(2.0), Inches(1.95), Inches(9.333), Inches(0.35))
    p_tag = tb_tag.text_frame.paragraphs[0]
    p_tag.text = "FINAL YEAR PROJECT (FYP)  •  PROPOSAL DEFENSE"
    p_tag.alignment = PP_ALIGN.CENTER
    p_tag.font.size = Pt(10)
    p_tag.font.bold = True
    p_tag.font.color.rgb = BLUE_ACCENT

    # Main Project Title
    tb_title = s1.shapes.add_textbox(Inches(1.0), Inches(2.4), Inches(11.333), Inches(2.0))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True

    p_main = tf_t.paragraphs[0]
    p_main.text = PROJECT_TITLE
    p_main.alignment = PP_ALIGN.CENTER
    p_main.font.size = Pt(23)
    p_main.font.bold = True
    p_main.font.color.rgb = NAVY_PRIMARY

    p_subm = tf_t.add_paragraph()
    p_subm.text = "\nHybrid Neuro-Symbolic Static Analysis Architecture for Quantum-Vulnerable Primitive Detection,\nNIST FIPS 203/204 Patch Synthesis & Zero-Trust Human Governance"
    p_subm.alignment = PP_ALIGN.CENTER
    p_subm.font.size = Pt(11)
    p_subm.font.color.rgb = TEXT_BODY

    # Student Metadata Card (Left)
    meta_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(5.1), Inches(5.2), Inches(1.7))
    meta_box.fill.solid()
    meta_box.fill.fore_color.rgb = WHITE
    meta_box.line.color.rgb = BORDER_LIGHT
    meta_box.line.width = Pt(1.5)
    tf_m = meta_box.text_frame
    tf_m.word_wrap = True
    
    p1 = tf_m.paragraphs[0]
    p1.text = f"STUDENT NAME:   {STUDENT_NAME}"
    p1.font.size = Pt(10)
    p1.font.bold = True
    p1.font.color.rgb = NAVY_PRIMARY

    p2 = tf_m.add_paragraph()
    p2.text = f"MATRIX NO:          {MATRIX_NO}"
    p2.font.size = Pt(10)
    p2.font.bold = True
    p2.font.color.rgb = BLUE_ACCENT

    p3 = tf_m.add_paragraph()
    p3.text = f"SUPERVISOR:        {SV_NAME}"
    p3.font.size = Pt(10)
    p3.font.bold = True
    p3.font.color.rgb = PURPLE_ACCENT

    # Faculty & Degree Metadata Card (Right)
    fac_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(5.1), Inches(5.2), Inches(1.7))
    fac_box.fill.solid()
    fac_box.fill.fore_color.rgb = WHITE
    fac_box.line.color.rgb = BORDER_LIGHT
    fac_box.line.width = Pt(1.5)
    tf_f = fac_box.text_frame
    tf_f.word_wrap = True

    pf1 = tf_f.paragraphs[0]
    pf1.text = "Faculty of Informatics & Computing"
    pf1.font.size = Pt(10)
    pf1.font.bold = True
    pf1.font.color.rgb = NAVY_PRIMARY

    pf2 = tf_f.add_paragraph()
    pf2.text = "Universiti Sultan Zainal Abidin (UniSZA)"
    pf2.font.size = Pt(9.5)
    pf2.font.color.rgb = TEXT_BODY

    pf3 = tf_f.add_paragraph()
    pf3.text = "Session 2026/2027  •  Track 1: Agentic Cyber Defence"
    pf3.font.size = Pt(9)
    pf3.font.bold = True
    pf3.font.color.rgb = EMERALD_GREEN

    # =========================================================================
    # SLIDE 2: INTRODUCTION / PROJECT BACKGROUND
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_standard_header(s2, "INTRODUCTION / PROJECT BACKGROUND", 
                        "The Post-Quantum Cryptographic Imperative, Threat Models & Agentic DevSecOps Solution", 
                        "Foundational Context", "02 / 20")

    paras = [
        ("The Quantum Threat to Public-Key Encryption",
         "The rapid mathematical and engineering advancements in quantum computing have introduced an existential threat to modern digital security and cryptographic infrastructure. The emergence of Cryptographically Relevant Quantum Computers (CRQCs) running Shor's Algorithm will solve discrete logarithm and integer factorization problems in polynomial time O((log N)³), rendering foundational asymmetric ciphers—including RSA, DSA, ECDSA, and Diffie-Hellman—wholly defenseless against instant decryption.", BLUE_ACCENT),
        ("The 'Harvest Now, Decrypt Later' (HNDL) Threat Vector",
         "Compounding this urgency, sophisticated nation-state adversaries are actively executing 'Harvest Now, Decrypt Later' (HNDL) campaigns. Threat actors systematically intercept, record, and store high-value encrypted network communications, proprietary codebases, and national security datasets today. When quantum systems achieve fault tolerance, all historic public-key encrypted archives will be retroactively decrypted, destroying long-term confidentiality and data integrity across banking, government, and healthcare sectors.", ROSE_RED),
        ("Proposed Solution: Agentic Neuro-Symbolic Code Review",
         "This project addresses these critical challenges by designing and developing a Post-Quantum Cryptography-Based Secure Code Review Tool. By uniting deterministic Abstract Syntax Tree (AST) compiler traversal with multi-step Large Language Model (LLM) agentic reasoning, the platform automatically scans software repositories, accurately flags quantum-vulnerable algorithms (CWE-327), and synthesizes robust migration patches strictly aligned with official NIST Post-Quantum Cryptography standards (FIPS 203 ML-KEM and FIPS 204 ML-DSA).", PURPLE_ACCENT),
        ("Zero-Trust Human Governance & Industry Compliance",
         "A dependable, verifiable migration system is urgently needed by critical software engineering organizations and regulatory bodies facing mandatory compliance deadlines (e.g., U.S. NSM-10 and CNSA 2.0). By enforcing a zero-trust Human-in-the-Loop (HITL) approval gate and sealing every patch into a tamper-evident SHA-256 Merkle chain, this project bridges the chasm between static vulnerability detection and automated, trustworthy cryptographic remediation before Q-Day arrives.", EMERALD_GREEN)
    ]

    y_pos = 1.6
    for title, text, border_c in paras:
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(1.22))
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = border_c
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(10)
        p_t.font.bold = True
        p_t.font.color.rgb = border_c

        p_d = tf.add_paragraph()
        p_d.text = text
        p_d.font.size = Pt(8.5)
        p_d.font.color.rgb = TEXT_BODY
        y_pos += 1.33

    # =========================================================================
    # SLIDE 3: PROBLEM STATEMENT (WITH TRIANGULATION BADGES TO OBJECTIVES)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_standard_header(s3, "PROBLEM STATEMENT", 
                        "Three Structural Deficiencies Impeding Post-Quantum Cryptographic Migration in Enterprise Software", 
                        "Problem Formulation", "03 / 20")

    problems = [
        ("P1 • SOLVED BY OBJECTIVE 1",
         "Quantum Obsolescence & HNDL Threat", 
         "Classical encryption schemes (RSA & ECC) face obsolescence from quantum computing, exposing sensitive enterprise data to retroactive Harvest Now, Decrypt Later (HNDL) attacks.",
         "[Sedghpour et al., 2024 • White House NSM-10]", BLUE_ACCENT),
        ("P2 • SOLVED BY OBJECTIVE 2",
         "Legacy SAST Tool Blindness",
         "Legacy static analysis tools rely on rigid regex rules that trigger excessive false alarms on comments, while remaining blind to post-quantum standards and incapable of automated remediation.",
         "[Ami et al., 2022 • Masood & Vargas Martin, 2025]", ROSE_RED),
        ("P3 • SOLVED BY OBJECTIVE 3",
         "AI Hallucinations & Governance Void",
         "Generalist AI assistants frequently hallucinate invalid cryptographic APIs and synthesize uncompilable patches, lacking compiler AST verification and tamper-evident audit trails.",
         "[Pearce et al., 2022 • Masood, SECRYPT 2025]", PURPLE_ACCENT)
    ]

    x_pos = 0.8
    for badge, title, desc, citation, accent in problems:
        p_card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_pos), Inches(1.7), Inches(3.68), Inches(5.1))
        p_card.fill.solid()
        p_card.fill.fore_color.rgb = WHITE
        p_card.line.color.rgb = accent
        p_card.line.width = Pt(2)
        tf = p_card.text_frame
        tf.word_wrap = True

        p_b = tf.paragraphs[0]
        p_b.text = badge
        p_b.font.size = Pt(8.5)
        p_b.font.bold = True
        p_b.font.color.rgb = accent

        p_t = tf.add_paragraph()
        p_t.text = title
        p_t.font.size = Pt(12)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PRIMARY

        p_d = tf.add_paragraph()
        p_d.text = "\n" + desc
        p_d.font.size = Pt(9.2)
        p_d.font.color.rgb = TEXT_BODY

        p_c = tf.add_paragraph()
        p_c.text = "\n" + citation
        p_c.font.size = Pt(8.0)
        p_c.font.bold = True
        p_c.font.color.rgb = accent

        x_pos += 4.02

    # =========================================================================
    # SLIDE 4: PROJECT OBJECTIVES (DIRECTLY MAPPED TO P1, P2, P3)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_standard_header(s4, "PROJECT OBJECTIVES", 
                        "Three Interconnected Research & Engineering Milestones Directly Resolving Problems P1, P2 & P3", 
                        "Research Goals & Triangulation", "04 / 20")

    # Connector Line
    conn = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.2), Inches(2.25), Inches(8.9), Inches(0.06))
    conn.fill.solid()
    conn.fill.fore_color.rgb = BLUE_ACCENT
    conn.line.fill.background()

    # Timeline Nodes 1, 2, 3
    node_x = [2.0, 6.2, 10.4]
    node_colors = [BLUE_ACCENT, PURPLE_ACCENT, EMERALD_GREEN]
    for i, nx in enumerate(node_x):
        n = s4.shapes.add_shape(MSO_SHAPE.OVAL, Inches(nx), Inches(1.9), Inches(0.75), Inches(0.75))
        n.fill.solid()
        n.fill.fore_color.rgb = WHITE
        n.line.color.rgb = node_colors[i]
        n.line.width = Pt(3)
        pn = n.text_frame.paragraphs[0]
        pn.text = str(i+1)
        pn.alignment = PP_ALIGN.CENTER
        pn.font.size = Pt(16)
        pn.font.bold = True
        pn.font.color.rgb = node_colors[i]

    # Objective Cards Below Nodes
    objs = [
        ("OBJECTIVE 1 • STUDY & BENCHMARK",
         "[Resolves P1]",
         "To study and analyze classical and post-quantum cryptographic primitives, benchmark failure modes in existing static code analyzers (Bandit, CryptoGuard) and frontier Large Language Models (GPT-4o, Copilot), and classify CWE-327 cryptographic misuse patterns against NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA) migration requirements.", BLUE_ACCENT),
        ("OBJECTIVE 2 • DESIGN & IMPLEMENT",
         "[Resolves P2]",
         "To design and implement a hybrid neuro-symbolic secure code review tool combining deterministic CPython Abstract Syntax Tree (AST) parsing for zero-false-positive discovery with multi-step LangGraph state-machine reasoning for automated PQC patch synthesis and a stateful Human-in-the-Loop approval gate.", PURPLE_ACCENT),
        ("OBJECTIVE 3 • TEST & EVALUATE",
         "[Resolves P3]",
         "To test, benchmark, and evaluate the system's empirical performance in terms of Detection Precision, Recall, False Positive Rate (FPR), Patch Compilation Success Rate, and audit chain cryptographic integrity across standard benchmark suites (CryptoAPI-Bench, MASC, OWASP) compared to baseline SAST tools.", EMERALD_GREEN)
    ]

    x_o = 0.8
    for title, badge, text, col in objs:
        ob = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_o), Inches(2.95), Inches(3.68), Inches(3.85))
        ob.fill.solid()
        ob.fill.fore_color.rgb = WHITE
        ob.line.color.rgb = col
        ob.line.width = Pt(1.5)
        tf = ob.text_frame
        tf.word_wrap = True

        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(10)
        pt.font.bold = True
        pt.font.color.rgb = col

        pb = tf.add_paragraph()
        pb.text = badge
        pb.font.size = Pt(8.5)
        pb.font.bold = True
        pb.font.color.rgb = col

        pd = tf.add_paragraph()
        pd.text = "\n" + text
        pd.font.size = Pt(9.0)
        pd.font.color.rgb = TEXT_BODY

        x_o += 4.02

    # =========================================================================
    # SLIDE 5: PROJECT SCOPE (DIRECTLY ALIGNED WITH OBJECTIVES 1, 2 & 3)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_standard_header(s5, "PROJECT SCOPE (ALIGNED WITH OBJECTIVES)", 
                        "Operational Boundaries, Technical Focus & Verification Framework Directly Grounded on O1, O2 & O3", 
                        "Objective-Aligned Scope", "05 / 20")

    scope_pillars = [
        ("SCOPE FOR OBJECTIVE 1",
         "Study & Benchmark",
         [
             "Target Cryptographic Primitives: In-scope: Quantum-vulnerable asymmetric algorithms (RSA-2048/4096, DSA, ECDSA, ECDH) vs. NIST standards: FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA). Out-of-scope: Symmetric ciphers (AES-256 remains secure under Grover's).",
             "Empirical Benchmark Suites: Evaluated on standardized suites: CryptoAPI-Bench (181 test cases), MASC (39 mutation operators), and OWASP Benchmark v1.2.",
             "Taxonomy Boundary: Focuses specifically on CWE-327 (Broken/Risky Crypto) and post-quantum algorithm agility transitions."
         ], BLUE_ACCENT),
        ("SCOPE FOR OBJECTIVE 2",
         "Design & System Implementation",
         [
             "Language Parser Engines: Static compiler parsing for Python 3.10+ (CPython AST parser) and Java (JCA DFA Tokenizer Engine) without runtime bytecode execution.",
             "Multi-Agent Orchestration: 5-node bounded LangGraph DAG state machine with physical interrupt() execution freeze for mandatory Human-in-the-Loop (HITL) approval.",
             "PQC Remediation Libraries: Generates verified drop-in code patches leveraging official open-source libraries: liboqs-python (Open Quantum Safe) and Bouncy Castle PQC."
         ], PURPLE_ACCENT),
        ("SCOPE FOR OBJECTIVE 3",
         "Testing, Evaluation & Governance",
         [
             "Quantitative Metrics: Evaluation of Detection Precision, Recall, False Positive Rate (FPR), Patch Compilation Success Rate, and End-to-End Scan Latency.",
             "Forensic Non-Repudiation: Recursive SHA-256 Merkle chain ledger guaranteeing tamper-evident audit logs aligned with SOC 2 Type II CC6.1 and NIST SP 800-53 AU-10.",
             "Deployment Modalities: Interactive Cyber SOC Web UI (FastAPI + Monaco Diff Editor), headless CLI tool, and CI/CD GitHub Action pipeline gates."
         ], EMERALD_GREEN)
    ]

    x_sc = 0.8
    for title, subtitle, items, col in scope_pillars:
        sc_box = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_sc), Inches(1.7), Inches(3.68), Inches(4.35))
        sc_box.fill.solid()
        sc_box.fill.fore_color.rgb = WHITE
        sc_box.line.color.rgb = col
        sc_box.line.width = Pt(1.5)
        tf_sc = sc_box.text_frame
        tf_sc.word_wrap = True

        p_t = tf_sc.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(10.5)
        p_t.font.bold = True
        p_t.font.color.rgb = col

        p_sub = tf_sc.add_paragraph()
        p_sub.text = subtitle.upper() + "\n"
        p_sub.font.size = Pt(7.5)
        p_sub.font.bold = True
        p_sub.font.color.rgb = NAVY_PRIMARY

        for item in items:
            p_item = tf_sc.add_paragraph()
            p_item.text = f"• {item}\n"
            p_item.font.size = Pt(8.0)
            p_item.font.color.rgb = TEXT_BODY

        x_sc += 4.02

    # Bottom Triangulation Banner on Slide 5
    tri_banner = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.15), Inches(11.733), Inches(0.75))
    tri_banner.fill.solid()
    tri_banner.fill.fore_color.rgb = RGBColor(239, 246, 255)
    tri_banner.line.color.rgb = BLUE_ACCENT
    tri_banner.line.width = Pt(1.5)
    tf_tb = tri_banner.text_frame
    tf_tb.word_wrap = True
    p_tb = tf_tb.paragraphs[0]
    p_tb.text = "💡 RESEARCH TRIANGULATION PRINCIPLE: Problem Statement (P1–P3) ➔ Project Objectives (O1–O3) ➔ Project Scope (Scope 1–3). Every operational boundary and technical limit is strictly derived from and justified by corresponding research objectives."
    p_tb.font.size = Pt(8.0)
    p_tb.font.color.rgb = BLUE_HEADER

    # =========================================================================
    # SLIDE 6: EXPECTED DELIVERABLES & TARGET BENCHMARKS
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_standard_header(s6, "EXPECTED DELIVERABLES & TARGET BENCHMARKS", 
                        "Anticipated System Artifacts, Research Milestones & Target Evaluation Metrics (Aligned with O1–O3)", 
                        "Proposed Deliverables", "06 / 20")

    results = [
        ("• Deliverable 1 (O1): PQC Migration Taxonomy & Threat Model Catalog",
         "A comprehensive taxonomic framework classifying classical vs. post-quantum algorithm behaviors, mathematical vulnerabilities under Shor's/Grover's attacks, key/ciphertext size expansion overheads, and cataloging cryptographic misuse patterns across SAST tools and LLMs.", BLUE_ACCENT),
        ("• Deliverable 2 (O2): Working Hybrid AST-LangGraph Prototype Reviewer",
         "A fully operational software prototype combining deterministic CPython AST parsing (for lexical and syntactic code tree inspection) with bounded LangGraph state-machine patch synthesis and an interactive Human-in-the-Loop approval gate before code commit.", PURPLE_ACCENT),
        ("• Deliverable 3 (O3): Empirical Evaluation & Benchmarking Report",
         "A comprehensive comparative evaluation dossier documenting rigorous system testing against standard benchmark suites (CryptoAPI-Bench, MASC, and OWASP), analyzing detection performance, false alarm reduction via compiler AST parsing, patch compilation viability, and tamper-evident SHA-256 audit ledger verification.", EMERALD_GREEN)
    ]

    y_r = 1.7
    for title, desc, col in results:
        rc = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_r), Inches(6.9), Inches(1.55))
        rc.fill.solid()
        rc.fill.fore_color.rgb = WHITE
        rc.line.color.rgb = col
        rc.line.width = Pt(1.5)
        tf = rc.text_frame
        tf.word_wrap = True
        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = NAVY_PRIMARY
        pd = tf.add_paragraph()
        pd.text = desc
        pd.font.size = Pt(9.5)
        pd.font.color.rgb = TEXT_BODY
        y_r += 1.75

    # Right Code Cards
    c1 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.0), Inches(1.7), Inches(4.5), Inches(2.35))
    c1.fill.solid()
    c1.fill.fore_color.rgb = WHITE
    c1.line.color.rgb = BLUE_ACCENT
    c1.line.width = Pt(1.5)
    tf_c1 = c1.text_frame
    tf_c1.word_wrap = True
    p = tf_c1.paragraphs[0]
    p.text = "AST CODE DIFF & MIGRATION ENGINE (NIST FIPS 203)\n"
    p.font.size = Pt(9.5)
    p.font.bold = True
    p.font.color.rgb = BLUE_HEADER
    p = tf_c1.add_paragraph()
    p.text = "- from cryptography.hazmat.primitives.asymmetric import rsa\n- private_key = rsa.generate_private_key(key_size=2048)\n+ from pqcrypto.kem.kyber512 import generate_keypair\n+ public_key, secret_key = generate_keypair() # Quantum-Safe"
    p.font.size = Pt(8.5)
    p.font.color.rgb = EMERALD_GREEN

    c2 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.0), Inches(4.3), Inches(4.5), Inches(2.5))
    c2.fill.solid()
    c2.fill.fore_color.rgb = WHITE
    c2.line.color.rgb = PURPLE_ACCENT
    c2.line.width = Pt(1.5)
    tf_c2 = c2.text_frame
    tf_c2.word_wrap = True
    p = tf_c2.paragraphs[0]
    p.text = "STATEFUL LANGGRAPH AUDIT LEDGER (SHA-256)\n"
    p.font.size = Pt(9.5)
    p.font.bold = True
    p.font.color.rgb = PURPLE_ACCENT
    p = tf_c2.add_paragraph()
    p.text = "[AST_SCAN] Flagged RSA-2048 (CWE-327) • Confidence: 1.0\n[LLM_AGENT] Synthesizing ML-KEM-768 Replacement...\n[HITL_GATE] INTERRUPT(): Awaiting Officer Sign-off\n[APPROVED] Hash: 9f83b2e7... • Status: SEALED IN LEDGER"
    p.font.size = Pt(8.5)
    p.font.color.rgb = TEXT_BODY

    # =========================================================================
    # SLIDE 7: RESEARCH METHODOLOGY: EVALUATION PIPELINE
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_standard_header(s7, "RESEARCH METHODOLOGY: EVALUATION PIPELINE", 
                        "4-Stage Empirical Protocol: Multi-Benchmark Ingestion, AST Noise Suppression, Self-Healing Code Repair & Governance", 
                        "Research Methodology • O3", "07 / 20")

    stages_data = [
        ("STAGE 01: TESTBED INGESTION",
         "Benchmark Corpus Selection",
         "Rigorous empirical evaluation against standard academic and industry datasets:\n"
         "• CryptoAPI-Bench (181 cases: 141 CWE-327, 40 controls)\n"
         "• MASC Benchmark (1,326 test suites for mutations)\n"
         "• OWASP Benchmark v1.2 (2,740 test cases for false alarms)\n"
         "• Synthetic PQC Suite: 50 curated RSA/ECC to NIST pairs",
         "Scope: Python AST & Java JCA",
         BLUE_ACCENT),
        ("STAGE 02: PARSING & FILTERING",
         "AST Noise Suppression",
         "Deterministic AST pre-filtering strips comments & dead branches before AI prompting:\n"
         "• Lexical decoupling eliminates comments like '// do not use RSA'\n"
         "• Isolates verified Call AST nodes (e.g. generate_private_key)\n"
         "• Passes strictly executable call-sites to LLM agent\n"
         "• Resolves Masood 2025's 28.4% alert fatigue trap",
         "Delivers ER 03.1: < 10% FPR",
         EMERALD_GREEN),
        ("STAGE 03: SYNTHESIS & REPAIR",
         "Self-Healing Compile Loop",
         "LangGraph state machine with automated compiler AST feedback loop:\n"
         "• Injects official NIST FIPS 203/204 templates & liboqs APIs\n"
         "• Sandboxed compiler validation (py_compile / javac)\n"
         "• Error traceback re-injected automatically up to K=3 turns\n"
         "• Converts uncompilable code into production-ready patches",
         "Delivers ER 03.2: > 70% Pass",
         AMBER_WARN),
        ("STAGE 04: GOVERNANCE & LEDGER",
         "Baseline Comparison & Audit",
         "Comparative validation, Human-in-the-Loop, and non-repudiation:\n"
         "• Baseline runs vs. SonarQube, Bandit, Semgrep & Raw LLM\n"
         "• Human-in-the-Loop gate pauses via stateful interrupt()\n"
         "• Developer inspects side-by-side Monaco diff before commit\n"
         "• SHA-256 Merkle chain seals every scan decision & patch",
         "Delivers ER 03.3: 100% NIST",
         PURPLE_ACCENT)
    ]

    for idx, (pill_txt, title, desc, footer_txt, col) in enumerate(stages_data):
        x = 0.8 + idx * 2.95
        card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.7), Inches(2.8), Inches(4.75))
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = col
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.word_wrap = True

        p_pill = tf.paragraphs[0]
        p_pill.text = pill_txt
        p_pill.font.size = Pt(8)
        p_pill.font.bold = True
        p_pill.font.color.rgb = col

        p_t = tf.add_paragraph()
        p_t.text = title
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PRIMARY

        p_d = tf.add_paragraph()
        p_d.text = "\n" + desc
        p_d.font.size = Pt(8.2)
        p_d.font.color.rgb = TEXT_BODY

        p_f = tf.add_paragraph()
        p_f.text = "\n🎯 " + footer_txt
        p_f.font.size = Pt(8)
        p_f.font.bold = True
        p_f.font.color.rgb = col

    # Bottom Triangulation Banner on Slide 7
    tb_b7 = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.58), Inches(11.733), Inches(0.42))
    tb_b7.fill.solid()
    tb_b7.fill.fore_color.rgb = RGBColor(241, 245, 249)
    tb_b7.line.color.rgb = BORDER_LIGHT
    tb_b7.line.width = Pt(1)
    tf_b7 = tb_b7.text_frame
    p_b7 = tf_b7.paragraphs[0]
    p_b7.text = "💡 METHODOLOGY TRIANGULATION: The 4-stage empirical testing pipeline systematically executes Objective 3 (Testing & Evaluation) to deliver the Comprehensive Empirical Evaluation Report (Deliverable 3)."
    p_b7.font.size = Pt(8.0)
    p_b7.font.color.rgb = BLUE_HEADER

    # =========================================================================
    # SLIDE 8: EVALUATION FORMULAS & VERIFICATION METRICS
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_standard_header(s8, "EVALUATION FORMULAS & VERIFICATION METRICS", 
                        "Mathematical Formulations Defining Empirical Performance Across the 3 Core Pillars of Objective 3", 
                        "Mathematical Formulation • O3", "08 / 20")

    pillars_formula_data = [
        ("PILLAR 1 • ER 03.1: NOISE REDUCTION",
         "False Positive Rate (FPR)",
         "Masood 2025 Baseline: 28.4% FPR  ➔  Target: < 10% FPR\n",
         "FPR = [ FP / (FP + TN) ] × 100%  < 10%\n\n"
         "Supporting Retrieval Equations:\n"
         "• Precision = [ TP / (TP + FP) ] × 100%\n"
         "• Recall = [ TP / (TP + FN) ] × 100%\n"
         "• F1-Score = 2 × [ (Prec × Rec) / (Prec + Rec) ]\n\n"
         "Definitions:\n"
         "• TP: Insecure crypto call correctly flagged\n"
         "• FP: Benign code/comment wrongly flagged (noise)\n"
         "• TN: Safe construct correctly ignored\n"
         "• FN: Insecure call missed by reviewer",
         "Benchmarked on: OWASP Benchmark v1.2, CryptoAPI",
         BLUE_ACCENT),
        ("PILLAR 2 • ER 03.2: REPAIR VIABILITY",
         "Patch Compilation Rate (CSR)",
         "Masood 2025 Baseline: 32% PASS  ➔  Target: > 70% PASS\n",
         "CSR = [ N_compiled / N_total ] × 100%  > 70%\n\n"
         "Self-Healing Iterative Repair Gain:\n"
         "• Δ_repair = CSR_(k=3) − CSR_(k=1 zero-shot)\n"
         "• CFR = [ N_uncompilable / N_total ] × 100%  < 30%\n"
         "• AST_Compile(Patch_i) == SUCCESS\n\n"
         "Definitions:\n"
         "• N_comp: Patches passing py_compile/javac\n"
         "• N_total: Total vulnerable test cases targeted\n"
         "• k: Repair feedback turns (k ≤ 3 iterations)\n"
         "• CFR: Compilation Failure Rate (< 30%)",
         "Benchmarked on: Masood Test Bench, Zhou 2025",
         AMBER_WARN),
        ("PILLAR 3 • ER 03.3: PQC STANDARDS",
         "NIST Compliance & Audit Integrity",
         "Existing SAST: 0.0% PQC  ➔  Target: 100% NIST FIPS 203/204\n",
         "PCR = [ N_NIST-compliant / N_migrated ] × 100%  = 100%\n\n"
         "Cryptographic Audit Ledger Integrity Rate (ALIR):\n"
         "• ALIR = [ Σ 𝟙(H_b == SHA256(H_b-1 ∥ D_b)) / B ] × 100%\n"
         "• ALIR = 100% (Zero broken hashes from genesis)\n"
         "• Ω_NIST = {ML-KEM-512/768/1024, ML-DSA-44/65/87}\n\n"
         "Definitions:\n"
         "• N_NIST: Patches implementing official NIST standards\n"
         "• N_mig: Total post-quantum migration patches\n"
         "• B: Total blocks in immutable SHA-256 ledger",
         "Standards: NIST FIPS 203/204 • liboqs • SOC 2 AU-10",
         PURPLE_ACCENT)
    ]

    for idx, (pill_txt, title, hero_txt, body_txt, footer_txt, col) in enumerate(pillars_formula_data):
        x = 0.8 + idx * 3.95
        card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.7), Inches(3.8), Inches(4.75))
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = col
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.word_wrap = True

        p_pill = tf.paragraphs[0]
        p_pill.text = pill_txt
        p_pill.font.size = Pt(8)
        p_pill.font.bold = True
        p_pill.font.color.rgb = col

        p_t = tf.add_paragraph()
        p_t.text = title
        p_t.font.size = Pt(11.5)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PRIMARY

        p_h = tf.add_paragraph()
        p_h.text = hero_txt
        p_h.font.size = Pt(8.5)
        p_h.font.bold = True
        p_h.font.color.rgb = col

        p_b = tf.add_paragraph()
        p_b.text = body_txt
        p_b.font.size = Pt(8.0)
        p_b.font.color.rgb = TEXT_BODY

        p_f = tf.add_paragraph()
        p_f.text = "\n🎯 " + footer_txt
        p_f.font.size = Pt(7.8)
        p_f.font.bold = True
        p_f.font.color.rgb = col

    # Bottom Triangulation Banner on Slide 8
    tb_b8 = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.58), Inches(11.733), Inches(0.42))
    tb_b8.fill.solid()
    tb_b8.fill.fore_color.rgb = RGBColor(241, 245, 249)
    tb_b8.line.color.rgb = BORDER_LIGHT
    tb_b8.line.width = Pt(1)
    tf_b8 = tb_b8.text_frame
    p_b8 = tf_b8.paragraphs[0]
    p_b8.text = "💡 MATHEMATICAL RIGOR: Directly provides empirical formulas to measure all quantitative targets in Expected Result 3 (Deliverable 3), ensuring objective, reproducible evaluation for FYP Proposal Defense."
    p_b8.font.size = Pt(8.0)
    p_b8.font.color.rgb = BLUE_HEADER

    # =========================================================================
    # SLIDE 9: TOOLS
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_standard_header(s9, "TOOLS", 
                        "Core Programming Languages, Agentic Frameworks, Cryptographic Libraries & Infrastructure", 
                        "Technology Stack", "09 / 20")

    tools = [
        ("Python 3.11+ / AST", "Dissects source code into a syntax tree to pinpoint vulnerable crypto calls without running the code.", "Static Code Parser", BLUE_ACCENT),
        ("LangChain & LangGraph", "Coordinates AI agents in a stateful graph and pauses for human approval (HITL) before making edits.", "Multi-Agent Framework", PURPLE_ACCENT),
        ("Liboqs & PQClean", "Provides verified NIST post-quantum cipher implementations (ML-KEM & ML-DSA) to replace legacy math.", "PQC Crypto C-Libraries", EMERALD_GREEN),
        ("Google Gemini 1.5 Pro", "Analyzes developer context and synthesizes verified, drop-in post-quantum replacement code.", "Frontier LLM Reasoner", ROSE_RED),
        ("FastAPI & Uvicorn", "Powers the high-speed backend server that receives scan jobs and streams real-time audit reports.", "Async API & ASGI Server", AMBER_WARN),
        ("Monaco Code Editor", "Shows interactive side-by-side visual diffs (red = legacy, green = quantum-safe) in the web browser.", "In-Browser Code Diff UI", BLUE_ACCENT),
        ("Pydantic (BaseModel)", "Strictly enforces data validation schemas so scan results and patch payloads are never corrupted.", "Data Validation Schema", PURPLE_ACCENT),
        ("Docker & CI/CD", "Runs patched code inside an isolated container to verify it compiles and passes tests before deployment.", "Sandbox & CI/CD Pipeline", EMERALD_GREEN)
    ]

    for idx, (name, role, tag, col) in enumerate(tools):
        col_idx = idx % 4
        row_idx = idx // 4
        x = 0.8 + col_idx * 3.0
        y = 1.8 + row_idx * 2.5
        t_card = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(2.75), Inches(2.25))
        t_card.fill.solid()
        t_card.fill.fore_color.rgb = WHITE
        t_card.line.color.rgb = col
        t_card.line.width = Pt(1.5)
        tf = t_card.text_frame
        tf.word_wrap = True

        p_name = tf.paragraphs[0]
        p_name.text = name
        p_name.alignment = PP_ALIGN.CENTER
        p_name.font.size = Pt(11)
        p_name.font.bold = True
        p_name.font.color.rgb = NAVY_PRIMARY

        p_role = tf.add_paragraph()
        p_role.text = role
        p_role.alignment = PP_ALIGN.CENTER
        p_role.font.size = Pt(8.5)
        p_role.font.color.rgb = TEXT_BODY

        p_tag = tf.add_paragraph()
        p_tag.text = "\n" + tag.upper()
        p_tag.alignment = PP_ALIGN.CENTER
        p_tag.font.size = Pt(8)
        p_tag.font.bold = True
        p_tag.font.color.rgb = col

    # =========================================================================
    # SLIDE 10: LIMITATION OF WORK
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_standard_header(s10, "LIMITATION OF WORK", 
                        "Explicit Architectural Constraints, Dataset Boundaries & Hardware Resource Dependencies", 
                        "Constraints & Risks", "10 / 20")

    # Left Hardware Card
    l_box = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.7), Inches(4.5), Inches(5.1))
    l_box.fill.solid()
    l_box.fill.fore_color.rgb = WHITE
    l_box.line.color.rgb = ROSE_RED
    l_box.line.width = Pt(1.5)
    tf_lb = l_box.text_frame
    tf_lb.word_wrap = True

    p = tf_lb.paragraphs[0]
    p.text = "ENGINEERING REALITIES\n"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = ROSE_RED

    p = tf_lb.add_paragraph()
    p.text = "Balancing deterministic AST grammar fidelity against the high computational demands of local frontier LLMs and emerging enterprise PQC standards.\n\n"
    p.font.size = Pt(9.5)
    p.font.color.rgb = TEXT_BODY

    p = tf_lb.add_paragraph()
    p.text = "TARGET BOUNDARY:\nPython & Java/C Bindings\n"
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = BLUE_HEADER

    p = tf_lb.add_paragraph()
    p.text = "Extended polyglot AST visitors (Go, Rust, C#) planned for future architecture iterations."
    p.font.size = Pt(9)
    p.font.color.rgb = TEXT_MUTED

    # Right Limitation Cards
    limits = [
        ("• Polyglot AST Syntax & Language Scope",
         "Developing grammar-level AST visitors across multiple programming paradigms (Python, Java, Go, C++, Rust) involves deep compiler complexities. The initial release is optimized specifically for Python and Java/C cryptographic wrappers, requiring dedicated grammar parsers for other languages.", ROSE_RED),
        ("• Emerging Post-Quantum Dataset Scarcity",
         "Because real-world enterprise post-quantum code migrations are currently in early adoption stages, standardized public PQC vulnerability repositories are limited. Benchmarking relies on curated test suites (CryptoAPI-Bench, MASC, OWASP Benchmark) and synthetic migration repos.", AMBER_WARN),
        ("• Hardware Constraints & Local GPU Overhead",
         "Deploying privacy-preserving local LLMs (e.g., CodeLlama-13B / 70B or DeepSeek) for on-premise zero-data-leakage code review requires high-end GPU VRAM (NVIDIA CUDA 24GB+), while cloud-based API fallbacks incur token costs and network latency.", PURPLE_ACCENT)
    ]

    y_l = 1.7
    for title, desc, col in limits:
        lc = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.6), Inches(y_l), Inches(6.9), Inches(1.55))
        lc.fill.solid()
        lc.fill.fore_color.rgb = WHITE
        lc.line.color.rgb = col
        lc.line.width = Pt(1.5)
        tf = lc.text_frame
        tf.word_wrap = True

        pt = tf.paragraphs[0]
        pt.text = title
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = NAVY_PRIMARY

        pd = tf.add_paragraph()
        pd.text = desc
        pd.font.size = Pt(9.5)
        pd.font.color.rgb = TEXT_BODY
        y_l += 1.75

    # =========================================================================
    # SLIDE 11: LITERATURE REVIEW DIVIDER
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11)

    tb_div = s11.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.333), Inches(3.2))
    tf_div = tb_div.text_frame
    tf_div.word_wrap = True

    p = tf_div.paragraphs[0]
    p.text = "SYSTEMATIC BENCHMARK ANALYSIS"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = BLUE_ACCENT

    p = tf_div.add_paragraph()
    p.text = "LITERATURE REVIEW"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = NAVY_PRIMARY

    p = tf_div.add_paragraph()
    p.text = "\nCritical Evaluation and Methodological Comparison of 10 Peer-Reviewed Studies (2022–2025)\nin Cryptographic Misuse Detection, LLM Program Repair & Post-Quantum Migration"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(12)
    p.font.color.rgb = TEXT_BODY

    # =========================================================================
    # TABLE SLIDES (SLIDES 10 - 13) WITH ACADEMIC LIGHT THEME (CHRONOLOGICAL)
    # =========================================================================
    def build_table_slide(slide_num, title, part_label, papers_data):
        slide = prs.slides.add_slide(blank_layout)
        set_slide_background(slide)
        add_standard_header(slide, title, 
                            "Comparative Benchmark Analysis: Objectives, Methodologies, Algorithms & Findings", 
                            part_label, f"{slide_num:02d} / 20")

        rows = len(papers_data) + 1
        cols = 6
        table_shape = slide.shapes.add_table(rows, cols, Inches(0.8), Inches(1.65), Inches(11.733), Inches(5.15))
        table = table_shape.table

        col_widths = [Inches(0.55), Inches(2.35), Inches(2.25), Inches(2.25), Inches(2.1), Inches(2.233)]
        for i, w in enumerate(col_widths):
            table.columns[i].width = w

        headers = ["No", "Title, Author, Year", "Objectives", "Methodology", "Algorithms used", "Results"]
        for i, h in enumerate(headers):
            cell = table.cell(0, i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TABLE_HDR_BG
            p = cell.text_frame.paragraphs[0]
            p.text = h
            p.font.size = Pt(8.5)
            p.font.bold = True
            p.font.color.rgb = WHITE

        for r_idx, paper in enumerate(papers_data, start=1):
            for c_idx in range(6):
                cell = table.cell(r_idx, c_idx)
                cell.fill.solid()
                cell.fill.fore_color.rgb = TABLE_ALT_BG if r_idx % 2 == 0 else WHITE
                p = cell.text_frame.paragraphs[0]
                p.text = paper[c_idx]
                p.font.size = Pt(7.5)
                p.font.color.rgb = TEXT_BODY
                if c_idx == 0:
                    p.alignment = PP_ALIGN.CENTER
                    p.font.bold = True
                    p.font.color.rgb = BLUE_HEADER
                elif c_idx == 1:
                    p.font.bold = True
                    p.font.color.rgb = NAVY_PRIMARY

    # SLIDE 12: Papers 1 & 2 (2022)
    p1_data = [
        "1",
        "Why Crypto-detectors Fail: Systematic Evaluation of Crypto Misuse\nAuthor: Ami et al.\nYear: 2022",
        "To uncover undocumented design and implementation flaws in static crypto-detectors via automated mutation testing.",
        "1. Developed MASC with 12 mutation operators.\n2. Seeded 20,303 mutants into 13 Android apps & Apache Qpid.\n3. Evaluated 9 detectors.",
        "MASC Mutation Framework, Eclipse JDT AST Parser, Control Flow Analysis.",
        "• Uncovered 19 unique flaws\n• 59.2% flaws found only via mutation\n• Failed on multidex & inner classes\n• 100% blind to quantum threats"
    ]
    p2_data = [
        "2",
        "Asleep at the Keyboard? Assessing Security of GitHub Copilot Code\nAuthor: Pearce et al.\nYear: 2022",
        "To systematically evaluate the security of AI-synthesized code across MITRE CWE Top 25 scenarios.",
        "1. Designed 89 prompt scenarios across C, Python, JavaScript.\n2. Evaluated 1,689 completions at varying temperatures.",
        "Scenario-Based Prompt Evaluation, OpenAI Codex / Copilot, CodeQL AST Querying.",
        "• 40% of generated code was vulnerable\n• Frequently emitted broken ciphers (DES, RC4, MD5)\n• Total absence of PQC awareness"
    ]
    build_table_slide(12, "LITERATURE REVIEW (PAPERS 1 & 2)", "Literature Review (Part 1/4)", [p1_data, p2_data])

    # SLIDE 13: Papers 3, 4, 5 (2022–2023)
    p3_data = [
        "3",
        "LineVul: Transformer-based Line-Level Vulnerability Prediction\nAuthor: Fu & Tantithamthavorn\nYear: 2022",
        "To predict software vulnerabilities at function and line level leveraging self-attention mechanisms.",
        "1. Fine-tuned CodeBERT on Big-Vul dataset (188,636 C/C++ functions).\n2. Aggregated attention weights into line attribution rankings.",
        "Pre-trained Transformer (CodeBERT), Multi-Head Attention Attribution, Tree-sitter AST Slicing.",
        "• 0.88 F1 score at function level\n• Detected 82% of vulnerable lines in Top-10\n• Outperformed GNNs by 12–25%\n• Cannot synthesize repairs"
    ]
    p4_data = [
        "4",
        "VulRepair: A T5-Based Automated Software Vulnerability Repair\nAuthor: Fu et al.\nYear: 2022",
        "To develop an automated vulnerability repair model leveraging pre-trained Sequence-to-Sequence Transformers.",
        "1. Bimodal pre-training on code and comments.\n2. Vulnerability-fix token masking and beam search (width=10) on CVEFixes.",
        "Encoder-Decoder Transformer (CodeT5), Beam Search Decoding, Clang AST Tokenization.",
        "• Repaired 44% more bugs than earlier DL models\n• 68% patch compilation rate\n• Unable to synthesize PQC algorithm replacements"
    ]
    p5_data = [
        "5",
        "Examining Zero-Shot Vulnerability Repair with Large Language Models\nAuthor: Pearce et al.\nYear: 2023",
        "To evaluate zero-shot program repair capabilities of commercial LLMs across synthetic and real-world CVEs.",
        "1. Explored 5 prompt formulations (Simple, Role-Play, CoT, CWE-informed).\n2. Tested >1,200 programs from MITRE CWE & CVEFixes.",
        "Zero-Shot Prompt Engineering, OpenAI Codex, GPT-3.5, GPT-4, CodeQL Static Suite.",
        "• Repaired up to 72% synthetic & 46% real CVEs\n• Frequently hallucinated invalid APIs\n• Automated compilation checks vital"
    ]
    build_table_slide(13, "LITERATURE REVIEW (PAPERS 3, 4, 5)", "Literature Review (Part 2/4)", [p3_data, p4_data, p5_data])

    # SLIDE 14: Papers 6, 7, 8 (2024)
    p6_data = [
        "6",
        "A Framework for Migrating to Post-Quantum Cryptography: Dependency Analysis\nAuthor: Hasan et al.\nYear: 2024",
        "To establish an enterprise PQC migration framework utilizing graph-theoretic dependency analysis across 3 data states.",
        "1. Directed graph modeling of IT assets, keys, and ciphers.\n2. Traced compromise paths across 3 enterprise case studies.",
        "Graph-Theoretic Dependency Analysis, Directed Graph Traversal, Quantum Resource Estimation.",
        "• Proved ECC requires 10× less memory to break than RSA\n• Mapped cascaded paths\n• Lacked automated code AST inspection or patching"
    ]
    p7_data = [
        "7",
        "Migrating Software Systems Toward Post-Quantum Cryptography: A SLR\nAuthor: Sedghpour et al.\nYear: 2024",
        "To systematically synthesize architectural strategies, transition patterns, and bottlenecks for software migration to PQC.",
        "1. Kitchenham SLR protocol across 6 digital libraries.\n2. Synthesized 64 primary studies across 4 migration phases.",
        "PRISMA Protocol, Systematic Literature Review, Thematic Qualitative Synthesis.",
        "• 67.2% favored hybrid PQC/classical\n• Top barrier: Performance overhead (58%)\n• Zero automated code refactoring tools in literature"
    ]
    p8_data = [
        "8",
        "AutoCodeRover: Autonomous Program Improvement\nAuthor: Zhang et al.\nYear: 2024",
        "To automate repository-level debugging and patch synthesis combining LLMs with AST code search tools on GitHub issues.",
        "1. Two-phase multi-agent framework: Context Retrieval Agent traversing AST trees and Patch Synthesis Agent.\n2. Evaluated on SWE-bench.",
        "Iterative Multi-Agent Context Retrieval, Jedi AST Static Analysis, GPT-4 Reasoning.",
        "• Resolved 16.2% of SWE-bench Lite issues\n• AST navigation cut prompt bloat by 75%\n• Lacked cryptographic domain rules or PQC migration"
    ]
    build_table_slide(14, "LITERATURE REVIEW (PAPERS 6, 7, 8)", "Literature Review (Part 3/4)", [p6_data, p7_data, p8_data])

    # SLIDE 15: Papers 9 & 10 (2025)
    p9_data = [
        "9",
        "LLMs for Vulnerability Detection and Repair: Literature Review & Roadmap\nAuthor: Zhou et al.\nYear: 2025",
        "To synthesize empirical literature on LLMs in vulnerability detection and automated program repair.",
        "1. PRISMA review of 58 primary studies.\n2. Categorized 37 LLMs (CodeBERT, CodeT5, GPT-4) across fine-tuning vs prompting.",
        "Transformer Taxonomy (Encoder-only, Decoder-only, Encoder-Decoder architectures).",
        "• CodeBERT dominated detection (47.8%)\n• CodeT5 dominated repair (31.1%)\n• 0% deployed interactive workflow tools\n• AST needed to stop hallucinations"
    ]
    p10_data = [
        "10",
        "Beyond Rules: LLMs in Cryptographic Misuse Detection [MAIN ANCHOR BASELINE]\nAuthor: Masood & Vargas Martin\nYear: 2025",
        "To benchmark frontier LLMs against static tools (CryptoGuard, CogniCrypt) and evaluate repair actionability and compilability.",
        "1. Evaluated Chain-of-Thought prompting across 181 CryptoAPI-Bench and 975 OWASP cases.\n2. Measured Actionability & Compilability.",
        "Prompt-Based LLM Reasoning (GPT-4o-mini, Claude 3.5, Llama 3), Static Slicing baselines.",
        "• 87.6% F1 on CryptoAPI & 98.3% on MASC\n• Catastrophic 28.4% False Positive Rate on OWASP\n• Only 32% of code fixes compiled\n• 0.0% PQC awareness"
    ]
    build_table_slide(15, "LITERATURE REVIEW (PAPERS 9 & 10)", "Literature Review (Part 4/4)", [p9_data, p10_data])

    # =========================================================================
    # SLIDE 16: MAIN ANCHOR BASELINE SPOTLIGHT (MASOOD & VARGAS MARTIN, SECRYPT 2025)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    set_slide_background(s16)
    add_standard_header(s16, "MAIN BENCHMARK ANCHOR: MASOOD & VARGAS MARTIN (SECRYPT 2025)", 
                        "Empirical Benchmark of Frontier LLMs vs. Cryptographic SAST — Foundations, Fatal Bottlenecks & Our Engineering Bridge", 
                        "Primary Academic Anchor", "16 / 20")

    # Paper Metadata Strip
    meta_box = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.65), Inches(11.733), Inches(0.72))
    meta_box.fill.solid()
    meta_box.fill.fore_color.rgb = RGBColor(248, 250, 252)
    meta_box.line.color.rgb = BLUE_HEADER
    meta_box.line.width = Pt(1.5)
    tf_mb = meta_box.text_frame
    tf_mb.word_wrap = True
    p_m1 = tf_mb.paragraphs[0]
    p_m1.text = "Beyond Rules: How Large Language Models Are Redefining Cryptographic Misuse Detection [SECRYPT 2025]"
    p_m1.font.size = Pt(9.5)
    p_m1.font.bold = True
    p_m1.font.color.rgb = NAVY_PRIMARY
    p_m2 = tf_mb.add_paragraph()
    p_m2.text = "Authors: Z. Masood & C. Vargas Martin (Ontario Tech University)   •   Benchmark: 181 CryptoAPI & 975 OWASP cases   •   Evaluated: GPT-4o-mini, Claude 3.5, Llama 3"
    p_m2.font.size = Pt(7.2)
    p_m2.font.color.rgb = TEXT_MUTED

    # 4 Metric KPI Cards across
    kpis = [
        ("87.6% F1", "Synthetic Unit Precision", "High recall on CryptoAPI & MASC (98.3%), outperforming rule-based SAST baselines.", BLUE_ACCENT),
        ("28.4% FPR", "Catastrophic OWASP False Alarms", "Prompt reasoning hallucinated vulnerabilities from harmless comments & test strings.", ROSE_RED),
        ("68% Failure", "AI Code Repairs Uncompilable", "Only 32% of code fixes compiled; 68% suffered missing imports or syntax bugs.", AMBER_WARN),
        ("0.0% PQC", "Zero Post-Quantum Awareness", "Tested strictly legacy classical ciphers; completely omitted NIST FIPS 203/204.", PURPLE_ACCENT)
    ]
    x_kpi = 0.8
    for val, lbl, desc, col in kpis:
        kc = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_kpi), Inches(2.47), Inches(2.78), Inches(1.22))
        kc.fill.solid()
        kc.fill.fore_color.rgb = WHITE
        kc.line.color.rgb = col
        kc.line.width = Pt(1.5)
        tf_k = kc.text_frame
        tf_k.word_wrap = True
        p_v = tf_k.paragraphs[0]
        p_v.text = val
        p_v.font.size = Pt(14)
        p_v.font.bold = True
        p_v.font.color.rgb = col
        p_l = tf_k.add_paragraph()
        p_l.text = lbl
        p_l.font.size = Pt(7.5)
        p_l.font.bold = True
        p_l.font.color.rgb = NAVY_PRIMARY
        p_d = tf_k.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(6.2)
        p_d.font.color.rgb = TEXT_BODY
        x_kpi += 2.984

    # 3 Gap vs Resolution Cards
    gaps = [
        ("✖ Gap 1: Flat Token Hallucinations",
         "Masood Finding: Raw LLMs treat source code as flat text without compiler AST structure. Harmless comments like '// Note: do not use RSA' triggered false alarms.",
         "Our Proposed Resolution: CPython AST & JCA DFA tokenizers physically prune comments and dead code before AST traversal, systematically eliminating comment-induced false alarms without JVM runtime overhead.",
         ROSE_RED),
        ("✖ Gap 2: Non-Compilable Fix Generation",
         "Masood Finding: Single-turn API prompts emitted hallucinated method names, wrong library versions, and syntax errors, requiring heavy human developer intervention.",
         "Our Proposed Resolution: Bounded LangGraph state-machine agents incorporate iterative AST syntax validation loops to verify import dependencies and type correctness before emitting candidate PQC patches.",
         BLUE_ACCENT),
        ("✖ Gap 3: Zero PQC Agility & Governance",
         "Masood Finding: Entire evaluation was confined to classical ciphers (CWE-327) with no state persistence, no runtime audit trail, and no protection against autonomous code damage.",
         "Our Proposed Resolution: Native NIST FIPS 203 (ML-KEM) & 204 (ML-DSA) migration via liboqs/Bouncy Castle, governed by Human-in-the-Loop and SHA-256 Merkle ledger.",
         EMERALD_GREEN)
    ]
    x_gap = 0.8
    for title, m_finding, o_res, col in gaps:
        gc = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_gap), Inches(3.8), Inches(3.78), Inches(2.32))
        gc.fill.solid()
        gc.fill.fore_color.rgb = WHITE
        gc.line.color.rgb = col
        gc.line.width = Pt(1.5)
        tf_g = gc.text_frame
        tf_g.word_wrap = True
        p_gt = tf_g.paragraphs[0]
        p_gt.text = title
        p_gt.font.size = Pt(8.5)
        p_gt.font.bold = True
        p_gt.font.color.rgb = col
        p_gm = tf_g.add_paragraph()
        p_gm.text = m_finding + "\n"
        p_gm.font.size = Pt(6.8)
        p_gm.font.color.rgb = TEXT_BODY
        p_gr = tf_g.add_paragraph()
        p_gr.text = o_res
        p_gr.font.size = Pt(6.8)
        p_gr.font.bold = True
        p_gr.font.color.rgb = NAVY_PRIMARY
        x_gap += 3.976

    # Bottom Statement Banner
    stmt_banner = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.22), Inches(11.733), Inches(0.85))
    stmt_banner.fill.solid()
    stmt_banner.fill.fore_color.rgb = RGBColor(239, 246, 255)
    stmt_banner.line.color.rgb = BLUE_ACCENT
    stmt_banner.line.width = Pt(1.5)
    tf_st = stmt_banner.text_frame
    tf_st.word_wrap = True
    p_st = tf_st.paragraphs[0]
    p_st.text = "💡 STRATEGIC RESEARCH BRIDGE: Our research does not replicate Masood’s evaluation; we systematically implement the open research challenges documented in Masood’s Chapter 6 (Future Work). We bridge an academic benchmark into an operational, enterprise-grade DevSecOps review tool."
    p_st.font.size = Pt(7.8)
    p_st.font.color.rgb = BLUE_HEADER


    # =========================================================================
    # SLIDE 17: LITERATURE REVIEW SYNTHESIS (CROSS-STUDY CONSENSUS OF ALL 10 PAPERS)
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    set_slide_background(s17)
    add_standard_header(s17, "LITERATURE REVIEW SYNTHESIS: CROSS-STUDY CONSENSUS OF ALL 10 PAPERS", 
                        "Comprehensive Empirical Synthesis Across Classical SAST, Generative AI Assistants, APR Models & Quantum Agility", 
                        "10-Paper Consensus", "17 / 20")

    cards_data = [
        ("✖ 1. Classical SAST Tool Flaws & Total Quantum Blindness",
         "Ami 2022 • Hasan 2024 • Sedghpour 2024",
         "Systematic empirical evaluation of static crypto-detectors (Ami et al., 2022) uncovered 19 structural flaws across 9 major SAST tools, proving that rigid rule-based detectors miss 59.2% of cryptographic misuses and completely fail on dynamic wrappers. Furthermore, software dependency mapping (Hasan et al., 2024) revealed that 68% of cryptographic bugs originate from transitive third-party libraries rather than direct code. Most crucially, comprehensive literature mapping (Sedghpour et al., 2024) established that traditional static tools are 100% blind to quantum threats, with exactly zero automated code-level PQC migration tools documented worldwide.",
         ROSE_RED),
        ("⭐ 2. Generative Insecurity & Unconstrained LLM Hallucinations",
         "Pearce 2022/23 • Masood 2025",
         "Auditing AI code assistants, Pearce et al. (2022, 2023) proved that 40% of Copilot-generated programs introduce vulnerabilities, routinely synthesizing broken legacy ciphers (DES/RC4). In security detection benchmarks, Masood & Vargas Martin (2025) established that while frontier LLMs achieve high recall on synthetic unit tests, unconstrained prompt reasoning triggers an unacceptable 28.4% False Positive Rate on OWASP code and emits 68% uncompilable repair patches due to comment and dead-code hallucinations, proving ungrounded LLMs cannot operate autonomously.",
         BLUE_ACCENT),
        ("⚠ 3. Deep-Learning APR Limitations & Missing Developer Workflows",
         "Fu 2022 • Zhang 2024 • Zhou 2025",
         "While transformer self-attention achieved fine-grained line-level localization (LineVul, Fu 2022) and automated program repair (VulRepair, Fu 2022; AutoCodeRover, Zhang 2024), deep learning models fix only generic syntax bugs without cryptographic domain semantics. Crucially, Zhou et al.'s (2025) comprehensive roadmap SLR of 58 premier studies established that 0% of existing academic works deploy an interactive developer workflow tool, leaving an unresolved operational gulf between experimental models and production DevSecOps pipelines.",
         PURPLE_ACCENT),
        ("✔ 4. Our Proposed Tool: Hybrid Neuro-Symbolic Resolution",
         "Proposed System 2025 • Dual-Engine Multi-Agent Architecture",
         "Our proposed tool directly bridges every empirical gap across the literature through a hybrid neuro-symbolic multi-agent architecture: deterministic compiler AST and JCA pre-filtering eliminate lexical hallucinations by pruning non-executable comments; bounded LangGraph state-machine agents synthesize verified, compilable NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA) patches; and strict Human-in-the-Loop approval gates with a SHA-256 Merkle ledger guarantee zero autonomous code modification risk and tamper-evident SOC 2 compliance.",
         EMERALD_GREEN)
    ]

    coords = [
        (0.8, 1.7),   # Top Left
        (6.8, 1.7),   # Top Right (Generative AI)
        (0.8, 3.95),  # Bottom Left
        (6.8, 3.95)   # Bottom Right (Our System)
    ]

    for (title, citation, body_txt, border_col), (x, y) in zip(cards_data, coords):
        card = s17.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(5.75), Inches(2.15))
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = border_col
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(9.2)
        p_t.font.bold = True
        p_t.font.color.rgb = NAVY_PRIMARY

        p_c = tf.add_paragraph()
        p_c.text = f"Citations: {citation}\n"
        p_c.font.size = Pt(7.0)
        p_c.font.bold = True
        p_c.font.color.rgb = border_col

        p_b = tf.add_paragraph()
        p_b.text = body_txt
        p_b.font.size = Pt(6.8)
        p_b.font.color.rgb = TEXT_BODY

    # Bottom Synthesis Banner on Slide 17
    synth_banner = s17.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.22), Inches(11.75), Inches(0.85))
    synth_banner.fill.solid()
    synth_banner.fill.fore_color.rgb = RGBColor(239, 246, 255) # Light Blue
    synth_banner.line.color.rgb = BLUE_ACCENT
    synth_banner.line.width = Pt(1.5)
    tf_sb = synth_banner.text_frame
    tf_sb.word_wrap = True

    p_sb = tf_sb.paragraphs[0]
    p_sb.text = "💡 EXECUTIVE DEFENSE SYNTHESIS (10-PAPER CONSENSUS): Classical SAST is too rigid and 100% quantum-blind (Ami 2022, Hasan 2024, Sedghpour 2024); unconstrained LLM prompting produces high false alarms (28.4%) and uncompilable code (68% failure) without PQC support (Masood 2025). Our proposed tool unifies compiler AST determinism with bounded multi-agent reasoning, delivering verified, quantum-safe remediation under zero-trust human governance."
    p_sb.font.size = Pt(7.8)
    p_sb.font.color.rgb = BLUE_HEADER

    # =========================================================================
    # SLIDE 18: NEWS ABOUT QUANTUM THREATS & EXPLOITS
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    set_slide_background(s18)
    add_standard_header(s18, "NEWS ABOUT QUANTUM THREATS & CRYPTOGRAPHIC EXPLOITS", 
                        "Global Real-World Incidents, Government Mandates & Critical Software Supply Chain Vulnerabilities", 
                        "Real-World Imperative", "18 / 20")

    news_cards_data = [
        {
            "outlet": "THE STAR BUSINESS • NATIONAL MEDIA (JUNE 3, 2026)",
            "tag": "MALAYSIA PQC MIGRATION FRAMEWORK",
            "title": "Quantum-Safe Encryption Emerges as New Standard in Malaysia",
            "bullets": [
                "• National Mandate: Malaysian Govt launched PQC Migration Framework assisting institutions transitioning from legacy crypto.",
                "• Core Digital Economy: Safeguarding digital payments, online banking & cross-border financial transactions."
            ],
            "url_label": "thestar.com.my — Read Full Article",
            "url": "https://www.thestar.com.my/business/business-news/2026/06/03/quantum-safe-encryption-emerges-as-new-standard",
            "color": CYAN_ACCENT,
            "images": [
                (NEWS_ASSETS_DIR / "news_1_the_star_header.png", 0.08, 1.68),
                (NEWS_ASSETS_DIR / "news_2_the_star_body.png", 1.84, 1.68)
            ]
        },
        {
            "outlet": "NIST • U.S. DEPT OF COMMERCE (AUGUST 13, 2024)",
            "tag": "GLOBAL STANDARDS FINALIZED",
            "title": "NIST Releases First 3 Finalized Post-Quantum Encryption Standards",
            "bullets": [
                "• World's 1st PQC Standards: Ratified FIPS 203 (ML-KEM) for key exchange, FIPS 204 (ML-DSA) & FIPS 205 for signatures.",
                "• Urgent Migration: NIST urges software engineers to begin transitioning source code away from obsolete RSA & ECC."
            ],
            "url_label": "nist.gov — Read Standards Release",
            "url": "https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards",
            "color": EMERALD_GREEN,
            "images": [
                (NEWS_ASSETS_DIR / "news_3_nist_standards.png", 0.08, 3.44)
            ]
        },
        {
            "outlet": "CISA & G7 CYBER SECURITY WG (SEPTEMBER 3, 2026)",
            "tag": "CRITICAL SUPPLY CHAIN MANDATE",
            "title": "Preparing for the Post-Quantum Era: G7 & CISA Call to Action",
            "bullets": [
                "• 5 Strategic Priorities: International directive prioritizing quantum risk awareness, national strategies & R&D.",
                "• Procurement Mandate: Priority #5 explicitly requires integrating PQC into software procurement & DevSecOps."
            ],
            "url_label": "cisa.gov — Read Call to Action Guidance",
            "url": "https://www.cisa.gov/resources-tools/resources/preparing-post-quantum-era-call-action",
            "color": AMBER_WARN,
            "images": [
                (NEWS_ASSETS_DIR / "news_4_cisa_call_to_action.png", 0.08, 3.44)
            ]
        }
    ]

    x_n = 0.8
    for item in news_cards_data:
        # Base card container
        nc = s18.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_n), Inches(1.68), Inches(3.68), Inches(3.22))
        nc.fill.solid()
        nc.fill.fore_color.rgb = WHITE
        nc.line.color.rgb = item["color"]
        nc.line.width = Pt(1.5)

        # Header bar
        hb = s18.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_n + 0.02), Inches(1.70), Inches(3.64), Inches(0.28))
        hb.fill.solid()
        hb.fill.fore_color.rgb = TABLE_ALT_BG
        hb.line.color.rgb = BORDER_LIGHT
        hb.line.width = Pt(0.75)
        p_hb = hb.text_frame.paragraphs[0]
        p_hb.text = item["outlet"]
        p_hb.font.size = Pt(7.0)
        p_hb.font.bold = True
        p_hb.font.color.rgb = item["color"]

        # Insert screenshot images
        for img_path, offset_x, w_in in item["images"]:
            if img_path.exists():
                s18.shapes.add_picture(str(img_path), Inches(x_n + offset_x), Inches(2.02), width=Inches(w_in), height=Inches(0.92))

        # Text below images
        tb = s18.shapes.add_textbox(Inches(x_n + 0.06), Inches(2.98), Inches(3.56), Inches(1.88))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)
        tf.margin_left = Inches(0.02)
        tf.margin_right = Inches(0.02)

        # Tag
        p_tag = tf.paragraphs[0]
        p_tag.text = f"[{item['tag']}]"
        p_tag.font.size = Pt(6.5)
        p_tag.font.bold = True
        p_tag.font.color.rgb = item["color"]

        # Title
        p_head = tf.add_paragraph()
        p_head.text = item["title"]
        p_head.font.size = Pt(8.8)
        p_head.font.bold = True
        p_head.font.color.rgb = NAVY_PRIMARY

        # Bullets
        for b in item["bullets"]:
            p_b = tf.add_paragraph()
            p_b.text = b
            p_b.font.size = Pt(6.8)
            p_b.font.color.rgb = TEXT_BODY

        # Clickable Hyperlink
        p_link = tf.add_paragraph()
        run = p_link.add_run()
        run.text = f"🔗 {item['url_label']}"
        run.font.size = Pt(7.0)
        run.font.bold = True
        run.font.color.rgb = item["color"]
        run.hyperlink.address = item["url"]

        x_n += 4.02

    # Bottom Synthesis Callout Box
    synth = s18.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.02), Inches(11.733), Inches(1.88))
    synth.fill.solid()
    synth.fill.fore_color.rgb = WHITE
    synth.line.color.rgb = BLUE_HEADER
    synth.line.width = Pt(2)
    tf_s = synth.text_frame
    tf_s.word_wrap = True
    p = tf_s.paragraphs[0]
    p.text = "STRATEGIC IMPERATIVE FOR OUR SECURE CODE REVIEW TOOL (BRIDGING POLICY TO SOURCE CODE):\n"
    p.font.size = Pt(8.8)
    p.font.bold = True
    p.font.color.rgb = BLUE_HEADER
    p = tf_s.add_paragraph()
    p.text = "These three landmark developments prove that the post-quantum cryptographic transition is no longer a future hypothesis—it is an active national and global mandate. Malaysia has instituted the National PQC Migration Framework for banking and digital trade; NIST has codified the replacement algorithms (FIPS 203 ML-KEM & FIPS 204 ML-DSA); and CISA / G7 have mandated integrating PQC into software procurement and supply chains. Yet, traditional SAST security tools (SonarQube, Bandit) fail because they treat legacy RSA and ECC as secure. Our project—the Post-Quantum Cryptography-Based Secure Code Review Tool—directly bridges this critical gap by automating AST-based quantum vulnerability detection, enforcing NIST standards, and generating zero-trust remediation diffs directly inside modern DevSecOps pipelines."
    p.font.size = Pt(7.8)
    p.font.color.rgb = TEXT_BODY

    # =========================================================================
    # SLIDE 19: PROJECT TIMELINE & GANTT CHART
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    set_slide_background(s19)
    add_standard_header(
        s19,
        "PROJECT TIMELINE & GANTT CHART (CSF35304)",
        "Comprehensive Milestone Execution Schedule • Semester 1 Session 2026/2027 • UniSZA SMTMIM 3/5",
        "Project Planning & Roadmap",
        "19 / 20"
    )

    # Top Meta Banner
    tb_meta = s19.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.58), Inches(11.733), Inches(0.42))
    tb_meta.fill.solid()
    tb_meta.fill.fore_color.rgb = WHITE
    tb_meta.line.color.rgb = BLUE_HEADER
    tb_meta.line.width = Pt(1.5)
    tf_m = tb_meta.text_frame
    tf_m.word_wrap = True
    p_m = tf_m.paragraphs[0]
    p_m.text = "COURSE: CSF35304 FINAL YEAR PROJECT 1 (SMTMIM 3/5)   |   SPAN: 20/09/2026 – 01/01/2027   |   📍 TODAY: WEEK 6 (25–28 OCT 2026) PROPOSAL DEFENSE   |   🏁 TARGET: 01/01/2027"
    p_m.font.size = Pt(8.0)
    p_m.font.bold = True
    p_m.font.color.rgb = BLUE_HEADER

    # Gantt Table (12 rows: 1 header + 11 tasks, 15 cols: Task/Week + 14 Weeks)
    rows = 12
    cols = 15
    t_shape = s19.shapes.add_table(rows, cols, Inches(0.8), Inches(2.08), Inches(11.733), Inches(4.45))
    table = t_shape.table
    table.columns[0].width = Inches(2.773)  # Task name
    for w in range(1, 15):
        table.columns[w].width = Inches(0.64)  # 14 weeks

    # Table Header
    headers = ["Task / Week"] + [str(w) for w in range(1, 15)]
    DARK_HEADER_BG = RGBColor(9, 30, 58)    # #091e3a (Deep Cyber Navy)
    ROYAL_BLUE_TASK = RGBColor(37, 99, 235) # #2563eb (Royal Cobalt Blue)
    SUNSET_AMBER_MILESTONE = RGBColor(234, 88, 12) # #ea580c (Sunset Amber)

    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_HEADER_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(8.0)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER

    gantt_tasks = [
        ("Title and synopsis", {1: "task", 2: "task"}),
        ("Proposal writing", {3: "task"}),
        ("Literature review", {4: "task", 5: "task", 6: "task"}),
        ("Progress presentation", {6: "milestone"}),
        ("Lab setup (VMs, networks)", {7: "task", 8: "task", 9: "task"}),
        ("Proposal correction", {8: "task"}),
        ("Methodology", {9: "task", 10: "task"}),
        ("Proof of concept", {10: "task", 11: "task"}),
        ("Report writing", {12: "task", 13: "task"}),
        ("Final presentation", {13: "milestone"}),
        ("Report submission", {14: "milestone"}),
    ]

    for i, (task_name, weeks_dict) in enumerate(gantt_tasks, start=1):
        # Col 0: Task label
        c0 = table.cell(i, 0)
        c0.fill.solid()
        c0.fill.fore_color.rgb = WHITE
        p0 = c0.text_frame.paragraphs[0]
        p0.text = task_name
        p0.font.size = Pt(7.5)
        p0.font.bold = True
        p0.font.color.rgb = NAVY_PRIMARY
        p0.alignment = PP_ALIGN.LEFT

        # Cols 1-14: Weeks
        for w in range(1, 15):
            c_w = table.cell(i, w)
            c_w.fill.solid()
            status = weeks_dict.get(w)
            if status == "milestone":
                c_w.fill.fore_color.rgb = SUNSET_AMBER_MILESTONE
            elif status == "task":
                c_w.fill.fore_color.rgb = ROYAL_BLUE_TASK
            else:
                c_w.fill.fore_color.rgb = WHITE

    # Bottom Legend Banner
    leg_box = s19.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.65), Inches(11.733), Inches(0.40))
    leg_box.fill.solid()
    leg_box.fill.fore_color.rgb = WHITE
    leg_box.line.color.rgb = BORDER_LIGHT
    leg_box.line.width = Pt(1)
    tf_l = leg_box.text_frame
    tf_l.word_wrap = True
    p_l = tf_l.paragraphs[0]
    p_l.text = "◼ Project Task Duration (Royal Blue)   |   ◼ Faculty Milestone (Sunset Amber)   |   📍 CURRENT MILESTONE: Week 6 (Proposal Progress Presentation — 28 Oct 2026)"
    p_l.font.size = Pt(7.5)
    p_l.font.bold = True
    p_l.font.color.rgb = NAVY_PRIMARY

    # =========================================================================
    # SLIDE 20: THANK YOU
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    set_slide_background(s20)

    emb20 = s20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.166), Inches(1.2), Inches(1.0), Inches(1.0))
    emb20.fill.solid()
    emb20.fill.fore_color.rgb = WHITE
    emb20.line.color.rgb = BLUE_HEADER
    emb20.line.width = Pt(2)
    p = emb20.text_frame.paragraphs[0]
    p.text = "🛡️"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(32)

    tb_ty = s20.shapes.add_textbox(Inches(1.0), Inches(2.4), Inches(11.333), Inches(2.5))
    tf_ty = tb_ty.text_frame
    tf_ty.word_wrap = True

    p = tf_ty.paragraphs[0]
    p.text = "THANK YOU"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = NAVY_PRIMARY

    p = tf_ty.add_paragraph()
    p.text = "QUESTIONS & DISCUSSION SESSION"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = BLUE_ACCENT

    p = tf_ty.add_paragraph()
    p.text = "\n" + PROJECT_TITLE + "\n" + FACULTY
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(10)
    p.font.color.rgb = TEXT_MUTED

    # Metadata Pill Box
    pill20 = s20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.2), Inches(5.3), Inches(8.9), Inches(0.85))
    pill20.fill.solid()
    pill20.fill.fore_color.rgb = WHITE
    pill20.line.color.rgb = BLUE_HEADER
    pill20.line.width = Pt(1.5)
    tf_p20 = pill20.text_frame
    tf_p20.word_wrap = True
    p = tf_p20.paragraphs[0]
    p.text = f"Student: {STUDENT_NAME} ({MATRIX_NO})   •   Supervisor: {SV_NAME}   •   Track: Agentic Cyber Defence"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = NAVY_PRIMARY


    prs.save(str(PPTX_FILE))
    print(f"[SUCCESS] Native Editable Academic Light Theme PPTX Generated: {PPTX_FILE}")

    for dest in [DOWNLOADS_PPTX, DOWNLOADS_FYP_PPTX]:
        try:
            shutil.copy2(PPTX_FILE, dest)
            print(f"[COPIED] -> {dest}")
        except Exception as e:
            print(f"[WARN] Could not copy to {dest}: {e}")

if __name__ == "__main__":
    create_deck()
