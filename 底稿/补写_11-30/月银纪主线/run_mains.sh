#!/usr/bin/env bash
# 月银纪主线扩写交给 Gemini。在仓库根上跑：bash 底稿/补写_11-30/月银纪主线/run_mains.sh <活名单.txt> [并几路]
# 活名单一行一个编号（M01…M43）。先 mains.py pack 拼包；收稿 mains.py recv [--apply]。
# 只走 Gemini，不转别的模型。连着三份没写出来（多半是额度用完）就停，留下 _日志/_gemini停。
set -u
LIST="$1"
N="${2:-6}"
D=底稿/补写_11-30/月银纪主线
OUT="$D/成稿"
LOG="$D/_日志"
MODEL="${GEMINI_MODEL:-gemini-4-carbon-high}"
mkdir -p "$OUT" "$LOG"

ok() { [ -s "$OUT/$1.md" ]; }

one() {
  local id="$1"
  if ok "$id"; then echo "已有，跳过：$id"; return; fi
  if [ -e "$LOG/_gemini停" ]; then echo "Gemini 停了，没派：$id"; return; fi
  echo "开始：$id $(date +%H:%M)"
  agy --model "$MODEL" --mode accept-edits --print-timeout "${PRINT_TIMEOUT:-25m}" -p "读 $D/包/$id.md 这一个文件，派活说明、原稿、材料都在里面。照里面「你的活」和派活说明把原稿扩写，成稿写到 $OUT/$id.md。不许运行任何终端命令，只读这一个文件，只写这一个文件。" > "$LOG/$id.log" 2>&1
  if ok "$id"; then echo "写完：$id $(date +%H:%M)"; rm -f "$LOG/_gemini败"; return; fi
  echo "$id" >> "$LOG/_gemini败"
  if grep -qiE 'quota|exhaust|rate.?limit|429|额度|resource_exhausted' "$LOG/$id.log"; then echo "额度：$id"; touch "$LOG/_gemini停"; fi
  if [ "$(wc -l < "$LOG/_gemini败")" -ge 3 ]; then touch "$LOG/_gemini停"; echo "Gemini 连着三份没写出来，停"; fi
  echo "没写成：$id $(date +%H:%M)"
}

grep -v '^\s*#' "$LIST" | grep -v '^\s*$' | tr -d '\r' > "$LOG/_单.$$.txt"
i=0
while read -r id; do
  one "$id" &
  i=$((i + 1))
  if [ $((i % N)) -eq 0 ]; then wait; fi
  sleep 3
done < "$LOG/_单.$$.txt"
wait
rm -f "$LOG/_单.$$.txt"
echo "这一单跑完了 $(date +%H:%M)"
