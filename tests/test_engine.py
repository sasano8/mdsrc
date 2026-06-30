"""Language-agnostic transpile engine behavior (profile-driven)."""

import dataclasses

from mdsrc.languages import PYTHON
from mdsrc.transpile import transpile

# Like PYTHON but also treats ``~~~`` as a fence. Demonstrates that fence
# recognition comes from the profile, not from anything Python-specific.
TILDE_PROFILE = dataclasses.replace(PYTHON, name="python+tilde", fence_chars=frozenset({"`", "~"}))


def test_fence_chars_are_profile_driven():
    md = "~~~python\na = 9\n~~~"
    assert "a = 9" not in transpile(md, PYTHON)  # backtick-only profile
    assert "a = 9" in transpile(md, TILDE_PROFILE)  # profile that allows ~~~
