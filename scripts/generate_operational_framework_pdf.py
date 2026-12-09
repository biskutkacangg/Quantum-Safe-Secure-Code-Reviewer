# ============================================================
# scripts/generate_operational_framework_pdf.py
# Generates a 6-Page A4 Landscape Pure-Vector PDF:
#   Page 1: Minimal-Word 5-Stage System Framework (Zero RBAC)
#   Page 2: Stage 1 Flowchart — Ingestion & AST Pre-Filtering
#   Page 3: Stage 2 Flowchart — AI Reasoning & PQC Patch Synthesis
#   Page 4: Stage 3 Flowchart — Compiler & NIST Policy Verification
#   Page 5: Stage 4 Flowchart — Human-in-the-Loop (HITL) Governance
#   Page 6: Stage 5 Flowchart — Audit Ledger & Benchmark Evaluation
#
# Uses ISO 5807 Standard Flowchart Symbols (Oval, Parallelogram,
# Process Rectangle, Decision Diamond) in 100% Pure Vector SVG.
# ============================================================

import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
WORKSPACE = SCRIPTS_DIR.parent
FYP_DIR = WORKSPACE / "fyp"
OUTPUT_DIR = FYP_DIR / "01_Proposals_and_Architecture"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PDF_FILE = OUTPUT_DIR / "PQC_System_Framework_and_Flowcharts.pdf"
DOWNLOADS_DIR = Path.home() / "Downloads" / "fyp"
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADS_PDF = DOWNLOADS_DIR / "PQC_System_Framework_and_Flowcharts.pdf"

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

PROJECT_TITLE = "Post-Quantum Cryptography-Based Secure Code Review Tool"


# ── ISO 5807 SVG Flowchart Shape Helpers ─────────────────────────────────────

def _escape(text: str) -> str:
    return html.escape(text, quote=True)


def fc_oval(cx: float, cy: float, w: float, h: float, lines: list[str],
            fill: str = "#0f172a", stroke: str = "#0f172a", text_color: str = "#ffffff") -> str:
    """Terminator (Start / End) stadium shape."""
    x = cx - w / 2
    y = cy - h / 2
    rx = h / 2
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>']
    start_y = cy - (len(lines) - 1) * 7 + 4
    for i, line in enumerate(lines):
        out.append(
            f'<text x="{cx}" y="{start_y + i * 14}" text-anchor="middle" '
            f'font-size="10.5" font-weight="800" fill="{text_color}">{_escape(line)}</text>'
        )
    return "\n".join(out)


def fc_io(cx: float, cy: float, w: float, h: float, lines: list[str],
          fill: str = "#eff6ff", stroke: str = "#1d4ed8", text_color: str = "#0f172a") -> str:
    """Input / Output parallelogram shape."""
    skew = 14
    x0, y0 = cx - w / 2, cy - h / 2
    x1, y1 = cx + w / 2, cy + h / 2
    pts = f"{x0 + skew},{y0} {x1 + skew},{y0} {x1 - skew},{y1} {x0 - skew},{y1}"
    out = [f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.8" stroke-linejoin="round"/>']
    start_y = cy - (len(lines) - 1) * 6.5 + 3.5
    for i, line in enumerate(lines):
        fw = "800" if i == 0 else "600"
        fs = "10" if i == 0 else "8.8"
        tc = text_color if i == 0 else "#475569"
        out.append(
            f'<text x="{cx}" y="{start_y + i * 13}" text-anchor="middle" '
            f'font-size="{fs}" font-weight="{fw}" fill="{tc}">{_escape(line)}</text>'
        )
    return "\n".join(out)


def fc_proc(cx: float, cy: float, w: float, h: float, lines: list[str],
            fill: str = "#ffffff", stroke: str = "#1d4ed8", accent: str = "#1d4ed8",
            dashed: bool = False) -> str:
    """Process rectangle shape with crisp left accent bar."""
    x = cx - w / 2
    y = cy - h / 2
    dash_attr = ' stroke-dasharray="5,3"' if dashed else ""
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{dash_attr}/>',
        f'<rect x="{x}" y="{y}" width="6" height="{h}" rx="3" fill="{accent}"/>',
    ]
    start_y = cy - (len(lines) - 1) * 6.5 + 3.5
    for i, line in enumerate(lines):
        fw = "800" if i == 0 else "600"
        fs = "10" if i == 0 else "8.6"
        tc = "#0f172a" if i == 0 else "#475569"
        out.append(
            f'<text x="{cx + 2}" y="{start_y + i * 13}" text-anchor="middle" '
            f'font-size="{fs}" font-weight="{fw}" fill="{tc}">{_escape(line)}</text>'
        )
    return "\n".join(out)


