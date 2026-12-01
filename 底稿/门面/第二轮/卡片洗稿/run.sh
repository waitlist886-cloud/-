#!/usr/bin/env bash
# 门面卡片洗稿交 Gemini（只用 Gemini，不转别的模型）。在仓库根上跑：
#   bash 底稿/门面/第二轮/卡片洗稿/run.sh <活名单.txt> [并几路，默认 8]
# 一份：agy 读 包/<活名>.md，只写 成稿/<活名>.json。已有成稿的跳过，断了接着跑。
# 连着三份没写出来，或者日志里出现额度用完的字样，记 _日志/_停，后面的不再开（额度回来了把它删掉再跑）。
set -u
LIST="$1"
N="${2:-8}"
D=底稿/门面/第二轮/卡片洗稿
OUT="$D/成稿"
LOG="$D/_日志"
MODEL="${GEMINI_MODEL:-gemini-4-carbon-high}"
mkdir -p "$OUT" "$LOG"

ok() { [ -s "$OUT/$1.json" ] && python -I -X utf8 -c "import json,sys,re;t=open(sys.argv[1],encoding='utf-8').read().strip();t=re.sub(r'^\`\`\`(?:json)?\s*|\s*\`\`\`$','',t);d=json.loads(t);assert 'people' in d" "$OUT/$1.json" 2>/dev/null; }

one() {
  local name="$1"
  if ok "$name"; then echo "已有，跳过：$name"; return; fi
  if [ -e "$LOG/_停" ]; then echo "停着，没开：$name"; return; fi
  echo "开始：$name $(date +%H:%M)"
  agy --model "$MODEL" --mode accept-edits --print-timeout 25m -p "读 $D/包/$name.md 这一个文件，派活说明、输入稿、材料都在里面。照派活说明洗输入稿，成稿写成一个 JSON 文件，路径 $OUT/$name.json。不许运行任何终端命令，只读这一个文件，只写这一个文件。" > "$LOG/$name.log" 2>&1
  if ok "$name"; then echo "写完：$name $(date +%H:%M)"; rm -f "$LOG/_败"; return; fi
  if grep -qiE 'quota|exhausted|rate limit|429|RESOURCE_EXHAUSTED|额度|usage limit' "$LOG/$name.log"; then
    touch "$LOG/_停"; echo "额度像是用完了（见 $LOG/$name.log），停"; return
  fi
  echo x >> "$LOG/_败"
  if [ "$(wc -l < "$LOG/_败")" -ge 3 ]; then touch "$LOG/_停"; echo "连着三份没写出来，停"; fi
  echo "没写成：$name $(date +%H:%M)"
}

grep -v '^\s*#' "$LIST" | grep -v '^\s*$' | tr -d '\r' > "$LOG/_单.$$.txt"
i=0
while read -r name; do
  one "$name" &
  i=$((i + 1))
  if [ $((i % N)) -eq 0 ]; then wait; fi
done < "$LOG/_单.$$.txt"
wait
rm -f "$LOG/_单.$$.txt"
echo "这一单跑完了 $(date +%H:%M)"
