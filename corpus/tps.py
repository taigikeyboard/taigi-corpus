"""方音符號 (吳守禮改良式) readings → Tâi-lô with tone diacritics.

Covers the variant used by 吳守禮《國臺對照活用辭典》: ㄜ = o, ㆦ = oo, ㆳ = inn,
U+0307 over a stop final = 8th tone, a leading ˙ = light syllable (→ `--`).
A syllable converts only if its rhyme is a legal Tâi-lô rhyme, so Mandarin
zhuyin (ˇ, ㄓㄔㄕㄖ, ㄛㄝㄟㄡ, bare ㄥ, ...) is rejected rather than misread.
"""

import re
import unicodedata

INITIALS = {
    "ㄅ": "p", "ㆠ": "b", "ㄆ": "ph", "ㄇ": "m", "ㄉ": "t", "ㄊ": "th", "ㄋ": "n", "ㄌ": "l",
    "ㄍ": "k", "ㆣ": "g", "ㄎ": "kh", "ㄫ": "ng", "ㄏ": "h", "ㄗ": "ts", "ㆡ": "j", "ㄘ": "tsh",
    "ㄙ": "s", "ㄐ": "ts", "ㆢ": "j", "ㄑ": "tsh", "ㄒ": "s",
}  # fmt: skip
# Longest match first. ㄥ is Taiwanese only in ㄧㄥ (elsewhere Mandarin); Wu spells
# -ik as ㄧㆤㆶ and -ok/-op with ㆦ.
RHYME_PARTS = {
    "ㄧㄥ": "ing", "ㄧ": "i", "ㄨ": "u", "ㄚ": "a", "ㄜ": "o", "ㆦ": "oo", "ㆤ": "e",
    "ㆨ": "ir", "ㄞ": "ai", "ㄠ": "au", "ㄢ": "an", "ㄣ": "n", "ㄤ": "ang", "ㆲ": "ong",
    "ㆰ": "am", "ㆱ": "om", "ㆬ": "m", "ㆭ": "ng", "ㆩ": "ann", "ㆥ": "enn", "ㆧ": "onn",
    "ㆫ": "unn", "ㆳ": "inn", "ㆮ": "ainn", "ㆯ": "aunn",
    "ㆴ": "p", "ㆵ": "t", "ㆶ": "k", "ㆷ": "h",
    "ㄧㆤㆶ": "ik", "ㆦㆶ": "ok", "ㆦㆴ": "op",
}  # fmt: skip
_RHYME_PART = re.compile("|".join(sorted(RHYME_PARTS, key=len, reverse=True)))
OPEN_RHYMES = {
    "a", "ai", "au", "am", "an", "ang", "ann", "ainn", "aunn", "e", "enn",
    "i", "ia", "iau", "iam", "ian", "iang", "iann", "iaunn", "io", "ioo", "iong", "ionn",
    "iu", "iunn", "im", "in", "ing", "inn", "o", "oo", "om", "ong", "onn",
    "u", "ua", "uai", "uainn", "uan", "uang", "uann", "ue", "ui", "uinn", "un", "unn",
    "m", "ng", "ir", "irn",
}  # fmt: skip
CHECKED_RHYMES = {
    "ap", "at", "ak", "ah", "aih", "auh", "eh", "ip", "it", "ik", "ih",
    "iap", "iat", "iak", "iah", "iauh", "ioh", "iok", "iuh", "oh", "ooh", "ok", "op",
    "ut", "uh", "uah", "uaih", "uak", "uat", "ueh", "uih", "mh", "ngh", "irt",
    "ahnn", "ehnn", "ihnn", "ohnn", "iahnn", "iuhnn", "uahnn", "aihnn", "auhnn", "uaihnn",
    "iauhnn",
}  # fmt: skip
TONE_MARKS = {"ˋ": 2, "˪": 3, "ˊ": 5, "˫": 7}
DIACRITICS = {2: "́", 3: "̀", 5: "̂", 7: "̄", 8: "̍"}
ZHUYIN = "ㄅ-ㄯㆠ-ㆿ"
_SYLLABLE = re.compile(rf"(˙?)([{ZHUYIN}]+)(̇?)([ˋ˪ˊ˫]?)(̇?)")
_SEPARATOR = re.compile(r"\s*([/→])\s*")


def _tone_position(syllable: str) -> int:
    """Index of the letter that carries the tone mark, by Tâi-lô placement rules."""
    for vowel in ("a", "oo", "e", "o"):
        if vowel in syllable:
            return syllable.index(vowel)
    for pair in ("iu", "ui"):
        if pair in syllable:
            return syllable.index(pair) + 1
    for vowel in ("i", "u"):
        if vowel in syllable:
            return syllable.index(vowel)
    if "ng" in syllable:
        return syllable.rindex("ng")
    return syllable.rindex("m")


def syllable_to_tailo(tps: str) -> str | None:
    """Convert one TPS syllable; None when it is not a valid Taiwanese syllable."""
    m = _SYLLABLE.fullmatch(tps)
    if not m:
        return None
    light, letters, dot_before, tone_mark, dot_after = m.groups()
    if dot_before and dot_after:
        return None
    initial = ""
    if letters[0] in INITIALS and len(letters) > 1:
        initial, letters = INITIALS[letters[0]], letters[1:]
    parts = _RHYME_PART.findall(letters)
    if "".join(parts) != letters:
        return None
    rhyme = "".join(RHYME_PARTS[p] for p in parts)
    # Tâi-lô writes h before the nasal nn: ahnn, not annh.
    if rhyme.endswith("nnh"):
        rhyme = rhyme[:-3] + "hnn"
    dotted = bool(dot_before or dot_after)
    if rhyme in CHECKED_RHYMES and not tone_mark:
        tone = 8 if dotted else 4
    elif rhyme in OPEN_RHYMES and not dotted:
        tone = TONE_MARKS.get(tone_mark, 1)
    else:
        return None
    syllable = initial + rhyme
    if diacritic := DIACRITICS.get(tone):
        at = _tone_position(syllable) + 1
        syllable = syllable[:at] + diacritic + syllable[at:]
    return unicodedata.normalize("NFC", ("--" if light else "") + syllable)


def reading_to_tailo(reading: str) -> str | None:
    """Convert a bracket reading with `/` alternatives and `→` sandhi; None if any part fails."""
    pieces = _SEPARATOR.split(reading.strip())
    out = []
    for index, piece in enumerate(pieces):
        if index % 2:
            out.append(piece)
            continue
        converted = syllable_to_tailo(piece)
        if converted is None:
            return None
        out.append(converted)
    return "".join(out)
