"""The links a test must check in a markdown file, and the ones it must not.

The documentation test and the claim sheet test both read links with
``markdown_links``, so the sheets, the READMEs and ``docs/`` follow one rule.

A fenced block or an inline code span holds an example, not a link, so it is
skipped. A reference-style link ``[text][ref]`` resolves through its
``[ref]: path`` line; a label with no such line renders as plain text, so it is
reported as undefined instead of passing unseen.
"""

import re
from pathlib import Path

FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1", re.DOTALL)
INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
REFERENCE_LINK = re.compile(r"!?\[[^\]]*\]\[([^\]]+)\]")
REFERENCE_DEFINITION = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*<?([^\s>]+)>?", re.MULTILINE)


def prose(text: str) -> str:
    """The text without its code blocks or code spans, so an example is no link."""
    kept, fence = [], None
    for line in text.splitlines():
        marker = FENCE.match(line)
        if marker and fence in (None, marker.group(1)):
            fence = None if fence else marker.group(1)
        elif fence is None:
            kept.append(line)
    return INLINE_CODE.sub(" ", "\n".join(kept))


def markdown_links(path: Path) -> tuple[list[str], list[str]]:
    """The relative targets in ``path``, and the reference labels it never defines.

    A target with a scheme (``https:``, ``mailto:``), an anchor alone (``#x``)
    or a path from the repository root (``/docs/x.md``) is not relative and is
    left out. A fragment after a path is kept, and the caller drops it to test
    that the file exists.
    """
    text = prose(path.read_text(encoding="utf-8"))
    defined = {
        label.strip().casefold(): target
        for label, target in REFERENCE_DEFINITION.findall(text)
    }
    references = [label.strip() for label in REFERENCE_LINK.findall(text)]
    targets = INLINE_LINK.findall(text) + [
        defined[label.casefold()] for label in references if label.casefold() in defined
    ]
    return (
        [
            target
            for target in targets
            if not target.startswith(("http:", "https:", "mailto:", "#", "/"))
        ],
        [label for label in references if label.casefold() not in defined],
    )
