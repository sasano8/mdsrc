"""Transpile a ``*.py.md`` Markdown document into Python source.

Rules (driven by the active :class:`~mdsrc.languages.base.Profile`)
-----------------------------------------------------------------
* Only *fenced* code blocks become source code. For the Python profile the
  fence character is the backtick only (```` ``` ````); a ``~~~`` line is
  treated as ordinary prose, not a fence.
* A fence's language tag decides inclusion:
  - one of ``profile.languages`` (``""``, ``python``, ``py``) -> included
  - anything else (``bash``, ``json`` ...) -> ignored
* Inline code (single backticks like ``x``) is never included.
* Prose, fence markers and non-Python blocks are replaced by blank lines so
  that line numbers in the generated ``.py`` line up 1:1 with the ``.py.md``.
  Tracebacks then point at the right line of the Markdown file.
"""

import re

from .languages import PYTHON, Profile


def _open_re(fence_chars: frozenset[str]) -> re.Pattern[str]:
    """Opening-fence matcher: optional indent, >=3 of an allowed fence char."""
    alt = "|".join(re.escape(c) + "{3,}" for c in sorted(fence_chars))
    return re.compile(rf"^(?P<indent>[ \t]*)(?P<fence>{alt})[ \t]*(?P<info>[^\s`]*)")


def _is_close(line: str, fence_char: str, fence_len: int) -> bool:
    """Return True if *line* closes a fence opened with the given char/length."""
    stripped = line.strip()
    if not stripped or stripped[0] != fence_char:
        return False
    return set(stripped) == {fence_char} and len(stripped) >= fence_len


def transpile(text: str, profile: Profile = PYTHON) -> str:
    """Convert Markdown *text* into source, preserving line numbers."""
    open_re = _open_re(profile.fence_chars)
    out: list[str] = []
    in_block = False
    include = False
    fence_char = ""
    fence_len = 0
    indent = 0

    for line in text.splitlines():
        if not in_block:
            m = open_re.match(line)
            if m:
                in_block = True
                fence = m.group("fence")
                fence_char = fence[0]
                fence_len = len(fence)
                indent = len(m.group("indent"))
                include = m.group("info").lower() in profile.languages
            out.append("")  # prose or the opening fence line
            continue

        if _is_close(line, fence_char, fence_len):
            in_block = False
            out.append("")  # the closing fence line
            continue

        if include:
            # Strip the fence's own indentation, but never past real content.
            prefix = line[:indent]
            out.append(line[indent:] if prefix.strip() == "" else line)
        else:
            out.append("")

    return "\n".join(out) + "\n"
