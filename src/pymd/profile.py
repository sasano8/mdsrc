"""Language profiles for pymd.

A *profile* bundles everything language-specific about turning a
``*.<lang>.md`` document into runnable source: the input/output extensions, the
command used to run it, which fence characters delimit code, and which fence
info-string tags are treated as that language.

Only the Python profile exists today. The dataclass exists so the behavior is
named in one place and other languages can be added later without threading
these constants through ``transpile`` and ``cli``.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Profile:
    name: str
    input_suffix: str  # document extension, e.g. ".py.md"
    output_suffix: str  # generated source extension, e.g. ".py"
    runner: tuple[str, ...]  # default command to execute generated source
    fence_chars: frozenset[str]  # fence delimiters (Python excludes "~")
    languages: frozenset[str]  # info-string tags taken as this language


PYTHON = Profile(
    name="python",
    input_suffix=".py.md",
    output_suffix=".py",
    # "python" is needed so `pymd run`'s -m / directory launcher semantics work.
    runner=("uv", "run", "python"),
    # Only backtick fences; a ``~~~`` line is treated as ordinary prose.
    fence_chars=frozenset({"`"}),
    languages=frozenset({"", "python", "py"}),
)
