"""Extract the heading outline of an HTML page and check its structure."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any

HEADINGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
SKIP_CONTENT = {"script", "style", "template", "noscript"}


@dataclass
class Heading:
    level: int
    text: str
    line: int
    hidden: bool = False


@dataclass
class Finding:
    code: str
    level: str  # error | warning
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.level}: line {self.line} {self.code}: {self.message}"


@dataclass
class Outline:
    title: str | None
    headings: list[Heading] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    @property
    def errors(self) -> int:
        return sum(f.level == "error" for f in self.findings)

    @property
    def warnings(self) -> int:
        return sum(f.level == "warning" for f in self.findings)

    def tree(self, indent: str = "  ") -> str:
        return "\n".join(
            f"{indent * (h.level - 1)}H{h.level} {h.text or '(empty)'}" for h in self.headings
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "headings": [h.__dict__ for h in self.headings],
            "errors": self.errors,
            "warnings": self.warnings,
            "findings": [f.__dict__ for f in self.findings],
        }


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.headings: list[Heading] = []
        self.title: str | None = None
        self._cur: Heading | None = None
        self._buf: list[str] = []
        self._in_title = False
        self._title_buf: list[str] = []
        self._skip = 0
        self._end = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag in SKIP_CONTENT:
            self._skip += 1
        elif tag == "title" and self.title is None:
            self._in_title = True
        elif tag in HEADINGS and self._cur is None:
            hidden = "hidden" in a or a.get("aria-hidden") == "true"
            self._cur = Heading(HEADINGS[tag], "", self.getpos()[0], hidden)
            self._end = tag
            self._buf = []
        elif a.get("role") == "heading" and self._cur is None:
            try:
                level = min(max(int(a.get("aria-level") or 2), 1), 6)
            except ValueError:
                level = 2
            hidden = "hidden" in a or a.get("aria-hidden") == "true"
            self._cur = Heading(level, "", self.getpos()[0], hidden)
            self._end = tag
            self._buf = []
        elif tag == "img" and self._cur is not None and a.get("alt"):
            self._buf.append(" " + (a.get("alt") or "") + " ")

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIP_CONTENT and self._skip:
            self._skip -= 1
        elif tag == "title" and self._in_title:
            self._in_title = False
            self.title = re.sub(r"\s+", " ", "".join(self._title_buf)).strip()
        elif self._cur is not None and tag == self._end:
            self._cur.text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            self.headings.append(self._cur)
            self._cur = None

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._in_title:
            self._title_buf.append(data)
        elif self._cur is not None:
            self._buf.append(data)


def outline(html: str, max_length: int = 70, allow_multiple_h1: bool = False) -> Outline:
    p = _Parser()
    p.feed(html)
    p.close()
    out = Outline(title=p.title, headings=[h for h in p.headings if not h.hidden])
    add = out.findings.append
    hs = out.headings
    h1 = [h for h in hs if h.level == 1]
    if not hs:
        add(Finding("no-headings", "error", 1, "page has no visible headings"))
        return out
    if not h1:
        add(Finding("no-h1", "error", hs[0].line, "page has no H1"))
    elif len(h1) > 1 and not allow_multiple_h1:
        for h in h1[1:]:
            add(
                Finding(
                    "multiple-h1", "warning", h.line, f"extra H1 {h.text!r}; use one H1 per page"
                )
            )
    if h1 and hs[0].level != 1:
        add(
            Finding(
                "h1-not-first",
                "warning",
                hs[0].line,
                f"first heading is H{hs[0].level}, not the H1",
            )
        )
    prev = 0
    seen: dict[tuple[int, str], int] = {}
    for h in hs:
        if not h.text:
            add(Finding("empty-heading", "error", h.line, f"H{h.level} has no text"))
        if prev and h.level > prev + 1:
            add(
                Finding(
                    "skipped-level",
                    "warning",
                    h.line,
                    f"H{prev} jumps to H{h.level}; use H{prev + 1}",
                )
            )
        prev = h.level
        if h.text and len(h.text) > max_length and h.level <= 2:
            add(
                Finding(
                    "long-heading",
                    "warning",
                    h.line,
                    f"H{h.level} is {len(h.text)} chars (> {max_length})",
                )
            )
        key = (h.level, h.text.lower())
        if h.text and key in seen:
            add(
                Finding(
                    "duplicate-heading",
                    "warning",
                    h.line,
                    f"same H{h.level} text as line {seen[key]}",
                )
            )
        seen.setdefault(key, h.line)
        if h.text and h.text.isupper() and len(h.text) > 20:
            add(Finding("all-caps", "warning", h.line, "all-caps heading; use CSS text-transform"))
    if out.title is not None and not out.title:
        add(Finding("empty-title", "error", 1, "<title> is empty"))
    if out.title is None:
        add(Finding("no-title", "warning", 1, "page has no <title>"))
    out.findings.sort(key=lambda f: f.line)
    return out
