"""End-to-end: setup -> demo -> recover, verifying originals are preserved
and recovered data matches by SHA-256."""

import hashlib

import pytest

from src.common.config import LabConfig, SyntheticConfig, DemoConfig
from src.common.paths import SandboxGuard
from src import setup_env, demo_engine
from recovery import recover as recovery_mod


def _config(algorithm):
    return LabConfig(
        experiment_id="TEST-001",
        workspace="ws",
        synthetic=SyntheticConfig(
            categories={"documents": 3, "source": 2}, min_file_bytes=128, max_file_bytes=512
        ),
        demo=DemoConfig(algorithm=algorithm, processing_rate_delay=0.0),
    )


@pytest.mark.parametrize("algorithm", ["AES-256-GCM", "FERNET"])
def test_full_roundtrip(tmp_path, algorithm):
    config = _config(algorithm)
    guard = SandboxGuard(config.workspace, project_root=tmp_path)

    manifest = setup_env.generate(config, guard)
    assert len(manifest["files"]) == 5

    # Snapshot originals.
    originals = {f.name: f.read_bytes() for f in guard.synthetic.iterdir()}

    demo_engine.run_demo(config, guard)

    # Originals preserved, unchanged.
    for f in guard.synthetic.iterdir():
        assert f.read_bytes() == originals[f.name]

    report = recovery_mod.recover(config, guard)
    assert report["summary"]["failed"] == 0
    assert report["summary"]["verified"] == 5

    # Recovered content byte-identical to originals.
    for name, data in originals.items():
        recovered = (guard.recovered / name).read_bytes()
        assert hashlib.sha256(recovered).hexdigest() == hashlib.sha256(data).hexdigest()


def test_keys_not_in_activity_log(tmp_path):
    config = _config("AES-256-GCM")
    guard = SandboxGuard(config.workspace, project_root=tmp_path)
    setup_env.generate(config, guard)
    result = demo_engine.run_demo(config, guard)

    log_text = (guard.logs / "activity.jsonl").read_text(encoding="utf-8")
    # The key identifier (hash) may appear; raw key material must not.
    assert "key_material" not in log_text
    assert result["key_identifier"] in log_text
