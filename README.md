# .conv

エクスプローラーの右クリックメニューから、画像・音声ファイルの拡張子をその場で変換する Windows 用ツールです。

```
ファイルを右クリック → .conv → 変換先の拡張子
```

- 変換元の拡張子を自動で判別し、**同じ形式への変換は候補に出しません**
- 常駐しません（右クリックで選んだときだけ起動し、変換後に終了します）
- 管理者権限は不要です（レジストリは `HKCU` のみ使用）
- 最高品質／標準品質を `quality.vbs` でワンクリック切り替えできます

## 対応形式

### 画像

| 右クリックできる拡張子 | `.conv` に出る変換先 |
|---|---|
| jpg, jpeg, png, webp, tiff, tif | jpg, png, webp, tiff（自分自身を除く） |
| jfif | jpg, png, webp, tiff |
| svg | jpg, png, webp, tiff |

- `jfif` と `svg` は**変換元のみ**です（変換先には出ません）
- `jpeg` は `jpg`、`tif` は `tiff` と同じ形式として扱います
- `jfif` → `jpg` は再エンコードせず、拡張子だけ `jpg` にしたコピーを作ります（画質は劣化しません）
- `jfif` → その他は、中身が JPEG なので `jpg` として読み込んでから変換します
- `svg` はラスタライズして出力します（既定は2倍サイズ）。ラスター画像から SVG への変換はできません

### 音声

| 右クリックできる拡張子 | `.conv` に出る変換先 |
|---|---|
| ogg, wav, mp3, m4a, aac | ogg, wav, mp3, m4a, aac（自分自身を除く） |

## 必要なもの

