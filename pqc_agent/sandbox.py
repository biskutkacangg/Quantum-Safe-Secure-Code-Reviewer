# ============================================================
# pqc_agent/sandbox.py
# Docker / CI-CD Isolated Compilation Sandbox (Default Mode)
# ============================================================
"""
Enforces isolated container compilation via Docker (`Dockerfile.sandbox`,
image `pqc-sandbox:latest`) as the default Stage 3 execution path.

Hard Rule #3 & #6 Compliance:
  - Default mode is ALWAYS `docker` (`PQC_SANDBOX_MODE=docker`).
  - Host compilation is NEVER silently used as a fallback when Docker
    is unavailable. Instead, `sandbox_blocked=True` and the exact
    `blocker_code` (`DOCKER_CLI_NOT_INSTALLED`, `DOCKER_DAEMON_UNREACHABLE`,
    or `SANDBOX_IMAGE_NOT_BUILT`) are returned honestly.
  - Explicit unsandboxed host execution is only available when the caller
    explicitly requests `sandbox_mode="local_host_explicit"`.
"""

from __future__ import annotations

import ast
import os
import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SANDBOX_IMAGE = os.getenv("PQC_SANDBOX_IMAGE", "pqc-sandbox:latest")
DEFAULT_BC_JAR = ROOT_DIR / "vendor" / "bcprov-jdk18on-1.80.jar"
SANDBOX_CONTAINER_UID = 10002
SANDBOX_CONTAINER_GID = 10002


def _prepare_bind_mount_permissions(tmp_dir: Path, source_file: Path) -> list[str]:
    """
    Align container UID/GID with host temp bind-mount ownership on POSIX.

    - Non-root host user: pass `--user <uid>:<gid>` and `HOME=/tmp` so the
      container process can read/write `/work` without loosening permissions.
    - Root host user (uid == 0): keep unprivileged container `sandboxuser`
      (10002:10002) and chown the temp directory/source file to match.
    """
    user_args: list[str] = ["-e", "HOME=/tmp"]
    if hasattr(os, "getuid") and hasattr(os, "getgid"):
        uid = os.getuid()
        gid = os.getgid()
        if uid != 0:
            user_args.extend(["--user", f"{uid}:{gid}"])
            return user_args
        try:
            os.chown(tmp_dir, SANDBOX_CONTAINER_UID, SANDBOX_CONTAINER_GID)
            os.chown(source_file, SANDBOX_CONTAINER_UID, SANDBOX_CONTAINER_GID)
        except OSError:
            os.chmod(tmp_dir, 0o777)
            os.chmod(source_file, 0o644)
    return user_args


def get_sandbox_mode(explicit_mode: str | None = None) -> str:
    """Return active sandbox mode (defaults strictly to 'docker')."""
    return (explicit_mode or os.getenv("PQC_SANDBOX_MODE", "docker")).strip().lower()


def probe_docker_sandbox(image_tag: str = DEFAULT_SANDBOX_IMAGE) -> dict[str, Any]:
    """Check whether Docker CLI, daemon, and built sandbox image are available."""
    docker_bin = shutil.which("docker")
    if not docker_bin:
        return {
            "available": False,
            "blocker": "DOCKER_CLI_NOT_INSTALLED",
            "detail": (
                "docker executable not found on PATH; isolated Docker sandbox "
                "cannot run on this host."
            ),
            "image": image_tag,
        }

    try:
        info = subprocess.run(
            [docker_bin, "info"],
            capture_output=True,
            text=True,
            timeout=6,
        )
        if info.returncode != 0:
            err = (info.stderr or info.stdout or "Docker daemon not responding").strip()
            return {
                "available": False,
                "blocker": "DOCKER_DAEMON_UNREACHABLE",
                "detail": err[:240],
                "image": image_tag,
            }

        img = subprocess.run(
            [docker_bin, "image", "inspect", image_tag],
            capture_output=True,
            text=True,
            timeout=6,
        )
        if img.returncode != 0:
            return {
                "available": False,
                "blocker": "SANDBOX_IMAGE_NOT_BUILT",
                "detail": (
                    f"Docker image '{image_tag}' not found. "
                    f"Build it with: docker build -f Dockerfile.sandbox -t {image_tag} ."
                ),
                "image": image_tag,
            }
    except (subprocess.TimeoutExpired, OSError) as exc:
        return {
            "available": False,
            "blocker": "DOCKER_PROBE_ERROR",
            "detail": str(exc),
            "image": image_tag,
        }

    return {
        "available": True,
        "blocker": None,
        "detail": f"Docker sandbox ready ({image_tag}).",
        "image": image_tag,
    }


