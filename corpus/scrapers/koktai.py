"""Scraper for 吳守禮《國臺對照活用辭典》 (g0v/koktai, `pug/01.pug` .. `pug/26.pug`).

Each volume is a Pug page: `div` blocks of `h3 <headword>` plus `dd` lines. Inline
markup is reduced to plain text here: `<ruby>字<rt>讀音</rt></ruby>` becomes
`字[讀音]` (Taiwanese readings in 方音符號; the h3 reading is Mandarin zhuyin), a
reading without a base becomes `[讀音]`, an unencoded glyph (`<img>`) becomes 〓,
and a variant group holding only an unencoded glyph, `(/<img>)`, is dropped.
The `u 國語` / `u 台` labels are not kept: upstream assigns them heuristically.
"""

import logging
import re
from pathlib import Path

from corpus.scrapers.github_tarball import iter_tarball_files, save_scrape, tarball_url

logger = logging.getLogger(__name__)

REPO = "g0v/koktai"
BRANCH = "main"
VOLUME_FILE = re.compile(r"pug/(\d\d)\.pug")
VOLUMES = [f"{n:02d}" for n in range(1, 27)]
MISSING_GLYPH = "〓"
_IMG_VARIANT = re.compile(r"\(/<img [^>]*>\)")
_IMG = re.compile(r"<img [^>]*>")
_RUBY = re.compile(r"<ruby>(.*?)<rt>(.*?)</rt></ruby>")
_BARE_RT = re.compile(r"<rt>(.*?)</rt>")
_LEFTOVER_TAG = re.compile(r"</?[a-zA-Z][^>]*>|&[#a-zA-Z0-9]+;")
_SCAFFOLD_TAGS = {"doctype", "html", "head", "meta", "script", "link", "body", "dl"}
_SECTION_LABELS = {"u 國語", "u 台"}
# Upstream writes "None" where a sense has no part-of-speech label.
_NO_POS = "None"
# Upstream draws ㄧ as 丨 (U+4E28) for display, also in zhuyin typed outside <rt>.
_ZHUYIN = "\u3105-\u312f\u31a0-\u31bf"
_ZHUYIN_I = re.compile(rf"(?<=[{_ZHUYIN}˙])丨|丨(?=[{_ZHUYIN}ˊˋ˪˫ˇ˙])")
# A bracket holding bopomofo is a reading; others are part-of-speech tags like [動].
_READING = re.compile(rf"\[[^\]]*[{_ZHUYIN}][^\]]*\]")


def _reading(raw: str) -> str:
    return raw.replace("丨", "ㄧ").strip()


def _inline(text: str, where: str) -> str:
    """Reduce one line of Pug inline HTML to plain text with bracketed readings."""
    text = text.replace("&thinsp;", "")
    text = _IMG_VARIANT.sub("", text)
    text = _IMG.sub(MISSING_GLYPH, text)
    text = _RUBY.sub(lambda m: f"{m[1].strip()}[{_reading(m[2])}]", text)
    text = _BARE_RT.sub(lambda m: f"[{_reading(m[1])}]", text)
    text = _ZHUYIN_I.sub("ㄧ", text)
    leftover = _LEFTOVER_TAG.search(text)
    if leftover:
        raise ValueError(
            f"Unhandled markup {leftover[0]!r} at {where}; extend corpus/scrapers/koktai.py"
        )
    return text.strip()


def _parse_volume(volume: str, page: str) -> list[dict]:
    """Return headword groups of one volume: consecutive divs sharing an h3 are one group."""
    groups: list[dict] = []
    senses: list[str] | None = None
    in_index_heading = False
    skipped_notes = 0
    for line_no, line in enumerate(page.split("\n"), 1):
        stripped = line.strip()
        where = f"pug/{volume}.pug:{line_no}"
        first_token = stripped.split(" ", 1)[0].split("(", 1)[0]
        if not stripped or first_token in _SCAFFOLD_TAGS or stripped in _SECTION_LABELS:
            continue
        if stripped == "div":
            senses = None
            in_index_heading = False
        elif stripped.startswith("h2 "):
            # Pronunciation index heading; its few dd notes belong to no headword.
            in_index_heading = True
        elif stripped.startswith("h3 "):
            if in_index_heading:
                raise ValueError(
                    f"h3 inside an index-heading div at {where}; check upstream layout"
                )
            headword = _inline(stripped[3:], where)
            if not (groups and groups[-1]["headword"] == headword and senses is None):
                groups.append({"headword": headword, "senses": []})
            senses = []
            groups[-1]["senses"].append(senses)
        elif stripped == "dd" or stripped.startswith("dd "):
            if in_index_heading:
                skipped_notes += 1
                continue
            if senses is None:
                raise ValueError(f"dd outside an h3 entry at {where}; check upstream layout")
            content = _inline(stripped[2:], where)
            if content and content != _NO_POS:
                senses.append(content)
        else:
            raise ValueError(f"Unexpected line {stripped[:40]!r} at {where}; check upstream layout")
    if skipped_notes:
        logger.info("  pug/%s.pug: skipped %d index-heading notes", volume, skipped_notes)
    for group in groups:
        group["senses"] = [sense for sense in group["senses"] if sense]
        group["title"] = _READING.sub("", group["headword"]).strip() or group["headword"]
    return [group for group in groups if group["senses"]]


def scrape() -> list[dict]:
    """Return headword groups: volume, ordinal, headword, title, senses = [[dd text]]."""
    entries: list[dict] = []
    volumes: list[str] = []
    pages = iter_tarball_files(tarball_url(REPO, BRANCH), lambda p: bool(VOLUME_FILE.fullmatch(p)))
    for path, data in sorted(pages):
        volume = path[len("pug/") : -len(".pug")]
        volumes.append(volume)
        for ordinal, group in enumerate(_parse_volume(volume, data.decode("utf-8")), 1):
            entries.append({"volume": volume, "ordinal": ordinal, **group})
    if volumes != VOLUMES:
        raise ValueError(
            f"{REPO}@{BRANCH} has pug volumes {volumes}, expected 01..26; check upstream layout"
        )
    logger.info("Parsed %d volumes, %d headwords", len(volumes), len(entries))
    return entries


def scrape_and_save(cache_dir: Path) -> Path:
    entries = scrape()
    return save_scrape(cache_dir, entries, len(entries), "headwords")
