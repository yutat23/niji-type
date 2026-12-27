[![Niji Type — a black cat taps a keyboard and sends a rainbow across the page](docs/images/niji-type.png)](https://nijitype.yutat23.com/)

**[Try it live](https://nijitype.yutat23.com/)** · [Download TTF](https://nijitype.yutat23.com/fonts/NijiType-Bold.ttf) · [Download WOFF2](https://nijitype.yutat23.com/fonts/NijiType-Bold.woff2) · [日本語](README.ja.md)

**Type `!` after `Rainbow`. Watch the `R` turn pink.** Press Backspace and it turns violet again.

Niji Type is a Japanese and Latin color font that shifts through seven colors as you type. The font picks the colors, so it works **in your browser and in compatible text editors** without JavaScript or a special extension. *Niji* (虹) means rainbow in Japanese.

[![Adding and removing an exclamation mark after Rainbow and にじいろのもじ shifts the colors of the letters already on screen.](docs/images/typing.gif)](https://nijitype.yutat23.com/)

## Niji Type Words

**Niji Type Words** displays each color name in its own color. It recognizes 12 colors in English and Japanese. Type the final `w` in `rainbow` and **all seven letters light up at once**.

[![“Roses are red, Violets are blue” with “red” in red and “blue” in blue.](docs/images/words-en.png)](https://nijitype.yutat23.com/?font=words#en)

[Try color names](https://nijitype.yutat23.com/?font=words#en) · [TTF](https://nijitype.yutat23.com/fonts/NijiTypeWords-Bold.ttf) · [WOFF2](https://nijitype.yutat23.com/fonts/NijiTypeWords-Bold.woff2) · [Download both families](https://github.com/yutat23/niji-type/releases/latest)

<details>
<summary>Color names and matching rules</summary>

In `rainbow` and `rainbows`, each letter takes a color from the rainbow. In apps that support COLRv1, a single gradient spans each Japanese spelling, including 虹, 虹色 and 七色.

Other text keeps your editor’s color. You can install both fonts side by side.

English matches ignore case. An adjacent ASCII letter, digit or underscore prevents a match. Japanese spellings can match inside longer words. For example, only 緑 in 緑茶 turns green. Results can vary if the app splits text into separate runs.

Try red, orange, yellow, green, cyan, blue, indigo, violet, purple, pink, brown and gray (or grey). To change the [spellings and palettes](scripts/words.py), edit the list and rebuild both fonts using the instructions below.

</details>

## Try Niji Type

Open the [playground](https://nijitype.yutat23.com/) and type in English or Japanese. The sample follows the page language, and you can switch languages at any time. To try it offline, open [docs/index.html](docs/index.html) from a local copy of this repository. Nothing you type leaves your browser.

| Mode | When you type at the end | CSS `font-feature-settings` |
| --- | --- | --- |
| **Wave** (default) | The last letter stays pink. Every earlier letter shifts one color. | `"calt" 1, "ss01" 0` |
| **Forward** | The first letter stays pink. Each new letter takes the next color. | `"calt" 0, "ss01" 1` |
| **Plain** | The letters keep their shape and spacing in a single color. | `"calt" 0, "ss01" 0` |

## Bring the rainbow to your text editor

Install the [TTF](https://nijitype.yutat23.com/fonts/NijiType-Bold.ttf) and select **Niji Type** in your editor. The effect relies on support for color fonts (COLR/CPAL) and contextual alternates (`calt`).

Here are two examples of editors where we verified the color changes in both English and Japanese.

| TextEdit on macOS | VS Code on macOS and Windows 11 |
| :---: | :---: |
| ![TextEdit showing Rainbow on two lines. Adding an exclamation mark on the second line turns its R pink.](docs/images/textedit-en.png) | ![VS Code showing Rainbow with a violet R on the first line and Rainbow! with a pink R on the second.](docs/images/vscode-windows-en.png) |

In **TextEdit on macOS**, open a rich text document and choose **Niji Type** from the font menu. Type `Rainbow` on two lines, then add `!` to the second line and compare the colors.

In **VS Code**, add these entries to `settings.json` and open a plain `.txt` file. We used the same settings in VS Code 1.151.1 on macOS and 1.146.0 on Windows 11. The file stores just the text. The font supplies the colors.

```json
{
  "editor.fontFamily": "'Niji Type', Consolas, monospace",
  "editor.fontWeight": "700",
  "editor.fontLigatures": true
}
```

In our Windows 11 test, Notepad 11.2609.11.0 displayed both English and Japanese in a single color.

## Use it on the web

Copy [NijiType-Bold.woff2](docs/fonts/NijiType-Bold.woff2) and [OFL.txt](docs/fonts/OFL.txt) next to your stylesheet. The same CSS works for an input, a textarea or a heading.

```css
@font-face {
  font-family: "Niji Type";
  src: url("./NijiType-Bold.woff2") format("woff2");
  font-weight: 700;
}

.niji {
  font: 700 2.5rem/1.5 "Niji Type", sans-serif;
  font-feature-settings: "calt" 1, "ss01" 0;
  font-palette: light;
}
```

```html
<input class="niji" aria-label="Try Niji Type" value="Rainbow">
```

Use `font-palette: dark` on dark backgrounds. A [WOFF](docs/fonts/NijiType-Bold.woff) file is also available.

## Build and test

The fonts in [docs/fonts](docs/fonts/) are ready to use. To change the palette, edit `LIGHT` and `DARK` in [scripts/build.py](scripts/build.py), keeping seven colors in each. The source font is included. These commands use Python 3.14 on macOS or Linux.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/build.py
.venv/bin/python -m unittest discover -s tests -v
```

The tests shape Japanese and Latin text with HarfBuzz, check both directions across palette boundaries and compare the desktop and web fonts.

## Credits and license

Niji Type and Niji Type Words adapt [Zen Maru Gothic Bold](https://github.com/google/fonts/tree/main/ofl/zenmarugothic) by Yoshimichi Ohira. The original and modified fonts are distributed under the [SIL Open Font License 1.1](OFL.txt). Include the license when redistributing the fonts.
