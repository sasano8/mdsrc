"""Command line interface for mdsrc.

Mirrors the ``python`` launcher, but delegates execution to a *runner* so the
target runs in the project's environment, not mdsrc's own interpreter::

    mdsrc run foo.py.md        ~  <runner> foo.py
    mdsrc run -m pkg           ~  <runner> -m pkg
    mdsrc run somedir/         ~  <runner> somedir/   (runs __main__.py)
    mdsrc build [path]            transpile only, no execution

The runner defaults to ``uv run python`` when a uv project is detected,
otherwise to the current interpreter. Override it with ``--runner`` or the
``MDSRC_RUNNER`` environment variable, e.g.::

    mdsrc run --runner "uv run python -O" foo.py.md
    MDSRC_RUNNER="python3.14" mdsrc run foo.py.md

Before running, every ``*.py.md`` under the build root is transpiled to a
sibling ``.py`` so that imports between Markdown modules resolve.
"""

import argparse
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from .languages import PYTHON, Profile
from .transpile import transpile

PROFILE: Profile = PYTHON
MD_SUFFIX = PROFILE.input_suffix


def resolve_runner(explicit: str | None, profile: Profile = PROFILE) -> list[str]:
    """Decide the command used to execute the generated source.

    Priority: ``--runner`` > ``$MDSRC_RUNNER`` > the profile's runner (when a uv
    project is detected) > the interpreter running mdsrc.
    """
    if explicit:
        return shlex.split(explicit)
    env = os.environ.get("MDSRC_RUNNER")
    if env:
        return shlex.split(env)
    if shutil.which("uv") and (Path("pyproject.toml").exists() or Path("uv.lock").exists()):
        return list(profile.runner)
    return [sys.executable]


def output_path(md: Path, profile: Profile = PROFILE) -> Path:
    """``foo.py.md`` -> ``foo.py`` (swap the input suffix for the output one)."""
    return md.with_name(md.name[: -len(profile.input_suffix)] + profile.output_suffix)


def build_file(md: Path) -> Path:
    """Transpile a single ``*.py.md`` file and return the generated path."""
    out = output_path(md)
    out.write_text(transpile(md.read_text(encoding="utf-8"), PROFILE), encoding="utf-8")
    return out


def build_tree(root: Path) -> list[Path]:
    """Transpile every ``*.py.md`` under *root* (or the single file *root*)."""
    if root.is_file():
        return [build_file(root)]
    built = []
    for md in sorted(root.rglob("*" + MD_SUFFIX)):
        built.append(build_file(md))
    return built


def _build_root_for(target: Path) -> Path:
    """Pick the directory tree to transpile before running *target*."""
    if target.is_dir():
        return target
    return target.parent if target.parent != Path("") else Path(".")


def cmd_build(args: argparse.Namespace) -> int:
    root = Path(args.path)
    if not root.exists():
        print(f"mdsrc: no such file or directory: {root}", file=sys.stderr)
        return 2
    built = build_tree(root)
    for path in built:
        print(f"built {path}")
    if not built:
        print("mdsrc: no *.py.md files found", file=sys.stderr)
        return 1
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    runner = resolve_runner(args.runner)

    if args.module:
        # <runner> -m pkg : transpile the whole cwd tree so the package exists.
        build_tree(Path("."))
        cmd = [*runner, "-m", args.module, *args.extra]
        return subprocess.run(cmd).returncode

    if args.target is None:
        print("mdsrc run: a TARGET or -m MODULE is required", file=sys.stderr)
        return 2

    target = Path(args.target)
    if not target.exists():
        print(f"mdsrc: can't open file {target}: no such file", file=sys.stderr)
        return 2

    build_tree(_build_root_for(target))

    if target.is_dir():
        # <runner> dir/  -> runs dir/__main__.py
        run_target = str(target)
    elif target.name.endswith(MD_SUFFIX):
        run_target = str(output_path(target))
    else:  # already a .py (or anything the runner understands)
        run_target = str(target)

    cmd = [*runner, run_target, *args.extra]
    return subprocess.run(cmd).returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mdsrc", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="transpile then execute")
    p_run.add_argument("target", nargs="?", help="a *.py.md file or a directory")
    p_run.add_argument("-m", "--module", help="run library module as a script")
    p_run.add_argument(
        "--runner",
        help="command to execute the generated Python "
        "(default: 'uv run python' in a uv project, else "
        "the current interpreter; also $MDSRC_RUNNER)",
    )
    p_run.add_argument("extra", nargs=argparse.REMAINDER, help="arguments forwarded to the program")
    p_run.set_defaults(func=cmd_run)

    p_build = sub.add_parser("build", help="transpile *.py.md to *.py only")
    p_build.add_argument("path", nargs="?", default=".", help="file or directory (default: .)")
    p_build.set_defaults(func=cmd_build)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
