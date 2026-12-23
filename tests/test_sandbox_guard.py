"""Tests for the sandbox jail — the core safety control."""

import pytest

from src.common.paths import SandboxGuard, SandboxViolation


def test_resolve_inside_ok(tmp_path):
    guard = SandboxGuard("ws", project_root=tmp_path)
    guard.ensure_layout()
    p = guard.resolve("synthetic/file.txt")
    assert guard.workspace in p.parents


def test_traversal_escape_blocked(tmp_path):
    guard = SandboxGuard("ws", project_root=tmp_path)
    guard.ensure_layout()
    with pytest.raises(SandboxViolation):
        guard.resolve("../../etc/passwd")


def test_absolute_outside_blocked(tmp_path):
    guard = SandboxGuard("ws", project_root=tmp_path)
    guard.ensure_layout()
    outside = tmp_path.parent / "secret.txt"
    with pytest.raises(SandboxViolation):
        guard.resolve(outside)


def test_is_inside(tmp_path):
    guard = SandboxGuard("ws", project_root=tmp_path)
    guard.ensure_layout()
    assert guard.is_inside("synthetic/a.txt")
    assert not guard.is_inside("../x")
