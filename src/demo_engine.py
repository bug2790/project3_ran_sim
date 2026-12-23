"""Section 3: File security demonstration engine.

Reads each synthetic sample, produces a SEPARATE encrypted demonstration
output (``<name>.enc``) in ``demo_output/``, and preserves every original.
A sidecar key file is written to ``demo_output/`` so the standalone
recovery utility can perform authorised decryption. Activity is logged
per file (Section 6) without ever recording the raw key.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from src.common.config import LabConfig
from src.common.crypto import encrypt_bytes, generate_key
from src.common.logutil import ActivityLogger, key_identifier
from src.common.paths import SandboxGuard
from src import notice


def _eligible(path: Path, config: LabConfig) -> bool:
    size = path.stat().st_size
    return config.demo.min_size_threshold <= size <= config.demo.max_size_threshold


def run_demo(config: LabConfig, guard: SandboxGuard, progress=None) -> dict:
    """Encrypt synthetic samples into demo outputs. Originals preserved.

    ``progress`` is an optional callback ``progress(filename, index, total,
    status)`` invoked once per processed file, so a UI can show live activity.
    """
    guard.ensure_layout()
    algorithm = config.demo.algorithm
    out_ext = config.demo.output_extension
    excluded = set(config.demo.excluded_paths)

    # One key per experiment run; stored in a sidecar for the recovery tool.
    key = generate_key(algorithm)
    key_id = key_identifier(key)

    logger = ActivityLogger(guard.logs / "activity.jsonl", config.experiment_id)

    candidates = [p for p in sorted(guard.synthetic.iterdir()) if p.is_file()]
    total = len(candidates)
    processed, skipped = 0, 0
    for idx, src in enumerate(candidates, start=1):
        if not src.is_file():
            continue
        # Never process excluded workspace locations.
        if any(part in excluded for part in src.parts):
            skipped += 1
            continue
        if not _eligible(src, config):
            logger.log_operation(
                src.name, src.suffix, out_ext, algorithm, key_id,
                "SKIPPED_SIZE", "N/A",
            )
            skipped += 1
            continue

        plaintext = src.read_bytes()
        container = encrypt_bytes(
            algorithm, key, plaintext,
            metadata={"original_name": src.name, "original_ext": src.suffix},
        )
        out_path = guard.resolve(guard.demo_output / (src.name + out_ext))
        out_path.write_bytes(container)

        logger.log_operation(
            src.name, src.suffix, out_ext, algorithm, key_id, "SUCCESS", "PENDING",
        )
        processed += 1
        if progress is not None:
            progress(src.name, idx, total, "ENCRYPTED")
        time.sleep(config.demo.processing_rate_delay)

    # Sidecar key material for the authorised recovery tool (academic).
    key_file = guard.resolve(guard.demo_output / "session_key.json")
    key_file.write_text(
        json.dumps({
            "experiment_id": config.experiment_id,
            "algorithm": algorithm,
            "key_identifier": key_id,
            "key_material": key.decode("ascii") if algorithm == "FERNET" else key.hex(),
        }, indent=2),
        encoding="utf-8",
    )

    # Drop the on-screen encryption notice (academic ransom-note demo).
    notice_text = None
    notice_file = None
    notice_html = None
    if config.demo.show_notice:
        notice_file = notice.write_notice_file(config, guard, processed)
        notice_html = notice.write_notice_html(config, guard, processed)
        notice_text = notice.build_notice_text(config, processed)

    return {
        "processed": processed,
        "skipped": skipped,
        "algorithm": algorithm,
        "key_identifier": key_id,
        "completion_message": config.demo.completion_message,
        "notice_text": notice_text,
        "notice_file": str(notice_file) if notice_file else None,
        "notice_html": str(notice_html) if notice_html else None,
    }
