# pakhelke_bible — 巴克禮臺語聖經

The complete Taiwanese Bible translated by Thomas Barclay (巴克禮): the New
Testament revision of 1916 and the Old Testament of 1933, in the Han-Lo edition
read on 信望愛 (taigi.fhl.net), with the original POJ alongside.

- **66 books, 1,189 chapters** (one `Document` per chapter); 31,103 verse lines,
  31,079 of them non-empty
- `text` = Han-Lo verses, one per line; `metadata.parallel_poj` = diacritic POJ.
  Line N of either field is verse N of the chapter.
- `tags`: `translation:巴克禮譯本`, `book:<book name>`, `testament:<old | new>`, `script:poj`
- `publication_date` = `1933` (Old Testament) or `1916` (New Testament)
- `id`: `pakhelke_bible:<book no. 01-66>/<chapter, 3 digits>`, e.g. `pakhelke_bible:40/001` = 馬太福音 1

## Overlap with taigi_bible_nt

Source `taigi_bible_nt` also carries the 1916 Barclay New Testament, from a
different Han-Lo revision (median line similarity ~0.98; few chapters are
identical). Both are kept; consumers who want one copy can filter on
`translation:巴克禮譯本` per source.

## Upstream quirks

- Verses the edition leaves empty (e.g. 馬太福音 17:21), or marks with a lone
  `b` / `c` placeholder (dropped to empty), stay as empty lines.
- Verse boundaries occasionally differ between the two files: 歷代志上 16:12-13
  is split differently, and the POJ of 馬太福音 1:6 also carries part of 1:7.
- A few `<h3>` section headings inside verses are stripped.
- About 100 Han-Lo lines contain numeric-tone leftovers (`tioh8`, `跋(撥8)`), and
  some name-list verses have no Han characters at all.

Religious register with period vocabulary. Consumers building a modern-usage
model may want to down-weight or drop it.

## Upstream

- GitHub: <https://github.com/Taiwanese-Corpus/Pakhelke-1916_Taiwanese-Bible>
- Files used: `pklhl.txt` (Han-Lo) and `pklcl.txt` (POJ), one verse per line as
  `<book> <chapter> <verse>| <text>`, joined on the verse key.
- Fetched by `corpus/scrapers/pakhelke_bible.py`.
- Reading / audio: <http://taigi.fhl.net/list.html>

## License

**Unknown.** Barclay's translation is out of copyright (he died in 1935). The
Han-Lo edition's converter and terms are not stated upstream.
