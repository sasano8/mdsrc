"""The Python profile: ``*.py.md`` -> ``*.py``."""

from ..base import Profile

PYTHON = Profile(
    name="python",
    input_suffix=".py.md",
    output_suffix=".py",
    # "python" is needed so `mdsrc run`'s -m / directory launcher semantics work.
    runner=("uv", "run", "python"),
    # Only backtick fences; a ``~~~`` line is treated as ordinary prose.
    fence_chars=frozenset({"`"}),
    languages=frozenset({"", "python", "py"}),
)

__all__ = ["PYTHON"]
