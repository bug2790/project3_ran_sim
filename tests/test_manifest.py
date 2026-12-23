"""Manifest generation tests."""

from src.common.config import LabConfig, SyntheticConfig, DemoConfig
from src.common.paths import SandboxGuard
from src import setup_env


def test_manifest_has_checksums(tmp_path):
    config = LabConfig(
        experiment_id="T", workspace="ws",
        synthetic=SyntheticConfig(categories={"documents": 2}, min_file_bytes=64, max_file_bytes=128),
        demo=DemoConfig(),
    )
    guard = SandboxGuard(config.workspace, project_root=tmp_path)
    manifest = setup_env.generate(config, guard)

    assert manifest["experiment_id"] == "T"
    for entry in manifest["files"]:
        assert len(entry["sha256"]) == 64
        assert entry["size_bytes"] > 0
