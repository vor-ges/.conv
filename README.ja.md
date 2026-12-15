# .conv

[English](README.md)

エクスプローラーの右クリックメニューから、画像・音声・動画ファイルの拡張子をその場で変換する Windows 用ツールです。

```
.conv
 ├─ .png         ← 変換先 (元の拡張子と同じ形式は出ません)
 ├─ .webp
 ├─ .tiff
 └─ setting      ← 品質モードの切り替え
     ├─ best ●
     └─ standard
```

- 常駐せず、変換元の拡張子を自動で判別して、変換先を表示します
- 品質モード（best / standard）をメニューから切り替えられます
- 管理者権限は不要です（レジストリは `HKCU` のみ使用）

## 対応形式

### 画像

| 右クリックできる拡張子 | `.conv` に出る変換先 |
|---|---|
| jpg, jpeg, png, webp, tiff, tif, jfif, svg | jpg, png, webp, tiff（自分自身を除く） |

- `jfif` と `svg` は**変換元のみ**です
- `jpeg` は `jpg`、`tif` は `tiff` と同じ形式として扱います
- `svg` はラスタライズして出力します（既定は2倍サイズ）。ラスター画像から SVG への変換はできません

### 音声

| 右クリックできる拡張子 | `.conv` に出る変換先 |
|---|---|
| ogg, wav, mp3, m4a, aac | ogg, wav, mp3, m4a, aac（自分自身を除く） |

### 動画

| 右クリックできる拡張子 | `.conv` に出る変換先 |
|---|---|
| mp4, mkv, mov | mp4, mkv, mov（自分自身を除く） |

## 必要なもの

