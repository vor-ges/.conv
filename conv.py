"""
.conv - ファイル拡張子変換
  画像 : jpg / jpeg / png / webp / tiff / tif (変換元・先)
         jfif / svg (変換元のみ)
  音声 : ogg / wav / mp3 / m4a / aac
使い方: pythonw conv.py <入力ファイル> <変換先拡張子>
常駐しません。右クリックで呼ばれたときだけ起動し、変換後に終了します。
"""
import ctypes
import io
import os
import shutil
import subprocess
import sys

# ---- 画像 -----------------------------------------------------------------
# jfif は変換先に含めない (変換元としてのみ扱う)
IMAGE_FORMATS = {"jpg": "JPEG", "png": "PNG", "webp": "WEBP", "tiff": "TIFF"}
IMAGE_SOURCES = {"jpg", "jpeg", "png", "jfif", "webp", "tiff", "tif", "svg"}
SVG_SCALE = 2  # SVGをラスタライズする倍率 (1 = SVG記載のピクセルサイズ)

# ---- 品質設定 (settings.ini / quality.vbs で切り替え) -------------------------
def load_max_quality():
    """settings.ini の MaxQuality を読む (0 = 標準 / それ以外 = 最高品質)。
    ファイルが無い・項目が無い場合は最高品質。"""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.ini")
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip().lstrip("\ufeff")
                if not line or line[0] in ";#" or "=" not in line:
                    continue
                key, _, val = line.partition("=")
                if key.strip().lower() == "maxquality":
                    return val.strip() != "0"
    except OSError:
        pass
    return True


MAX_QUALITY = load_max_quality()

if MAX_QUALITY:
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

# ---- 音声 -----------------------------------------------------------------
AUDIO_SOURCES = set(AUDIO_CODECS)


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


# ============================ main ==========================================
def main():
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
