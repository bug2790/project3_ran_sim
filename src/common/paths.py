"""Sandbox jail / path-validation guard.

This is the primary safety control of the whole project. Every module
that touches the filesystem must resolve paths through ``SandboxGuard``.
Any path that resolves outside the workspace is rejected, which makes it
structurally impossible for the simulator to touch real user or system
files, walk drives, or perform arbitrary-directory encryption.
"""

from __future__ import annotations

from pathlib import Path


class SandboxViolation(Exception):
    """Raised when a path escapes the sandbox workspace."""


class SandboxGuard:
    """Confines all filesystem access to a single workspace directory."""

    # Subdirectories that make up the lab workspace layout.
    SUBDIRS = ("synthetic", "demo_output", "recovered", "logs")

    def __init__(self, workspace: str | Path, project_root: str | Path | None = None):
        root = Path(project_root) if project_root else Path.cwd()
        ws = Path(workspace)
        # Resolve the workspace relative to the project root if it's relative.
        self.workspace = (ws if ws.is_absolute() else root / ws).resolve()

    def ensure_layout(self) -> None:
        """Create the workspace and its standard subdirectories."""
        self.workspace.mkdir(parents=True, exist_ok=True)
        for sub in self.SUBDIRS:
            (self.workspace / sub).mkdir(exist_ok=True)

    def resolve(self, *parts: str | Path) -> Path:
        """Resolve a path inside the sandbox, rejecting any escape.

        Accepts a path relative to the workspace (or an absolute path that
        already lies within it). Raises :class:`SandboxViolation` otherwise.
        """
        candidate = Path(*parts)
        full = (candidate if candidate.is_absolute() else self.workspace / candidate).resolve()
        if full != self.workspace and self.workspace not in full.parents:
            raise SandboxViolation(
                f"Path escapes sandbox workspace: {full} (workspace={self.workspace})"
            )
        return full

    def is_inside(self, path: str | Path) -> bool:
        """Return True if *path* is safely inside the workspace."""
        try:
            self.resolve(path)
            return True
        except SandboxViolation:
            return False

    # Convenience accessors for the standard subdirectories.
    @property
    def synthetic(self) -> Path:
        return self.workspace / "synthetic"

    @property
    def demo_output(self) -> Path:
        return self.workspace / "demo_output"

    @property
    def recovered(self) -> Path:
        return self.workspace / "recovered"

    @property
    def logs(self) -> Path:
        return self.workspace / "logs"

    @property
    def manifest_path(self) -> Path:
        return self.workspace / "manifest.json"
