#!/usr/bin/env bash
# 下载 refs/refs.txt 里的基准图到 refs/images/，用于给新账号做参考图。
set -euo pipefail
PACK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$PACK_DIR/refs/images"
mkdir -p "$OUT"
n=0
while IFS=$'\t' read -r name url desc; do
  case "$name" in \#*|"") continue ;; esac
  ext="${url##*.}"; ext="${ext%%\?*}"
  [[ "$ext" =~ ^(jpg|jpeg|png|webp)$ ]] || ext="jpg"
  if curl -fsSL --max-time 30 "$url" -o "$OUT/$name.$ext"; then
    echo "OK    $OUT/$name.$ext   ($desc)"
    n=$((n+1))
  else
    echo "FAIL  $name  $url" >&2
  fi
done < "$PACK_DIR/refs/refs.txt"
echo "共下载 $n 张，目录：$OUT"
