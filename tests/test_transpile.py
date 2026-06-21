import dataclasses

from pymd.languages import PYTHON
from pymd.transpile import transpile

# Like PYTHON but also treats ``~~~`` as a fence. ``~~~`` is intentionally
# excluded from the shipped Python profile; this test profile keeps the engine's
# tilde handling under test and documents that fences are profile-driven.
TILDE_PROFILE = dataclasses.replace(PYTHON, name="python+tilde", fence_chars=frozenset({"`", "~"}))


def test_default_block_is_python():
    src = transpile("text\n\n```\nx = 1\n```\n")
    assert "x = 1" in src


def test_python_tagged_block_included():
    assert "y = 2" in transpile("```python\ny = 2\n```")
    assert "z = 3" in transpile("```py\nz = 3\n```")


def test_non_python_block_excluded():
    src = transpile("```bash\necho hi\n```")
    assert "echo hi" not in src


def test_inline_code_excluded():
    src = transpile("call `print('no')` here")
    assert "print('no')" not in src


def test_prose_excluded():
    assert transpile("just some prose").strip() == ""


def test_line_numbers_are_preserved():
    md = "intro line\n\n```\nraise ValueError('boom')\n```\n"
    out = transpile(md)
    # The code sits on line 4 of the markdown; it must stay on line 4.
    assert out.splitlines()[3] == "raise ValueError('boom')"


def test_tilde_fence_excluded_by_default():
    # The Python profile only recognizes backtick fences; ~~~ is prose.
    assert "a = 9" not in transpile("~~~python\na = 9\n~~~")


def test_tilde_fence_included_with_tilde_profile():
    # A profile that lists "~" as a fence char does pick up ~~~ blocks.
    assert "a = 9" in transpile("~~~python\na = 9\n~~~", TILDE_PROFILE)


def test_indented_fence_dedented():
    src = transpile("- item\n\n  ```\n  v = 7\n  ```\n")
    assert "\nv = 7\n" in "\n" + src


def test_resolve_runner_explicit():
    from pymd.cli import resolve_runner

    assert resolve_runner("uv run python -O") == ["uv", "run", "python", "-O"]


def test_resolve_runner_env(monkeypatch):
    from pymd.cli import resolve_runner

    monkeypatch.setenv("PYMD_RUNNER", "python3.12")
    assert resolve_runner(None) == ["python3.12"]
