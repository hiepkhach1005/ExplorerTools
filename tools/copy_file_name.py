"""Copy the name of the selected file(s) to the clipboard. Used from the Explorer context menu.

Usage: pythonw copy_file_name.py <file>

When several files are selected, Explorer starts one process per file. The
processes gather the names in a temp file and the last one copies every name,
one per line.
"""
import os
import sys
import tempfile
import time
import ctypes
from ctypes import wintypes
from pathlib import Path

BATCH_FILE = Path(tempfile.gettempdir()) / "explorertools_copyname.txt"
LOCK_FILE = BATCH_FILE.with_suffix(".lock")
WINDOW = 0.6  # seconds: processes started within this window form one batch


def set_clipboard(text: str) -> None:
    k32, u32 = ctypes.windll.kernel32, ctypes.windll.user32
    k32.GlobalAlloc.restype = wintypes.HGLOBAL
    k32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    k32.GlobalLock.restype = wintypes.LPVOID
    k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    k32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    u32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]

    data = text.encode("utf-16-le") + b"\0\0"
    for _ in range(20):
        if u32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        return
    try:
        u32.EmptyClipboard()
        h = k32.GlobalAlloc(0x0002, len(data))  # GMEM_MOVEABLE
        ctypes.memmove(k32.GlobalLock(h), data, len(data))
        k32.GlobalUnlock(h)
        u32.SetClipboardData(13, h)  # CF_UNICODETEXT
    finally:
        u32.CloseClipboard()


def locked(fn):
    while True:
        try:
            fd = os.open(LOCK_FILE, os.O_CREAT | os.O_EXCL)
            break
        except FileExistsError:
            if time.time() - LOCK_FILE.stat().st_mtime > 5:
                LOCK_FILE.unlink(missing_ok=True)
            time.sleep(0.01)
    try:
        return fn()
    finally:
        os.close(fd)
        LOCK_FILE.unlink(missing_ok=True)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    name = Path(sys.argv[1]).name

    def append():
        fresh = BATCH_FILE.exists() and time.time() - BATCH_FILE.stat().st_mtime < WINDOW
        with open(BATCH_FILE, "a" if fresh else "w", encoding="utf-8") as f:
            f.write(name + "\n")

    locked(append)
    time.sleep(WINDOW)

    def flush():
        # Only the last process of the batch (nothing written after it) copies.
        if not BATCH_FILE.exists() or time.time() - BATCH_FILE.stat().st_mtime < WINDOW:
            return
        names = BATCH_FILE.read_text(encoding="utf-8").splitlines()
        BATCH_FILE.unlink(missing_ok=True)
        set_clipboard("\r\n".join(names))

    locked(flush)
    return 0


if __name__ == "__main__":
    sys.exit(main())
