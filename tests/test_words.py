"""Exercise the actual Words font in HarfBuzz."""

import unittest
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.otTables import PaintFormat

from scripts.words import COLORS

TTF = Path(__file__).resolve().parents[1] / "docs/fonts/NijiTypeWords-Bold.ttf"


class WordsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.face = hb.Face(TTF.read_bytes())
        cls.font = hb.Font(cls.face)

    def check(self, text, expected):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf)
        self.assertEqual(len(buf.glyph_infos), len(text), text)
        colors = []
        for char, glyph, pos in zip(text, buf.glyph_infos, buf.glyph_positions):
            original = self.font.get_nominal_glyph(ord(char))
            layers = self.face.get_glyph_color_layers(glyph.codepoint)
            colors.append(layers[0].color_index if layers else None)
            self.assertEqual(layers[0].glyph if layers else glyph.codepoint, original, char)
            self.assertEqual(pos.x_advance, self.font.get_glyph_h_advance(original), char)
        self.assertEqual(colors, expected, text)

    def test_every_spelling(self):
        for slot, (_, _, names) in enumerate(COLORS):
            for word in names.split():
                for spelling in {word, word.upper(), word.title()}:
                    with self.subTest(spelling=spelling):
                        self.check(spelling, [slot] * len(spelling))

    def test_english_boundaries_and_edits(self):
        for word in ("gree", "greenhouse", "evergreen", "green2", "_Green", "xRed",
                     "blue_y", "greenred", "redgreen", "tired", "credited"):
            self.check(word, [None] * len(word))
        self.check("Green!", [3] * 5 + [None])
        self.check("red-blue", [0] * 3 + [None] + [5] * 4)
        self.check("green tea", [3] * 5 + [None] * 4)

    def test_incomplete_words_keep_context_during_edits(self):
        for text in ("gree", "greenh", "みど", "ミド", "rainbo", "にじい", "なない",
                     "Niji T", "Niji Type Wor", "Niji\u00a0Type W"):
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(self.font, buf)
            for glyph in buf.glyph_infos[1:]:
                self.assertTrue(glyph.flags & hb.GlyphFlags.UNSAFE_TO_BREAK, text)

    def test_japanese(self):
        self.check("みどり・緑・ミドリ", [3, 3, 3, None, 3, None, 3, 3, 3])
        self.check("緑の葉と赤い実", [3, None, None, None, 0, None, None])
        self.check("緑茶", [3, None])
        self.check("みど", [None, None])
        self.check("青空と黄色", [5, None, None, 2, 2])

    def test_rainbow_letters_and_boundaries(self):
        for text in ("rainbow", "Rainbow", "RAINBOW"):
            self.check(text, list(range(12, 19)))
        self.check("rainbows", [12, 13, 14, 15, 15, 16, 17, 18])
        for text in ("rainbo", "rainbowfish", "_rainbow", "rainbows2", "xNiji",
                     "Type Words", "colorful", "にじむ", "プリズム", "七"):
            self.check(text, [None] * len(text))
        self.check("Niji", [12, 14, 16, 18])
        self.check("Niji Type", [12, 13, 14, 15, None, 15, 16, 17, 18])
        for name in ("Niji Type Words", "NIJI TYPE WORDS", "Niji\u00a0Type\u00a0Words"):
            self.check(name, [12, 12, 13, 14, None, 14, 14, 15, 16, None, 16, 16, 17, 18, 18])

    def test_gradient_spans_each_japanese_word(self):
        with TTFont(TTF) as font:
            records = font["COLR"].table.BaseGlyphList.BaseGlyphPaintRecord
            paints = {font.getGlyphID(r.BaseGlyph): r.Paint for r in records}
            em = font["head"].unitsPerEm
            for text in ("虹", "虹色", "七色", "にじいろ", "なないろ", "ニジイロ",
                         "ナナイロ", "レインボー", "にじたいぷ"):
                buf = hb.Buffer()
                buf.add_str(text)
                buf.guess_segment_properties()
                hb.shape(self.font, buf)
                self.assertEqual(len(buf.glyph_infos), len(text))
                for i, glyph in enumerate(buf.glyph_infos):
                    paint = paints[glyph.codepoint]
                    self.assertEqual(paint.Format, PaintFormat.PaintGlyph)
                    self.assertEqual(paint.Glyph, font.getBestCmap()[ord(text[i])])
                    self.assertEqual(buf.glyph_positions[i].x_advance, em)
                    gradient = paint.Paint
                    self.assertEqual(gradient.Format, PaintFormat.PaintLinearGradient)
                    self.assertEqual(gradient.x0 + i * em, em // 10)
                    self.assertEqual(gradient.x1 + i * em, len(text) * em - em // 10)
                    stops = gradient.ColorLine.ColorStop
                    self.assertEqual([s.PaletteIndex for s in stops], list(range(12, 19)))

    def test_distribution(self):
        original = hb.Face(TTF.with_name("NijiType-Bold.ttf").read_bytes())
        for palette, rainbow in zip(self.face.color_palettes, original.color_palettes, strict=True):
            self.assertEqual(len(set(palette.colors[:len(COLORS)])), len(COLORS))
            self.assertEqual(palette.colors[len(COLORS):], rainbow.colors[::-1])
        with TTFont(TTF) as desktop:
            self.assertEqual(desktop["name"].getDebugName(1), "Niji Type Words")
            for ext in (".woff", ".woff2"):
                with TTFont(TTF.with_suffix(ext)) as web:
                    for tag in ("cmap", "GSUB", "CPAL", "COLR", "name"):
                        self.assertEqual(web.getTableData(tag), desktop.getTableData(tag), tag)
                    self.assertEqual(web["hmtx"].metrics, desktop["hmtx"].metrics)
