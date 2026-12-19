# -*- coding: utf-8 -*-
"""Write a desktop .pyw with the actual project path."""
import ctypes
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    desktop_buffer = ctypes.create_unicode_buffer(260)
    result = ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, desktop_buffer)
    if result:
        raise OSError("无法确定桌面文件夹")
    desktop = Path(desktop_buffer.value)
    code = (
        "# -*- coding: utf-8 -*-\n"
        "import sys\n"
        f"sys.path.insert(0, {str(root)!r})\n"
        "from unit_convert.gui import main\n"
        "main()\n"
    )
    target = desktop / "单位换算.pyw"
    target.write_text(code, encoding="utf-8")
    previous = desktop / "convert.pyw"
    if previous.is_file() and previous.read_text(encoding="utf-8") == code:
        previous.unlink()
    print(f"已创建：{target}")


if __name__ == "__main__":
    main()
