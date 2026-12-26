#!/usr/bin/env python3
"""Read-only estimate of top-level regular files in the current user's LocalAppData/Temp."""

import ctypes
import os
from pathlib import PureWindowsPath
import stat
import sys


def local_app_data():
    """Ask Windows for the current account's local folder, without creating one."""
    csidl_local_appdata = 0x001C
    path = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, csidl_local_appdata, None, 0, path) != 0:
        raise OSError("Windows 无法定位当前用户的本地应用数据目录")
    return PureWindowsPath(path.value)


def preview():
    folder = local_app_data() / "Temp"
    if folder.anchor.lower() != "c:\\" or ".." in folder.parts:
        raise OSError("用户临时目录不在本地 C 盘的绝对路径下")
    for part in [*reversed(folder.parents), folder]:
        info = os.lstat(part)
        if not stat.S_ISDIR(info.st_mode) or info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise OSError("路径含重解析点或非目录项")

    count = total = skipped = 0
    with os.scandir(folder) as entries:
        for entry in entries:
            try:
                info = entry.stat(follow_symlinks=False)
            except OSError:
                skipped += 1
                continue
            if not stat.S_ISREG(info.st_mode) or info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                skipped += 1
                continue
            count += 1
            total += info.st_size
    return count, total, skipped


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args:
        print("仅支持无参数只读预览。已移除 --execute，未扫描或删除文件。", file=sys.stderr)
        return 2
    if sys.platform != "win32":
        print("仅支持 Windows，未扫描文件。", file=sys.stderr)
        return 2
    try:
        count, total, skipped = preview()
    except OSError as exc:
        print(f"无法预览：{exc}。请查看 Windows 设置中的「系统 → 存储」。", file=sys.stderr)
        return 1
    print(f"只读预览：C 盘当前用户 LocalAppData\\Temp 顶层普通文件 {count} 个，"
          f"逻辑大小合计 {total:,} 字节，跳过 {skipped} 项（含子目录、链接和无法读取项）。")
    print("未删除文件。文件大小不代表可释放空间，请在「设置 → 系统 → 存储」中核对。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
