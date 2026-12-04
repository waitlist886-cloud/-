#!/usr/bin/env bash
# 12-05 叶子画面交 Gemini：bash leafart_run.sh [并几路=4] [份…]（份不写就跑 叶子画面/活/ 下全部）
cd "$(dirname "$0")"
N="${1:-4}"; shift || true
D="叶子画面"; mkdir -p "$D/日志"
JOBS=("$@"); [ ${#JOBS[@]} -eq 0 ] && JOBS=($(ls $D/活/*.md | xargs -n1 basename | sed 's/\.md$//'))
run() {
  local j="$1"
  timeout 3600 agy --model gemini-4-carbon-high --mode accept-edits --print-timeout 55m -p "先读 $D/派活说明.md ，再读 $D/活/$j.md ，照说明给里头每一片叶子写一句英文画面，一处出生地写一个文件 $D/<出生地编号>.json 。只写这些 JSON，不要跑终端命令，不要改别的文件。" > "$D/日志/$j.log" 2>&1
  echo "完 $j"
}
i=0
for j in "${JOBS[@]}"; do
  run "$j" &
  i=$((i+1)); if [ $((i % N)) -eq 0 ]; then wait; fi
done
wait
python -I -X utf8 leafart.py check | tail -3
