import unicodedata

import pytest

from corpus.tps import reading_to_tailo


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


@pytest.mark.parametrize(
    ("tps", "tailo"),
    [
        # Tones: none = 1, ˋ = 2, ˪ = 3, bare stop = 4, ˊ = 5, ˫ = 7, dotted stop = 8.
        ("ㄒㄧ", "si"),
        ("ㄌㄧˋ", "lí"),
        ("ㄎㄧ˪", "khì"),
        ("ㄐㄧㆵ", "tsit"),
        ("ㄌㄤˊ", "lâng"),
        ("ㄒㄧ˫", "sī"),
        ("ㄐㄧㆵ̇", nfc("tsi̍t")),
        # Tone mark placement: oo, ui / iu (second vowel), syllabic ng and m.
        ("ㄏㆦ˫", "hōo"),
        ("ㄗㄨㄧˋ", "tsuí"),
        ("ㄍㄧㄨˋ", "kiú"),
        ("ㄋㆭ˫", "nn̄g"),
        ("ㄏㆭˊ", "hn̂g"),
        ("ㆬ˫", "m̄"),
        # Wu spellings: ㄧㆤㆶ = ik, ㆦㆶ = ok, ㄧㄥ = ing, ㆳ = inn, ㄜ = o, ㆨ = ir.
        ("ㄉㄧㆤㆶ̇", nfc("ti̍k")),
        ("ㄍㆦㆶ", "kok"),
        ("ㄏㄧㄥˊ", "hîng"),
        ("ㄐㆳˊ", "tsînn"),
        ("ㆠㄜˊ", "bô"),
        ("ㄉㆨ", "tir"),
        ("ㄋㄧㆦˊ", "niôo"),
        # Nasal checked rhymes put h before nn.
        ("ㄨㆮㆷ", "uaihnn"),
        ("ㄙㆯㆷ̇", nfc("sa̍uhnn")),
        # Light syllable keeps its written tone after the -- prefix.
        ("˙ㆤ", "--e"),
        ("˙ㄌㄞˊ", "--lâi"),
        # Alternatives and sandhi arrows.
        ("ㄗㄨㆤ˪/ㄗㄜ˪", "tsuè/tsò"),
        ("ㄑㄧㆧˊ/ㄑㄧㆫˊ", "tshiônn/tshiûnn"),
        ("ㄍㆲˋ→ㄍㆲ", "kóng→kong"),
    ],
)
def test_converts_taiwanese_readings(tps: str, tailo: str) -> None:
    assert reading_to_tailo(tps) == tailo


@pytest.mark.parametrize(
    "tps",
    [
        "ㄗˇ",  # Mandarin 3rd tone
        "ㄕㄥ",  # Mandarin initial
        "ㄉㄥˋ",  # bare ㄥ is Mandarin; Wu writes syllabic ng as ㆭ
        "ㄍㄨㄛˊ",  # ㄛ is not in Wu's table
        "ㄨㄥˋ",  # uong is not a Tâi-lô rhyme
        "ㄅ〓ˋ",  # unencoded glyph inside the reading
        "ㄋㄧㄚ˫ㄋㄧㄚ˫",  # two syllables without a separator
        "ㄚㆷˋ",  # tone mark on a checked syllable
        "ㄚ̇",  # 8th-tone dot on an open syllable
        "ㄒㄧ/ㄗˇ",  # one bad alternative fails the whole reading
        "ㄒㄧ/",  # trailing separator
    ],
)
def test_rejects_non_taiwanese_readings(tps: str) -> None:
    assert reading_to_tailo(tps) is None