- Windows 10 / 11
- [Python 3](https://www.python.org/)

必要な Python パッケージは、インストーラーが自動で入れます。

| パッケージ | 用途 |
|---|---|
| Pillow | 画像の変換 |
| PyMuPDF | SVG の読み込み |
| imageio-ffmpeg | 音声の変換（PATH に `ffmpeg` がある場合、それを優先） |

## インストール

1. このフォルダ一式を、好きな場所に置き、決めたら移動しないでください。
2. `install.py` をダブルクリック、またはこのフォルダ内で起動したPowershellで"py install.py"を実行します。
3. 「インストール完了。」と表示されたら完了です

### Windows 11 の場合

Windows 11 では、右クリックメニューの **「その他のオプションを確認」**（または `Shift + F10`）を開いた先に `.conv` が表示されます。

## 使い方

### 変換する

1. 変換したいファイルを右クリックします
2. `.conv` を選びます
3. 変換先の拡張子を選びます

変換後のファイルは、元ファイルと同じフォルダに作られます。

- 元ファイルは削除されません
- 同名ファイルがある場合は上書きせず、`名前_1.拡張子`、`名前_2.拡張子` のように連番を付けます
- 失敗した場合は、メッセージボックスで理由が表示されます

### 品質を切り替える

`.conv` の一番下の **setting** から **best** か **standard** を選びます。
選ぶと、メニューの ● が選んだ方に移ります（反映を見るには、メニューを開き直してください）。

設定はレジストリ（`HKEY_CURRENT_USER\Software\dotconv` の `Mode`）に保存され、**次の変換からすぐ反映されます**。再インストールは不要です。
`install.py` を再実行しても、現在のモードは維持されます。未設定の場合は best です。

## アンインストール

`uninstall.py` をダブルクリックします（動かない場合は `py uninstall.py`）。
右クリックメニューと品質設定（レジストリ）が削除されます。
インストールした Python パッケージは残るので、不要なら `pip uninstall pillow pymupdf imageio-ffmpeg` で削除してください。

## 変換の仕様

| 変換先 | best（既定） | standard |
|---|---|---|
| jpg | 品質 100・4:4:4 | 品質 95 |
| webp | **無劣化（lossless）** | 品質 90 |
| png | 無劣化 | 無劣化 |
| tiff | 無劣化（LZW 圧縮） | 無劣化（LZW 圧縮） |
| wav | **24bit PCM（無劣化）** | 16bit PCM |
| m4a | **ALAC（無劣化）** | AAC 192 kbps |
| mp3 | 320 kbps（最大） | VBR 高音質（`-q:a 2`） |
| aac | AAC 320 kbps | AAC 192 kbps |
| ogg | Vorbis 最高品質（`-q:a 10`） | Vorbis `-q:a 5` |

- jpg は透過部分を白背景で塗りつぶします。jpg と webp は Exif を引き継ぎます
- 品質 100 でも再エンコードのため、わずかに劣化します
- 音声はメタデータ（タグ）を引き継ぎ、アルバムアートは除去します
- best は、standard よりファイルサイズがかなり大きくなります
- SVG の倍率（`SVG_SCALE`）など、メニューに無い設定は `conv.py` の冒頭で変更できます

## 動画の変換

動画は、次の順で処理します。

無劣化でコンテナの入れ替えができる組み合わせは次の通りです（映像・音声の**すべて**が当てはまる場合）。

| 変換先 | 入れ替えられる映像 | 入れ替えられる音声 |
|---|---|---|
| mp4 | h264, hevc, mpeg4, av1 | aac, mp3, ac3, eac3 |
| mov | h264, hevc, mpeg4 | aac, mp3, alac, ac3, pcm |
| mkv | h264, hevc, mpeg4, vp8, vp9, av1 | aac, mp3, opus, vorbis, ac3, eac3, flac, alac, dts, pcm |

無劣化で入れ替えられない場合の再エンコード設定です。

| 変換先 | best | standard |
|---|---|---|
| mp4 / mkv / mov | H.264 CRF 12（preset slow） + AAC 320 kbps | H.264 CRF 23（preset medium） + AAC 192 kbps |

- 変換中は黒いウィンドウに ffmpeg の進捗が表示されます。**ウィンドウを閉じると中断**できます
- 再エンコード時は、映像が 8bit 4:2:0 になります（10bit・HDR・4:4:4 の映像は変わります）。幅や高さが奇数の映像は、1px 削って偶数にそろえます
- 映像は1本目のみ、音声は全トラックを引き継ぎます。字幕・データ・サムネイル画像は含まれません

## 既知の制限

- 複数ファイルを選択して実行すると、1ファイルずつ別々に処理が起動します
- アニメーション webp や複数ページの tiff は、最初の1フレーム／1ページだけが変換されます
- SVG は、複雑なフィルターや埋め込みフォントなどが再現されない場合があります
- 長い音声ファイルは、変換が終わるまで何も表示されません
- mp3 や aac などの非可逆形式への変換では、best にしても音質が少し落ちます
- メニューには `conv.py` のパスを登録しているため、フォルダを移動した場合は `install.py` を再実行してください
- 動画を複数選択すると、同時に複数の変換が始まって PC が重くなります。1本ずつ実行するのをおすすめします
- 動画の再エンコードは CPU で行います

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| `install.py` をダブルクリックしても動かない | このフォルダでコマンドプロンプトか PowerShell を開き、`py install.py` を実行 |
| `pythonw.exe が見つかりません` | python.org の通常版の Python で `install.py` を実行 |
| メニューに `.conv` が出ない | Windows 11 は「その他のオプションを確認」の中を確認。それでも出ない場合は `install.py` を再実行 |
| ● が動かない | メニューを一度閉じて、開き直す。それでも変わらなければ `install.py` を再実行 |
| `Failed` や pip のエラーが出る | ネットワーク接続を確認して `install.py` を再実行 |
| 動画の変換が終わらない | 再エンコードは時間がかかります。黒いウィンドウの進捗（`time=` や `speed=`）を確認。急ぐ場合は standard にするか、コンテナの入れ替えができる形式を選ぶ |
| mp3 / ogg の変換でエラーになる | 表示された内容を確認。PATH に別の `ffmpeg` がある場合は、そちらが優先されます |

## ファイル構成

```
.conv/
├─ conv.py        変換本体 / 右クリックメニューの登録・品質設定
├─ install.py     インストーラー
├─ uninstall.py   アンインストーラー
└─ README.md
```

## 仕組み

`install.py` が、対象の拡張子ごとに `HKCU\Software\Classes\SystemFileAssociations\.拡張子\shell\conv` を登録します。
各変換先のコマンドは `pythonw.exe conv.py "%1" 変換先拡張子`、品質の切り替えは `pythonw.exe conv.py --set best|standard` です。
`--set` が実行されると、現在のモードを保存し、メニューの表示名（● の位置）を書き換えます。

## 作者

- vor_ges
- nur_ieren

## ライセンス
 
このプロジェクトは [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)（SPDX: `PolyForm-Noncommercial-1.0.0`）で提供します。
 
- 個人利用、趣味、研究、教育機関・非営利団体・公的機関などでの**非営利目的**の利用・改変・再配布が可能です
- 営利目的での利用（会社の業務での利用など）は許可されません
- 再配布する場合は、ライセンスの条件（または上記 URL）と、下記の `Required Notice` の行を付けてください
- OSI の定義する「オープンソース」ではなく、ソース公開型のライセンスです

`Required Notice: Copyright (C) 2026 vor_ges and nur_ieren`
 
### 利用しているライブラリ
 
利用している主なライブラリのライセンスは次の通りです。
 
- [Pillow](https://github.com/python-pillow/Pillow): HPND
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF): AGPL-3.0（商用ライセンスも提供）
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg): BSD-2-Clause（同梱の FFmpeg は別途 FFmpeg のライセンスに従います）
