#!/usr/bin/env bash
# 千风原示范帖：一纪一份交 Gemini（agy），并着跑。用法：bash run.sh [纪…]。材料都在这一层（材料/），读上一层会被挡
D="$(cd "$(dirname "$0")" && pwd)"
cd "$D"
mkdir -p 日志
for e in ${@:-moon strife bronze pre now}; do
  [ -s "$e.md" ] && { echo "跳过 $e（写过了）"; continue; }
  ( timeout 2400 agy --model gemini-4-carbon-high --mode accept-edits --print-timeout 35m -p "先读 $D/派活说明.md ，再读 $D/材料/qf_lore.py 和 $D/材料/方向稿_第三版.md 。照说明做。你负责的纪的键是 $e，写一个文件 $D/$e.md 。只写这一个文件，不要跑终端命令。" > "日志/$e.log" 2>&1; echo "完 $e $(wc -c < $e.md 2>/dev/null)" ) &
done
wait
