"""Section 7: Standalone recovery application.

Separate executable that reads the demonstration outputs, performs
authorised decryption using the session key, reconstructs the sample
data in a dedicated ``recovered/`` directory, verifies integrity against
the manifest's SHA-256 checksums, and emits a recovery report.

Run:  python -m recovery.recover
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

# Allow running as a standalone script from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.common.config import LabConfig  # noqa: E402
from src.common.crypto import MAGIC, decrypt_container, parse_container  # noqa: E402
from src.common.logutil import utc_timestamp  # noqa: E402
from src.common.paths import SandboxGuard  # noqa: E402


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_key(guard: SandboxGuard) -> dict:
    key_file = guard.demo_output / "session_key.json"
    if not key_file.exists():
        raise FileNotFoundError("session_key.json not found. Run the demo first.")
    return json.loads(key_file.read_text(encoding="utf-8"))


def _key_bytes(key_info: dict) -> bytes:
    if key_info["algorithm"] == "FERNET":
        return key_info["key_material"].encode("ascii")
    return bytes.fromhex(key_info["key_material"])


def recover(config: LabConfig, guard: SandboxGuard, progress=None) -> dict:
    """Decrypt, rebuild, and SHA-256-verify every demo output.

    ``progress`` is an optional callback ``progress(filename, index, total,
    status)`` invoked once per file, so a UI can show live recovery activity.
    """
    guard.ensure_layout()
    key_info = _load_key(guard)
    key = _key_bytes(key_info)

    manifest = {}
    if guard.manifest_path.exists():
        data = json.loads(guard.manifest_path.read_text(encoding="utf-8"))
        manifest = {f["filename"]: f["sha256"] for f in data.get("files", [])}

    report = {
        "experiment_id": config.experiment_id,
        "recovered_at": utc_timestamp(),
        "algorithm": key_info["algorithm"],
        "results": [],
        "summary": {"recovered": 0, "verified": 0, "failed": 0},
    }

    containers = [
        p for p in sorted(guard.demo_output.iterdir())
        if p.is_file() and p.name != "session_key.json" and p.read_bytes()[:8] == MAGIC
    ]
    total = len(containers)
    for idx, enc in enumerate(containers, start=1):
        blob = enc.read_bytes()
        try:
            header, _ = parse_container(blob)
            original_name = header.get("original_name", enc.stem)
            plaintext = decrypt_container(key, blob)

            out_path = guard.resolve(guard.recovered / original_name)
            out_path.write_bytes(plaintext)

            actual = _sha256_bytes(plaintext)
            expected = manifest.get(original_name)
            if expected is None:
                status = "RECOVERED_NO_MANIFEST"
            elif actual == expected:
                status = "VERIFIED"
                report["summary"]["verified"] += 1
            else:
                status = "INTEGRITY_MISMATCH"

            report["summary"]["recovered"] += 1
            report["results"].append({
                "output_file": enc.name,
                "recovered_as": original_name,
                "sha256": actual,
                "status": status,
            })
            if progress is not None:
                progress(original_name, idx, total, status)
        except Exception as exc:  # noqa: BLE001
            report["summary"]["failed"] += 1
            report["results"].append({
                "output_file": enc.name,
                "status": "FAILED",
                "error": str(exc),
            })
            if progress is not None:
                progress(enc.name, idx, total, "FAILED")

    report_path = guard.resolve(guard.recovered / "recovery_report.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> int:
    config = LabConfig.load()
    guard = SandboxGuard(config.workspace)
    report = recover(config, guard)
    s = report["summary"]
    print(f"Recovery complete: {s['recovered']} recovered, "
          f"{s['verified']} verified, {s['failed']} failed.")
    print(f"Report: {guard.recovered / 'recovery_report.json'}")
    return 0 if s["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
