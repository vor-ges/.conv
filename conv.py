"""
.conv - ファイル拡張子変換 (エクスプローラーの右クリックメニュー用)

  画像 : jpg / jpeg / png / webp / tiff / tif (変換元・先)
         jfif / svg (変換元のみ)
  音声 : ogg / wav / mp3 / m4a / aac

使い方 (右クリックメニューから呼ばれる):
  pythonw conv.py <入力ファイル> <変換先拡張子>
  pythonw conv.py --set best|standard      品質モードの切り替え

常駐しません。メニューで選んだときだけ起動し、処理後に終了します。
"""
import ctypes
import io
import os
import shutil
import subprocess
import sys

# ============================ 対応形式 ======================================
IMAGE_SOURCE_EXTS = ["jpg", "jpeg", "png", "jfif", "webp", "svg", "tiff", "tif"]
IMAGE_TARGETS = ["jpg", "png", "webp", "tiff"]          # jfif / svg は変換元のみ
AUDIO_EXTS = ["ogg", "wav", "mp3", "m4a", "aac"]        # 変換元・先
ALIASES = {"jpeg": "jpg", "tif": "tiff"}                # 同じ形式として扱う
IMAGE_FORMATS = {"jpg": "JPEG", "png": "PNG", "webp": "WEBP", "tiff": "TIFF"}
IMAGE_SOURCES = set(IMAGE_SOURCE_EXTS)
SVG_SCALE = 2  # SVGをラスタライズする倍率 (1 = SVG記載のピクセルサイズ)

# ============================ 品質モード ====================================
REG_APP = r"Software\dotconv"      # 設定の保存先 (HKCU)
MODES = ("best", "standard")


def get_mode():
    """現在の品質モード。未設定なら best。
    環境変数 DOTCONV_MODE があればそれを優先 (テスト用)。"""
    env = os.environ.get("DOTCONV_MODE", "").lower()
    if env in MODES:
        return env
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_APP) as k:
            value, _ = winreg.QueryValueEx(k, "Mode")
        if str(value).lower() == "standard":
            return "standard"
    except (ImportError, OSError):
        pass
    return "best"


MODE = get_mode()

if MODE == "best":
    # 最高品質: 無劣化にできる形式は無劣化、非可逆形式は最高設定
    JPEG_KW = {"quality": 100, "subsampling": 0}   # 4:4:4 (色情報を間引かない)
    WEBP_KW = {"lossless": True, "quality": 100}   # 無劣化
    AUDIO_CODECS = {
        "mp3": ["-c:a", "libmp3lame", "-b:a", "320k"],  # mp3の最高ビットレート
        "ogg": ["-c:a", "libvorbis", "-q:a", "10"],     # Vorbisの最高品質
        "wav": ["-c:a", "pcm_s24le"],                   # 24bit PCM (無劣化)
        "m4a": ["-c:a", "alac"],                        # ALAC (無劣化)
        "aac": ["-c:a", "aac", "-b:a", "320k"],
    }
else:
    # 標準: ファイルサイズ重視
    JPEG_KW = {"quality": 95}
    WEBP_KW = {"quality": 90}
    AUDIO_CODECS = {
        "mp3": ["-c:a", "libmp3lame", "-q:a", "2"],
        "ogg": ["-c:a", "libvorbis", "-q:a", "5"],
        "wav": ["-c:a", "pcm_s16le"],
        "m4a": ["-c:a", "aac", "-b:a", "192k"],
        "aac": ["-c:a", "aac", "-b:a", "192k"],
    }

AUDIO_SOURCES = set(AUDIO_EXTS)


# ============================ 共通 ==========================================
def msg(text, icon=0x10):
    try:
        ctypes.windll.user32.MessageBoxW(0, text, ".conv", icon)
    except Exception:  # Windows以外(テスト用)
        print(text, file=sys.stderr)


def unique_path(base, ext):
    dst = f"{base}.{ext}"
    n = 1
    while os.path.exists(dst):
        dst = f"{base}_{n}.{ext}"
        n += 1
    return dst


