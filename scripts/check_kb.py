#!/usr/bin/env python3
"""Audit both editions of the knowledge base; exit non-zero if anything is wrong.

    python3 scripts/check_kb.py          # structure, content, links, translation parity
    python3 scripts/check_kb.py --urls   # also request every external link (slow)
"""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote
from urllib.request import Request, urlopen
import re
import sys

import build_kb as en
import build_kb_zh as zh


REPO = en.ROOT.parent
LINK = re.compile(r"\]\(([^)\s]+)\)")
MATH = re.compile(r"\\\((.*?)\\\)|\\\[(.*?)\\\]", re.S)


def keys() -> list[tuple[str, str]]:
    return [(d, s) for d, slugs in en.STRUCTURE.items() for s in slugs.split()]


def shape(text: str) -> dict[str, object]:
    """Features that a faithful translation must share with its source."""
    lines = [line.strip() for line in text.strip().splitlines()]
    return {
        "headings": sum(line.startswith("#") for line in lines),
        "table rows": sum(line.startswith("|") for line in lines),
        "list items": sum(bool(re.match(r"([-*]|\d+\.) ", line)) for line in lines),
        "links": Counter(LINK.findall(text)),
        "math": Counter(" ".join((a or b).split()) for a, b in MATH.findall(text)),
    }


def check_content() -> list[str]:
    problems = []
    known = {f"{d}/{s}" for d, s in keys()}
    for name, table in [("TOPIC_NOTES", en.TOPIC_NOTES), ("RECENT_UPDATES", en.RECENT_UPDATES),
                        ("TOPIC_READING", en.TOPIC_READING), ("RECENT_SOURCES", en.RECENT_SOURCES)]:
        problems += [f"{name}: unknown note {k}" for k in table if k not in known]
    for d, s in keys():
        if s not in en.SPECIAL and f"{d}/{s}" not in en.TOPIC_NOTES:
            problems.append(f"{d}/{s}: no topic-specific content")
    problems += [f"{k}: recent developments without sources" for k, text in en.RECENT_UPDATES.items()
                 if not en.RECENT_SOURCES.get(k) and "](http" not in text]
    return problems


def check_translation() -> list[str]:
    problems = []
    for name, source, target in [
        ("special", en.SPECIAL, zh.SPECIAL_ZH),
        ("topic", en.TOPIC_NOTES, zh.TOPIC_NOTES_ZH),
        ("recent", en.RECENT_UPDATES, zh.RECENT_UPDATES_ZH),
    ]:
        for key, text in source.items():
            if key not in target:
                problems.append(f"{name} {key}: not translated")
                continue
            a, b = shape(text), shape(target[key])
            problems += [f"{name} {key}: {f} differ ({a[f]} vs {b[f]})" for f in a if a[f] != b[f]]
        problems += [f"{name} {key}: translation without source" for key in target if key not in source]
    return problems


def check_files() -> list[str]:
    problems = []
    for d, s in keys():
        for root, render in [(en.ROOT, en.note), (zh.ROOT, zh.note)]:
            path = root / d / f"{s}.md"
            if not path.exists() or path.read_text(encoding="utf-8") != en.github_markdown(render(d, s)):
                problems.append(f"{path.relative_to(REPO)}: out of date, rebuild both editions")
    for path in pages():
        text = path.read_text(encoding="utf-8")
        name = path.relative_to(REPO)
        if "\\(" in text or "\\[" in text or "<<" in text:
            problems.append(f"{name}: unconverted math or placeholder")
        if "\\operatorname" in text:
            problems.append(f"{name}: GitHub rejects \\operatorname; use \\mathrm")
        for target in LINK.findall(text):
            if not re.match(r"[a-z]+:", target) and not (path.parent / unquote(target.split("#")[0])).exists():
                problems.append(f"{name}: broken link {target}")
        for block in re.findall(r"(?:^\|.*\n)+", text, flags=re.M):
            if len({len(re.findall(r"(?<!\\)\|", row)) for row in block.splitlines()}) > 1:
                problems.append(f"{name}: uneven table: {block.splitlines()[0][:60]}")
    return problems


def pages() -> list[Path]:
    return [REPO / "README.md", *sorted(en.ROOT.rglob("*.md")), *sorted(zh.ROOT.rglob("*.md"))]


def check_urls() -> list[str]:
    urls = sorted({u for p in pages() for u in LINK.findall(p.read_text(encoding="utf-8")) if u.startswith("http")})

    def status(url: str) -> tuple[str, object]:
        try:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as reply:
                return url, reply.status
        except HTTPError as error:
            return url, error.code
        except Exception as error:  # DNS, TLS, timeout
            return url, type(error).__name__

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(status, urls))
    print(f"{len(urls)} external links requested")
    for url, code in results:
        if code not in (200, 404, 410):
            print(f"  not confirmed ({code}): {url}")
    return [f"dead link ({code}): {url}" for url, code in results if code in (404, 410)]


def main() -> None:
    problems = check_content() + check_translation() + check_files()
    if "--urls" in sys.argv[1:]:
        problems += check_urls()
    for problem in problems:
        print(problem)
    print(f"{len(keys())} notes per edition, {len(problems)} problems")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
