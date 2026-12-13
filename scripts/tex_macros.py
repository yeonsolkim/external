"""
The macros of the posts' formulas, which the vault's note _posts/Macros.md defines as
`\\newcommand` lines.

Preview and Publish write them out in the posts (format_math.py), so the site, the book and the
narration only ever see standard TeX. Obsidian writes them out in a note as it comes into Reading
view: the Math Preview plugin keeps a copy of `parse` and `expand`, and of format_math.formulas,
which _tests/test_format_math.py checks against these.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Optional

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "_posts" / "Macros.md"
FENCE_RE = re.compile(r"\s{0,3}(`{3,}|~{3,})")
DEFINITION_RE = re.compile(
    r"\s*\\(?:re)?newcommand\*?\s*(?:\{\s*\\([A-Za-z]+|[^A-Za-z\s])\s*\}|\\([A-Za-z]+|[^A-Za-z\s]))\s*\{(.*)\}\s*\Z")
TOKEN_RE = re.compile(r"\\(?:[A-Za-z]+|.)", re.S)
# A LaTeX command of the same name keeps its meaning where its argument follows it.
KEPT_BEFORE = {"end": re.compile(r"\s*\{"), "tag": re.compile(r"\s*[{*]")}
DEPTH = 10  # how deep a macro is written out within another; one that uses itself stops here


def parse(text: str) -> Dict[str, str]:
    """The note's text -> {name: replacement}. Only lines in code blocks count."""
    macros: Dict[str, str] = {}
    fence: Optional[str] = None
    for line in text.splitlines():
        found = FENCE_RE.match(line)
        marker = found.group(1) if found else None
        if fence:
            if marker and marker[0] == fence[0] and len(marker) >= len(fence) and line.strip() == marker:
                fence = None
                continue
            match = DEFINITION_RE.match(line)
            if match and balanced(match.group(3)):
                macros[match.group(1) or match.group(2)] = match.group(3).strip()
        elif marker:
            fence = marker
    return macros


def balanced(text: str) -> bool:
    depth = 0
    for token in re.findall(r"\\.|[{}]", text, re.S):
        depth += {"{": 1, "}": -1}.get(token, 0)
        if depth < 0:
            return False
    return depth == 0


_loaded: Optional[Dict[str, str]] = None


def load() -> Dict[str, str]:
    global _loaded
    if _loaded is None:
        _loaded = parse(NOTE.read_text(encoding="utf-8")) if NOTE.is_file() else {}
    return _loaded


def kept(name: str, rest: str) -> bool:
    """Whether the command stands in its LaTeX meaning here, as \\end{aligned} does."""
    pattern = KEPT_BEFORE.get(name)
    return bool(pattern and pattern.match(rest))


def expand(tex: str, macros: Dict[str, str], depth: int = 0) -> str:
    """One formula's TeX with its macros written out."""
    if not macros or "\\" not in tex:
        return tex
    output = ""
    at = 0
    for match in TOKEN_RE.finditer(tex):
        output += tex[at:match.start()]
        name, rest = match.group()[1:], tex[match.end():]
        body = macros.get(name)
        if body is None or kept(name, rest):
            output += match.group()
        else:
            text = expand(body, macros, depth + 1) if depth < DEPTH else body
            # A command must not run into the letters beside it: \alpha\foo, \setminus B.
            if re.match(r"[A-Za-z]", text) and re.search(r"\\[A-Za-z]+\Z", output):
                text = " " + text
            if re.search(r"\\[A-Za-z]+\Z", text) and re.match(r"[A-Za-z]", rest):
                text += " "
            output += text
        at = match.end()
    return output + tex[at:]
