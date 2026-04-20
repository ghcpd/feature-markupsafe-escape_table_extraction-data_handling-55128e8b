"""MarkupSafe benchmark suite.

Benchmarks escape performance across available back-ends and exercises
key :class:`~markupsafe.Markup` operations.  Run with ``--help`` for
options.
"""

from __future__ import annotations

import argparse
import subprocess
import sys

from markupsafe import _available_escape_impls
from markupsafe._native import _ESCAPE_TABLE

# ---------------------------------------------------------------------------
# Escape benchmarks – pairs of (label, Python expression yielding a str)
# ---------------------------------------------------------------------------
ESCAPE_BENCHMARKS: list[tuple[str, str]] = [
    ("short escape", '"<strong>Hello, World!</strong>"'),
    ("long escape", '"Hello, World!" * 1000'),
    ("short plain", '"Hello, World!"'),
    ("long plain", '"Hello, World!" * 1000'),
    ("long suffix", '"<strong>Hello, World!</strong>" + "x" * 100_000'),
]

# Per-character benchmarks generated from the escape table, so that new
# entries added to ``_ESCAPE_TABLE`` are automatically benchmarked.
CHAR_ESCAPE_BENCHMARKS: list[tuple[str, str]] = [
    (f"char {entity.strip('&;')}", f'"{char}" * 1000')
    for char, entity in _ESCAPE_TABLE.items()
]

# ---------------------------------------------------------------------------
# Markup method benchmarks – (label, setup code, timed statement)
# ---------------------------------------------------------------------------
MARKUP_BENCHMARKS: list[tuple[str, str, str]] = [
    (
        "markup join",
        (
            "from markupsafe import Markup\n"
            "items = ['<b>hello</b>', 'world &amp; friends', '<i>!</i>'] * 100"
        ),
        "Markup(', ').join(items)",
    ),
    (
        "markup format",
        (
            "from markupsafe import Markup\n"
            "tpl = Markup('<em>{}</em> &mdash; {}')"
        ),
        "tpl.format('<script>alert(1)</script>', 'safe text')",
    ),
    (
        "markup mod",
        (
            "from markupsafe import Markup\n"
            "tpl = Markup('<em>%s</em> %s')"
        ),
        "tpl % ('<script>alert(1)</script>', 'safe text')",
    ),
    (
        "markup add",
        (
            "from markupsafe import Markup\n"
            "m = Markup('<em>Hello</em>')"
        ),
        "m + ' <World>'",
    ),
]


def _pyperf_cmd(name: str, setup: str, stmt: str) -> list[str]:
    """Build the command list for a single ``pyperf timeit`` invocation."""
    return [
        sys.executable,
        "-m",
        "pyperf",
        "timeit",
        "--name",
        name,
        "-s",
        setup,
        stmt,
    ]


def run_escape_benchmarks(implementations: list[str]) -> None:
    """Benchmark :func:`~markupsafe.escape` with each back-end."""
    for label, expr in ESCAPE_BENCHMARKS:
        for mod in implementations:
            setup = (
                "import markupsafe\n"
                f"from markupsafe._{mod} import _escape_inner\n"
                "markupsafe._escape_inner = _escape_inner\n"
                "from markupsafe import escape\n"
                f"s = {expr}"
            )
            subprocess.run(_pyperf_cmd(f"{label} {mod}", setup, "escape(s)"))

    # Per-character benchmarks derived from the escape table
    for label, expr in CHAR_ESCAPE_BENCHMARKS:
        for mod in implementations:
            setup = (
                "import markupsafe\n"
                f"from markupsafe._{mod} import _escape_inner\n"
                "markupsafe._escape_inner = _escape_inner\n"
                "from markupsafe import escape\n"
                f"s = {expr}"
            )
            subprocess.run(_pyperf_cmd(f"{label} {mod}", setup, "escape(s)"))


def run_markup_benchmarks() -> None:
    """Benchmark :class:`~markupsafe.Markup` operations."""
    for label, setup, stmt in MARKUP_BENCHMARKS:
        subprocess.run(_pyperf_cmd(label, setup, stmt))


def main() -> None:
    implementations = _available_escape_impls()

    parser = argparse.ArgumentParser(description="MarkupSafe benchmark suite")
    parser.add_argument(
        "--category",
        choices=["escape", "markup", "all"],
        default="all",
        help="benchmark category to run (default: all)",
    )
    args = parser.parse_args()

    if args.category in ("escape", "all"):
        run_escape_benchmarks(implementations)
    if args.category in ("markup", "all"):
        run_markup_benchmarks()


if __name__ == "__main__":
    main()
