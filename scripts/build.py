"""Build Niji Type from the bundled Zen Maru Gothic Bold outlines."""

from pathlib import Path

from fontTools.colorLib.builder import ColorPaletteType, buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import (
    ROUND_XY_TO_GRID,
    USE_MY_METRICS,
    Glyph,
    GlyphComponent,
)

import words

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source" / "ZenMaruGothic-Bold.ttf"
DEST = ROOT / "docs" / "fonts"

LIGHT = "E33168 F36632 CB8A00 009A6D 009BC2 375CE6 9344D7".split()
DARK = "FF74AC FF955D FFDB58 5AE4AC 4FD9F0 869DFF CE95FF".split()


def set_identity(font, family, description, version):
    ps_name = family.replace(" ", "") + "-Bold"
    # Keep the original copyright, designer and license records.
    names = font["name"]
    names.names = [r for r in names.names if r.nameID in (0, 9, 13, 14)]
    font["head"].fontRevision = float(version)
    font["OS/2"].achVendID = "NONE"
    fields = {
        1: family,
        2: "Bold",
        3: f"{version};NONE;{ps_name}",
        4: f"{family} Bold",
        5: f"Version {version}",
        6: ps_name,
        10: description,
    }
    for key, value in fields.items():
        names.setName(value, key, 3, 1, 0x409)
        names.setName(value, key, 1, 0, 0)


def variant(original, has_outline):
    # If color rendering is unavailable, the composite stays legible.
    glyph = Glyph()
    if has_outline:
        component = GlyphComponent()
        component.glyphName = original
        component.x = component.y = 0
        component.flags = ROUND_XY_TO_GRID | USE_MY_METRICS
        glyph.numberOfContours = -1
        glyph.components = [component]
    return glyph


def add_colors(font):
    order = list(font.getGlyphOrder())
    mapped = set(font.getBestCmap().values())
    originals = [g for g in order if g in mapped]
    if len(order) + len(originals) * len(LIGHT) > 65535:
        raise ValueError("Too many glyphs for OpenType. Reduce the palette or character set.")
    if len(LIGHT) != len(DARK):
        raise ValueError("Both palettes must have the same number of colors.")

    groups = [originals]
    layers = {}
    glyf = font["glyf"]
    metrics = font["hmtx"].metrics
    for slot in range(len(LIGHT)):
        # Contiguous IDs let coverage tables encode a whole color as a range.
        group = []
        for index, original in enumerate(originals):
            name = f"color{slot}_{index}"
            glyf.glyphs[name] = variant(original, glyf[original].numberOfContours != 0)
            metrics[name] = metrics[original]
            layers[name] = [(original, slot)]
            group.append(name)
        groups.append(group)
        order.extend(group)

    font.setGlyphOrder(order)
    font["maxp"].numGlyphs = len(order)
    font["post"].formatType = 3.0
    set_palettes(font, layers, LIGHT, DARK)
    return groups


def set_palettes(font, layers, light, dark):
    font["COLR"] = buildCOLR(layers, glyphMap=font.getReverseGlyphMap())
    palettes = [
        [tuple(c / 255 for c in bytes.fromhex(rgb)) + (1.0,) for rgb in colors]
        for colors in (light, dark)
    ]
    font["CPAL"] = buildCPAL(
        palettes,
        paletteTypes=[
            ColorPaletteType.USABLE_WITH_LIGHT_BACKGROUND,
            ColorPaletteType.USABLE_WITH_DARK_BACKGROUND,
        ],
    )


def features(groups):
    scripts = ["DFLT", "latn", "kana", "hani", "grek", "cyrl"]
    rows = [f"languagesystem {script} dflt;" for script in scripts]
    for number, group in enumerate(groups):
        rows.append(f"@C{number} = [{' '.join(group)}];")

    # C0 is plain. Seed every glyph with C1, then advance by one color
    # relative to its already-processed neighbor. Explicitly match C7 → C1
    # even though C1 is already the seed. The shaper needs to know this
    # boundary depends on context when it reuses runs after an edit.
    count = len(groups) - 1
    steps = range(1, count + 1)
    rows += [
        "lookup Seed { sub @C0 by @C1; } Seed;",
        "lookup FromEnd useExtension {",
        *(f"  rsub @C1' @C{i} by @C{i % count + 1};" for i in steps),
        "} FromEnd;",
        "lookup FromStart useExtension {",
        *(f"  sub @C{i} @C1' by @C{i % count + 1};" for i in steps),
        "} FromStart;",
        "feature calt { lookup Seed; lookup FromEnd; } calt;",
        "feature ss01 { lookup Seed; lookup FromStart; } ss01;",
    ]
    return "\n".join(rows)


def new_font(family, description, version="1.000"):
    font = TTFont(SOURCE, recalcTimestamp=False)
    # This horizontal font supplies its own shaping rules.
    for tag in ("GSUB", "GPOS", "GDEF", "BASE", "vhea", "vmtx", "DSIG"):
        if tag in font:
            del font[tag]
    set_identity(font, family, description, version)
    return font


def save(font):
    stem = font["name"].getDebugName(6)
    for flavor in (None, "woff", "woff2"):
        font.flavor = flavor
        path = DEST / f"{stem}.{flavor or 'ttf'}"
        font.save(path)
        print(path.relative_to(ROOT), path.stat().st_size)


def build_words():
    font = new_font("Niji Type Words", "Color names and rainbows in English and Japanese. "
                    "Based on Zen Maru Gothic Bold.", version="1.001")
    layers, rules = words.build_rules(font, variant, len(LIGHT))
    light, dark, _ = zip(*words.COLORS)
    set_palettes(font, layers, [*light, *reversed(LIGHT)], [*dark, *reversed(DARK)])
    addOpenTypeFeaturesFromString(font, rules)
    save(font)


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "OFL.txt").write_bytes((ROOT / "OFL.txt").read_bytes())
    font = new_font("Niji Type", "A seven-color adaptation of Zen Maru Gothic Bold. Use calt for "
                    "a wave or disable calt and enable ss01 for a forward rainbow.")
    groups = add_colors(font)
    addOpenTypeFeaturesFromString(font, features(groups))
    save(font)
    build_words()


if __name__ == "__main__":
    main()
