#!/usr/bin/env python3
"""Windows 管道 UTF-8 输出（）。

Windows 11 的管道/重定向默认按本地代码页（GBK）编码，`print()` 出的中文在宿主侧会乱码。
各 CLI 入口在 `if __name__ == "__main__":` 先调用 `ensure_utf8_stdio()`，统一把
stdout/stderr 的编码设为 UTF-8；不能 reconfigure 的流（如测试替换的 StringIO）静默跳过。
"""

from __future__ import annotations

import sys


def ensure_utf8_stdio() -> None:
    """Best-effort：把 stdout/stderr 输出编码设为 UTF-8（不改变内容与退出码）。"""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass


if __name__ == "__main__":
    ensure_utf8_stdio()
