"""Document-driven tests.

Test inputs live as real ``*.py.md`` documents under ``tests/python/fixtures``,
split into two groups that are managed separately:

* ``fixtures/normal``   — well-formed documents that transpile to the intended
  Python. Their golden output must also be valid Python.
* ``fixtures/abnormal`` — malformed / edge-case documents (unclosed fences,
  a bare ``` line inside a string, ...). Their golden output is a *snapshot* of
  the current behavior so regressions are caught; some are intentionally broken
  and pin known issues listed in ``tutorials/hello.py.md`` の課題.

Each ``<name>.py.md`` is paired with a ``<name>.expected.py`` golden file.
"""

from pathlib import Path

import pytest

from mdsrc.transpile import transpile

FIXTURES = Path(__file__).parent / "fixtures"
NORMAL = sorted((FIXTURES / "normal").glob("*.py.md"))
ABNORMAL = sorted((FIXTURES / "abnormal").glob("*.py.md"))


def _expected_for(md: Path) -> Path:
    return md.with_name(md.name[: -len(".py.md")] + ".expected.py")


def _eq(a: str, b: str) -> bool:
    # Tolerate trailing-newline drift; internal line alignment is what matters.
    return a.rstrip("\n") == b.rstrip("\n")


@pytest.mark.parametrize("md", NORMAL + ABNORMAL, ids=lambda p: p.name)
def test_transpile_matches_golden(md: Path):
    got = transpile(md.read_text(encoding="utf-8"))
    expected = _expected_for(md).read_text(encoding="utf-8")
    assert _eq(got, expected)


@pytest.mark.parametrize("md", NORMAL, ids=lambda p: p.name)
def test_normal_output_is_valid_python(md: Path):
    got = transpile(md.read_text(encoding="utf-8"))
    compile(got, str(md), "exec")  # raises SyntaxError if the output is broken


def test_line_numbers_are_preserved_in_fixtures():
    # In default_block.py.md the code starts on line 4 and must stay there.
    md = (FIXTURES / "normal" / "default_block.py.md").read_text(encoding="utf-8")
    assert transpile(md).splitlines()[3] == "x = 1"


def test_known_issue_nested_fence_closes_early():
    """A bare ``` line inside a string closes the block early -> broken Python.

    Pins the known issue (課題: 異常系の整理). When fixed, update this test.
    """
    md = (FIXTURES / "abnormal" / "nested_fence_closes_early.py.md").read_text(encoding="utf-8")
    got = transpile(md)
    with pytest.raises(SyntaxError):
        compile(got, "nested_fence", "exec")
