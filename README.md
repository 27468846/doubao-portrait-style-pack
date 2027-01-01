# doubao-portrait-style-pack

把一套已经调好的人像画风（**钝感幼态冷萌日系少女 + 手机直出生活随拍**）打包成**机器可读规格 + 确定性提示词编译器 + 一键部署脚本**，让任意账号的任意豆包 clone 下来就能继承，不依赖原账号的记忆和偏好设置。

## 给"另一个豆包"的一句话部署指令

把 `ONE_SHOT.md` 里那段话整段发给它即可。核心就三条命令：

```bash
git clone https://github.com/27468846/doubao-portrait-style-pack.git
cd doubao-portrait-style-pack
bash scripts/install.sh          # 注入 AGENTS.md + 生成偏好块 + 跑自检
```

验收标准：`scripts/verify.sh` 全 PASS，且 `python3 scripts/compile_prompt.py dorm_mirror --seed 3` 能吐出完整正向/负向/画幅/自检清单。

## 为什么不是"一段提示词"

一段提示词只能继承措辞，继承不了**判据**。本仓库把画风拆成五层，任一层缺失都会掉细节：

| 层 | 文件 | 作用 |
| --- | --- | --- |
| 规格 | `style/spec.json` | 长相锚点、四线穿搭、光线画质、35 条负向词、自检清单、硬性禁止 |
| 配方 | `style/presets.json` | 8 个已验收预设，含各自易错点 |
| 编译 | `scripts/compile_prompt.py` | 同 preset + 同 seed ⇒ 输出逐字相同，跨账号可复现 |
| 部署 | `scripts/install.sh` / `inject.py` | 幂等写入 AGENTS.md，标记块外不动，自动备份 |
| 校准 | `docs/TROUBLESHOOT.md` | 症状 → 只改一处的定点修正表 |

## 三条部署路径（建议叠加）

1. **仓库 + AGENTS.md（自动）**：`bash scripts/install.sh`。写入 `~/.doubao/agent_mode/workspace/AGENTS.md` 等位置，Agent 下次读到就会强制走"先编译、再出图、出图后自检"。
2. **偏好块（手动，手机端可用）**：脚本生成 `build/preference_block.txt`，整段粘到 `设置 → 工作模式设置 → 个性化 → 工作任务偏好指令`。换账号最省事的一条。
3. **参考图（一致性最高）**：`bash scripts/fetch_refs.sh` 下载已验收基准图，出图时"参考图 + 编译出的正向词"一起用。

## 5 分钟验证

```bash
python3 scripts/compile_prompt.py --list                # 看 8 个预设
python3 scripts/compile_prompt.py dorm_mirror --seed 3  # 出完整提示词
python3 scripts/selftest.py                             # 规格是否退化
bash    scripts/verify.sh                               # 部署是否到位
```

`selftest.py` 会检查每条预设的正向词是否仍带齐 `钝感 / 真实纹理 / 受光方向一致`、负向词是否仍含 `手部畸形 / 抠图合成感 / 立正站姿`，缺一个就 FAIL —— 这是防"越改越不像"的护栏。

## 预设一览

| preset | 场景 | 画幅 |
| --- | --- | --- |
| `dorm_mirror` | 宿舍近景对镜自拍（深圳校服近景版，当前最稳） | 3:4 |
| `shenzhen_school_full` | 深圳校服 半身/全身（高风险，需核对配色） | 4:5 |
| `softgirl_bedroom` | 日系软妹洋装 卧室（优先推荐线） | 4:5 |
| `baseline_coolmoe` | 冷萌日系短发基线（未指定方向时的默认） | 3:4 |
| `jk_campus` | JK 学院 走廊 | 4:5 |
| `korean_sweet_street` | 韩系甜妹 街边午后 | 4:5 |
| `night_street_film` | 夜拍街景 日系胶片 | 9:16 |
| `closeup_soft_focus` | 灰沙发 柔焦梦核特写 | 4:5 |

## 常用操作

```bash
# 只换发型，其他不动
python3 scripts/compile_prompt.py baseline_coolmoe --set hair="黑色长发，低位双马尾，薄刘海"

# 同一人多张：固定 seed 与 subject，只换场景
python3 scripts/compile_prompt.py softgirl_bedroom --seed 11 --set scene="卧室靠窗，午后阳光"

# 给程序用
python3 scripts/compile_prompt.py jk_campus --seed 2 --json

# 卸载
bash scripts/install.sh --uninstall
```

## 文档

- `docs/STYLE_SPEC.md` —— 每一维为什么这么写、错在哪
- `docs/TROUBLESHOOT.md` —— 症状 → 定点修正
- `docs/BOUNDARIES.md` —— 能继承什么、不能继承什么、换账号第一轮怎么校准
- `AGENTS.md` —— 本仓库内工作的执行约定

## License

MIT
