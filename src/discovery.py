"""Section 2: Read-only system discovery and access assessment.

This module ONLY reads and reports information. It never modifies the
system and never operates on files outside the sandbox. File statistics
are computed exclusively over the synthetic workspace.
"""

from __future__ import annotations

import getpass
import os
import platform
import socket
import string
from collections import Counter
from pathlib import Path

from src.common.paths import SandboxGuard


def system_info() -> dict:
    """Return read-only host/OS/user information."""
    try:
        username = getpass.getuser()
    except Exception:
        username = "unknown"
    return {
        "hostname": socket.gethostname(),
        "os": platform.system(),
        "os_version": platform.version(),
        "os_release": platform.release(),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "current_user": username,
    }


def available_drives() -> list[str]:
    """List available drives/mount roots (read-only)."""
    if os.name == "nt":
        drives = []
        for letter in string.ascii_uppercase:
            root = f"{letter}:\\"
            if os.path.exists(root):
                drives.append(root)
        return drives
    return ["/"]


def user_profiles() -> list[str]:
    """List user profile directory names (read-only, names only)."""
    base = Path("C:/Users") if os.name == "nt" else Path("/home")
    if not base.exists():
        return []
    try:
        return sorted(p.name for p in base.iterdir() if p.is_dir())
    except PermissionError:
        return ["<access denied>"]


def access_assessment(guard: SandboxGuard) -> dict:
    """Demonstrate permission facts for the synthetic workspace (read-only)."""
    ws = guard.synthetic
    return {
        "workspace": str(guard.workspace),
        "readable": os.access(ws, os.R_OK),
        "writable": os.access(ws, os.W_OK),
        "executable": os.access(ws, os.X_OK),
        "note": "Permissions are reported as-is; OS permissions are never bypassed.",
    }


def synthetic_stats(guard: SandboxGuard) -> dict:
    """Compute file-type counts, counts and total size over synthetic data."""
    ws = guard.synthetic
    type_counter: Counter = Counter()
    total_size = 0
    file_count = 0
    if ws.exists():
        for f in ws.iterdir():
            if f.is_file():
                file_count += 1
                total_size += f.stat().st_size
                type_counter[f.suffix or "<none>"] += 1
    return {
        "file_types": dict(type_counter),
        "file_count": file_count,
        "total_size_bytes": total_size,
    }


def full_report(guard: SandboxGuard) -> dict:
    return {
        "system": system_info(),
        "drives": available_drives(),
        "user_profiles": user_profiles(),
        "access": access_assessment(guard),
        "synthetic": synthetic_stats(guard),
    }