def fc_diamond(cx: float, cy: float, w: float, h: float, lines: list[str],
               fill: str = "#fefce8", stroke: str = "#ca8a04") -> str:
    """Decision diamond shape."""
    pts = f"{cx},{cy - h/2} {cx + w/2},{cy} {cx},{cy + h/2} {cx - w/2},{cy}"
    out = [f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.9" stroke-linejoin="round"/>']
    start_y = cy - (len(lines) - 1) * 6 + 3.5
    for i, line in enumerate(lines):
        out.append(
            f'<text x="{cx}" y="{start_y + i * 12}" text-anchor="middle" '
            f'font-size="9.2" font-weight="800" fill="#0f172a">{_escape(line)}</text>'
        )
    return "\n".join(out)


def fc_arrow(points: list[tuple[float, float]], color: str = "#1e293b",
             dashed: bool = False, marker: str = "arr-slate",
             label: str = "", label_pos: tuple[float, float] | None = None,
             label_bg: str = "#ffffff", label_color: str = "#0f172a") -> str:
    """Orthogonal polyline connector with optional pill badge label."""
    d = "M " + " L ".join(f"{px} {py}" for px, py in points)
    dash_attr = ' stroke-dasharray="5,3"' if dashed else ""
    out = [
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.0"{dash_attr} marker-end="url(#{marker})"/>'
    ]
    if label and label_pos:
        lx, ly = label_pos
        pw = max(28, len(label) * 6.5 + 10)
        out.append(
            f'<rect x="{lx - pw/2}" y="{ly - 9}" width="{pw}" height="16" rx="4" '
            f'fill="{label_bg}" stroke="{color}" stroke-width="1.1"/>'
        )
        out.append(
            f'<text x="{lx}" y="{ly + 2.5}" text-anchor="middle" '
            f'font-size="8.2" font-weight="800" fill="{label_color}">{_escape(label)}</text>'
        )
    return "\n".join(out)


def fc_legend_svg(y: float = 524) -> str:
    """Standard ISO 5807 symbol legend bar at bottom of flowchart pages."""
    return f"""
    <g transform="translate(155, {y})">
        <rect x="0" y="0" width="38" height="18" rx="9" fill="#0f172a"/>
        <text x="46" y="12.5" font-size="9.5" font-weight="700" fill="#334155">Terminator (Start / End)</text>

        <polygon points="195,0 230,0 222,18 187,18" fill="#f1f5f9" stroke="#334155" stroke-width="1.5"/>
        <text x="239" y="12.5" font-size="9.5" font-weight="700" fill="#334155">Input / Output (I/O)</text>

        <rect x="368" y="0" width="34" height="18" rx="4" fill="#ffffff" stroke="#334155" stroke-width="1.5"/>
        <text x="410" y="12.5" font-size="9.5" font-weight="700" fill="#334155">Process Step</text>

        <polygon points="518,9 536,0 554,9 536,18" fill="#fefce8" stroke="#ca8a04" stroke-width="1.5"/>
        <text x="562" y="12.5" font-size="9.5" font-weight="700" fill="#334155">Decision Branch</text>

        <line x1="670" y1="9" x2="704" y2="9" stroke="#dc2626" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>
        <text x="712" y="12.5" font-size="9.5" font-weight="700" fill="#334155">Retry / Reject / Loop</text>
    </g>
    """


SVG_DEFS = """
<defs>
    <marker id="arr-slate" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#1e293b"/>
    </marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#059669"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#dc2626"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#1d4ed8"/>
    </marker>
    <marker id="arr-amber" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#b45309"/>
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#0f766e"/>
    </marker>
    <marker id="arr-plum" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#7e22ce"/>
    </marker>
    <marker id="arr-gray" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 9 5 L 0 9 z" fill="#475569"/>
    </marker>
</defs>
"""


# ── Build Stage Flowcharts (Pages 2 to 6) ────────────────────────────────────

def build_stage_1_svg() -> str:
    """Stage 1 Flowchart: Ingestion & AST Pre-Filtering (Sapphire Blue)."""
    parts = [SVG_DEFS]
    # Subtle stage frame
    parts.append('<rect x="30" y="14" width="1120" height="496" rx="14" fill="#f8faff" stroke="#bfdbfe" stroke-width="1.8"/>')

    # Main vertical spine (cx=430) + Python/Java split + Empty Retry + No-Findings Exit
    parts.append(fc_oval(430, 50, 160, 34, ["START: Stage 1"], fill="#1d4ed8", stroke="#1e40af"))
    parts.append(fc_io(430, 114, 240, 44, ["Input: Source Code & Filename", "(.py / .java via Web UI or CLI)"], fill="#eff6ff", stroke="#1d4ed8"))
    parts.append(fc_diamond(430, 196, 200, 62, ["Source Code", "Non-Empty?"], fill="#fefce8", stroke="#ca8a04"))

    # Empty -> HTTP 400 loop back to Input
    parts.append(fc_io(170, 196, 190, 44, ["Output: Error (HTTP 400)", "Prompt Valid Upload"], fill="#fff1f2", stroke="#dc2626"))
    parts.append(fc_arrow([(330, 196), (272, 196)], color="#dc2626", dashed=True, marker="arr-red", label="No", label_pos=(302, 196), label_color="#dc2626"))
    parts.append(fc_arrow([(170, 174), (170, 114), (302, 114)], color="#dc2626", dashed=True, marker="arr-red", label="Retry", label_pos=(170, 142), label_color="#dc2626"))

    # Language Detection + INGEST audit
    parts.append(fc_proc(430, 274, 236, 44, ["Detect Language & Log INGEST", "_detect_language() -> AgentState"], stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_diamond(430, 356, 194, 60, ["Language ==", "Python?"], fill="#fefce8", stroke="#ca8a04"))

    # Left Branch: Java Regex (cx=175, y=356 -> 446)
    parts.append(fc_proc(175, 446, 210, 46, ["Java JCA Pattern Scan", "_scan_java() Regex Matcher"], stroke="#1d4ed8", accent="#1d4ed8"))

    # Right Branch: Python AST Parse (cx=740)
    parts.append(fc_proc(740, 274, 210, 44, ["Parse Python Syntax Tree", "ast.parse(source_code)"], stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_diamond(740, 356, 190, 60, ["Valid AST", "Syntax?"], fill="#fefce8", stroke="#ca8a04"))
    parts.append(fc_proc(740, 446, 236, 48, ["AST Node Filter (Method 02)", "Exclude Comments & Dead Code"], fill="#eff6ff", stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_proc(995, 356, 200, 46, ["Regex Fallback Scan", "Line-by-Line Match"], stroke="#64748b", accent="#64748b", dashed=True))

    # Bottom Merge -> LEGACY_CRYPTO_DB + Findings? -> Output
    parts.append(fc_proc(430, 446, 224, 46, ["Match LEGACY_CRYPTO_DB", "Tag CWE-327 & Severity"], stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_diamond(740, 148, 192, 60, ["Findings", "> 0?"], fill="#fefce8", stroke="#ca8a04"))

    # Wait: let's route bottom merge cleanly on the right side without crossing!
    # Look at cleaner coordinate layout:
    # Let's place Findings > 0? at cx=995, cy=446? No, let's check space:
    # Better yet! Put Start -> Input -> Non-Empty -> Detect -> Python? on LEFT-CENTER (cx=340),
    # Python AST on CENTER-RIGHT (cx=690), Java on FAR-LEFT (cx=145),
    # and Merge -> Match DB -> Findings > 0? -> Outputs on RIGHT (cx=980)!
    # Let's rebuild with ZERO crossing clean orthogonal grid!
    parts = [SVG_DEFS]
    parts.append('<rect x="26" y="14" width="1128" height="496" rx="14" fill="#f8faff" stroke="#bfdbfe" stroke-width="1.8"/>')

    # Column 1 (x=140): Empty Retry | Java Scan
    # Column 2 (x=395): Main Spine (Start -> Input -> Non-Empty? -> Detect Lang -> Python? -> Match DB)
    # Column 3 (x=725): Python AST Branch (ast.parse -> Syntax OK? -> AST Filter Pre-AI)
    # Column 4 (x=1015): Decision & Exit (Regex Fallback / Findings > 0? -> To Stage 2 or Safe Skip)

    # Nodes
    parts.append(fc_oval(395, 48, 155, 32, ["START: Stage 1"], fill="#1d4ed8", stroke="#1e40af"))
    parts.append(fc_io(395, 110, 232, 42, ["Input: Source Code & File", "(.py / .java via Web UI / CLI)"], fill="#eff6ff", stroke="#1d4ed8"))
    parts.append(fc_diamond(395, 192, 186, 58, ["Source Code", "Non-Empty?"], fill="#fefce8", stroke="#ca8a04"))
    parts.append(fc_io(148, 192, 182, 44, ["Error: Empty Payload", "(HTTP 400)"], fill="#fff1f2", stroke="#dc2626"))

    parts.append(fc_proc(395, 274, 226, 44, ["Detect Language & Log INGEST", "_detect_language() -> State"], stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_diamond(395, 358, 186, 58, ["Language ==", "Python?"], fill="#fefce8", stroke="#ca8a04"))

    # Java branch (Left: cx=148, cy=358 -> 454)
    parts.append(fc_proc(148, 454, 196, 46, ["Java JCA Pattern Scan", "_scan_java() Regex"], stroke="#1d4ed8", accent="#1d4ed8"))

    # Python AST branch (cx=710)
    parts.append(fc_proc(710, 192, 204, 44, ["Parse Python AST", "ast.parse(source_code)"], stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_diamond(710, 270, 176, 54, ["AST Syntax", "Valid?"], fill="#fefce8", stroke="#ca8a04"))
    parts.append(fc_proc(710, 344, 224, 46, ["AST Node Filter (Method 02)", "Strip Comments & Dead Code"], fill="#eff6ff", stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_proc(995, 270, 200, 44, ["Regex Fallback Scan", "Line-by-Line Pattern"], stroke="#64748b", accent="#64748b", dashed=True))

    # Merge + Match DB + Findings?
    parts.append(fc_proc(395, 454, 226, 46, ["Match LEGACY_CRYPTO_DB", "Isolate CWE-327 Primitives"], stroke="#1d4ed8", accent="#1d4ed8"))
    parts.append(fc_diamond(710, 454, 182, 56, ["Findings", "> 0?"], fill="#fefce8", stroke="#ca8a04"))

    # Outcomes (cx=1015)
    parts.append(fc_oval(1015, 374, 206, 38, ["Skip AI: Code Safe"], fill="#059669", stroke="#047857"))
    parts.append(fc_oval(1015, 454, 206, 40, ["TO STAGE 2: AI Synthesis"], fill="#1d4ed8", stroke="#1e40af"))

    # Arrows (Zero crossing!)
    parts.append(fc_arrow([(395, 64), (395, 86)], color="#1d4ed8", marker="arr-blue"))
    parts.append(fc_arrow([(395, 131), (395, 160)], color="#1d4ed8", marker="arr-blue"))
    parts.append(fc_arrow([(302, 192), (242, 192)], color="#dc2626", dashed=True, marker="arr-red", label="No", label_pos=(272, 192), label_color="#dc2626"))
    parts.append(fc_arrow([(148, 170), (148, 110), (275, 110)], color="#dc2626", dashed=True, marker="arr-red", label="Retry", label_pos=(148, 136), label_color="#dc2626"))

    parts.append(fc_arrow([(395, 221), (395, 249)], color="#059669", marker="arr-green", label="Yes", label_pos=(395, 234), label_color="#059669"))
    parts.append(fc_arrow([(395, 296), (395, 326)], color="#1d4ed8", marker="arr-blue"))

    # Java No branch: 358 -> left to 148 -> down to 428 -> right to 279
    parts.append(fc_arrow([(302, 358), (148, 358), (148, 428)], color="#1d4ed8", marker="arr-blue", label="No (Java)", label_pos=(225, 358), label_color="#1d4ed8"))
    parts.append(fc_arrow([(246, 454), (279, 454)], color="#1d4ed8", marker="arr-blue"))

    # Python Yes branch: 358 -> up/right to ast.parse (710, 192) cleanly via x=552 gutter!
    parts.append(fc_arrow([(488, 358), (552, 358), (552, 192), (605, 192)], color="#059669", marker="arr-green", label="Yes (Py)", label_pos=(552, 274), label_color="#059669"))
    parts.append(fc_arrow([(710, 214), (710, 240)], color="#1d4ed8", marker="arr-blue"))
    parts.append(fc_arrow([(710, 297), (710, 318)], color="#059669", marker="arr-green", label="Yes", label_pos=(710, 307), label_color="#059669"))
    parts.append(fc_arrow([(798, 270), (892, 270)], color="#dc2626", dashed=True, marker="arr-red", label="No", label_pos=(844, 270), label_color="#dc2626"))

    # Merge Python AST Filter (bottom y=367) & Regex Fallback -> Match LEGACY_CRYPTO_DB along y=386
    parts.append(fc_arrow([(710, 367), (710, 386), (395, 386), (395, 428)], color="#1d4ed8", marker="arr-blue"))
    parts.append(fc_arrow([(995, 292), (995, 316), (848, 316), (848, 386), (508, 386), (508, 428)], color="#64748b", dashed=True, marker="arr-gray"))

    # Match DB -> Findings > 0? (y=426 top vertex -> up to y=406 -> right to x=872 -> up to y=374 -> Skip AI)
    parts.append(fc_arrow([(508, 454), (616, 454)], color="#1d4ed8", marker="arr-blue"))
    parts.append(fc_arrow([(710, 426), (710, 405), (872, 405), (872, 374), (909, 374)], color="#059669", marker="arr-green", label="No", label_pos=(795, 405), label_color="#059669"))
    parts.append(fc_arrow([(801, 454), (909, 454)], color="#1d4ed8", marker="arr-blue", label="Yes", label_pos=(855, 454), label_color="#1d4ed8"))

    parts.append(fc_legend_svg())
    return "\n".join(parts)


def build_stage_2_svg() -> str:
    """Stage 2 Flowchart: AI Reasoning & PQC Patch Synthesis (Warm Amber-Gold)."""
    parts = [SVG_DEFS]
    parts.append('<rect x="26" y="14" width="1128" height="496" rx="14" fill="#fffdf5" stroke="#fde68a" stroke-width="1.8"/>')

    # Main top-left spine (cx=220) -> Algorithm classification branches -> Patch Gen -> LLM CoT Check -> Stage 3
    parts.append(fc_oval(220, 48, 170, 32, ["START: Stage 2"], fill="#b45309", stroke="#92400e"))
    parts.append(fc_io(220, 112, 240, 42, ["Input: Flagged Findings", "(From AgentState / Stage 1)"], fill="#fffbeb", stroke="#b45309"))
    parts.append(fc_diamond(220, 198, 206, 62, ["Crypto Category", "Classification?"], fill="#fefce8", stroke="#ca8a04"))

    # 3 Crypto Branches (cx=560)
    parts.append(fc_proc(560, 112, 246, 44, ["Key Exchange (RSA / DH / ECDH)", "Target: ML-KEM-768 (FIPS 203)"], stroke="#b45309", accent="#b45309"))
    parts.append(fc_proc(560, 198, 246, 44, ["Digital Signature (ECDSA / DSA)", "Target: ML-DSA-65 (FIPS 204)"], stroke="#b45309", accent="#b45309"))
    parts.append(fc_proc(560, 284, 246, 44, ["Symmetric / Hash (DES / MD5 / SHA1)", "Target: AES-256-GCM / SHA-3-256"], stroke="#b45309", accent="#b45309"))

    # Patch Generator (cx=920, cy=198)
    parts.append(fc_proc(920, 198, 250, 50, ["Generate PQC Replacement Code", "pqc_patch_generator_tool()"], fill="#fffbeb", stroke="#b45309", accent="#b45309"))

    # LLM Availability Decision (cx=560, cy=374)
    parts.append(fc_diamond(560, 374, 214, 60, ["LLM API Key", "Available & Online?"], fill="#fefce8", stroke="#ca8a04"))
    parts.append(fc_proc(220, 374, 246, 48, ["Static CoT Fallback Engine", "Deterministic Threat Breakdown"], stroke="#64748b", accent="#64748b", dashed=True))
    parts.append(fc_proc(920, 374, 250, 48, ["LLM Chain-of-Thought Analysis", "node_investigate (CoT + Uncertainty)"], stroke="#b45309", accent="#b45309"))

    # Composite Risk + Audit + End (cx=560, cy=464 -> right to 920, 464)
    parts.append(fc_proc(560, 464, 276, 44, ["Compute Composite Risk & Log", "Store Patches & CoT in AgentState"], stroke="#b45309", accent="#b45309"))
    parts.append(fc_oval(960, 464, 236, 40, ["TO STAGE 3: Verification"], fill="#b45309", stroke="#92400e"))

    # Arrows
    parts.append(fc_arrow([(220, 64), (220, 88)], color="#b45309", marker="arr-amber"))
    parts.append(fc_arrow([(220, 133), (220, 164)], color="#b45309", marker="arr-amber"))

    # Category fan-out (220 -> 560, split at x=352, labels cleanly on horizontal arms at x=394)
    parts.append(fc_arrow([(323, 198), (352, 198), (352, 112), (434, 112)], color="#b45309", marker="arr-amber", label="KEM", label_pos=(394, 112), label_color="#b45309"))
    parts.append(fc_arrow([(323, 198), (434, 198)], color="#b45309", marker="arr-amber", label="SIG", label_pos=(394, 198), label_color="#b45309"))
    parts.append(fc_arrow([(323, 198), (352, 198), (352, 284), (434, 284)], color="#b45309", marker="arr-amber", label="SYM/HASH", label_pos=(394, 284), label_color="#b45309"))

    # 3 targets -> Patch Generator (560 -> 920)
    parts.append(fc_arrow([(683, 112), (742, 112), (742, 198), (792, 198)], color="#b45309", marker="arr-amber"))
    parts.append(fc_arrow([(683, 198), (792, 198)], color="#b45309", marker="arr-amber"))
    parts.append(fc_arrow([(683, 284), (742, 284), (742, 198), (792, 198)], color="#b45309", marker="arr-amber"))

    # Patch Gen -> LLM Check (920, 223 -> down/left to 560, 344 via y=322)
    parts.append(fc_arrow([(920, 223), (920, 322), (560, 322), (560, 341)], color="#b45309", marker="arr-amber"))

    # LLM Check Yes/No
    parts.append(fc_arrow([(667, 374), (792, 374)], color="#059669", marker="arr-green", label="Yes", label_pos=(730, 374), label_color="#059669"))
    parts.append(fc_arrow([(453, 374), (346, 374)], color="#dc2626", dashed=True, marker="arr-red", label="No / Offline", label_pos=(398, 374), label_color="#dc2626"))

    # Both CoT engines -> Composite Risk -> Stage 3
    parts.append(fc_arrow([(220, 398), (220, 464), (419, 464)], color="#64748b", dashed=True, marker="arr-gray"))
    parts.append(fc_arrow([(920, 398), (920, 424), (560, 424), (560, 439)], color="#b45309", marker="arr-amber"))
    parts.append(fc_arrow([(698, 464), (839, 464)], color="#b45309", marker="arr-amber"))

    parts.append(fc_legend_svg())
    return "\n".join(parts)


def build_stage_3_svg() -> str:
    """Stage 3 Flowchart: Compiler & NIST Policy Verification (Deep Teal)."""
    parts = [SVG_DEFS]
    parts.append('<rect x="26" y="14" width="1128" height="496" rx="14" fill="#f4fbfa" stroke="#99f6e4" stroke-width="1.8"/>')

    # Left Spine (cx=260): Start -> Input -> Init retry=0 -> Compile Check -> Compiles?
    parts.append(fc_oval(260, 48, 170, 32, ["START: Stage 3"], fill="#0f766e", stroke="#115e59"))
    parts.append(fc_io(260, 108, 240, 42, ["Input: Proposed PQC Patches", "(From Stage 2 Synthesis)"], fill="#f0fdfa", stroke="#0f766e"))
    parts.append(fc_proc(260, 174, 220, 40, ["Initialize Retry Counter", "attempt = 0  (max = 3)"], stroke="#0f766e", accent="#0f766e"))
    parts.append(fc_proc(260, 244, 240, 46, ["Run Compiler AST Gate", "py_compile / javac [Proposed]"], fill="#f0fdfa", stroke="#0f766e", accent="#0f766e"))
    parts.append(fc_diamond(260, 336, 198, 60, ["Compilation", "Passed?"], fill="#fefce8", stroke="#ca8a04"))

    # Retry Branch below/left (cx=260, cy=446) & Max Retries Block (cx=565, cy=446)
    parts.append(fc_diamond(260, 446, 178, 56, ["attempt", "< 3?"], fill="#fefce8", stroke="#ca8a04"))
    parts.append(fc_proc(90, 290, 130, 56, ["Increment Counter", "& Feed Error Trace", "to Stage 2 AI"], stroke="#dc2626", accent="#dc2626", dashed=True))
    parts.append(fc_io(565, 446, 224, 44, ["Block: Compile Failed", "Escalate to HITL Gate"], fill="#fff1f2", stroke="#dc2626"))

    # Right Verification Spine (cx=660 -> cx=985): Policy Checks
    parts.append(fc_proc(660, 174, 248, 44, ["Verify AST Noise Exclusion", "Confirm Zero Comment False Alarms"], stroke="#0f766e", accent="#0f766e"))
    parts.append(fc_proc(660, 250, 248, 44, ["Evaluate NIST Policy Rules", "pqc_config.yaml (FIPS 203/204/205)"], stroke="#0f766e", accent="#0f766e"))
    parts.append(fc_proc(660, 326, 248, 44, ["Compute CIA Triad Impact", "compute_cia_summary(findings)"], stroke="#0f766e", accent="#0f766e"))

    parts.append(fc_diamond(985, 250, 194, 62, ["All Policy Checks", "Passed?"], fill="#fefce8", stroke="#ca8a04"))
    parts.append(fc_io(985, 136, 210, 44, ["Flag CRITICAL Alert", "Policy Violation Notice"], fill="#fff1f2", stroke="#dc2626"))
    parts.append(fc_io(985, 360, 210, 44, ["Mark Verification Passed", "Patch Ready for Review"], fill="#ecfdf5", stroke="#059669"))
    parts.append(fc_oval(985, 454, 218, 40, ["TO STAGE 4: HITL Gate"], fill="#0f766e", stroke="#115e59"))

    # Arrows
    parts.append(fc_arrow([(260, 64), (260, 84)], color="#0f766e", marker="arr-teal"))
    parts.append(fc_arrow([(260, 129), (260, 151)], color="#0f766e", marker="arr-teal"))
    parts.append(fc_arrow([(260, 194), (260, 218)], color="#0f766e", marker="arr-teal"))
    parts.append(fc_arrow([(260, 267), (260, 303)], color="#0f766e", marker="arr-teal"))

    # Compile No -> attempt < 3?
    parts.append(fc_arrow([(260, 366), (260, 415)], color="#dc2626", dashed=True, marker="arr-red", label="No", label_pos=(260, 390), label_color="#dc2626"))
    parts.append(fc_arrow([(171, 446), (90, 446), (90, 321)], color="#dc2626", dashed=True, marker="arr-red", label="Yes", label_pos=(132, 446), label_color="#dc2626"))
    parts.append(fc_arrow([(90, 262), (90, 244), (137, 244)], color="#dc2626", dashed=True, marker="arr-red"))
    parts.append(fc_arrow([(349, 446), (450, 446)], color="#dc2626", dashed=True, marker="arr-red", label="No", label_pos=(398, 446), label_color="#dc2626"))

    # Compile Yes -> Policy Chain (359,336 -> x=465 -> up to y=174 -> 533,174)
    parts.append(fc_arrow([(359, 336), (465, 336), (465, 174), (533, 174)], color="#059669", marker="arr-green", label="Yes", label_pos=(465, 255), label_color="#059669"))
    parts.append(fc_arrow([(660, 196), (660, 225)], color="#0f766e", marker="arr-teal"))
    parts.append(fc_arrow([(660, 272), (660, 301)], color="#0f766e", marker="arr-teal"))
    parts.append(fc_arrow([(784, 326), (836, 326), (836, 250), (885, 250)], color="#0f766e", marker="arr-teal"))

    # Policy Decision -> Alert / Ready -> Stage 4
    parts.append(fc_arrow([(985, 219), (985, 161)], color="#dc2626", dashed=True, marker="arr-red", label="No", label_pos=(985, 190), label_color="#dc2626"))
    parts.append(fc_arrow([(985, 281), (985, 335)], color="#059669", marker="arr-green", label="Yes", label_pos=(985, 308), label_color="#059669"))
    parts.append(fc_arrow([(985, 382), (985, 431)], color="#0f766e", marker="arr-teal"))
    parts.append(fc_arrow([(1090, 136), (1126, 136), (1126, 454), (1097, 454)], color="#dc2626", dashed=True, marker="arr-red"))
    parts.append(fc_arrow([(677, 446), (760, 446), (760, 454), (873, 454)], color="#dc2626", dashed=True, marker="arr-red"))

    parts.append(fc_legend_svg())
    return "\n".join(parts)


def build_stage_4_svg() -> str:
    """Stage 4 Flowchart: Human-in-the-Loop (HITL) Governance (Royal Plum)."""
    parts = [SVG_DEFS]
    parts.append('<rect x="26" y="14" width="1128" height="496" rx="14" fill="#fdfaff" stroke="#e9d5ff" stroke-width="1.8"/>')

    # Left Column (cx=230): Start -> Input -> MemorySaver Checkpoint -> interrupt() Pause -> Render Diff UI
    parts.append(fc_oval(230, 48, 170, 32, ["START: Stage 4"], fill="#7e22ce", stroke="#6b21a8"))
    parts.append(fc_io(230, 114, 246, 44, ["Input: Verified Findings, CoT", "& Compiled PQC Patches"], fill="#faf5ff", stroke="#7e22ce"))
    parts.append(fc_proc(230, 190, 246, 44, ["Persist Graph Checkpoint", "MemorySaver (thread_id)"], stroke="#7e22ce", accent="#7e22ce"))
    parts.append(fc_proc(230, 268, 246, 48, ["Trigger LangGraph interrupt()", "Halt Autonomous Execution"], fill="#faf5ff", stroke="#7e22ce", accent="#7e22ce"))
    parts.append(fc_io(230, 350, 246, 46, ["Output to Developer UI:", "Side-by-Side Diff + CoT Risk"], fill="#faf5ff", stroke="#7e22ce"))

    # Center-Right Column (cx=610): Wait for Human -> Command(resume) -> Log HITL -> Decision Diamond
    parts.append(fc_io(610, 114, 250, 46, ["Input: Human Reviewer Action", "(Approve / Reject + Comment)"], fill="#faf5ff", stroke="#7e22ce"))
    parts.append(fc_proc(610, 190, 250, 44, ["Resume Workflow State", "Command(resume=payload)"], stroke="#7e22ce", accent="#7e22ce"))
    parts.append(fc_proc(610, 268, 250, 44, ["Record HITL Decision Entry", "Append to audit_trail"], stroke="#7e22ce", accent="#7e22ce"))
    parts.append(fc_diamond(610, 358, 206, 62, ["Human Decision", "== Approved?"], fill="#fefce8", stroke="#ca8a04"))

    # Right Outcomes (cx=985)
    parts.append(fc_proc(985, 290, 238, 48, ["Mark PATCHES_APPROVED", "Ready for Merge & Export"], fill="#ecfdf5", stroke="#059669", accent="#059669"))
    parts.append(fc_proc(985, 418, 238, 48, ["Mark PATCHES_REJECTED", "Block Changes (0 Auto-Writes)"], fill="#fff1f2", stroke="#dc2626", accent="#dc2626"))

    # Merge -> WORKFLOW_COMPLETE -> Stage 5
    parts.append(fc_proc(610, 456, 250, 40, ["Append WORKFLOW_COMPLETE", "node_finalise() Closes State"], stroke="#7e22ce", accent="#7e22ce"))
    parts.append(fc_oval(230, 456, 232, 40, ["TO STAGE 5: Audit & Eval"], fill="#7e22ce", stroke="#6b21a8"))

    # Arrows
    parts.append(fc_arrow([(230, 64), (230, 89)], color="#7e22ce", marker="arr-plum"))
    parts.append(fc_arrow([(230, 136), (230, 165)], color="#7e22ce", marker="arr-plum"))
    parts.append(fc_arrow([(230, 212), (230, 241)], color="#7e22ce", marker="arr-plum"))
    parts.append(fc_arrow([(230, 292), (230, 324)], color="#7e22ce", marker="arr-plum"))

    # UI -> Human Input (230, 350 -> x=418 -> up to y=114 -> 482, 114)
    parts.append(fc_arrow([(353, 350), (418, 350), (418, 114), (482, 114)], color="#7e22ce", marker="arr-plum", label="Await", label_pos=(418, 230), label_color="#7e22ce"))
    parts.append(fc_arrow([(610, 137), (610, 165)], color="#7e22ce", marker="arr-plum"))
    parts.append(fc_arrow([(610, 212), (610, 243)], color="#7e22ce", marker="arr-plum"))
    parts.append(fc_arrow([(610, 290), (610, 324)], color="#7e22ce", marker="arr-plum"))

    # Decision Diamond -> Approve / Reject
    parts.append(fc_arrow([(713, 358), (788, 358), (788, 290), (863, 290)], color="#059669", marker="arr-green", label="Approve", label_pos=(788, 320), label_color="#059669"))
    parts.append(fc_arrow([(713, 358), (788, 358), (788, 418), (863, 418)], color="#dc2626", dashed=True, marker="arr-red", label="Reject", label_pos=(788, 392), label_color="#dc2626"))

    # Approve & Reject -> WORKFLOW_COMPLETE -> Stage 5
    parts.append(fc_arrow([(985, 314), (985, 356), (1126, 356), (1126, 464), (738, 464)], color="#059669", marker="arr-green"))
    parts.append(fc_arrow([(985, 442), (985, 456), (738, 456)], color="#dc2626", dashed=True, marker="arr-red"))
    parts.append(fc_arrow([(485, 456), (349, 456)], color="#7e22ce", marker="arr-plum"))

    parts.append(fc_legend_svg())
    return "\n".join(parts)


def build_stage_5_svg() -> str:
    """Stage 5 Flowchart: Audit Ledger & Benchmark Evaluation (Graphite Slate)."""
    parts = [SVG_DEFS]
    parts.append('<rect x="26" y="14" width="1128" height="496" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.8"/>')

    # Left Spine (cx=235): Start -> Input -> Genesis & SHA-256 Chain -> Generate JSON/TXT -> Integrity Check?
    parts.append(fc_oval(235, 48, 170, 32, ["START: Stage 5"], fill="#334155", stroke="#1e293b"))
    parts.append(fc_io(235, 114, 250, 44, ["Input: Closed Audit Trail", "& CIA Summary (Stage 4)"], fill="#f1f5f9", stroke="#334155"))
    parts.append(fc_proc(235, 192, 250, 48, ["Compute SHA-256 Chain Hash", "_compute_chain_hash(entries)"], stroke="#334155", accent="#334155"))
    parts.append(fc_io(235, 272, 250, 44, ["Export Tamper-Evident Logs", "JSON & TXT (audit.py)"], fill="#f1f5f9", stroke="#334155"))
    parts.append(fc_diamond(235, 362, 210, 62, ["Verify Ledger", "Integrity?"], fill="#fefce8", stroke="#ca8a04"))

    # Integrity Verification Branch (cx=580)
    parts.append(fc_proc(560, 272, 232, 46, ["Recompute SHA-256 Chain", "verify_ledger_integrity()"], stroke="#334155", accent="#334155"))
    parts.append(fc_diamond(560, 362, 186, 58, ["Expected ==", "Actual Hash?"], fill="#fefce8", stroke="#ca8a04"))
    parts.append(fc_io(560, 456, 200, 40, ["Alert: COMPROMISED", "Tampering Detected"], fill="#fff1f2", stroke="#dc2626"))
    parts.append(fc_io(560, 188, 200, 40, ["Status: VERIFIED", "Chain Integrity Intact"], fill="#ecfdf5", stroke="#059669"))

    # Offline Research Benchmark Evaluation Suite (cx=940, Method 05)
    parts.append(fc_proc(940, 128, 266, 48, ["Run Offline Benchmark Suite", "OWASP / Crypto Test Cases [M05]"], fill="#f1f5f9", stroke="#334155", accent="#1d4ed8", dashed=True))
    parts.append(fc_proc(940, 204, 266, 44, ["Measure Detection Accuracy (FPR)", "Wrongly Flagged Benign / Total Benign"], stroke="#1d4ed8", accent="#1d4ed8", dashed=True))
    parts.append(fc_proc(940, 276, 266, 44, ["Measure Compile Success (CSR)", "Compiled Patches / Total Scenarios"], stroke="#0f766e", accent="#0f766e", dashed=True))
    parts.append(fc_proc(940, 348, 266, 44, ["Measure PQC Compliance (PCR)", "FIPS 203/204 Migrated / Total"], stroke="#7e22ce", accent="#7e22ce", dashed=True))
    parts.append(fc_io(940, 418, 250, 40, ["Output: Evaluation Report", "FPR, CSR & PCR Metrics"], fill="#f1f5f9", stroke="#334155"))
    parts.append(fc_oval(940, 478, 196, 34, ["END: Workflow Complete"], fill="#0f172a", stroke="#0f172a"))

    # Arrows
    parts.append(fc_arrow([(235, 64), (235, 89)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(235, 136), (235, 165)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(235, 216), (235, 247)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(235, 294), (235, 328)], color="#334155", marker="arr-gray"))

    # Integrity Yes -> Recompute -> Match?
    parts.append(fc_arrow([(340, 362), (402, 362), (402, 272), (441, 272)], color="#059669", marker="arr-green", label="Yes", label_pos=(402, 318), label_color="#059669"))
    parts.append(fc_arrow([(560, 295), (560, 330)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(560, 391), (560, 433)], color="#dc2626", dashed=True, marker="arr-red", label="No", label_pos=(560, 412), label_color="#dc2626"))
    parts.append(fc_arrow([(653, 362), (710, 362), (710, 188), (663, 188)], color="#059669", marker="arr-green", label="Yes", label_pos=(710, 275), label_color="#059669"))

    # Integrity No (skip check) -> straight down & across to Benchmark Suite
    parts.append(fc_arrow([(235, 393), (235, 488), (748, 488), (748, 128), (804, 128)], color="#475569", dashed=True, marker="arr-gray", label="No (Skip)", label_pos=(330, 488), label_color="#475569"))
    # Verified -> Benchmark Suite
    parts.append(fc_arrow([(560, 168), (560, 128), (804, 128)], color="#059669", marker="arr-green"))

    # Benchmark Stack -> Output -> END
    parts.append(fc_arrow([(940, 152), (940, 179)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(940, 226), (940, 251)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(940, 298), (940, 323)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(940, 370), (940, 395)], color="#334155", marker="arr-gray"))
    parts.append(fc_arrow([(940, 438), (940, 458)], color="#0f172a", marker="arr-slate"))

    parts.append(fc_legend_svg())
    return "\n".join(parts)


STAGE_FLOWCHARTS = [
    ("Stage 1 Flowchart: Ingestion & AST Pre-Filtering",
     "ISO 5807 Process Flow — Language Detection, Non-Executing AST Parsing, Comment Stripping (Method 02) & Legacy Crypto Isolation",
     "STAGE 1 • SAPPHIRE", "chip-sapphire", "Page 2 of 6", build_stage_1_svg()),
    ("Stage 2 Flowchart: AI Reasoning & PQC Patch Synthesis",
     "ISO 5807 Process Flow — Algorithm Classification (ML-KEM / ML-DSA / AES-GCM), Patch Generation & LLM Chain-of-Thought with Static Fallback",
     "STAGE 2 • AMBER", "chip-amber", "Page 3 of 6", build_stage_2_svg()),
    ("Stage 3 Flowchart: Compiler & NIST Policy Verification",
     "ISO 5807 Process Flow — Compiler AST Gate (3-Turn Self-Healing Retry Loop), NIST FIPS 203/204/205 Evaluation & CIA Triad Scoring",
     "STAGE 3 • TEAL", "chip-teal", "Page 4 of 6", build_stage_3_svg()),
    ("Stage 4 Flowchart: Human-in-the-Loop (HITL) Governance",
     "ISO 5807 Process Flow — MemorySaver Checkpointing, LangGraph interrupt() Suspension, Developer Diff Review & Zero-Auto-Write Enforcement",
     "STAGE 4 • PLUM", "chip-plum", "Page 5 of 6", build_stage_4_svg()),
    ("Stage 5 Flowchart: Audit Ledger & Benchmark Evaluation",
     "ISO 5807 Process Flow — Recursive SHA-256 Chain Hashing, Tamper Integrity Verification & Offline Benchmark Metrics (FPR, CSR, PCR)",
     "STAGE 5 • SLATE", "chip-slate", "Page 6 of 6", build_stage_5_svg()),
]


def render_flowchart_pages() -> str:
    pages = []
    for title, subtitle, badge, badge_cls, page_lbl, svg_body in STAGE_FLOWCHARTS:
        pages.append(f"""
<div class="page-container">
    <div class="doc-header">
        <div class="doc-header-left">
            <h1>{_escape(title)}</h1>
            <p>{_escape(subtitle)}</p>
        </div>
        <div class="doc-header-right">
            <span class="badge-pill {badge_cls}">{_escape(badge)}</span>
            <span class="badge-pill emerald">ISO 5807 Standard</span>
        </div>
    </div>

    <div class="diagram-stage">
        <svg viewBox="0 0 1180 554" xmlns="http://www.w3.org/2000/svg"
             font-family="Inter, sans-serif" shape-rendering="geometricPrecision" text-rendering="geometricPrecision">
            {svg_body}
        </svg>
    </div>

    <div class="doc-footer">
        <span><strong>{PROJECT_TITLE}</strong> &bull; Detailed Stage Flowchart (Pure Vector SVG)</span>
        <span>{_escape(title)} &bull; {page_lbl}</span>
    </div>
</div>
""")
    return "\n".join(pages)


html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{PROJECT_TITLE} — System Framework &amp; Stage Flowcharts</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
    @page {{
        size: A4 landscape;
        margin: 7mm 9mm 7mm 9mm;
    }}

    * {{
        box-sizing: border-box;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
    }}

    body {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        color: #0f172a;
        background: #ffffff;
        margin: 0;
        padding: 0;
        line-height: 1.3;
        text-rendering: geometricPrecision;
        -webkit-font-smoothing: antialiased;
    }}

    .page-container {{
        page-break-after: always;
        width: 279mm;
        height: 196mm;
        max-height: 196mm;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}

    .page-container:last-child {{
        page-break-after: avoid;
    }}

    /* ── Top Header Banner ── */
    .doc-header {{
        background: linear-gradient(135deg, #090d16 0%, #172554 55%, #0f172a 100%);
        color: #ffffff;
        padding: 7px 14px;
        border-radius: 7px;
        border-left: 4px solid #38bdf8;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}

    .doc-header-left h1 {{
        margin: 0;
        font-size: 10.6pt;
        font-weight: 800;
        letter-spacing: -0.015em;
        color: #ffffff;
        white-space: nowrap;
    }}

    .doc-header-left p {{
        margin: 1.5px 0 0 0;
        font-size: 6.75pt;
        color: #cbd5e1;
        font-weight: 500;
    }}

    .doc-header-right {{
        display: flex;
        gap: 6px;
        align-items: center;
        flex-shrink: 0;
    }}

    .badge-pill {{
        background: rgba(56, 189, 248, 0.18);
        border: 1px solid #38bdf8;
        color: #e0f2fe;
        font-size: 6.1pt;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 12px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }}

    .badge-pill.emerald {{
        background: rgba(16, 185, 129, 0.22);
        border-color: #34d399;
        color: #d1fae5;
    }}
    .badge-pill.chip-sapphire {{ background: rgba(37, 99, 235, 0.35); border-color: #60a5fa; color: #dbeafe; }}
    .badge-pill.chip-amber {{ background: rgba(217, 119, 6, 0.35); border-color: #fbbf24; color: #fef3c7; }}
    .badge-pill.chip-teal {{ background: rgba(13, 148, 136, 0.35); border-color: #2dd4bf; color: #ccfbf1; }}
    .badge-pill.chip-plum {{ background: rgba(126, 34, 206, 0.35); border-color: #c084fc; color: #f3e8ff; }}
    .badge-pill.chip-slate {{ background: rgba(71, 85, 105, 0.45); border-color: #94a3b8; color: #f1f5f9; }}

    /* ── Diagram Wrapper ── */
    .diagram-stage {{
        flex: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 2px 0;
    }}

    .diagram-stage svg {{
        width: 100%;
        height: auto;
        max-height: 162mm;
        display: block;
    }}

    /* ── Footer Bar ── */
    .doc-footer {{
        border-top: 1px solid #e2e8f0;
        padding-top: 4px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 6.3pt;
        color: #64748b;
    }}
</style>
</head>
<body>

<!-- ══════════════════════════════════════════════════════════════ -->
<!-- PAGE 1: MINIMAL-WORD 5-STAGE SYSTEM FRAMEWORK (ZERO RBAC)      -->
<!-- ══════════════════════════════════════════════════════════════ -->
<div class="page-container">
    <div class="doc-header">
        <div class="doc-header-left">
            <h1>System Framework: {PROJECT_TITLE}</h1>
            <p>5-Stage Hybrid Architecture &bull; AST Pre-Filtering &bull; AI Patch Synthesis &bull; Compiler &amp; NIST Verification &bull; HITL Governance &amp; Audit</p>
        </div>
        <div class="doc-header-right">
            <span class="badge-pill">5-Stage Framework</span>
            <span class="badge-pill emerald">NIST FIPS 203 / 204 / 205</span>
        </div>
    </div>

    <div class="diagram-stage">
        <svg viewBox="0 0 1180 554" xmlns="http://www.w3.org/2000/svg"
             font-family="Inter, sans-serif" shape-rendering="geometricPrecision" text-rendering="geometricPrecision">
            {SVG_DEFS}

            <!-- ══ OUTER TECHNICAL RUNTIME BOUNDARY (STEEL SLATE FRAME) ══ -->
            <rect x="138" y="24" width="1030" height="486" rx="12" fill="#fbfdff" stroke="#334155" stroke-width="1.8" stroke-dasharray="6,4"/>
            <rect x="156" y="12" width="445" height="23" rx="6" fill="#0f172a"/>
            <text x="378.5" y="27" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.2" font-weight="700" fill="#e2e8f0">
                PQC REVIEW ENGINE // FASTAPI + LANGGRAPH + AST
            </text>

            <!-- ══ FAR LEFT: DEVELOPER INPUT (NO RBAC) ══ -->
            <g transform="translate(50, 46)">
                <circle cx="18" cy="11" r="8" fill="#1e293b"/>
                <path d="M4,33 C4,24 10,21 18,21 C26,21 32,24 32,33 Z" fill="#1e293b"/>
                <text x="18" y="48" text-anchor="middle" font-size="11" font-weight="800" fill="#0f172a">Developer</text>
            </g>
            <line x1="68" y1="100" x2="68" y2="122" stroke="#059669" stroke-width="2.2" marker-end="url(#arr-green)"/>

            <rect x="12" y="126" width="112" height="96" rx="10" fill="#f8fafc" stroke="#64748b" stroke-width="1.5" stroke-dasharray="4,3"/>
            <rect x="20" y="134" width="96" height="62" rx="8" fill="#ffffff" stroke="#1e293b" stroke-width="1.6"/>
            <g transform="translate(52, 141)">
                <rect x="0" y="0" width="32" height="20" rx="3" fill="none" stroke="#1d4ed8" stroke-width="1.8"/>
                <line x1="0" y1="6" x2="32" y2="6" stroke="#1d4ed8" stroke-width="1.5"/>
                <circle cx="4.5" cy="3" r="1.1" fill="#1d4ed8"/>
                <circle cx="8.5" cy="3" r="1.1" fill="#1d4ed8"/>
                <circle cx="12.5" cy="3" r="1.1" fill="#1d4ed8"/>
                <path d="M8,13 L14,13 M17,11 L24,11 M17,15 L22,15" stroke="#3b82f6" stroke-width="1.6" stroke-linecap="round"/>
            </g>
            <text x="68" y="177" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Web UI / CLI</text>
            <text x="68" y="189" text-anchor="middle" font-size="8.0" font-weight="600" fill="#475569">.py / .java</text>
            <text x="68" y="213" text-anchor="middle" font-size="8.4" font-weight="700" fill="#475569">Source Input</text>

            <!-- Entry Arrow: Web UI -> Step 1 -->
            <line x1="116" y1="165" x2="162" y2="165" stroke="#059669" stroke-width="2.4" marker-end="url(#arr-green)"/>

            <!-- ═══════════════════════════════════════════════════════════════ -->
            <!-- TIER 1 (UPPER ROW): STAGES 1 -> 2 -> 3 (MINIMAL WORDS)          -->
            <!-- ═══════════════════════════════════════════════════════════════ -->

            <!-- STAGE 1 POD (SAPPHIRE BLUE) -->
            <rect x="152" y="54" width="386" height="202" rx="12" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
            <rect x="168" y="43" width="244" height="21" rx="6" fill="#1d4ed8"/>
            <text x="290" y="57" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">STAGE 1: INGESTION &amp; AST PRE-FILTER</text>

            <!-- STEP 1 (Clean Minimal Title Only) -->
            <rect x="166" y="96" width="108" height="136" rx="9" fill="#ffffff" stroke="#2563eb" stroke-width="1.5"/>
            <rect x="170" y="100" width="20" height="18" rx="5" fill="#1d4ed8"/>
            <text x="180" y="113" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">1</text>
            <g transform="translate(204, 128)">
                <path d="M4,0 L20,0 L28,8 L28,30 L4,30 Z" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8" stroke-linejoin="round"/>
                <path d="M20,0 L20,8 L28,8" fill="none" stroke="#1d4ed8" stroke-width="1.6"/>
                <path d="M16,23 L16,12 M11,16 L16,11 L21,16" fill="none" stroke="#2563eb" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="220" y="182" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Code</text>
            <text x="220" y="196" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Ingestion</text>
            <text x="220" y="216" text-anchor="middle" font-size="8.2" font-weight="700" fill="#1d4ed8">POST /api/scan</text>

            <line x1="274" y1="164" x2="288" y2="164" stroke="#059669" stroke-width="2.2" marker-end="url(#arr-green)"/>

            <!-- STEP 2 (M01) -->
            <rect x="291" y="96" width="108" height="136" rx="9" fill="#ffffff" stroke="#2563eb" stroke-width="1.5"/>
            <rect x="295" y="100" width="20" height="18" rx="5" fill="#1d4ed8"/>
            <text x="305" y="113" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">2</text>
            <rect x="367" y="101" width="26" height="13" rx="5" fill="#dbeafe" stroke="#93c5fd" stroke-width="0.9"/>
            <text x="380" y="110.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#1e40af">M01</text>
            <g transform="translate(330, 128)">
                <rect x="0" y="0" width="30" height="27" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
                <path d="M11,9 L6,13.5 L11,18 M19,9 L24,13.5 L19,18 M16,8 L14,19" fill="none" stroke="#1d4ed8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="345" y="182" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">AST &amp; JCA</text>
            <text x="345" y="196" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Parser</text>
            <text x="345" y="216" text-anchor="middle" font-size="8.2" font-weight="700" fill="#1d4ed8">ast.parse</text>

            <!-- Retry Loop 2 -> 1 -->
            <path d="M 345 96 L 345 78 L 220 78 L 220 92" fill="none" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>

            <line x1="399" y1="164" x2="413" y2="164" stroke="#059669" stroke-width="2.2" marker-end="url(#arr-green)"/>

            <!-- STEP 3 (M02) -->
            <rect x="416" y="96" width="108" height="136" rx="9" fill="#ffffff" stroke="#2563eb" stroke-width="1.5"/>
            <rect x="420" y="100" width="20" height="18" rx="5" fill="#1d4ed8"/>
            <text x="430" y="113" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">3</text>
            <rect x="492" y="101" width="26" height="13" rx="5" fill="#dbeafe" stroke="#93c5fd" stroke-width="0.9"/>
            <text x="505" y="110.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#1e40af">M02</text>
            <g transform="translate(455, 128)">
                <path d="M2,2 L28,2 L18,14 L18,26 L12,23 L12,14 Z" fill="#dbeafe" stroke="#1d4ed8" stroke-width="1.8" stroke-linejoin="round"/>
                <line x1="6" y1="7" x2="24" y2="7" stroke="#2563eb" stroke-width="1.4" stroke-linecap="round"/>
            </g>
            <text x="470" y="182" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Pre-AI</text>
            <text x="470" y="196" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Noise Filter</text>
            <text x="470" y="216" text-anchor="middle" font-size="8.2" font-weight="700" fill="#1d4ed8">CWE-327 Flag</text>

            <line x1="524" y1="164" x2="560" y2="164" stroke="#059669" stroke-width="2.4" marker-end="url(#arr-green)"/>

            <!-- STAGE 2 POD (WARM AMBER-GOLD) -->
            <rect x="550" y="54" width="268" height="202" rx="12" fill="#fffbeb" stroke="#d97706" stroke-width="1.8"/>
            <rect x="566" y="43" width="224" height="21" rx="6" fill="#b45309"/>
            <text x="678" y="57" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">STAGE 2: AI REASONING &amp; PATCHING</text>

            <!-- STEP 4 (M03) -->
            <rect x="564" y="96" width="110" height="136" rx="9" fill="#ffffff" stroke="#d97706" stroke-width="1.5"/>
            <rect x="568" y="100" width="20" height="18" rx="5" fill="#b45309"/>
            <text x="578" y="113" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">4</text>
            <rect x="642" y="101" width="26" height="13" rx="5" fill="#fef3c7" stroke="#fcd34d" stroke-width="0.9"/>
            <text x="655" y="110.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#92400e">M03</text>
            <g transform="translate(604, 128)">
                <circle cx="15" cy="14" r="11.5" fill="#fef3c7" stroke="#b45309" stroke-width="1.8"/>
                <path d="M8,14 L12,14 L14,9 L16,19 L18,14 L22,14" fill="none" stroke="#b45309" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="619" y="182" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">LLM CoT</text>
            <text x="619" y="196" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Reasoning</text>
            <text x="619" y="216" text-anchor="middle" font-size="8.2" font-weight="700" fill="#b45309">Risk Analysis</text>

            <line x1="674" y1="164" x2="688" y2="164" stroke="#059669" stroke-width="2.2" marker-end="url(#arr-green)"/>

            <!-- STEP 5 (M03) -->
            <rect x="692" y="96" width="112" height="136" rx="9" fill="#ffffff" stroke="#d97706" stroke-width="1.5"/>
            <rect x="696" y="100" width="20" height="18" rx="5" fill="#b45309"/>
            <text x="706" y="113" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">5</text>
            <rect x="772" y="101" width="26" height="13" rx="5" fill="#fef3c7" stroke="#fcd34d" stroke-width="0.9"/>
            <text x="785" y="110.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#92400e">M03</text>
            <g transform="translate(733, 128)">
                <circle cx="15" cy="14" r="11.5" fill="#fef3c7" stroke="#b45309" stroke-width="1.8"/>
                <path d="M11,10 L7,14 L11,18 M19,10 L23,14 L19,18 M16,9 L14,19" fill="none" stroke="#b45309" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="748" y="182" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">PQC Patch</text>
            <text x="748" y="196" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Synthesis</text>
            <text x="748" y="216" text-anchor="middle" font-size="8.2" font-weight="700" fill="#b45309">ML-KEM / ML-DSA</text>

            <line x1="804" y1="164" x2="840" y2="164" stroke="#059669" stroke-width="2.4" marker-end="url(#arr-green)"/>

            <!-- STAGE 3 POD (DEEP TEAL) -->
            <rect x="830" y="54" width="322" height="202" rx="12" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.8"/>
            <rect x="846" y="43" width="256" height="21" rx="6" fill="#0f766e"/>
            <text x="974" y="57" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">STAGE 3: COMPILE &amp; NIST VERIFICATION</text>

            <!-- STEP 6 (M04) -->
            <rect x="844" y="96" width="122" height="136" rx="9" fill="#ffffff" stroke="#0d9488" stroke-width="1.5"/>
            <rect x="848" y="100" width="20" height="18" rx="5" fill="#0f766e"/>
            <text x="858" y="113" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">6</text>
            <rect x="934" y="101" width="26" height="13" rx="5" fill="#ccfbf1" stroke="#5eead4" stroke-width="0.9"/>
            <text x="947" y="110.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#115e59">M04</text>
            <g transform="translate(891, 128)">
                <rect x="0" y="1" width="28" height="24" rx="4" fill="#ccfbf1" stroke="#0f766e" stroke-width="1.7"/>
                <path d="M6,10 L10,13 L6,16 M13,16 L21,16" fill="none" stroke="#0f766e" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
                <circle cx="22" cy="7" r="2.3" fill="#059669"/>
            </g>
            <text x="905" y="182" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Compiler</text>
            <text x="905" y="196" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">AST Gate</text>
            <text x="905" y="216" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0f766e">py_compile / javac</text>

            <!-- Self-Heal Loop 6 -> 5 -->
            <path d="M 905 96 L 905 76 L 748 76 L 748 92" fill="none" stroke="#dc2626" stroke-width="1.9" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>

            <line x1="966" y1="164" x2="980" y2="164" stroke="#059669" stroke-width="2.2" marker-end="url(#arr-green)"/>

            <!-- STEP 7 (PDP) -->
            <rect x="984" y="96" width="154" height="136" rx="9" fill="#ffffff" stroke="#0d9488" stroke-width="1.5"/>
            <rect x="988" y="100" width="20" height="18" rx="5" fill="#0f766e"/>
            <text x="998" y="113" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">7</text>
            <rect x="1104" y="101" width="28" height="13" rx="5" fill="#ccfbf1" stroke="#5eead4" stroke-width="0.9"/>
            <text x="1118" y="110.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#115e59">PDP</text>
            <g transform="translate(1047, 125)">
                <path d="M14,0 L27,5 L27,15 C27,23 21,28 14,31 C7,28 1,23 1,15 L1,5 Z" fill="#ccfbf1" stroke="#0f766e" stroke-width="1.8"/>
                <path d="M9,15 L13,19 L20,11" fill="none" stroke="#0f766e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="1061" y="182" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">NIST Policy</text>
            <text x="1061" y="196" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Check</text>
            <text x="1061" y="216" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0f766e">FIPS 203/204/205</text>

            <!-- ══ STRAIGHT VERTICAL TRANSITION: Step 7 -> Step 8 ══ -->
            <line x1="1061" y1="232" x2="1061" y2="332" stroke="#059669" stroke-width="2.5" marker-end="url(#arr-green)"/>

            <!-- ═══════════════════════════════════════════════════════════════ -->
            <!-- TIER 2 (LOWER ROW): STAGES 4 -> OUTCOMES -> STAGE 5             -->
            <!-- ═══════════════════════════════════════════════════════════════ -->

            <!-- STAGE 4 POD (ROYAL PLUM) -->
            <rect x="814" y="302" width="338" height="192" rx="12" fill="#faf5ff" stroke="#7e22ce" stroke-width="1.8"/>
            <rect x="826" y="291" width="214" height="21" rx="6" fill="#7e22ce"/>
            <text x="933" y="305" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">STAGE 4: HITL GOVERNANCE</text>

            <!-- STEP 8 (M04) -->
            <rect x="984" y="336" width="154" height="136" rx="9" fill="#ffffff" stroke="#7e22ce" stroke-width="1.5"/>
            <rect x="988" y="340" width="20" height="18" rx="5" fill="#7e22ce"/>
            <text x="998" y="353" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">8</text>
            <rect x="1104" y="341" width="28" height="13" rx="5" fill="#f3e8ff" stroke="#d8b4fe" stroke-width="0.9"/>
            <text x="1118" y="350.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#6b21a8">M04</text>
            <g transform="translate(1047, 365)">
                <path d="M14,0 L27,5 L27,15 C27,23 21,28 14,31 C7,28 1,23 1,15 L1,5 Z" fill="#7e22ce"/>
                <path d="M9,15 L13,19 L20,11" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="1061" y="422" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Human Review</text>
            <text x="1061" y="436" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">(HITL Gate)</text>
            <text x="1061" y="456" text-anchor="middle" font-size="8.2" font-weight="700" fill="#7e22ce">interrupt()</text>

            <line x1="984" y1="404" x2="968" y2="404" stroke="#059669" stroke-width="2.2" marker-end="url(#arr-green)"/>

            <!-- STEP 9 (M04) -->
            <rect x="828" y="336" width="136" height="136" rx="9" fill="#ffffff" stroke="#7e22ce" stroke-width="1.5"/>
            <rect x="832" y="340" width="20" height="18" rx="5" fill="#7e22ce"/>
            <text x="842" y="353" text-anchor="middle" font-size="10" font-weight="800" fill="#ffffff">9</text>
            <rect x="932" y="341" width="26" height="13" rx="5" fill="#f3e8ff" stroke="#d8b4fe" stroke-width="0.9"/>
            <text x="945" y="350.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#6b21a8">M04</text>
            <g transform="translate(881, 365)">
                <circle cx="15" cy="15" r="9.5" fill="none" stroke="#7e22ce" stroke-width="3.2" stroke-dasharray="4.2,2.8"/>
                <circle cx="15" cy="15" r="4.5" fill="#7e22ce"/>
            </g>
            <text x="896" y="422" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Final</text>
            <text x="896" y="436" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f172a">Decision</text>
            <text x="896" y="456" text-anchor="middle" font-size="8.2" font-weight="700" fill="#7e22ce">Approve / Reject</text>

            <!-- OUTCOME ARROWS FROM STEP 9 -->
            <line x1="828" y1="354" x2="778" y2="354" stroke="#059669" stroke-width="2.4" marker-end="url(#arr-green)"/>
            <line x1="828" y1="450" x2="778" y2="450" stroke="#dc2626" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arr-red)"/>

            <!-- ENFORCEMENT OUTCOMES (MINIMAL) -->
            <rect x="520" y="316" width="254" height="74" rx="10" fill="#ecfdf5" stroke="#059669" stroke-width="1.8"/>
            <g transform="translate(536, 338)">
                <rect x="0" y="0" width="22" height="8" rx="2" fill="#334155"/>
                <rect x="0" y="11" width="22" height="8" rx="2" fill="#334155"/>
                <rect x="0" y="22" width="22" height="8" rx="2" fill="#334155"/>
                <circle cx="20" cy="25" r="6.5" fill="#059669" stroke="#ffffff" stroke-width="1.5"/>
                <path d="M17,25 L19,27 L23,23" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <text x="576" y="349" font-size="10.4" font-weight="800" fill="#065f46">Approved Patch</text>
            <text x="576" y="366" font-size="8.6" font-weight="600" fill="#047857">Ready for Merge &amp; Diff Export</text>

            <rect x="520" y="412" width="254" height="74" rx="10" fill="#fff1f2" stroke="#dc2626" stroke-width="1.8"/>
            <g transform="translate(536, 435)">
                <circle cx="14" cy="14" r="13" fill="#dc2626"/>
                <path d="M9,9 L19,19 M19,9 L9,19" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
            </g>
            <text x="576" y="445" font-size="10.4" font-weight="800" fill="#881337">Rejected / Blocked</text>
            <text x="576" y="462" font-size="8.6" font-weight="600" fill="#9f1239">Zero Autonomous Writes</text>

            <!-- Audit Connectors -->
            <line x1="520" y1="354" x2="478" y2="354" stroke="#475569" stroke-width="2.1" stroke-dasharray="5,3" marker-end="url(#arr-gray)"/>
            <line x1="520" y1="450" x2="478" y2="450" stroke="#475569" stroke-width="2.1" stroke-dasharray="5,3" marker-end="url(#arr-gray)"/>

            <!-- STAGE 5 POD (GRAPHITE SLATE) -->
            <rect x="152" y="302" width="322" height="192" rx="12" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
            <rect x="168" y="291" width="256" height="21" rx="6" fill="#334155"/>
            <text x="296" y="305" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">STAGE 5: AUDIT &amp; EVALUATION</text>

            <!-- STEP 10 (M05 — Clean Minimal Bullets) -->
            <rect x="166" y="330" width="294" height="150" rx="9" fill="#ffffff" stroke="#475569" stroke-width="1.5"/>
            <rect x="171" y="335" width="22" height="18" rx="5" fill="#334155"/>
            <text x="182" y="348" text-anchor="middle" font-size="9.8" font-weight="800" fill="#ffffff">10</text>
            <rect x="424" y="336" width="28" height="13" rx="5" fill="#e2e8f0" stroke="#94a3b8" stroke-width="0.9"/>
            <text x="438" y="345.5" text-anchor="middle" font-size="7.1" font-weight="800" fill="#1e293b">M05</text>

            <g transform="translate(186, 376)">
                <rect x="0" y="0" width="28" height="34" rx="4" fill="#f1f5f9" stroke="#334155" stroke-width="1.8"/>
                <line x1="6" y1="9" x2="22" y2="9" stroke="#334155" stroke-width="2" stroke-linecap="round"/>
                <line x1="6" y1="16" x2="22" y2="16" stroke="#64748b" stroke-width="1.8" stroke-linecap="round"/>
                <line x1="6" y1="23" x2="16" y2="23" stroke="#64748b" stroke-width="1.8" stroke-linecap="round"/>
            </g>

            <text x="232" y="384" font-size="10.4" font-weight="800" fill="#0f172a">SHA-256 Audit &amp; Metrics</text>
            <text x="232" y="406" font-size="9.0" font-weight="600" fill="#334155">Tamper-Evident Ledger (JSON / TXT)</text>
            <text x="232" y="427" font-size="9.2" font-weight="800" fill="#1d4ed8">FPR  &bull;  <tspan fill="#0f766e">CSR</tspan>  &bull;  <tspan fill="#7e22ce">PCR</tspan></text>

            <!-- ══ COMPACT LEGEND ══ -->
            <g transform="translate(235, 524)">
                <line x1="0" y1="9" x2="36" y2="9" stroke="#059669" stroke-width="2.5" marker-end="url(#arr-green)"/>
                <text x="45" y="13" font-size="10" font-weight="700" fill="#334155">Verified / Approved</text>

                <line x1="185" y1="9" x2="221" y2="9" stroke="#dc2626" stroke-width="2.3" stroke-dasharray="5,3" marker-end="url(#arr-red)"/>
                <text x="230" y="13" font-size="10" font-weight="700" fill="#334155">Retry / Self-Heal / Rejected</text>

                <line x1="415" y1="9" x2="451" y2="9" stroke="#475569" stroke-width="2.3" stroke-dasharray="5,3" marker-end="url(#arr-gray)"/>
                <text x="460" y="13" font-size="10" font-weight="700" fill="#334155">Audit Log &amp; Evaluation</text>
            </g>
        </svg>
    </div>

    <div class="doc-footer">
        <span><strong>{PROJECT_TITLE}</strong> &bull; System Framework (Pure Vector SVG)</span>
        <span>See Pages 2–6 for Detailed Stage Flowcharts &bull; Page 1 of 6</span>
    </div>
</div>

{render_flowchart_pages()}

</body>
</html>
"""

with tempfile.NamedTemporaryFile(mode="w", suffix=".html", encoding="utf-8", delete=False) as tmp_html:
    tmp_html.write(html_content)
    tmp_html_path = Path(tmp_html.name)

try:
    cmd = [
        EDGE_EXE,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_FILE}",
        str(tmp_html_path.resolve()),
    ]

    print("[RUNNING] Compiling 6-Page Framework & Stage Flowcharts PDF via Edge headless...")
    res = subprocess.run(cmd, capture_output=True, text=True)
finally:
    tmp_html_path.unlink(missing_ok=True)

if PDF_FILE.exists() and PDF_FILE.stat().st_size > 0:
    print(f"[SUCCESS] Generated PDF: {PDF_FILE} ({PDF_FILE.stat().st_size} bytes)")
    try:
        shutil.copy2(PDF_FILE, DOWNLOADS_PDF)
        print(f"[COPIED] Synced to Downloads: {DOWNLOADS_PDF}")
    except Exception as e:
        print(f"[WARN] Could not copy to Downloads: {e}")

    pdf_bytes = PDF_FILE.read_bytes()
    page_count = len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))
    print(f"[INFO] Verified Page Count: {page_count} page(s)")
else:
    print(f"[ERROR] PDF compilation failed (code={res.returncode}): {res.stderr}")
