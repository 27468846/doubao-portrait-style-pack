#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对目标文件做标记块手术：幂等写入 / 替换 / 移除 PORTRAIT-STYLE-PACK 块。

标记块之外的内容一个字节都不动；写入用临时文件 + rename，避免半截文件。
"""

import argparse
import pathlib
import re
import sys

BEGIN_RE = re.compile(r"<!-- PORTRAIT-STYLE-PACK:BEGIN[^>]*?-->")
END_RE = re.compile(r"<!-- PORTRAIT-STYLE-PACK:END\s*-->")
BLOCK_RE = re.compile(
    r"<!-- PORTRAIT-STYLE-PACK:BEGIN[^>]*?-->.*?<!-- PORTRAIT-STYLE-PACK:END\s*-->",
    re.DOTALL,
)


def strip_block(text):
    return BLOCK_RE.sub("", text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--block-file")
    ap.add_argument("--remove", action="store_true")
    args = ap.parse_args()

    path = pathlib.Path(args.file).expanduser()
    existed = path.exists()
    text = path.read_text(encoding="utf-8") if existed else ""
    had_block = bool(BLOCK_RE.search(text))

    base = strip_block(text).rstrip() + "\n" if text else ""

    if args.remove:
        if not had_block:
            print(f"SKIP     {path} 无标记块")
            return 0
        new_text = base
        action = "removed"
    else:
        if not args.block_file:
            raise SystemExit("未指定 --block-file")
        block = pathlib.Path(args.block_file).read_text(encoding="utf-8").strip()
        if not BEGIN_RE.search(block) or not END_RE.search(block):
            raise SystemExit("块文件缺少 BEGIN/END 标记，拒绝写入")
        new_text = (base + "\n" + block + "\n") if base else block + "\n"
        action = "replaced" if had_block else "inserted"

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(new_text, encoding="utf-8")
    tmp.replace(path)
    print(f"{action:<9}{path}  ({'新建' if not existed else '已存在'}, {len(new_text)} 字符)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
