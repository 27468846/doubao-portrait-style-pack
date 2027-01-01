#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 spec.json 生成两段可部署文本，保证"部署出去的约束"和"编译器用的规格"永远同源。

  --kind agents     给其他 Agent 读的执行块（注入 AGENTS.md）
  --kind preference 给手机端"个性化 → 工作任务偏好指令"直接粘贴的偏好块
"""

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "style" / "spec.json").read_text(encoding="utf-8"))
PRESETS = {k: v for k, v in json.loads((ROOT / "style" / "presets.json").read_text(encoding="utf-8")).items()
           if isinstance(v, dict)}

BEGIN = "<!-- PORTRAIT-STYLE-PACK:BEGIN v{ver} -->"
END = "<!-- PORTRAIT-STYLE-PACK:END -->"


def agents_block(pack_dir):
    ver = SPEC["version"]
    faces = SPEC["defaults"]["face"]
    outfits = SPEC["outfit_lines"]
    neg = "，".join(SPEC["negative"])
    presets = "、".join(f"`{n}`" for n in PRESETS)
    checks = "\n".join(f"   - {c}" for c in SPEC["selfcheck"])
    forbid = "；".join(SPEC["forbidden"])
    return f"""{BEGIN.format(ver=ver)}
## 人像出图强制流程（风格包 v{ver}）

包路径：`{pack_dir}`

凡是要生成年轻女生 / 少女写实人像、自拍、穿搭照、校服照、JK、软妹、宿舍、梦核柔焦等图片，一律按下面流程执行，不得凭印象自由发挥、不得自造提示词：

1. 选预设：`python3 {pack_dir}/scripts/compile_prompt.py --list`。用户没指定方向时默认 `baseline_coolmoe`；宿舍对镜自拍用 `dorm_mirror`；软妹棚内推荐 `softgirl_bedroom`；深圳校服用 `dorm_mirror` 或 `shenzhen_school_full`。
2. 编译：`python3 {pack_dir}/scripts/compile_prompt.py <preset> --seed <N> --json`。把输出里的 `positive` / `negative` / `width` / `height` 原样使用：不改写、不缩写、不删负向词、不把负向词写进正向句。
3. 出图后按 `selfcheck` 逐条核对，命中任一项即按 `{pack_dir}/docs/TROUBLESHOOT.md` 定点返工；禁止以"看起来还行"放行。
4. 同一人多张：固定 `--seed` 与 `--set subject=...`（写明同一人外观锚点），只换 pose / scene，保证脸是同一张。
5. 交付时报告 preset 名、seed、画幅，便于他人逐字复现。

固定长相锚点（所有预设共用，不得删减）：
{faces}

穿搭四线（按预设引用，不得混搭）：
- JK：{outfits['jk']}
- 韩系甜妹：{outfits['korean_sweet']}
- 软妹洋装：{outfits['softgirl_dress']}
- 深圳校服：{outfits['shenzhen_school']}

负向词（每次全量带入）：
{neg}

出图自检：
{checks}

硬性禁止：{forbid}

可用预设：{presets}。
规格源头为 `{pack_dir}/style/spec.json`，改风格只改它，不要改这里（本块由脚本生成）。
{END}"""


def preference_block():
    ver = SPEC["version"]
    d = SPEC["defaults"]
    outfits = SPEC["outfit_lines"]
    neg = "，".join(SPEC["negative"])
    checks = "；".join(SPEC["selfcheck"][:6])
    return f"""【人像出图风格契约 v{ver}｜冷萌日系短发少女基线】
1. 默认基线（不指定方向时一律用）：{d['subject']}；{d['face']}。
2. 发型：黑色日系短碎发、狼尾层次、轻薄碎刘海、脸侧发丝自然凌乱；软妹线可长直发或低双马尾。
3. 穿搭四线（不混搭）：
 - JK：{outfits['jk']}
 - 韩系甜妹：{outfits['korean_sweet']}
 - 软妹洋装：{outfits['softgirl_dress']}
 - 深圳校服：{outfits['shenzhen_school']}
4. 姿态：{d['pose'][0]}；抓拍感，身体扭转、重心落一条腿、视线可不看镜头，不立正、不标准微笑正对镜头。
5. 场景：室内素色灰墙 / 真实学生宿舍（物品自然堆放略乱）/ 卧室床铺玩偶 / 夜拍街景。不做样板间式整洁。
6. 光线画质：{d['lighting'][0]}；{d['quality']}；{d['camera']}。
7. 负向词每次全量带入：{neg}。
8. 出图后自检，命中任一项即重做：{checks}。
9. 硬性禁止：{'；'.join(SPEC['forbidden'])}。
10. 可复现：报告预设名 + seed，同一 seed 出的提示词逐字相同。"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["agents", "preference"], default="agents")
    ap.add_argument("--pack-dir", default=str(ROOT))
    args = ap.parse_args()
    if args.kind == "agents":
        print(agents_block(args.pack_dir.rstrip("/")))
    else:
        print(preference_block())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
