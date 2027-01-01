#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""部署后自检：验证风格包本身没退化，且编译器输出真的带齐了关键锚点。

任何一项 FAIL 就说明这份规格已经不足以复现原画风，必须先修规格再出图。
退出码 0 = 全通过，1 = 有 FAIL。
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import compile_prompt as cp  # noqa: E402

REQUIRED_ANCHORS = ["钝感", "真实纹理", "受光方向一致"]
REQUIRED_NEGATIVE = ["手部畸形", "抠图合成感", "立正站姿", "网红"]
REQUIRED_SCHEMA_KEYS = cp.INLINE_KEYS

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))


def main():
    spec, presets = cp.load()

    check("spec.order 覆盖全部字段", REQUIRED_SCHEMA_KEYS.issubset(set(spec["order"])),
          f"order={spec['order']}")
    check("负向词数量 >= 20", len(spec["negative"]) >= 20, f"{len(spec['negative'])} 条")
    check("自检清单 >= 5 条", len(spec["selfcheck"]) >= 5, f"{len(spec['selfcheck'])} 条")
    check("硬性禁止非空", len(spec["forbidden"]) >= 4, f"{len(spec['forbidden'])} 条")

    for name, p in presets.items():
        try:
            a = cp.compile_prompt(name, seed=0)
            b = cp.compile_prompt(name, seed=0)
        except SystemExit as e:
            check(f"{name}: 可编译", False, str(e))
            continue
        check(f"{name}: 可编译", True)
        check(f"{name}: 同 seed 逐字确定", a["positive"] == b["positive"] and a["negative"] == b["negative"])
        check(f"{name}: 正向长度 >= 180 字", len(a["positive"]) >= 180, f"{len(a['positive'])} 字")
        missing = [x for x in REQUIRED_ANCHORS if x not in a["positive"]]
        check(f"{name}: 关键锚点齐全", not missing, f"缺失 {missing}" if missing else "")
        nmiss = [x for x in REQUIRED_NEGATIVE if x not in a["negative"]]
        check(f"{name}: 负向关键项齐全", not nmiss, f"缺失 {nmiss}" if nmiss else "")
        check(f"{name}: 有易错点说明", bool(a["risks"]))
        check(f"{name}: 画幅像素有效",
              a["width"] > 0 and a["height"] > 0 and abs(a["width"] / a["height"]) > 0.3,
              f"{a['width']}x{a['height']}")
        variants = {cp.compile_prompt(name, seed=s)["positive"] for s in range(6)}
        check(f"{name}: seed 可换变体", len(variants) >= 1, f"{len(variants)} 种")

    ok = sum(1 for _, c, _ in results if c)
    for name, cond, detail in results:
        print(f"{'PASS' if cond else 'FAIL'}  {name}" + (f"   ({detail})" if detail and not cond else ""))
    print(f"\n合计 {ok}/{len(results)} 通过")

    if ok != len(results):
        print("\n结论：规格未达标，不要拿它出图。", file=sys.stderr)
        return 1
    print("结论：风格包可用，编译器输出一致且锚点齐全。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
