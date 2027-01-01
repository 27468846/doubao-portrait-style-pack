# 本仓库工作约定（给在本仓库内动手的 Agent）

- 风格源头是 `style/spec.json` 与 `style/presets.json`。`build/` 下的文件和注入到其它 AGENTS.md 的块都由 `scripts/make_block.py` 生成，**手改会被覆盖**。
- 改画风：先改 JSON，再跑 `bash scripts/verify.sh`，全 PASS 才算改完。
- 出图流程：`compile_prompt.py <preset> --seed <N>` → 原样使用输出的正向/负向/像素 → 出图 → 按 `selfcheck` 核 → 命中即按 `docs/TROUBLESHOOT.md` 只改一处重出。
- 不新增第三方依赖：所有脚本只用 Python 3 标准库与 bash。
- 新增验收图：preset 名、seed、画幅、图片 URL 追加进 `refs/refs.txt`。
- 提交信息用中文动宾短语，一次提交一件事。