# ============================ 画像 ==========================================
def open_image(src, Image):
    ext = os.path.splitext(src)[1].lower().lstrip(".")
    if ext == "svg":
        try:
            import pymupdf as fitz
        except ImportError:
            try:
                import fitz
            except ImportError:
                raise RuntimeError("PyMuPDF が見つかりません。\n`pip install pymupdf` を実行してください。")
        doc = fitz.open(src)
        try:
            pix = doc[0].get_pixmap(matrix=fitz.Matrix(SVG_SCALE, SVG_SCALE), alpha=True)
            data = pix.tobytes("png")
        finally:
            doc.close()
        im = Image.open(io.BytesIO(data))
    else:
        im = Image.open(src)
    im.load()
    return im


def convert_image(src, target):
    # jfif は中身が JPEG なので、jpg として読み込んでから変換先へ変換する
    # (Pillow は拡張子ではなく中身で形式を判別するため、jpg と同じ結果になる)
    try:
        from PIL import Image
    except ImportError:
        msg("Pillow が見つかりません。\n`pip install pillow` を実行してください。")
        return

    dst = unique_path(os.path.splitext(src)[0], target)
    fmt = IMAGE_FORMATS[target]

    with open_image(src, Image) as im:
        exif = im.info.get("exif")

        if fmt == "JPEG":
            has_alpha = im.mode in ("RGBA", "LA") or (
                im.mode == "P" and "transparency" in im.info
            )
            if has_alpha:
                rgba = im.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (255, 255, 255))
                bg.paste(rgba, mask=rgba.getchannel("A"))
                im = bg
            elif im.mode != "RGB":
                im = im.convert("RGB")
            kw = dict(JPEG_KW)
            if exif:
                kw["exif"] = exif
            im.save(dst, "JPEG", **kw)

        elif fmt == "PNG":
            if im.mode not in ("RGB", "RGBA", "L", "LA", "P", "1"):
                im = im.convert("RGBA")
            im.save(dst, "PNG")

        elif fmt == "TIFF":
            if im.mode not in ("1", "L", "LA", "P", "RGB", "RGBA", "CMYK", "I", "I;16", "F"):
                im = im.convert("RGBA")
            im.save(dst, "TIFF", compression="tiff_lzw")

        else:  # WEBP
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
            kw = dict(WEBP_KW)
            if exif:
                kw["exif"] = exif
            im.save(dst, "WEBP", **kw)


# ============================ 音声 ==========================================
def find_ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def convert_audio(src, target):
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        msg("ffmpeg が見つかりません。\n`pip install imageio-ffmpeg` を実行するか、\nffmpeg を PATH に追加してください。")
        return

    dst = unique_path(os.path.splitext(src)[0], target)
    cmd = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-n",
        "-i", src, "-vn", "-map_metadata", "0",
        *AUDIO_CODECS[target], dst,
    ]
    r = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if r.returncode != 0:
        if os.path.exists(dst):
            try:
                os.remove(dst)
            except OSError:
                pass
        raise RuntimeError((r.stderr or "ffmpeg が失敗しました。").strip()[-800:])


# ============================ 右クリックメニューの登録 ======================
# 構成: 右クリック -> .conv -> [変換先...] / setting -> best, standard(現在の方に ●)
CLASSES = r"Software\Classes\SystemFileAssociations"
DOT = "\u25cf"  # ●


def mode_label(mode, current):
    return f"{mode} {DOT}" if mode == current else mode


def _set(path, name, value, kind=None):
    import winreg
    kind = winreg.REG_SZ if kind is None else kind
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, name, 0, kind, value)


def _delete_tree(path):
    import winreg
    try:
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_ALL_ACCESS)
    except FileNotFoundError:
        return
    with k:
        while True:
            try:
                sub = winreg.EnumKey(k, 0)
            except OSError:
                break
            _delete_tree(path + "\\" + sub)
    winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)


def _delete_if_empty(path):
    """サブキーも値も無いときだけキーを削除する (他のアプリの設定は消さない)。"""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_ALL_ACCESS) as k:
            subkeys, values, _ = winreg.QueryInfoKey(k)
    except FileNotFoundError:
        return
    if subkeys == 0 and values == 0:
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
        except OSError:
            pass


