# ============================================================
# pqc_agent/audit.py
# Audit Trail Generator — Secure Timestamped Logging
# ============================================================
"""
Generates tamper-evident, timestamped audit logs in both JSON and
human-readable TXT formats.  Each entry is cryptographically
fingerprinted with SHA-256 for integrity verification.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def compute_cia_summary(findings: list[dict]) -> dict[str, int]:
    """Calculate the distribution of impacted CIA Triad pillars across findings."""
    summary = {"Confidentiality": 0, "Integrity": 0, "Availability": 0}
    for f in findings:
        pillars = f.get("cia_triad", [])
        for p in pillars:
            if p in summary:
                summary[p] += 1
    return summary


GENESIS_SEED = "0" * 64


def _canonical_entry_json(entry: dict[str, Any]) -> str:
    """Serialize an audit entry canonically with sorted keys."""
    return json.dumps(entry, sort_keys=True, separators=(",", ":"), default=str)


def _hash_leaf(payload: str) -> str:
    """Domain-separated SHA-256 leaf hash (0x00 || payload)."""
    return hashlib.sha256(b"\x00" + payload.encode("utf-8")).hexdigest()


def _hash_internal(left_hash: str, right_hash: str) -> str:
    """Domain-separated SHA-256 internal Merkle node hash (0x01 || left || right)."""
    return hashlib.sha256(
        b"\x01" + left_hash.encode("ascii") + right_hash.encode("ascii")
    ).hexdigest()


def build_merkle_tree(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Build a binary SHA-256 Merkle Tree over audit entries anchored by a
    dedicated genesis leaf (`0x00 || '0'*64`).
    """
    genesis_leaf = _hash_leaf(GENESIS_SEED)
    leaves = [genesis_leaf] + [_hash_leaf(_canonical_entry_json(e)) for e in entries]
    levels: list[list[str]] = [list(leaves)]

    current = list(leaves)
    while len(current) > 1:
        if len(current) % 2 == 1:
            current.append(current[-1])  # Standard Merkle odd-leaf duplication
        next_level: list[str] = []
        for idx in range(0, len(current), 2):
            next_level.append(_hash_internal(current[idx], current[idx + 1]))
        levels.append(next_level)
        current = next_level

    return {
        "genesis_leaf": genesis_leaf,
        "leaf_hashes": leaves,
        "levels": levels,
        "merkle_root": levels[-1][0],
        "entry_count": len(entries),
        "leaf_count": len(leaves),
    }


def compute_merkle_root(entries: list[dict[str, Any]]) -> str:
    """Return the 64-char hex SHA-256 Merkle Root over the audit entries."""
    return build_merkle_tree(entries)["merkle_root"]


def get_merkle_inclusion_proof(
    entries: list[dict[str, Any]], entry_index: int
) -> dict[str, Any]:
    """Generate a Merkle inclusion proof for audit entry `entry_index` (0-based)."""
    if entry_index < 0 or entry_index >= len(entries):
        raise IndexError(
            f"entry_index {entry_index} out of range for {len(entries)} entries"
        )
    tree = build_merkle_tree(entries)
    levels = tree["levels"]
    leaf_index = entry_index + 1  # Offset by 1 because leaf 0 is the Genesis leaf
    idx = leaf_index
    siblings: list[dict[str, str]] = []

    for level in levels[:-1]:
        padded = list(level)
        if len(padded) % 2 == 1:
            padded.append(padded[-1])
        if idx % 2 == 0:
            siblings.append({"position": "right", "hash": padded[idx + 1]})
        else:
            siblings.append({"position": "left", "hash": padded[idx - 1]})
        idx //= 2

    return {
        "entry_index": entry_index,
        "leaf_index": leaf_index,
        "leaf_hash": tree["leaf_hashes"][leaf_index],
        "genesis_leaf": tree["genesis_leaf"],
        "proof": siblings,
        "merkle_root": tree["merkle_root"],
    }


