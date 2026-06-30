"""CLI behavior that is not specific to any one language profile."""

from mdsrc.cli import resolve_runner


def test_resolve_runner_explicit():
    assert resolve_runner("uv run python -O") == ["uv", "run", "python", "-O"]


def test_resolve_runner_env(monkeypatch):
    monkeypatch.setenv("MDSRC_RUNNER", "python3.12")
    assert resolve_runner(None) == ["python3.12"]
