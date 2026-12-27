"""Color complete English names and Japanese spelling sequences with calt."""

import string
from collections import defaultdict

from fontTools.ttLib.tables.otTables import PaintFormat

# Light background, dark background, space-separated spellings.
# Keep kana and kanji spellings separate: renderers can split mixed scripts.
COLORS = (
    ("D53142", "FF747B", "red 赤色 赤 あかいろ あか アカイロ アカ レッド"),
    ("D65A0A", "FF9C5E", "orange 橙色 橙 だいだいいろ だいだい オレンジ おれんじ"),
    ("B28200", "FFDB58", "yellow 黄色 黄 きいろ キイロ イエロー"),
    ("00894B", "58E599", "green 緑色 緑 みどりいろ みどり ミドリイロ ミドリ グリーン"),
    ("008FAE", "52DFF2", "cyan 水色 みずいろ ミズイロ シアン"),
    ("305BE2", "83ACFF", "blue 青色 青 あおいろ あお アオイロ アオ ブルー"),
    ("4345A6", "999CFF", "indigo 藍色 藍 あいいろ アイイロ インディゴ"),
    ("7941CE", "BE93FF", "violet 菫色 すみれいろ スミレイロ バイオレット"),
    ("9B36BD", "DB8CFF", "purple 紫色 紫 むらさきいろ むらさき ムラサキイロ ムラサキ パープル"),
    ("DF337D", "FF8FBF", "pink 桃色 ももいろ モモイロ ピンク ぴんく"),
    ("98542F", "D59973", "brown 茶色 ちゃいろ チャイロ ブラウン"),
    ("727681", "B2B6C2", "gray grey 灰色 はいいろ ハイイロ グレー グレイ"),
)


RAINBOW_WORDS = (
    "rainbow", "rainbows", "虹", "虹色", "七色", "にじいろ", "なないろ",
    "ニジイロ", "ナナイロ", "レインボー",
    "niji", "niji type", "niji type words", "にじたいぷ",
)


def rainbow_paints(word, count):
    # Latin gets one palette entry per letter. Spaces stay ordinary spaces.
    if word.isascii():
        length = len(word.replace(" ", ""))
        slots = iter(len(COLORS) + round(i * (count - 1) / (length - 1))
                     for i in range(length))
        return [None if c == " " else next(slots) for c in word]
    return [(i, len(word)) for i in range(len(word))]


def gradient(original, position, length, em, count):
    # All Japanese spellings use full-width glyphs. Shift the same gradient
    # into each glyph's coordinate system so it spans the entire word.
    start = em // 10 - position * em
    end = (length - position) * em - em // 10
    stops = [(i / (count - 1), len(COLORS) + i) for i in range(count)]
    return {
        "Format": PaintFormat.PaintGlyph,
        "Glyph": original,
        "Paint": {
            "Format": PaintFormat.PaintLinearGradient,
            "ColorLine": {"ColorStop": stops},
            "x0": start, "y0": 0, "x1": end, "y1": 0, "x2": start, "y2": em,
        },
    }


def build_rules(font, variant, rainbow_count):
    cmap = font.getBestCmap()

    def glyph(char):
        return cmap[ord(char)]

    def pattern(char):
        # Editors such as VS Code can render spaces as non-breaking spaces.
        if char == " ":
            return f"[{glyph(' ')} {glyph(chr(0xA0))}]"
        if char.isascii() and char.isalpha():
            return f"[{glyph(char.lower())} {glyph(char.upper())}]"
        return glyph(char)

    order = list(font.getGlyphOrder())
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    layers = {}
    matches = {}
    for slot, (_, _, spellings) in enumerate(COLORS):
        for word in spellings.split():
            if word in matches:
                raise ValueError(f"Duplicate spelling: {word}")
            matches[word] = [slot] * len(word)
    for word in RAINBOW_WORDS:
        if word in matches:
            raise ValueError(f"Duplicate spelling: {word}")
        matches[word] = rainbow_paints(word, rainbow_count)

    # Reuse glyph variants for words sharing a color or gradient segment.
    groups = defaultdict(set)
    for word, paints in matches.items():
        for char, paint in zip(word, paints, strict=True):
            if paint is not None:
                groups[paint].update((char, char.upper()))
    lookups = {paint: f"Paint{i}" for i, paint in enumerate(groups)}
    scripts = ("DFLT", "latn", "kana", "hani")
    rows = [f"languagesystem {s} dflt;" for s in scripts]
    word_chars = string.ascii_letters + string.digits + "_"
    rows.append("@word = [" + " ".join(map(glyph, word_chars)) + "];")
    kana = sorted({c for word in matches for c in word if not c.isascii()})
    rows.append("@jp = [" + " ".join(map(glyph, kana)) + "];")
    # Mark adjacent characters as context dependent even for partial input.
    # Otherwise Chromium may reuse a plain prefix when the last letter arrives.
    rows.extend([
        "@gap = " + pattern(" ") + ";",
        "lookup Context {",
        "  sub @word @word' by @word;",
        "  sub @jp @jp' by @jp;",
    ])
    # Join only the relevant spaces to their neighbors while the user types.
    prefixes = {part for word in RAINBOW_WORDS for part in word.split()[:-1]}
    for prefix in sorted(prefixes):
        context = " ".join(map(pattern, prefix))
        rows.append(f"  sub {context} @gap' by @gap;")
        rows.append(f"  sub {context} @gap @word' by @word;")
    rows.append("} Context;")
    for paint, chars in groups.items():
        lookup = lookups[paint]
        rows.append(f"lookup {lookup} {{")
        for char in sorted(chars):
            original = glyph(char)
            alt = f"word{lookup}_{ord(char)}"
            glyf.glyphs[alt] = variant(original, True)
            metrics[alt] = metrics[original]
            order.append(alt)
            if isinstance(paint, int):
                layers[alt] = [(original, paint)]
            else:
                em = font["head"].unitsPerEm
                if metrics[original][0] != em:
                    raise ValueError(f"Expected a full-width glyph: {char}")
                layers[alt] = gradient(original, *paint, em, rainbow_count)
            rows.append(f"  sub {original} by {alt};")
        rows.append(f"}} {lookup};")
    font.setGlyphOrder(order)
    font["maxp"].numGlyphs = len(order)
    font["post"].formatType = 3.0
    rows.extend(["feature calt {", "  lookup Context;"])
    # Match the longest spelling first. Apply single substitutions to each
    # letter so the text keeps its cursor positions, widths and outlines.
    for word in sorted(matches, key=len, reverse=True):
        marked = [pattern(c) + "'" for c in word]
        if word.isascii():
            run = " ".join(marked)
            rows.append(f"  ignore sub @word {run}, {run} @word;")
        rule = " ".join(
            f"{m} lookup {lookups[paint]}" if paint is not None else m
            for m, paint in zip(marked, matches[word], strict=True)
        )
        rows.append(f"  sub {rule};")
    rows.append("} calt;")
    return layers, "\n".join(rows)
