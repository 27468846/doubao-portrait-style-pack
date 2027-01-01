#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 style/spec.json + style/presets.json 编译成可直接投喂的完整提示词。

设计要点
- 只用标准库，不依赖任何第三方包，克隆下来就能跑。
- 正向提示词按 spec.order 的固定顺序拼接，字段内容确定，不随机措辞。
- 数组型字段按 (preset, seed) 确定性取样：同样的 preset + seed，在任何账号、任何机器上输出逐字相同 —— 这是跨账号继承风格的关键。
- 输出包含正向、负向、画幅像素、出图后自检清单、本预设已知易错点。

用法
  python3 scripts/compile_prompt.py --list
  python3 scripts/compile_prompt.py dorm_mirror
  python3 scripts/compile_prompt.py baseline_coolmoe --seed 7 --json
  python3 scripts/compile_prompt.py softgirl_bedroom --set hair="黑色长发，低双马尾" --ratio 3:4
  python3 scripts/compile_prompt.py dorm_mirror --only positive
  python3 scripts/compile_prompt.py dorm_mirror --out out/
"""

import argparse
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "style" / "spec.json"
PRESETS_PATH = ROOT / "style" / "presets.json"

INLINE_KEYS = {"subject", "face", "hair", "outfit", "pose", "scene", "lighting", "quality", "camera", "composition"}


def load():
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    presets = json.loads(PRESETS_PATH.read_text(encoding="utf-8"))
    presets = {k: v for k, v in presets.items() if isinstance(v, dict)}
    return spec, presets


def pick(value, rng):
    """数组按 seed 确定性取一个；字符串原样返回。"""
    if isinstance(value, list):
        if not value:
            return ""
        return value[rng.randrange(len(value))]
    return value


def resolve(key, preset, spec, rng, overrides):
    if key in overrides:
        return overrides[key]
    if key in preset and preset[key] not in (None, "", [], {}):
        return pick(preset[key], rng)
    return pick(spec["defaults"].get(key, ""), rng)


def outfit_of(preset, spec, overrides, rng):
    if "outfit" in overrides:
        return overrides["outfit"]
    if preset.get("outfit"):
        return pick(preset["outfit"], rng)
    ref = preset.get("outfit_ref")
    if ref:
        line = spec["outfit_lines"].get(ref)
        if line is None:
            raise SystemExit(f"outfit_ref '{ref}' 不在 spec.outfit_lines 中")
        return line
    return pick(spec["defaults"]["outfit"], rng)


def compile_prompt(preset_name, seed=0, overrides=None, ratio=None):
    spec, presets = load()
    if preset_name not in presets:
        raise SystemExit(f"未知预设: {preset_name}；用 --list 查看全部")
    preset = presets[preset_name]
    overrides = dict(overrides or {})
    rng = random.Random(f"{preset_name}:{seed}")

    parts = {}
    for key in spec["order"]:
        if key == "outfit":
            parts[key] = outfit_of(preset, spec, overrides, rng)
        else:
            parts[key] = resolve(key, preset, spec, rng, overrides)

    extra = (preset.get("face_extra") or "").strip()
    if extra:
        parts["face"] = (parts.get("face") or "") + "，" + extra

    blocks = []
    for key in spec["order"]:
        text = (parts.get(key) or "").strip().strip("。")
        if text:
            blocks.append(text)

    positive = "。".join(blocks) + "。"
    negative = "，".join(spec["negative"])

    ratio = ratio or preset.get("ratio") or "3:4"
    if ratio not in spec["ratios"]:
        raise SystemExit(f"未知画幅: {ratio}；可选 {list(spec['ratios'])}")
    width, height = spec["ratios"][ratio]

    return {
        "preset": preset_name,
        "label": preset.get("label", preset_name),
        "seed": seed,
        "ratio": ratio,
        "width": width,
        "height": height,
        "positive": positive,
        "negative": negative,
        "selfcheck": spec["selfcheck"],
        "risks": preset.get("risks", []),
        "forbidden": spec["forbidden"],
        "spec_version": spec["version"],
    }


def render(pkg):
    lines = []
    lines.append(f"预设：{pkg['preset']}（{pkg['label']}）   seed={pkg['seed']}   规格版本 {pkg['spec_version']}")
    lines.append("")
    lines.append("════ 正向提示词 ════")
    lines.append(pkg["positive"])
    lines.append("")
    lines.append("──── 负向提示词 ────")
    lines.append(pkg["negative"])
    lines.append("")
    lines.append("──── 画幅 ────")
    lines.append(f"{pkg['width']}x{pkg['height']}（{pkg['ratio']}）")
    lines.append("")
    lines.append("──── 出图后自检（命中任一项即重做，不要将就）────")
    for i, item in enumerate(pkg["selfcheck"], 1):
        lines.append(f"{i}. {item}")
    if pkg["risks"]:
        lines.append("")
        lines.append("──── 本预设易错点 ────")
        for item in pkg["risks"]:
            lines.append(f"- {item}")
    lines.append("")
    lines.append("──── 硬性禁止 ────")
    lines.append("，".join(pkg["forbidden"]))
    return "\n".join(lines)


def parse_overrides(pairs):
    out = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise SystemExit(f"--set 需要 key=value 形式，收到: {pair}")
        k, v = pair.split("=", 1)
        k = k.strip()
        if k not in INLINE_KEYS:
            raise SystemExit(f"--set 不支持的字段: {k}；可选 {sorted(INLINE_KEYS)}")
        out[k] = v.strip()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="编译人像风格提示词")
    ap.add_argument("preset", nargs="?", help="预设名，见 --list")
    ap.add_argument("--list", action="store_true", help="列出全部预设")
    ap.add_argument("--seed", type=int, default=0, help="确定性取样种子，同 preset+seed 输出逐字相同")
    ap.add_argument("--set", action="append", metavar="KEY=VALUE", help="覆盖字段，可重复")
    ap.add_argument("--ratio", help="覆盖画幅，如 3:4")
    ap.add_argument("--json", action="store_true", help="输出 JSON，便于机器调用")
    ap.add_argument("--only", choices=["positive", "negative"], help="只输出其中一段")
    ap.add_argument("--out", help="把正向/负向/元数据写入该目录")
    args = ap.parse_args(argv)

    spec, presets = load()
    if args.list or not args.preset:
        print("可用预设：")
        for name, p in presets.items():
            print(f"  {name:<22} {p.get('label','')}  [{p.get('ratio','3:4')}]")
        print("\n画幅可选：" + "、".join(spec["ratios"].keys()))
        return 0

    pkg = compile_prompt(args.preset, args.seed, parse_overrides(args.set), args.ratio)

    if args.only == "positive":
        print(pkg["positive"])
    elif args.only == "negative":
        print(pkg["negative"])
    elif args.json:
        print(json.dumps(pkg, ensure_ascii=False, indent=2))
    else:
        print(render(pkg))

    if args.out:
        d = pathlib.Path(args.out)
        d.mkdir(parents=True, exist_ok=True)
        stem = f"{pkg['preset']}_s{pkg['seed']}"
        (d / f"{stem}.positive.txt").write_text(pkg["positive"] + "\n", encoding="utf-8")
        (d / f"{stem}.negative.txt").write_text(pkg["negative"] + "\n", encoding="utf-8")
        (d / f"{stem}.json").write_text(json.dumps(pkg, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {d}/{stem}.*", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
