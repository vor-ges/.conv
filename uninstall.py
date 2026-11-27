"""
.conv アンインストーラー
  ダブルクリック、または  py uninstall.py  で実行します。
  右クリックメニューと品質設定 (レジストリ) を削除します。
  インストールした Python パッケージは残ります。
"""
import os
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
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import conv

    conv.unregister_menu()
    print("右クリックメニューと設定を削除しました。")
    print("不要なら次のコマンドで Python パッケージも削除できます:")
    print("  pip uninstall pillow pymupdf imageio-ffmpeg")
    return 0


if __name__ == "__main__":
    code = 1
    try:
        code = main()
    except Exception as e:  # noqa: BLE001
        print(f"\nエラー: {e}")
    pause()
    sys.exit(code)
