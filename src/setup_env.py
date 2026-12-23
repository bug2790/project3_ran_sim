"""Section 1: Synthetic data generation and manifest.

Generates harmless, application-owned sample files (documents, simple
generated images, archives, source files) inside the sandbox workspace,
then records a manifest with a SHA-256 checksum per file.
"""

from __future__ import annotations

import hashlib
import json
import random
import struct
import zipfile
from pathlib import Path

from src.common.config import LabConfig
from src.common.logutil import utc_timestamp
from src.common.paths import SandboxGuard

LOREM = (
    "This is synthetic academic sample content generated solely for a "
    "controlled laboratory demonstration. It contains no real user data. "
)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _make_document(path: Path, size: int) -> None:
    text = (LOREM * ((size // len(LOREM)) + 1))[:size]
    path.write_text(text, encoding="utf-8")


def _make_source(path: Path, size: int) -> None:
    lines = ["# Synthetic source file for lab demo", "def demo(n):", "    return n * 2", ""]
    body = "\n".join(lines)
    while len(body) < size:
        body += f"# padding comment line {len(body)}\n"
    path.write_text(body, encoding="utf-8")


def _make_image(path: Path, size: int) -> None:
    """Write a tiny valid 24-bit BMP with random pixel data (synthetic)."""
    # Keep it small; derive dimensions from requested size.
    px = max(4, int((size / 3) ** 0.5))
    row_bytes = px * 3
    padding = (4 - row_bytes % 4) % 4
    pixel_data_size = (row_bytes + padding) * px
    file_size = 54 + pixel_data_size
    header = b"BM" + struct.pack("<IHHI", file_size, 0, 0, 54)
    dib = struct.pack("<IiiHHIIiiII", 40, px, px, 1, 24, 0, pixel_data_size, 2835, 2835, 0, 0)
    rng = random.Random(42)
    rows = bytearray()
    for _ in range(px):
        rows += bytes(rng.getrandbits(8) for _ in range(row_bytes)) + b"\x00" * padding
    path.write_bytes(header + dib + bytes(rows))


def _make_archive(path: Path, size: int) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("readme.txt", (LOREM * (size // len(LOREM) + 1))[:size])


CATEGORY_BUILDERS = {
    "documents": (".txt", _make_document),
    "images": (".bmp", _make_image),
    "archives": (".zip", _make_archive),
    "source": (".py", _make_source),
}


def generate(config: LabConfig, guard: SandboxGuard) -> dict:
    """Generate synthetic files and return the manifest dict."""
    guard.ensure_layout()
    rng = random.Random(1234)
    manifest = {
        "experiment_id": config.experiment_id,
        "generated_at": utc_timestamp(),
        "files": [],
    }

    for category, count in config.synthetic.categories.items():
        if category not in CATEGORY_BUILDERS:
            continue
        ext, builder = CATEGORY_BUILDERS[category]
        for i in range(int(count)):
            size = rng.randint(config.synthetic.min_file_bytes, config.synthetic.max_file_bytes)
            name = f"{category}_{i:03d}{ext}"
            target = guard.resolve(guard.synthetic / name)
            builder(target, size)
            manifest["files"].append(
                {
                    "filename": name,
                    "category": category,
                    "extension": ext,
                    "size_bytes": target.stat().st_size,
                    "sha256": _sha256(target),
                }
            )

    guard.manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def load_manifest(guard: SandboxGuard) -> dict:
    if not guard.manifest_path.exists():
        raise FileNotFoundError("Manifest not found. Run environment setup first.")
    return json.loads(guard.manifest_path.read_text(encoding="utf-8"))
