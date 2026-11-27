"""
.conv インストーラー
  ダブルクリック、または  py install.py  で実行します。
  管理者権限は不要です (レジストリは HKCU のみ使用)。

  右クリック -> .conv -> 変換先拡張子
                       -> setting -> best / standard
"""
import os
import shutil
import subprocess
import sys


def pause():
    try:
        if sys.stdin and sys.stdin.isatty():
            input("\nEnter キーで閉じます...")
    except EOFError:
        pass


def main():
    if os.name != "nt":
        print("このツールは Windows 専用です。")
        return 1

    here = os.path.dirname(os.path.abspath(__file__))
    script = os.path.join(here, "conv.py")
    if not os.path.exists(script):
        print("conv.py が見つかりません。install.py と同じフォルダに置いてください。")
        return 1

    # この install.py を実行している Python をそのまま使う (検出処理は不要)
    py = sys.executable
    pyw = os.path.join(os.path.dirname(py), "pythonw.exe")
    if not os.path.exists(pyw):
        print(f"pythonw.exe が見つかりません: {pyw}")
        print("https://www.python.org/ の通常版の Python で実行してください。")
        return 1
    if "WindowsApps" in py:
        print("注意: Microsoft Store 版の Python は、右クリックメニューからの起動が不安定な場合があります。")
        print("      python.org の通常版の利用をおすすめします。\n")
    print(f"使用する Python: {py}\n")

    pkgs = ["pillow", "pymupdf"]  # 画像 / SVG
    if not shutil.which("ffmpeg"):
        pkgs.append("imageio-ffmpeg")  # 音声 (ffmpeg が PATH に無い場合のみ)
    print("パッケージをインストールします:", ", ".join(pkgs))
    try:
        subprocess.check_call([py, "-m", "pip", "install", "--upgrade", *pkgs])
    except subprocess.CalledProcessError:
        print("\nパッケージのインストールに失敗しました。ネットワーク接続を確認してください。")
        return 1

    sys.path.insert(0, here)
    import conv

    conv.register_menu(pyw, script)
    print("\nインストール完了。")
    print("  ファイルを右クリック -> .conv -> 変換先")
    print("  品質の切り替え        -> .conv の一番下 -> setting -> best / standard")
    print("\n※ Windows 11 では「その他のオプションを確認」(Shift+F10) の中に表示されます。")
    print("※ このフォルダを移動した場合は install.py を再実行してください。")
    return 0


if __name__ == "__main__":
    code = 1
    try:
        code = main()
    except Exception as e:  # noqa: BLE001
        print(f"\nエラー: {e}")
    pause()
    sys.exit(code)