def verify_merkle_inclusion_proof(
    leaf_hash: str, proof: list[dict[str, str]], expected_root: str
) -> bool:
    """Verify a Merkle inclusion proof against an expected SHA-256 Merkle Root."""
    cur = leaf_hash
    for step in proof:
        pos = step.get("position")
        sib = step.get("hash", "")
        if pos == "left":
            cur = _hash_internal(sib, cur)
        elif pos == "right":
            cur = _hash_internal(cur, sib)
        else:
            return False
    return cur == expected_root


def verify_merkle_ledger(
    entries: list[dict[str, Any]], expected_root: str
) -> dict[str, Any]:
    """
    Recompute Merkle tree over `entries`, compare Merkle root against
    `expected_root`, and verify every entry's inclusion proof.
    """
    tree = build_merkle_tree(entries)
    actual_root = tree["merkle_root"]
    root_matches = actual_root == expected_root
    proofs_verified = 0
    for idx in range(len(entries)):
        pr = get_merkle_inclusion_proof(entries, idx)
        if verify_merkle_inclusion_proof(pr["leaf_hash"], pr["proof"], expected_root):
            proofs_verified += 1
    all_valid = root_matches and (proofs_verified == len(entries))
    return {
        "valid": all_valid,
        "root_matches": root_matches,
        "expected_root": expected_root,
        "actual_root": actual_root,
        "genesis_leaf": tree["genesis_leaf"],
        "leaf_count": tree["leaf_count"],
        "entries_verified": proofs_verified,
        "entries_total": len(entries),
    }


def generate_audit_json(
    audit_trail: list[dict],
    metadata: dict[str, Any] | None = None,
    latest_only: bool = False,
) -> str:
    """
    Generate a JSON audit report with integrity hash and CIA impact analysis.
    If latest_only is True, filters to only retain the latest human approval records.

    Args:
        audit_trail: List of AuditEntry dicts from the agent state.
        metadata: Optional additional metadata (file_name, language, etc.)
        latest_only: Whether to keep only latest approval events (default False).

    Returns:
        Pretty-printed JSON string of the complete audit report.
    """
    entries_to_report = filter_latest_audit(audit_trail) if latest_only else audit_trail
    tree = build_merkle_tree(entries_to_report)
    merkle_root = tree["merkle_root"]
    inclusion_proofs = [
        get_merkle_inclusion_proof(entries_to_report, idx)
        for idx in range(len(entries_to_report))
    ]
    meta = dict(metadata or {})
    findings = meta.get("findings", [])
    if findings and "cia_summary" not in meta:
        meta["cia_summary"] = compute_cia_summary(findings)

    report = {
        "audit_report": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "version": "2.0.0",
            "agent": "PQC Secure-Code Reviewer Agent",
            "status": meta.get("decision", "pending").upper(),
            "ledger_type": "SHA-256 Binary Merkle Tree",
            "merkle_root_sha256": merkle_root,
            "merkle_genesis_leaf": tree["genesis_leaf"],
            "merkle_leaf_count": tree["leaf_count"],
            "entry_count": len(entries_to_report),
            "cia_triad_summary": meta.get("cia_summary", {}),
            "metadata": meta,
        },
        "entries": entries_to_report,
        "merkle_inclusion_proofs": inclusion_proofs,
    }

    return json.dumps(report, indent=2, default=str)


def filter_latest_audit(audit_trail: list[dict]) -> list[dict]:
    """
    Filter the audit trail to retain only the latest human approval/decision records,
    discarding raw preliminary system/scanning steps.
    """
    if not audit_trail:
        return []

    # Find human decision or patch approval entries
    approved_entries = [
        e for e in audit_trail
        if e.get("action") in ("HITL_DECISION_APPROVED", "PATCHES_APPROVED", "HITL_DECISION_REJECTED", "PATCHES_REJECTED")
        or e.get("actor") == "human"
    ]
    if approved_entries:
        return approved_entries

    return [audit_trail[-1]]


