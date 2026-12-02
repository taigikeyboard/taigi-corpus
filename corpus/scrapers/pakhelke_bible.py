"""Scraper for the 巴克禮 Taiwanese Bible (Taiwanese-Corpus/Pakhelke-1916_Taiwanese-Bible).

Two files cover all 66 books: `pklhl.txt` (Han-Lo) and `pklcl.txt` (POJ), one
verse per line as `<book> <chapter> <verse>| <text>`. Lines are joined on the
(book, chapter, verse) key rather than line number: a few verses are ordered
differently between the two files. Every verse is kept, empty ones too, so
line N of a chapter is verse N.
"""

import logging
import re
from pathlib import Path

from corpus.scrapers.github_tarball import iter_tarball_files, save_scrape, tarball_url

logger = logging.getLogger(__name__)

REPO = "Taiwanese-Corpus/Pakhelke-1916_Taiwanese-Bible"
FILES = {"pklhl.txt": "hanlo", "pklcl.txt": "poj"}
VERSE_LINE = re.compile(r"^(\S+) (\d+) (\d+)\| ?(.*)$")
# Upstream marks a few untranslated verses with a lone "b" (Han-Lo) / "c" (POJ).
PLACEHOLDER = {"hanlo": "b", "poj": "c"}
# A handful of verses open with an HTML section heading on one side only.
SECTION_HEADING = re.compile(r"<h3>.*?</h3>")


def _parse(path: str, data: bytes) -> dict[tuple[str, int, int], str]:
    verses: dict[tuple[str, int, int], str] = {}
    for line in data.decode("utf-8").split("\n"):
        if not line.strip():
            continue
        m = VERSE_LINE.match(line)
        if not m:
            raise ValueError(
                f"Unexpected line in {REPO}/{path}: {line[:60]!r}; check upstream format"
            )
        text = SECTION_HEADING.sub("", m[4]).strip()
        verses[(m[1], int(m[2]), int(m[3]))] = "" if text == PLACEHOLDER[FILES[path]] else text
    return verses


def scrape() -> list[dict]:
    """Return one entry per chapter: book, book_no, chapter, verses = [{verse, hanlo, poj}]."""
    sides: dict[str, dict[tuple[str, int, int], str]] = {}
    for path, data in iter_tarball_files(tarball_url(REPO), lambda p: p in FILES):
        sides[FILES[path]] = _parse(path, data)
    if sides.keys() != {"hanlo", "poj"}:
        raise ValueError(f"{REPO} tarball lacks {sorted(set(FILES.values()) - sides.keys())}")
    hanlo, poj = sides["hanlo"], sides["poj"]
    if hanlo.keys() != poj.keys():
        raise ValueError(f"{REPO}: pklhl.txt and pklcl.txt verse keys differ; check upstream")

    book_order = list(dict.fromkeys(key[0] for key in hanlo))
    book_no = {book: index + 1 for index, book in enumerate(book_order)}
    chapters: dict[tuple[str, int], list[dict]] = {}
    for book, chapter, verse in sorted(hanlo, key=lambda k: (book_no[k[0]], k[1], k[2])):
        key = (book, chapter, verse)
        chapters.setdefault((book, chapter), []).append(
            {"verse": verse, "hanlo": hanlo[key], "poj": poj[key]}
        )
    for (book, chapter), verses in chapters.items():
        if [v["verse"] for v in verses] != list(range(1, len(verses) + 1)):
            raise ValueError(f"{REPO}: {book} {chapter} verse numbers are not 1..n; check upstream")
    entries = [
        {"book": book, "book_no": book_no[book], "chapter": chapter, "verses": verses}
        for (book, chapter), verses in chapters.items()
    ]
    logger.info(
        "Parsed %d books, %d chapters, %d verses", len(book_order), len(entries), len(hanlo)
    )
    return entries


def scrape_and_save(cache_dir: Path) -> Path:
    entries = scrape()
    return save_scrape(cache_dir, entries, len(entries), "chapters")
