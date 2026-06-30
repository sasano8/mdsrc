"""The language-agnostic profile schema.

A *profile* bundles everything language-specific about turning a
``*.<lang>.md`` document into runnable source: the input/output extensions, the
command used to run it, which fence characters delimit code, and which fence
info-string tags are treated as that language.

Concrete profiles live in sibling packages (``languages/python``, later
``languages/shell``); the registry is assembled in ``languages/__init__``.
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
