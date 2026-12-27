[![Niji Type — 黒猫がキーボードをたたくと、虹が広がる](docs/images/niji-type.png)](https://nijitype.yutat23.com/#ja)

**[ブラウザで試す](https://nijitype.yutat23.com/#ja)** · [TTF をダウンロード](https://nijitype.yutat23.com/fonts/NijiType-Bold.ttf) · [WOFF2 をダウンロード](https://nijitype.yutat23.com/fonts/NijiType-Bold.woff2) · [English](README.md)

**「にじいろのもじ」の最後に「！」を足すと、先頭の「に」が紫からピンクに。** 「！」を消すと、また紫に戻ります。

Niji Type は、文字を打つたびに、それまで打った文字も7色に変化するカラーフォントです。色の並びを決めるのはフォント自身。**ブラウザでも、対応するテキストエディタでも**、日本語と英語で遊べます。JavaScript も専用の拡張機能もいりません。

[![「にじいろのもじ」に「！」を、Rainbow に ! を足したり消したりすると、先頭まで色が順に変わる様子](docs/images/typing.gif)](https://nijitype.yutat23.com/#ja)

## Niji Type Words

**Niji Type Words** は、日本語と英語で12色の名前をその色で表示するフォントです。「七」に「色」を足すと、**「七色」の二文字にひとつの虹**がかかります。

[![「青は藍より出でて藍より青し」の「青」は青色、「藍」は藍色で表示されます。](docs/images/words-ja.png)](https://nijitype.yutat23.com/?font=words#ja)

[色の名前を打ってみる](https://nijitype.yutat23.com/?font=words#ja) · [TTF](https://nijitype.yutat23.com/fonts/NijiTypeWords-Bold.ttf) · [WOFF2](https://nijitype.yutat23.com/fonts/NijiTypeWords-Bold.woff2) · [2書体まとめてダウンロード](https://github.com/yutat23/niji-type/releases/latest)

<details>
<summary>対応する色と表記</summary>

「虹」「虹色」「七色」「にじいろ」「なないろ」「ニジイロ」「ナナイロ」「レインボー」は、COLRv1 対応の環境で単語全体がグラデーションになります。英語の `rainbow` と `rainbows` は一文字ずつ色づきます。

ほかの文字にはアプリの文字色が使われます。Niji Type と一緒にインストールできます。

「みどり」「緑」「ミドリ」「Green」「green」はすべて緑色です。日本語では「緑茶」の「緑」も色づきます。英語では大文字と小文字を区別せず、前後に英数字やアンダースコアが続く場合は色をつけません。例えば `greenhouse` はそのままです。アプリが文字列を分けて描画する場合、結果が変わることがあります。

対応する12色は赤・橙・黄・緑・水色・青・藍色・菫色・紫・ピンク・茶色・灰色です。[表記と配色の一覧](scripts/words.py) を編集して下記の手順で両方のフォントを作り直せます。

</details>

## Niji Type を試す

[デモページ](https://nijitype.yutat23.com/#ja) の入力欄には、日本語も英語も入力できます。見本の文字はページの表示言語に合わせて切り替わります。リポジトリを手元に保存すれば、[docs/index.html](docs/index.html#ja) を開くだけでオフラインでも試せます。入力した文字はサーバーに送信しません。

| モード | 末尾に文字を足すと | CSS の `font-feature-settings` |
| --- | --- | --- |
| **全体が変わる**（初期設定） | 最後の文字はいつもピンク。その前の文字は一つずつ色がずれます。 | `"calt" 1, "ss01" 0` |
| **順に色づく** | 先頭はピンクのまま。新しい文字に次の色がつきます。 | `"calt" 0, "ss01" 1` |
| **単色** | 文字の形と幅を保ったまま、一色で表示します。 | `"calt" 0, "ss01" 0` |

## テキストエディタでも、虹色に。

[TTF 版](https://nijitype.yutat23.com/fonts/NijiType-Bold.ttf) をインストールして、お使いのエディタで **Niji Type** を選んでください。カラーフォント（COLR/CPAL）と文脈に応じた字形置換（`calt`）に対応するエディタで、文字を打つたびに色が変わります。

以下は、日本語と英語の両方で色の変化を確認した環境の一例です。

| テキストエディット（macOS） | VS Code（macOS・Windows 11） |
| :---: | :---: |
| ![テキストエディットで「にじいろのもじ」を2行に入力。2行目の末尾に「！」を足すと、先頭の「に」がピンクに変わります。](docs/images/textedit-ja.png) | ![VS Code で「Rainbow」と「にじいろのもじ」を表示した画面（Windows 11 で撮影）。感嘆符を足した行では先頭が紫からピンクに変わります。](docs/images/vscode-windows.png) |

**Mac のテキストエディット** では、リッチテキスト書類を開き、フォントに **Niji Type** を選びます。「にじいろのもじ」を2行に入力して、2行目の最後に「！」を足してみてください。

**VS Code** では、`settings.json` に次の設定を追加します。macOS（VS Code 1.151.1）と Windows 11（VS Code 1.146.0）で同じ設定を使いました。普通の `.txt` ファイルでも色が変わります。ファイルに保存されるのは文字だけです。

```json
{
  "editor.fontFamily": "'Niji Type', Consolas, monospace",
  "editor.fontWeight": "700",
  "editor.fontLigatures": true
}
```

Windows 11 のメモ帳（11.2609.11.0）で試したところ、日本語も英語も単色で表示されました。

## 自分のサイトで使う

[NijiType-Bold.woff2](docs/fonts/NijiType-Bold.woff2) と [OFL.txt](docs/fonts/OFL.txt) を CSS ファイルと同じ場所に置きます。入力欄のほか、見出しやテキストエリアにも使えます。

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
<input class="niji" aria-label="Niji Type の試し打ち" value="にじいろのもじ">
```

暗い背景には `font-palette: dark` が使えます。[WOFF 版](docs/fonts/NijiType-Bold.woff) もあります。

## フォントを作り直す

そのまま使えるフォントは [docs/fonts](docs/fonts/) にあります。自分の好きな7色に変えるには、[scripts/build.py](scripts/build.py) の `LIGHT` と `DARK` を書き換えてください。元のフォントも同梱しています。以下は macOS または Linux で Python 3.14 を使う場合の手順です。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/build.py
.venv/bin/python -m unittest discover -s tests -v
```

テストでは HarfBuzz で日本語と英語を描画する際の字形と色を調べます。7色が一周する境目での動作や、デスクトップ版と Web 版の一致も確認します。

## クレジットとライセンス

Niji Type と Niji Type Words は、Yoshimichi Ohira 氏による [Zen Maru Gothic Bold](https://github.com/google/fonts/tree/main/ofl/zenmarugothic) をベースにしています。元のフォントと改変版のライセンスは [SIL Open Font License 1.1](OFL.txt) です。フォントを再配布する際はライセンスを同梱してください。
