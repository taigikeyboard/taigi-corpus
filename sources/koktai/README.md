# koktai — 吳守禮《國臺對照活用辭典》

Mandarin→Taiwanese dictionary by 吳守禮 (published 2000). The family licensed
the electronic source files to 中華民國維基媒體協會, which released them; the
converted files are maintained as g0v/koktai.

- **34,498 headwords, 43,926 senses** across 26 volumes (one `Document` per headword)
- `text` line 1 = the Mandarin headword; then one line per sense, numbered `1.`, `2.`, ...
  with the part of speech (`[動]`, `[名]`, ...), the Mandarin gloss and examples, and
  the Taiwanese renderings, in upstream order
- Readings stay inline after each character as `字[讀音]`, in 方音符號 (吳守禮改良式),
  e.g. `兩[ㄋㆭ˫]人[ㄌㄤˊ]`. Alternatives are slash-separated (`[ㄗㄨㆤ˪/ㄗㄜ˪]`);
  the 8th tone is the combining dot U+0307; neutral tone is `˙`. A reading with no
  base character appears as a bare `[讀音]`.
- Most bracketed readings are Taiwanese, but not all: the headword's own reading
  (line 1) is Mandarin zhuyin, and Mandarin examples sometimes carry Mandarin zhuyin
  too (`～[ㄅㄚˊ]號[ㄏㄠˋ]`).
- `tags`: `dictionary`, `script:tps`, `reading:inline-bracket`, `volume:<01-26>`
- `id`: `koktai:<volume>/<ordinal within volume, 5 digits>`. Headwords repeat, so
  the headword is not the key; ids are positional and shift if upstream edits a volume.

To get plain text, strip only brackets that contain bopomofo
(`\[[^\]]*[ㄅ-ㄯㆠ-ㆿ][^\]]*\]`): a plain `\[[^\]]*\]` also removes
part-of-speech tags such as `[動]`.

## Conversion from upstream

- Source files: `pug/01.pug` .. `pug/26.pug` (HTML ruby inside Pug); all 26 must be
  present or the build fails.
- `<ruby>字<rt>讀音</rt></ruby>` → `字[讀音]`. Upstream's display stand-in `丨` for `ㄧ`
  is restored inside readings and in zhuyin typed as plain text; `&thinsp;` padding
  is removed.
- Unencoded glyphs (`<img>`, Big-5 user-defined characters of the original) → `〓`
  (8,631 left, about 60 of them inside readings such as `[ㄅ〓ˋ]`). A variant group
  holding only an unencoded glyph, `(/<img>)`, is dropped.
- `dd None` (upstream's placeholder for a missing part of speech) is dropped.
- Upstream's `國語` / `台` section labels are not kept: they come from a heuristic,
  and about half of the Taiwanese readings sit under `國語`. Mandarin and Taiwanese
  text are therefore mixed on a sense line.
- Consecutive senses with the same headword form one Document. The 13 notes under
  pronunciation index headings (`h2`) are skipped.
- Unknown markup or layout fails the build (`corpus/scrapers/koktai.py`).

## Upstream quirks kept as-is

- About 3,900 readings carry a tone-sandhi arrow, e.g. `[ㄍㆲˋ→ㄍㆲ]` (citation → sandhi).
- About 50 sense lines repeat upstream's own sense number (`2. 2[動狀]…`).
- A handful of unbalanced brackets and one literal `[]` come from upstream.

Readings are not converted to Tâi-lô in this source.

## Upstream

- GitHub: <https://github.com/g0v/koktai> (`main`, live; a 2016 fork lives at
  Taiwanese-Corpus/koktai)

## License

CC BY-SA 3.0 TW. Upstream README 著作權 (verbatim): 「本辭典電子原始檔由吳守禮家族授權中華民國維基媒體協會，
以創用CC 姓名標示-相同方式分享 3.0 台灣 授權條款釋出。除原始資料外，此檔案庫內轉換格式、重新編排的編輯著作權等衍生著作物授權皆為創用CC 姓名標示-相同方式分享 3.0 台灣。」
