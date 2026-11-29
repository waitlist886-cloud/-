#!/usr/bin/env bash
# 大图书馆洗稿交给 Gemini（11-29 用户定的：Gemini 洗，主会话收）。走本机登录着的 Antigravity 命令行 agy，模型 Gemini 4 Argon（用户说 Argon 最好）。
#   bash 底稿/洗稿_图书馆/run_gemini.sh <书单.txt> [并几路，默认 3] [日志目录]
# 书单一行一本，写书稿的文件名不带 .md（圆厅_位阶与命星浅说），# 起头的行不算。
# 一本一回 agy，照 派活说明_Gemini_11-29.md 干活，洗好的写到 重写_Gemini/。已经有成稿和改动单的跳过，所以断了可以接着跑。
# 只给它自动改文件的权限（--mode accept-edits），不给跑命令：无人值守的时候它一跑命令整轮就白做，说明里写明了不许跑。
# 在仓库根上跑。
set -u
LIST="$1"
N="${2:-3}"
LOG="${3:-底稿/洗稿_图书馆/重写_Gemini/_日志}"
MODEL="${GEMINI_MODEL:-gemini-4-carbon-high}"
OUT=底稿/洗稿_图书馆/重写_Gemini
SRC=底稿/门面/第二轮/大图书馆/书稿
mkdir -p "$LOG" "$OUT"

one() {
  local b="$1"
  if [ ! -f "$SRC/$b.md" ]; then echo "没有这本：$b"; return; fi
  if [ -s "$OUT/$b.md" ] && [ -s "$OUT/${b}_改动单.md" ]; then echo "已有，跳过：$b"; return; fi
  echo "开始：$b $(date +%H:%M)"
  agy --model "$MODEL" --mode accept-edits --print-timeout 45m -p "照 底稿/洗稿_图书馆/派活说明_Gemini_11-29.md 干活，先把它从头读完。记住不许运行任何终端命令，只用读文件、搜索、上网、写文件的工具。你这本是 $SRC/$b.md。作者是谁、写给谁看、什么时候写的、装帧什么样，照书头那几行；这本书当初是照现实里哪一类书起的，可以到 底稿/门面/第二轮/大图书馆_书目_第三版.md 和 大图书馆_书目_第二版.md 里搜书名看一眼。" > "$LOG/$b.log" 2>&1
  if [ -s "$OUT/$b.md" ] && [ -s "$OUT/${b}_改动单.md" ]; then echo "写完：$b $(date +%H:%M)"; else echo "没写成：$b $(date +%H:%M)（看 $LOG/$b.log）"; fi
}

grep -v '^\s*#' "$LIST" | grep -v '^\s*$' | tr -d '\r' > "$LOG/_单.txt"
i=0
while IFS= read -r b; do
  one "$b" &
  i=$((i + 1))
  if [ $((i % N)) -eq 0 ]; then wait; fi
done < "$LOG/_单.txt"
wait
echo "这一单跑完了 $(date +%H:%M)"
