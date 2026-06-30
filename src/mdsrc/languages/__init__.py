"""Language profile registry.

Each language has its own package under ``languages/`` (``python``, later
``shell``). This module collects their profiles so ``cli`` can look one up by
the document's input suffix.
"""

from .base import Profile
from .python import PYTHON

PROFILES: tuple[Profile, ...] = (PYTHON,)
BY_SUFFIX: dict[str, Profile] = {p.input_suffix: p for p in PROFILES}

__all__ = ["BY_SUFFIX", "PROFILES", "PYTHON", "Profile"]