def generate_audit_txt(
    audit_trail: list[dict],
    metadata: dict[str, Any] | None = None,
    latest_only: bool = False,
) -> str:
    """
    Generate a clean human-readable TXT audit report including CIA Triad analysis.
    If latest_only is True, filters out intermediate scanning steps to focus on
    the latest human approval/decision.
    """
    entries_to_report = filter_latest_audit(audit_trail) if latest_only else audit_trail
    tree = build_merkle_tree(entries_to_report)
    merkle_root = tree["merkle_root"]
    meta = dict(metadata or {})
    decision = meta.get("decision", "pending").upper()

    lines: list[str] = []
    lines.append("=" * 72)
    lines.append("  PQC SECURE-CODE REVIEWER AGENT - AUDIT TRAIL")
    lines.append("=" * 72)
    lines.append(f"  Generated : {datetime.now(timezone.utc).isoformat()}")
    if decision in ("APPROVED", "REJECTED"):
        lines.append(f"  Status    : {decision} (Human-in-the-Loop Verified)")
    lines.append(f"  Entries   : {len(entries_to_report)} (Merkle Leaves: {tree['leaf_count']})")
    lines.append(f"  Genesis   : {tree['genesis_leaf']}")
    lines.append(f"  MerkleRoot: SHA-256 = {merkle_root}")

    if meta:
        lines.append(f"  File      : {meta.get('file_name', 'N/A')}")
        lines.append(f"  Language  : {meta.get('language', 'N/A')}")
        cia = meta.get("cia_summary")
        if not cia and "findings" in meta:
            cia = compute_cia_summary(meta["findings"])
        if cia:
            lines.append("  CIA Triad Impact Breakdown:")
            lines.append(f"    - Confidentiality (HNDL Threat) : {cia.get('Confidentiality', 0)}")
            lines.append(f"    - Integrity (Quantum Forgery)   : {cia.get('Integrity', 0)}")
            lines.append(f"    - Availability (PQC Overhead)   : {cia.get('Availability', 0)}")

    lines.append("=" * 72)
    lines.append("")

    for i, entry in enumerate(entries_to_report, start=1):
        ts = entry.get("timestamp", "N/A")
        actor = entry.get("actor", "N/A")
        action = entry.get("action", "N/A")
        detail = entry.get("detail", "N/A")

        # Strip markdown syntax and emojis for clean plain text
        clean_detail = (
            detail.replace("## ✅ ", "")
            .replace("## ❌ ", "")
            .replace("## ", "")
            .replace("**", "")
            .strip()
        )

        lines.append(f"  [{i:03d}] {ts}")
        lines.append(f"        Actor  : {actor}")
        lines.append(f"        Action : {action}")
        lines.append(f"        Detail : {clean_detail}")
        if entry.get("metadata"):
            for k, v in entry["metadata"].items():
                if v:
                    lines.append(f"        {k}: {v}")
        lines.append("")

    lines.append("=" * 72)
    lines.append("  END OF AUDIT TRAIL")
    lines.append("=" * 72)

    return "\n".join(lines)


def save_audit_file(
    audit_trail: list[dict],
    output_dir: str | Path = ".",
    file_name: str = "audit_trail",
    metadata: dict[str, Any] | None = None,
    formats: tuple[str, ...] = ("json", "txt"),
) -> dict[str, Path]:
    """
    Save audit trail to disk in the specified formats.

    Returns:
        Dict mapping format name to the saved file path.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: dict[str, Path] = {}

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    if "json" in formats:
        json_path = output_dir / f"{file_name}_{timestamp}.json"
        json_path.write_text(
            generate_audit_json(audit_trail, metadata), encoding="utf-8"
        )
        saved["json"] = json_path

    if "txt" in formats:
        txt_path = output_dir / f"{file_name}_{timestamp}.txt"
        txt_path.write_text(
            generate_audit_txt(audit_trail, metadata), encoding="utf-8"
        )
        saved["txt"] = txt_path

    return saved
