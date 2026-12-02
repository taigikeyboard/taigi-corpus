"""巴克禮臺語聖經 — the whole Barclay Bible, verse-aligned Han-Lo / POJ.

One Document per chapter. text = Han-Lo verses, one per line;
metadata.parallel_poj = diacritic POJ verses, line-aligned.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from corpus.normalize import normalize
from corpus.pipeline import content_hash
from corpus.schema import Document, DocumentMetadata, Provenance, Script, SourceMetadata
from corpus.scrapers.pakhelke_bible import scrape_and_save

logger = logging.getLogger(__name__)

EXTRACTOR_VERSION = "sources.pakhelke_bible.ingest@v1"
PROCESSOR_VERSION = "corpus.scrapers.pakhelke_bible@v1"
FIRST_NT_BOOK = 40
# Barclay's OT translation was published in 1933; his NT revision in 1916.
PUBLICATION_YEAR = {"old": "1933", "new": "1916"}


def _side(verses: list[dict], side: str) -> str:
    """One normalized line per verse, so text and parallel_poj stay line-aligned."""
    # normalize() can turn U+2028 and similar separators inside a verse into "\n".
    return "\n".join(normalize(verse[side]).replace("\n", " ") for verse in verses)


def ingest(source: SourceMetadata, source_dir: Path) -> Iterator[Document]:
    json_path = scrape_and_save(source_dir / "raw")
    with open(json_path, encoding="utf-8") as f:
        chapters = json.load(f)
    logger.info("Loaded %d chapters from %s", len(chapters), json_path.name)

    now = datetime.now(timezone.utc)
    for entry in chapters:
        verses = entry["verses"]
        text = _side(verses, "hanlo")
        if not text.strip():
            continue
        testament = "new" if entry["book_no"] >= FIRST_NT_BOOK else "old"
        chapter_id = f"{entry['book_no']:02d}/{entry['chapter']:03d}"
        yield Document(
            id=f"{source.source_id}:{chapter_id}",
            text=text,
            metadata=DocumentMetadata.from_source(
                source,
                format="txt",
                collected_at=now,
                script=Script.HANLO,
                publication_date=PUBLICATION_YEAR[testament],
                title=f"{entry['book']} {entry['chapter']}",
                tags=[
                    "translation:巴克禮譯本",
                    f"book:{entry['book']}",
                    f"testament:{testament}",
                    "script:poj",
                ],
                parallel_poj=_side(verses, "poj"),
            ),
            provenance=Provenance(
                raw_path=f"{json_path.name}#{chapter_id}",
                extractor=EXTRACTOR_VERSION,
                processor=PROCESSOR_VERSION,
                content_hash=content_hash(text),
            ),
        )
