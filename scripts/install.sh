#!/usr/bin/env bash
# 一键部署：把风格约束写进当前这台机器上 Agent 会读到的 AGENTS.md，并生成可粘贴的偏好块。
#
#   bash scripts/install.sh                  # 部署到默认候选路径
#   bash scripts/install.sh --dry-run        # 只看会改哪些文件
#   bash scripts/install.sh --target ~/x/AGENTS.md   # 指定文件（可重复）
#   bash scripts/install.sh --print-only     # 不写文件，只打印偏好块
#   bash scripts/install.sh --uninstall      # 移除标记块
#
# 幂等：重复执行只会替换标记块内部内容，块外内容不动；每次写入前自动备份。
set -euo pipefail

PACK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON:-python3}"
BUILD="$PACK_DIR/build"
DRY=0
PRINT_ONLY=0
UNINSTALL=0
NO_VERIFY=0
TARGETS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGETS+=("$2"); shift 2 ;;
    --dry-run) DRY=1; shift ;;
    --print-only) PRINT_ONLY=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    --no-verify) NO_VERIFY=1; shift ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

need_cmd() { command -v "$1" >/dev/null 2>&1 || { echo "缺少命令: $1" >&2; exit 1; }; }
need_cmd "$PY"

mkdir -p "$BUILD"

# 1) 由 spec.json 生成两段文本（唯一可信来源）
"$PY" "$PACK_DIR/scripts/make_block.py" --kind agents --pack-dir "$PACK_DIR" > "$BUILD/agents_block.md"
"$PY" "$PACK_DIR/scripts/make_block.py" --kind preference > "$BUILD/preference_block.txt"

echo "== 风格包 =="
echo "路径      : $PACK_DIR"
echo "预设数量  : $("$PY" -c "import json;d=json.load(open('$PACK_DIR/style/presets.json'));print(sum(1 for k,v in d.items() if isinstance(v,dict)))")"

if [[ $PRINT_ONLY -eq 1 ]]; then
  echo
  cat "$BUILD/preference_block.txt"
  exit 0
fi

# 2) 目标文件：显式指定优先，否则用默认候选
if [[ ${#TARGETS[@]} -eq 0 ]]; then
  TARGETS=(
    "$HOME/.doubao/agent_mode/workspace/AGENTS.md"
    "$HOME/.doubao/AGENTS.md"
  )
fi

echo
echo "== 注入 AGENTS.md =="
for t in "${TARGETS[@]}"; do
  t="${t/#\~/$HOME}"
  has_parent=1
  [[ -d "$(dirname "$t")" ]] || has_parent=0
  if [[ $DRY -eq 1 ]]; then
    echo "DRY       $t  (父目录存在=$has_parent)"
    continue
  fi
  # 父目录不存在就跳过，不替用户凭空造目录树
  if [[ $has_parent -eq 0 ]]; then
    echo "SKIP      $t  父目录不存在"
    continue
  fi
  if [[ -f "$t" ]]; then
    cp -p "$t" "$t.bak.$(date +%Y%m%d%H%M%S)"
  fi
  if [[ $UNINSTALL -eq 1 ]]; then
    "$PY" "$PACK_DIR/scripts/inject.py" --file "$t" --remove
  else
    "$PY" "$PACK_DIR/scripts/inject.py" --file "$t" --block-file "$BUILD/agents_block.md"
  fi
done

if [[ $UNINSTALL -eq 1 ]]; then
  echo; echo "已卸载标记块。"; exit 0
fi

# 让 verify.sh 也检查显式指定的目标
export PACK_AGENTS_TARGET="${PACK_AGENTS_TARGET:-${TARGETS[0]}}"

echo
echo "== 手机端/无法写文件时的人工入口 =="
echo "偏好块已生成：$BUILD/preference_block.txt"
echo "粘到：设置 → 工作模式设置 → 个性化 → 工作任务偏好指令 → 编辑"

# 3) 自检
if [[ $NO_VERIFY -eq 0 ]]; then
  echo
  bash "$PACK_DIR/scripts/verify.sh" || exit 1
fi

cat <<'EOF'

下一步（任意环境都能跑）：
  python3 scripts/compile_prompt.py --list
  python3 scripts/compile_prompt.py dorm_mirror --seed 3
EOF
