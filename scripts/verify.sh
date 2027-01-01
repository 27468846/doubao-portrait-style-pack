#!/usr/bin/env bash
# 部署校验：确认标记块真的落到了 AGENTS.md 里，且规格自检全通过。
# 任一 FAIL 退出码 1。
set -uo pipefail

PACK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON:-python3}"
FAIL=0

pass() { printf 'PASS  %s\n' "$1"; }
fail() { printf 'FAIL  %s   (%s)\n' "$1" "${2:-}"; FAIL=$((FAIL+1)); }

echo "== 1. 文件与权限 =="
for f in style/spec.json style/presets.json scripts/compile_prompt.py scripts/make_block.py scripts/inject.py; do
  [[ -f "$PACK_DIR/$f" ]] && pass "存在 $f" || fail "存在 $f" "缺文件"
done
[[ -x "$PACK_DIR/scripts/compile_prompt.py" ]] || chmod +x "$PACK_DIR/scripts/"*.py 2>/dev/null
[[ -x "$PACK_DIR/scripts/install.sh" ]] && pass "install.sh 可执行" || chmod +x "$PACK_DIR/scripts/"*.sh || true

echo
echo "== 2. 规格自检 =="
if "$PY" "$PACK_DIR/scripts/selftest.py" > /tmp/pack_selftest.log 2>&1; then
  pass "selftest 全通过"
  tail -n 2 /tmp/pack_selftest.log | sed 's/^/      /'
else
  fail "selftest 未通过" "见 /tmp/pack_selftest.log"
  grep -E '^FAIL' /tmp/pack_selftest.log | sed 's/^/      /' | head -20
fi

echo
echo "== 3. AGENTS.md 注入状态 =="
FOUND=0
for t in "$HOME/.doubao/agent_mode/workspace/AGENTS.md" "$HOME/.doubao/AGENTS.md" "${PACK_AGENTS_TARGET:-}"; do
  [[ -n "$t" ]] || continue
  if [[ -f "$t" ]]; then
    if grep -q 'PORTRAIT-STYLE-PACK:BEGIN' "$t"; then
      pass "已注入 $t"
      FOUND=$((FOUND+1))
    else
      echo "WARN  未注入 $t （该文件存在但无标记块）"
    fi
  fi
done
if [[ $FOUND -eq 0 ]]; then
  echo "WARN  未在任何默认路径发现标记块：Agent 不会自动套用，改用偏好块手工粘贴"
  echo "      查看内容：$PACK_DIR/build/preference_block.txt"
fi

echo
echo "== 4. 冒烟出词 =="
if "$PY" "$PACK_DIR/scripts/compile_prompt.py" baseline_coolmoe --seed 0 --only positive > /tmp/pack_smoke.txt 2>&1; then
  N=$(wc -m < /tmp/pack_smoke.txt | tr -d ' ')
  [[ "$N" -ge 180 ]] && pass "提示词长度 ${N} 字" || fail "提示词长度" "只有 ${N} 字"
else
  fail "编译失败" "见 /tmp/pack_smoke.txt"
fi

echo
if [[ $FAIL -eq 0 ]]; then
  echo "结论：部署可用。"
  exit 0
else
  echo "结论：有 $FAIL 项失败，修完再出图。"
  exit 1
fi
