"""Transpile a ``*.py.md`` Markdown document into Python source.

Rules
-----
* Only *fenced* code blocks (```` ``` ```` or ``~~~``) become source code.
* A fence's language tag decides inclusion:
  - empty, ``python`` or ``py``  -> included as Python source
  - anything else (``bash``, ``json`` ...) -> ignored
* Inline code (single backticks like ``x``) is never included.
* Prose, fence markers and non-Python blocks are replaced by blank lines so
  that line numbers in the generated ``.py`` line up 1:1 with the ``.py.md``.
  Tracebacks then point at the right line of the Markdown file.
"""

import re

# Opening fence: optional indent, >=3 of ` or ~, optional info string.
_OPEN_RE = re.compile(r"^(?P<indent>[ \t]*)(?P<fence>`{3,}|~{3,})[ \t]*(?P<info>[^\s`]*)")

_PYTHON_LANGS = {"", "python", "py", "python3"}


def _is_close(line: str, fence_char: str, fence_len: int) -> bool:
    """Return True if *line* closes a fence opened with the given char/length."""
    stripped = line.strip()
    if not stripped or stripped[0] != fence_char:
        return False
    return set(stripped) == {fence_char} and len(stripped) >= fence_len


def transpile(text: str) -> str:
    """Convert Markdown *text* into Python source, preserving line numbers."""
    out: list[str] = []
    in_block = False
    include = False
    fence_char = ""
    fence_len = 0
    indent = 0

    for line in text.splitlines():
        if not in_block:
            m = _OPEN_RE.match(line)
            if m:
                in_block = True
                fence = m.group("fence")
                fence_char = fence[0]
                fence_len = len(fence)
                indent = len(m.group("indent"))
                include = m.group("info").lower() in _PYTHON_LANGS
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
