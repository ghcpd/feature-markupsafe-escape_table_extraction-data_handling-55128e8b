from __future__ import annotations

# Character-to-entity mapping for HTML escaping.  Ampersand must be
# first so that entities introduced by later replacements are not
# double-escaped.
_ESCAPE_TABLE: dict[str, str] = {
    "&": "&amp;",
    ">": "&gt;",
    "<": "&lt;",
    "'": "&#39;",
    '"': "&quot;",
}


def _escape_inner(s: str, /) -> str:
    """Replace HTML-unsafe characters with their entity references.

    Uses :data:`_ESCAPE_TABLE` for the character-to-entity mapping,
    iterating in insertion order so that ``&`` is always handled first.
    """
    for char, replacement in _ESCAPE_TABLE.items():
        s = s.replace(char, replacement)
    return s