def _extract_java_class_and_source(code: str) -> tuple[str, str]:
    m_pub = re.search(r"\bpublic\s+class\s+([A-Za-z_]\w*)", code)
    m_cls = re.search(r"\bclass\s+([A-Za-z_]\w*)", code)
    if m_pub:
        return m_pub.group(1), code
    if m_cls:
        return m_cls.group(1), code
    class_name = "PQCPatchCheck"
    return class_name, f"public class {class_name} {{\n{code}\n}}"


def run_sandbox_compile(
    code: str,
    language: str = "python",
    sandbox_mode: str | None = None,
    bc_jar: Path | None = None,
) -> dict[str, Any]:
    """
    Compile a PQC patch inside the configured sandbox.
    Default mode (`docker`) refuses silent fallback to host compilation.
    """
    cleaned = (code or "").strip()
    if not cleaned:
        return {
            "compile_passed": False,
            "sandbox_blocked": False,
            "sandbox_mode": get_sandbox_mode(sandbox_mode),
            "blocker_code": None,
            "compile_method": "empty_check",
            "compile_status": "BLOCKED_COMPILE_FAIL",
            "compile_message": "Patched code is empty.",
        }

    mode = get_sandbox_mode(sandbox_mode)
    lang = (language or "python").lower().strip()
    jar_path = bc_jar or DEFAULT_BC_JAR

    if mode == "docker":
        probe = probe_docker_sandbox()
        if not probe["available"]:
            return {
                "compile_passed": False,
                "sandbox_blocked": True,
                "sandbox_mode": "docker",
                "blocker_code": probe["blocker"],
                "compile_method": f"docker_sandbox (BLOCKED: {probe['blocker']})",
                "compile_status": "BLOCKED_SANDBOX_UNAVAILABLE",
                "compile_message": f"Docker sandbox blocker: {probe['detail']}",
            }

        docker_bin = shutil.which("docker") or "docker"
        image_tag = probe["image"]
        try:
            with tempfile.TemporaryDirectory(prefix="pqc_dkr_") as tmpdir:
                tmp = Path(tmpdir)
                if lang == "python":
                    src_path = tmp / "patch_check.py"
                    src_path.write_text(cleaned, encoding="utf-8")
                    user_args = _prepare_bind_mount_permissions(tmp, src_path)
                    cmd = [
                        docker_bin,
                        "run",
                        "--rm",
                        "--network=none",
                        "--memory=256m",
                        "--cpus=1.0",
                        *user_args,
                        "-v",
                        f"{tmp.resolve()}:/work:rw",
                        image_tag,
                        "python3",
                        "-m",
                        "py_compile",
                        "/work/patch_check.py",
                    ]
                    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    passed = proc.returncode == 0
                    msg = (
                        "Docker sandbox Python bytecode compilation passed."
                        if passed
                        else (proc.stderr or proc.stdout or "py_compile failed").strip()[:400]
                    )
                    return {
                        "compile_passed": passed,
                        "sandbox_blocked": False,
                        "sandbox_mode": "docker",
                        "blocker_code": None,
                        "compile_method": "docker_sandbox (py_compile)",
                        "compile_status": "PASSED" if passed else "BLOCKED_COMPILE_FAIL",
                        "compile_message": msg,
                    }

                class_name, java_source = _extract_java_class_and_source(cleaned)
                java_src_path = tmp / f"{class_name}.java"
                java_src_path.write_text(java_source, encoding="utf-8")
                user_args = _prepare_bind_mount_permissions(tmp, java_src_path)
                cmd = [
                    docker_bin,
                    "run",
                    "--rm",
                    "--network=none",
                    "--memory=384m",
                    "--cpus=1.0",
                    *user_args,
                    "-v",
                    f"{tmp.resolve()}:/work:rw",
                    image_tag,
                    "javac",
                    "-J-Xms16m",
                    "-J-Xmx128m",
                    "-cp",
                    "/opt/pqc/bcprov-jdk18on-1.80.jar:/work",
                    f"/work/{class_name}.java",
                ]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=35)
                class_file = tmp / f"{class_name}.class"
                passed = proc.returncode == 0 and class_file.exists()
                msg = (
                    f"Docker sandbox javac succeeded ({class_name}.class)."
                    if passed
                    else (proc.stderr or proc.stdout or "javac failed").strip()[:400]
                )
                return {
                    "compile_passed": passed,
                    "sandbox_blocked": False,
                    "sandbox_mode": "docker",
                    "blocker_code": None,
                    "compile_method": "docker_sandbox (javac + BCPQC)",
                    "compile_status": "PASSED" if passed else "BLOCKED_COMPILE_FAIL",
                    "compile_message": msg,
                }
        except (subprocess.TimeoutExpired, OSError) as exc:
            return {
                "compile_passed": False,
                "sandbox_blocked": True,
                "sandbox_mode": "docker",
                "blocker_code": "DOCKER_EXECUTION_ERROR",
                "compile_method": "docker_sandbox (ERROR)",
                "compile_status": "BLOCKED_SANDBOX_UNAVAILABLE",
                "compile_message": f"Docker container execution failed: {exc}",
            }

    if mode != "local_host_explicit":
        return {
            "compile_passed": False,
            "sandbox_blocked": True,
            "sandbox_mode": mode,
            "blocker_code": "UNSUPPORTED_SANDBOX_MODE",
            "compile_method": f"sandbox ({mode})",
            "compile_status": "BLOCKED_SANDBOX_UNAVAILABLE",
            "compile_message": (
                f"Unsupported sandbox mode '{mode}'. Use 'docker' (default) "
                "or 'local_host_explicit'."
            ),
        }

    # Explicit unsandboxed host compilation (never default)
    if lang == "python":
        try:
            ast.parse(cleaned)
            with tempfile.TemporaryDirectory(prefix="pqc_py_host_") as tmpdir:
                src_path = Path(tmpdir) / "patch_check.py"
                src_path.write_text(cleaned, encoding="utf-8")
                py_compile.compile(str(src_path), doraise=True)
            return {
                "compile_passed": True,
                "sandbox_blocked": False,
                "sandbox_mode": "local_host_explicit (UNSANDBOXED)",
                "blocker_code": None,
                "compile_method": "ast.parse + py_compile (local_host_explicit)",
                "compile_status": "PASSED",
                "compile_message": "Python AST and bytecode compilation passed (explicit host mode).",
            }
        except (SyntaxError, py_compile.PyCompileError) as exc:
            return {
                "compile_passed": False,
                "sandbox_blocked": False,
                "sandbox_mode": "local_host_explicit (UNSANDBOXED)",
                "blocker_code": None,
                "compile_method": "ast.parse + py_compile (local_host_explicit)",
                "compile_status": "BLOCKED_COMPILE_FAIL",
                "compile_message": f"Compilation failed: {exc}",
            }

    javac_bin = shutil.which("javac")
    if not javac_bin:
        return {
            "compile_passed": False,
            "sandbox_blocked": True,
            "sandbox_mode": "local_host_explicit (UNSANDBOXED)",
            "blocker_code": "JAVAC_NOT_INSTALLED",
            "compile_method": "javac (BLOCKED: missing)",
            "compile_status": "BLOCKED_SANDBOX_UNAVAILABLE",
            "compile_message": "javac binary not found on PATH.",
        }

    class_name, java_source = _extract_java_class_and_source(cleaned)
    try:
        with tempfile.TemporaryDirectory(prefix="pqc_javac_host_") as tmpdir:
            java_file = Path(tmpdir) / f"{class_name}.java"
            java_file.write_text(java_source, encoding="utf-8")
            cmd = [javac_bin, "-J-Xms16m", "-J-Xmx128m", "-J-XX:+UseSerialGC"]
            if jar_path.exists():
                cmd.extend(["-cp", str(jar_path.resolve())])
            cmd.append(str(java_file))
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            class_file = Path(tmpdir) / f"{class_name}.class"
            if proc.returncode == 0 and class_file.exists():
                return {
                    "compile_passed": True,
                    "sandbox_blocked": False,
                    "sandbox_mode": "local_host_explicit (UNSANDBOXED)",
                    "blocker_code": None,
                    "compile_method": "javac + BCPQC (local_host_explicit)",
                    "compile_status": "PASSED",
                    "compile_message": f"Java bytecode compilation succeeded ({class_name}.class).",
                }
            err = (proc.stderr or proc.stdout or "Unknown javac error").strip()
            return {
                "compile_passed": False,
                "sandbox_blocked": False,
                "sandbox_mode": "local_host_explicit (UNSANDBOXED)",
                "blocker_code": None,
                "compile_method": "javac + BCPQC (local_host_explicit)",
                "compile_status": "BLOCKED_COMPILE_FAIL",
                "compile_message": f"javac failed (exit {proc.returncode}): {err[:400]}",
            }
    except (subprocess.TimeoutExpired, OSError) as exc:
        return {
            "compile_passed": False,
            "sandbox_blocked": False,
            "sandbox_mode": "local_host_explicit (UNSANDBOXED)",
            "blocker_code": None,
            "compile_method": "javac + BCPQC (local_host_explicit)",
            "compile_status": "BLOCKED_COMPILE_FAIL",
            "compile_message": f"javac execution error: {exc}",
        }
