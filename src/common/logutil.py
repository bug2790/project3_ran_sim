"""Structured JSONL activity logger (Section 6).

Records the 11 required fields per processed sample. Raw cryptographic
keys are NEVER written; only a derived key identifier is stored.
"""

from __future__ import annotations

import getpass
import hashlib
import json
import socket
from datetime import datetime, timezone
from pathlib import Path


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def key_identifier(key: bytes) -> str:
    """Return a non-reversible identifier for a key (never the key itself)."""
    return "sha256:" + hashlib.sha256(key).hexdigest()[:16]


class ActivityLogger:
    """Append-only structured logger writing JSON Lines."""

    def __init__(self, log_path: str | Path, experiment_id: str):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.experiment_id = experiment_id
        self.hostname = socket.gethostname()
        try:
            self.username = getpass.getuser()
        except Exception:
            self.username = "unknown"

    def log_operation(
        self,
        sample_filename: str,
        original_extension: str,
        output_extension: str,
        algorithm: str,
        key_id: str,
        processing_status: str,
        integrity_status: str = "PENDING",
    ) -> dict:
        record = {
            "timestamp": utc_timestamp(),
            "hostname": self.hostname,
            "username": self.username,
            "experiment_id": self.experiment_id,
            "sample_filename": sample_filename,
            "original_extension": original_extension,
            "output_extension": output_extension,
            "algorithm": algorithm,
            "key_identifier": key_id,
            "processing_status": processing_status,
            "integrity_status": integrity_status,
        }
        with open(self.log_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
        return record
