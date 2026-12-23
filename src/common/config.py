"""Configuration loader and validator (Section 4)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

DEFAULT_CONFIG_PATH = Path("config") / "lab_config.yaml"

VALID_ALGORITHMS = {"AES-256-GCM", "FERNET"}


@dataclass
class SyntheticConfig:
    categories: dict = field(default_factory=dict)
    min_file_bytes: int = 256
    max_file_bytes: int = 8192


@dataclass
class DemoConfig:
    algorithm: str = "AES-256-GCM"
    output_extension: str = ".enc"
    processing_rate_delay: float = 0.1
    min_size_threshold: int = 0
    max_size_threshold: int = 1048576
    excluded_paths: list = field(default_factory=list)
    completion_message: str = "Demonstration complete."
    campaign_id: str = "LAB-CAMPAIGN-01"
    show_notice: bool = True


@dataclass
class LabConfig:
    experiment_id: str
    workspace: str
    synthetic: SyntheticConfig
    demo: DemoConfig

    @classmethod
    def load(cls, path: str | Path | None = None) -> "LabConfig":
        cfg_path = Path(path) if path else DEFAULT_CONFIG_PATH
        if not cfg_path.exists():
            raise FileNotFoundError(f"Config file not found: {cfg_path}")
        with open(cfg_path, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}

        demo_raw = raw.get("demo", {})
        algorithm = demo_raw.get("algorithm", "AES-256-GCM")
        if algorithm not in VALID_ALGORITHMS:
            raise ValueError(
                f"Unsupported algorithm '{algorithm}'. "
                f"Choose one of: {', '.join(sorted(VALID_ALGORITHMS))}"
            )

        return cls(
            experiment_id=raw.get("experiment_id", "EXP-UNKNOWN"),
            workspace=raw.get("workspace", "lab_workspace"),
            synthetic=SyntheticConfig(**raw.get("synthetic", {})),
            demo=DemoConfig(
                algorithm=algorithm,
                output_extension=demo_raw.get("output_extension", ".enc"),
                processing_rate_delay=float(demo_raw.get("processing_rate_delay", 0.1)),
                min_size_threshold=int(demo_raw.get("min_size_threshold", 0)),
                max_size_threshold=int(demo_raw.get("max_size_threshold", 1048576)),
                excluded_paths=demo_raw.get("excluded_paths", []),
                completion_message=demo_raw.get(
                    "completion_message", "Demonstration complete."
                ),
                campaign_id=demo_raw.get("campaign_id", "LAB-CAMPAIGN-01"),
                show_notice=bool(demo_raw.get("show_notice", True)),
            ),
        )
