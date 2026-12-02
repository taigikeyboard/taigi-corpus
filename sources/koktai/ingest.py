"""吳守禮《國臺對照活用辭典》 — Mandarin headwords with Taiwanese renderings.

One Document per headword. text = the headword line, then one numbered line per
sense. Sense readings are inline as 字[讀音] in Tâi-lô, converted from 方音符號;
readings that do not parse as Taiwanese stay in 方音符號. See the source README.
"""

import json
import logging
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from corpus.normalize import normalize
from corpus.pipeline import content_hash
from corpus.schema import Document, DocumentMetadata, Provenance, Script, SourceMetadata
from corpus.scrapers.koktai import scrape_and_save
from corpus.tps import ZHUYIN, reading_to_tailo

logger = logging.getLogger(__name__)

EXTRACTOR_VERSION = "sources.koktai.ingest@v2"
PROCESSOR_VERSION = "corpus.scrapers.koktai@v1"
TAGS = ["dictionary", "script:tl", "reading:inline-bracket"]
READING = re.compile(rf"\[([^\]]*[{ZHUYIN}][^\]]*)\]")


def _to_tailo(sense_line: str, counts: Counter) -> str:
    def convert(m: re.Match) -> str:
        tailo = reading_to_tailo(m[1])
        counts["converted" if tailo else "kept"] += 1
        return f"[{tailo}]" if tailo else m[0]

    return READING.sub(convert, sense_line)


def _text(entry: dict, counts: Counter) -> str:
    # The headword line carries the Mandarin reading: it stays in zhuyin.
    lines = [normalize(entry["headword"])]
    for number, sense in enumerate(entry["senses"], 1):
        # normalize() can turn U+2028 and similar separators into "\n".
        body = normalize(" ".join(sense)).replace("\n", " ")
        lines.append(f"{number}. {_to_tailo(body, counts)}")
    return "\n".join(lines)


def ingest(source: SourceMetadata, source_dir: Path) -> Iterator[Document]:
    json_path = scrape_and_save(source_dir / "raw")
    with open(json_path, encoding="utf-8") as f:
        entries = json.load(f)
    logger.info("Loaded %d headwords from %s", len(entries), json_path.name)

    now = datetime.now(timezone.utc)
    counts: Counter = Counter()
    for entry in entries:
        text = _text(entry, counts)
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
    logger.info(
        "Converted %d sense readings to Tâi-lô, kept %d in 方音符號",
        counts["converted"],
        counts["kept"],
    )