- Windows 10 / 11
- [Python 3](https://www.python.org/)（python.org の通常版。Microsoft Store 版は非対応）
  - インストール時に「Add python.exe to PATH」にチェックを入れるのを推奨します（入れなくても自動検出を試みます）

インストーラーが次のパッケージを自動で入れます。

| パッケージ | 用途 |
|---|---|
| Pillow | 画像の変換 |
| PyMuPDF | SVG の読み込み |
| imageio-ffmpeg | 音声の変換（PATH に `ffmpeg` がある場合は入れず、そちらを使います） |

## インストール

1. このフォルダ一式を好きな場所に置きます（置き場所を決めたら移動しないでください）
2. `install.bat` をダブルクリックします
3. 「Installed.」と表示されたら完了です

> `.ps1` を直接実行する必要はありません。`install.bat` が実行ポリシーを回避して呼び出します。

### Windows 11 の場合

Windows 11 では、右クリックメニューの **「その他のオプションを確認」**（または `Shift + F10`）を開いた先に `.conv` が表示されます。

### Python が自動で見つからない場合

PowerShell で Python のパスを調べます。

```powershell
py -c "import sys;print(sys.executable)"
```

表示されたパスを指定して、インストーラーを実行します。

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -PythonPath "表示されたパス"
```

## 使い方

1. 変換したいファイルを右クリックします
2. `.conv` を選びます
3. 変換先の拡張子を選びます

変換後のファイルは、元ファイルと同じフォルダに作られます。

- 元ファイルは削除されません
- 同名ファイルがある場合は上書きせず、`名前_1.拡張子`、`名前_2.拡張子` のように連番を付けます
- 失敗した場合は、メッセージボックスで理由が表示されます

## アンインストール

`uninstall.bat` をダブルクリックします。右クリックメニューの登録が削除されます。
インストールした Python パッケージは残るので、不要なら `pip uninstall pillow pymupdf imageio-ffmpeg` で削除してください。

## 品質設定

`quality.vbs` をダブルクリックすると、ダイアログで品質モードを切り替えられます。

| ボタン | モード |
|---|---|
| はい | 最高品質 |
| いいえ | 標準品質 |
| キャンセル | 変更しない |

設定は同じフォルダの `settings.ini` に保存され、**次の変換からすぐ反映されます**（再インストール不要）。
`settings.ini` はテキストファイルなので、`MaxQuality=1`（最高品質）/ `MaxQuality=0`（標準）を直接書き換えても切り替えられます。ファイルが無い場合は最高品質です。

> VBScript は Microsoft が廃止予定としており、将来の Windows では既定で使えなくなる可能性があります。`quality.vbs` が動かない環境では、`settings.ini` を直接編集してください。

## 変換の仕様

| 変換先 | 最高品質（既定） | 標準品質 |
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
- 音声はメタデータ（タグ）を引き継ぎ、アルバムアートは除去します

### 「劣化なし」にできるもの・できないもの

| 形式 | 劣化なし | 補足 |
|---|---|---|
| png / tiff / webp（最高品質時） / wav / m4a（最高品質時、ALAC） | ○ | 変換前後で内容が完全に一致します |
| jpg | × | 品質 100 でも再エンコードのため、わずかに劣化します |
| mp3 / aac / ogg（Vorbis） | × | 非可逆の形式なので、設定では劣化なしにできません。最高設定で出力します |

- **変換元がすでに非可逆**（mp3 など）の場合は、無劣化形式に変換しても失われた情報は戻りません（ファイルサイズが大きくなるだけです）
- **ALAC の m4a** は、Apple 製品や多くのプレーヤーで再生できますが、非対応のプレーヤーもあります。AAC の m4a が必要な場合は標準品質にしてください
- 最高品質は、標準品質よりファイルサイズがかなり大きくなります

画質以外の設定（SVG の倍率 `SVG_SCALE` など）は `conv.py` 内で変更できます。

## 既知の制限

- 複数ファイルを選択して実行すると、1ファイルずつ別々に処理が起動します
- アニメーション webp や複数ページの tiff は、最初の1フレーム／1ページだけが変換されます
- SVG は、複雑なフィルターや埋め込みフォントなどが再現されない場合があります
- 長い音声ファイルは、変換が終わるまで何も表示されません（完了するとファイルが現れます）
- mp3 や aac などの非可逆形式への変換では、最高品質にしても音質が少し落ちます（上記「劣化なしにできるもの・できないもの」を参照）
- 登録時の `conv.py` のパスを使うため、フォルダを移動した場合は `install.bat` を再実行してください

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| メニューに `.conv` が出ない | Windows 11 は「その他のオプションを確認」の中を確認。それでも出ない場合は `install.bat` を再実行 |
| `Python not found.` | 上記「Python が自動で見つからない場合」を参照。Store 版の場合は python.org の通常版を入れ直す |
| `Failed to install Python packages.` | ネットワーク接続を確認して `install.bat` を再実行 |
| mp3 / ogg の変換でエラーになる | 表示された内容を確認。PATH に別の `ffmpeg` がある場合は、そちらが優先されます |
| `quality.vbs` が動かない / 文字化けする | `settings.ini` を直接編集（`MaxQuality=1` か `0`）。文字化けは、日本語 Windows 以外の環境で起こり得ます |
| ダウンロードしたファイルがブロックされる | ファイルのプロパティで「許可する」にチェックを入れる |

## ファイル構成

```
.conv/
├─ conv.py          変換本体
├─ settings.ini     品質設定（MaxQuality=1 / 0）
├─ quality.vbs      品質設定の切り替え（ダブルクリック用）
├─ install.bat      インストール（ダブルクリック用）
├─ install.ps1      インストーラー本体
├─ uninstall.bat    アンインストール（ダブルクリック用）
├─ uninstall.ps1    アンインストーラー本体
└─ README.md
```

## 仕組み

`install.ps1` が、対象の拡張子ごとに `HKCU\Software\Classes\SystemFileAssociations\.拡張子\shell\conv` を登録します。
各変換先のコマンドは `pythonw.exe conv.py "%1" 変換先拡張子` で、これを呼び出して変換します。

## ライセンス

<!-- TODO: このプロジェクトのライセンスを決めて記載してください -->

利用している主なライブラリのライセンスは次の通りです。

- [Pillow](https://github.com/python-pillow/Pillow): HPND
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF): AGPL-3.0（商用ライセンスも提供）
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg): BSD-2-Clause（同梱の FFmpeg は別途 FFmpeg のライセンスに従います）

> このリポジトリはこれらのライブラリを同梱せず、インストール時に `pip` で取得します。
> 将来 exe 化などで同梱して配布する場合は、各ライセンスの条件（特に PyMuPDF の AGPL-3.0 と FFmpeg）を確認してください。
