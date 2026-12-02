"""吳守禮《國臺對照活用辭典》 — Mandarin headwords with Taiwanese renderings.

One Document per headword. text = the headword line, then one numbered line per
sense. Readings stay inline as 字[讀音] in 方音符號; see the source README.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from corpus.normalize import normalize
from corpus.pipeline import content_hash
from corpus.schema import Document, DocumentMetadata, Provenance, Script, SourceMetadata
from corpus.scrapers.koktai import scrape_and_save

logger = logging.getLogger(__name__)

EXTRACTOR_VERSION = "sources.koktai.ingest@v1"
PROCESSOR_VERSION = "corpus.scrapers.koktai@v1"
TAGS = ["dictionary", "script:tps", "reading:inline-bracket"]


def _text(entry: dict) -> str:
    lines = [normalize(entry["headword"])]
    for number, sense in enumerate(entry["senses"], 1):
        # normalize() can turn U+2028 and similar separators into "\n".
        body = normalize(" ".join(sense)).replace("\n", " ")
        lines.append(f"{number}. {body}")
    return "\n".join(lines)


def ingest(source: SourceMetadata, source_dir: Path) -> Iterator[Document]:
    json_path = scrape_and_save(source_dir / "raw")
    with open(json_path, encoding="utf-8") as f:
        entries = json.load(f)
    logger.info("Loaded %d headwords from %s", len(entries), json_path.name)

    now = datetime.now(timezone.utc)
    for entry in entries:
        text = _text(entry)
        entry_id = f"{entry['volume']}/{entry['ordinal']:05d}"
        yield Document(
            id=f"{source.source_id}:{entry_id}",
            text=text,
            metadata=DocumentMetadata.from_source(
                source,
                format="html",
                collected_at=now,
                script=Script.HAN,
                publication_date="2000",
                title=entry["title"],
                tags=TAGS + [f"volume:{entry['volume']}"],
            ),
            provenance=Provenance(
                raw_path=f"{json_path.name}#{entry_id}",
                extractor=EXTRACTOR_VERSION,
                processor=PROCESSOR_VERSION,
                content_hash=content_hash(text),
            ),
        )
