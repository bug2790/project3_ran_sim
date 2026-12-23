"""Section 5: Security event simulation (mock journal only).

Generates application-owned MOCK records describing security-relevant
events. It NEVER touches real recovery mechanisms, backups, registry, or
security software. Every event is purely a journal entry written inside
the sandbox for demonstration and log-analysis exercises.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

from src.common.config import LabConfig
from src.common.logutil import utc_timestamp
from src.common.paths import SandboxGuard

# Catalogue of mock event templates (all simulated, none real).
EVENT_TEMPLATES = [
    ("RECOVERY_AVAILABLE", "INFO", "Mock recovery mechanism reported as available."),
    ("RECOVERY_UNAVAILABLE", "WARNING", "Mock recovery mechanism reported as unavailable (simulated)."),
    ("FILE_MODIFICATION", "WARNING", "Unexpected modification detected on synthetic sample (simulated)."),
    ("ACCESS_DENIED", "WARNING", "Access-denied event for a restricted synthetic path (simulated)."),
    ("DIAGNOSTIC", "INFO", "Diagnostic self-check passed."),
    ("MONITORING", "INFO", "Security monitoring heartbeat (mock)."),
    ("BACKUP_CREATED", "INFO", "Mock backup snapshot recorded."),
    ("RESTORE_SCENARIO", "INFO", "Mock restoration scenario executed successfully."),
]


def simulate(config: LabConfig, guard: SandboxGuard, count: int = 8) -> list[dict]:
    """Append *count* mock security events to the mock events journal."""
    guard.ensure_layout()
    rng = random.Random()
    journal = guard.resolve(guard.logs / "mock_events.jsonl")
    events = []

    for i in range(count):
        event_type, severity, message = rng.choice(EVENT_TEMPLATES)
        record = {
            "timestamp": utc_timestamp(),
            "experiment_id": config.experiment_id,
            "event_id": f"EVT-{i:04d}",
            "event_type": event_type,
            "severity": severity,
            "message": message,
            "simulated": True,
        }
        events.append(record)

    with open(journal, "a", encoding="utf-8") as fh:
        for rec in events:
            fh.write(json.dumps(rec) + "\n")
    return events