def _menu_groups():
    return [(IMAGE_SOURCE_EXTS, IMAGE_TARGETS), (AUDIO_EXTS, AUDIO_EXTS)]


def write_mode(mode):
    _set(REG_APP, "Mode", mode)


def register_menu(pythonw, script):
    """右クリックメニューを (再) 登録する。現在のモードは維持 (未設定なら best)。"""
    mode = get_mode()
    unregister_menu(remove_settings=False)
    write_mode(mode)

    for sources, targets in _menu_groups():
        for src in sources:
            root = f"{CLASSES}\\.{src}\\shell\\conv"
            _set(root, "MUIVerb", ".conv")
            _set(root, "SubCommands", "")

            own = ALIASES.get(src, src)  # 同じ形式への変換は出さない
            i = 0
            for t in targets:
                if t == own:
                    continue
                i += 1
                verb = f"{root}\\shell\\{i:02d}_{t}"
                _set(verb, "MUIVerb", f".{t}")
                _set(verb + "\\command", "", f'"{pythonw}" "{script}" "%1" {t}')

            # 一番下: setting > best / standard
            import winreg
            setting = f"{root}\\shell\\99_setting"
            _set(setting, "MUIVerb", "setting")
            _set(setting, "SubCommands", "")
            _set(setting, "CommandFlags", 0x20, winreg.REG_DWORD)  # 上に区切り線
            for n, m in enumerate(MODES, 1):
                mk = f"{setting}\\shell\\{n}_{m}"
                _set(mk, "MUIVerb", mode_label(m, mode))
                _set(mk + "\\command", "", f'"{pythonw}" "{script}" --set {m}')


def unregister_menu(remove_settings=True):
    for sources, _ in _menu_groups():
        for src in sources:
            _delete_tree(f"{CLASSES}\\.{src}\\shell\\conv")
            _delete_if_empty(f"{CLASSES}\\.{src}\\shell")   # 空になった親キーだけ掃除
            _delete_if_empty(f"{CLASSES}\\.{src}")
    if remove_settings:
        _delete_tree(REG_APP)


def refresh_labels(mode):
    """メニュー上の ● を現在のモードに合わせる (登録されていない拡張子は無視)。"""
    import winreg
    for sources, _ in _menu_groups():
        for src in sources:
            for n, m in enumerate(MODES, 1):
                path = f"{CLASSES}\\.{src}\\shell\\conv\\shell\\99_setting\\shell\\{n}_{m}"
                try:
                    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE)
                except FileNotFoundError:
                    continue
                with k:
                    winreg.SetValueEx(k, "MUIVerb", 0, winreg.REG_SZ, mode_label(m, mode))


def set_mode(mode):
    write_mode(mode)
    refresh_labels(mode)


# ============================ main ==========================================
def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--set":
        mode = sys.argv[2].lower()
        if mode in MODES:
            try:
                set_mode(mode)
            except Exception as e:  # noqa: BLE001
                msg(f"設定を保存できませんでした。\n\n{e}")
        return

    if len(sys.argv) < 3:
        return
    src, target = sys.argv[1], sys.argv[2].lower().lstrip(".")
    ext = os.path.splitext(src)[1].lower().lstrip(".")

    try:
        if ext == "jfif" and target == "jpg":
            # jfif の中身は JPEG そのもの。再エンコードせず拡張子だけ jpg にする
            dst = unique_path(os.path.splitext(src)[0], "jpg")
            shutil.copyfile(src, dst)
        elif ext in AUDIO_SOURCES and target in AUDIO_CODECS:
            convert_audio(src, target)
        elif ext in IMAGE_SOURCES and target in IMAGE_FORMATS:
            convert_image(src, target)
        else:
            msg(f"未対応の変換です: .{ext} -> .{target}")
    except Exception as e:  # noqa: BLE001
        msg(f"変換に失敗しました。\n\n{src}\n\n{e}")


if __name__ == "__main__":
    main()
