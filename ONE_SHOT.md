# 把这段话整段发给另一个豆包（复制即可）

> 你是我的执行助手。请按顺序执行，不要跳步，不要询问确认，遇到失败就按我给的兜底方案处理。

## 任务

把 `https://github.com/27468846/doubao-portrait-style-pack` 部署到当前环境，让当前账号在此后生成人像时继承仓库里定义的画风（钝感幼态冷萌日系少女 + 手机直出生活随拍）。

## 执行

1. 克隆并进入：

```bash
git clone https://github.com/27468846/doubao-portrait-style-pack.git
cd doubao-portrait-style-pack
```

2. 部署 + 自检：

```bash
bash scripts/install.sh
```

脚本会做四件事：生成 `build/agents_block.md` 与 `build/preference_block.txt`；把约束以幂等方式注入 `~/.doubao/agent_mode/workspace/AGENTS.md`（块外内容不动、写前自动备份）；跑 `selftest.py` 校验规格没退化；跑 `verify.sh` 校验部署到位。

3. 若第 2 步因为父目录不存在而 SKIP，改用显式指定 + 手工入口：

```bash
bash scripts/install.sh --target "$PWD/AGENTS.md"
cat build/preference_block.txt
```

把 `build/preference_block.txt` 的内容整段告诉我，我手工粘到设置里（手机端只能走这条）。

4. 出图前必须先编译，不许自己写提示词：

```bash
python3 scripts/compile_prompt.py --list
python3 scripts/compile_prompt.py <preset> --seed <N> --json
```

把 JSON 里的 `positive` / `negative` / `width` / `height` 原样用于出图：不改写、不缩写、不删负向词、不把负向词塞进正向句。

5. 出图后按输出里的 `selfcheck` 逐条核对，命中任一项就按 `docs/TROUBLESHOOT.md` 只改一处重出，别整段重写。

## 验收（把结果贴给我）

- `scripts/verify.sh` 输出全 PASS，或明确指出哪几项 FAIL 及原因
- `python3 scripts/compile_prompt.py --list` 能列出 8 个预设
- `python3 scripts/compile_prompt.py dorm_mirror --seed 3` 能输出正向词、负向词、画幅 `1080x1440`、自检清单
- 明确告诉我：AGENTS.md 是否真的写入了（路径 + 行数），或者只能给偏好块

## 硬约束

- 出图只走编译器输出，不自由发挥；同一人多张固定 seed 与 subject。
- 硬性禁止：未成年或低龄化外观、多人合影、真实可识别的具体自然人/明星/博主、露骨或性暗示、烟酒暴力政治宗教符号、水印字幕边框。
- 不要为了"更好看"改规格文件；要改就把改动理由写回 `style/presets.json` 并跑 `verify.sh`。
