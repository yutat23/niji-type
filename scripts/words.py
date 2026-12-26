"""Color complete English names and Japanese spelling sequences with calt."""

import string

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


def build_rules(font, variant):
    cmap = font.getBestCmap()

    def glyph(char):
        return cmap[ord(char)]

    def pattern(char):
        if char.isascii():
            return f"[{glyph(char.lower())} {glyph(char.upper())}]"
        return glyph(char)

    order = list(font.getGlyphOrder())
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    layers, matches = {}, {}
    scripts = ("DFLT", "latn", "kana", "hani")
    rows = [f"languagesystem {s} dflt;" for s in scripts]
    word_chars = string.ascii_letters + string.digits + "_"
    rows.append("@word = [" + " ".join(map(glyph, word_chars)) + "];")
    kana = sorted({c for _, _, names in COLORS for c in names if not c.isascii()})
    rows.append("@jp = [" + " ".join(map(glyph, kana)) + "];")
    # Mark adjacent characters as context dependent even for partial input.
    # Otherwise Chromium may reuse a plain prefix when the last letter arrives.
    rows.extend([
        "lookup Context {",
        "  sub @word @word' by @word;",
        "  sub @jp @jp' by @jp;",
        "} Context;",
    ])
    for slot, (_, _, spellings) in enumerate(COLORS):
        lookup = f"Paint{slot}"
        rows.append(f"lookup {lookup} {{")
        chars = set()
        for word in spellings.split():
            if word in matches:
                raise ValueError(f"Duplicate spelling: {word}")
            matches[word] = lookup
            chars.update(word + word.upper())
        for char in sorted(chars):
            original = glyph(char)
            alt = f"word{slot}_{ord(char)}"
            glyf.glyphs[alt] = variant(original, True)
            metrics[alt] = metrics[original]
            order.append(alt)
            layers[alt] = [(original, slot)]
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
        rule = " ".join(f"{m} lookup {matches[word]}" for m in marked)
        rows.append(f"  sub {rule};")
    rows.append("} calt;")
    return layers, "\n".join(rows)
