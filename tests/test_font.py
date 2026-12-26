"""Test actual shaping and the three distributed font files."""

import unittest
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "docs" / "fonts"
TTF = FONTS / "NijiType-Bold.ttf"
FORWARD = {"calt": False, "ss01": True}
PLAIN = {"calt": False, "ss01": False}


class NijiTypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.face = hb.Face(TTF.read_bytes())
        cls.font = hb.Font(cls.face)

    def shape(self, text, features=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, features)
        glyphs = [g.codepoint for g in buf.glyph_infos]
        advances = [p.x_advance for p in buf.glyph_positions]
        return glyphs, advances

    def colors(self, text, features=None):
        glyphs, _ = self.shape(text, features)
        return [self.face.get_glyph_color_layers(g)[0].color_index for g in glyphs]

    def test_wave_follows_the_last_character(self):
        for text in ("Rainbow!", "にじいろのもじ！", "カラーフォント", "春夏秋冬", "0123456789"):
            with self.subTest(text=text):
                for n in range(1, len(text) + 1):
                    expected = [i % 7 for i in reversed(range(n))]
                    self.assertEqual(self.colors(text[:n]), expected)

    def test_forward_cycle_keeps_existing_colors(self):
        for n in (1, 7, 8, 16):
            self.assertEqual(self.colors("あ" * n, FORWARD), [i % 7 for i in range(n)])

    def test_context_continues_across_palette_wraps(self):
        # Chromium can otherwise reuse a stale prefix after deleting the s
        # in "Rainbows". Check two palette boundaries in both directions.
        for text in ("RainbowsRainbows", "Rainbow!" * 2, "にじいろのもじ！" * 2):
            for features in (None, FORWARD):
                buf = hb.Buffer()
                buf.add_str(text)
                buf.guess_segment_properties()
                hb.shape(self.font, buf, features)
                for glyph in buf.glyph_infos[1:]:
                    self.assertTrue(glyph.flags & hb.GlyphFlags.UNSAFE_TO_BREAK,
                                    (text, features, glyph.cluster))

    def test_modes_preserve_outlines_and_spacing(self):
        for text in ("Mississippi!", "にじいろ", "東京大阪"):
            originals, widths = self.shape(text, PLAIN)
            self.assertTrue(all(originals))
            for glyph in originals:
                self.assertFalse(self.face.get_glyph_color_layers(glyph))
            for mode in (None, FORWARD):
                glyphs, advances = self.shape(text, mode)
                layers = [self.face.get_glyph_color_layers(g)[0] for g in glyphs]
                self.assertEqual([layer.glyph for layer in layers], originals)
                self.assertEqual(advances, widths)

    def test_character_coverage_and_palettes(self):
        with TTFont(ROOT / "source" / "ZenMaruGothic-Bold.ttf") as source:
            self.assertEqual(set(self.face.unicodes), set(source.getBestCmap()))
        self.assertEqual(self.face.glyph_count, 62548)
        self.assertEqual(len(self.face.color_palettes), 2)
        for palette in self.face.color_palettes:
            self.assertEqual(len(set(palette.colors)), 7)

    def test_web_fonts_share_the_same_rules_and_metrics(self):
        with TTFont(TTF) as desktop:
            for ext in ("woff", "woff2"):
                with self.subTest(ext=ext), TTFont(TTF.with_suffix("." + ext)) as web:
                    for tag in ("cmap", "GSUB", "CPAL", "COLR", "name"):
                        self.assertEqual(web.getTableData(tag), desktop.getTableData(tag), tag)
                    self.assertEqual(web["hmtx"].metrics, desktop["hmtx"].metrics)


if __name__ == "__main__":
    unittest.main()
