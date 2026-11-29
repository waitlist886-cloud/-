#!/usr/bin/env bash
# 四纪旅伴条交给 Gemini 洗，Gemini 没写出来转本机 Codex（GPT）。在仓库根上跑。
#   bash 底稿/档案重写/四纪/run_pages.sh <活名单.txt> [并几路，默认 3]
# 活名单一行一个活名（单子.tsv 头一列），# 起头的不算。先 pages.py cut 切过活才有输入稿。
# 一份：pages.py pack 把说明、口径、输入稿拼成 包/<活名>.md；Gemini 只读这一个文件、只写 交稿/<活名>.md。
# Gemini 连着三份没写出来就记 _日志/_gemini停，后面的直接走 GPT（多半是额度到了；想再试 Gemini 把这个文件删掉）。
# GPT 那一路无人值守时读不了文件，所以把整包从标准输入喂进去，它把成稿当回复吐出来。
# 已有成稿的跳过，断了可以接着跑。收稿：pages.py recv [--apply]。
set -u
LIST="$1"
N="${2:-3}"
D=底稿/档案重写/四纪
OUT="$D/交稿"
LOG="$D/_日志"
MODEL="${GEMINI_MODEL:-gemini-4-carbon-medium}"
CODEX="$(ls -t "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe 2>/dev/null | head -1)"
mkdir -p "$OUT" "$LOG"

ok() { [ -s "$OUT/$1.md" ] && grep -q '^## 旅途同行：' "$OUT/$1.md"; }

one() {
  local name="$1"
  if ok "$name"; then echo "已有，跳过：$name"; return; fi
  python -I -X utf8 "$D/pages.py" pack "$name" > "$LOG/$name.pack.log" 2>&1 || { echo "拼不出包：$name"; return; }
  if [ ! -e "$LOG/_gemini停" ]; then
    echo "开始（Gemini）：$name $(date +%H:%M)"
    agy --model "$MODEL" --mode accept-edits --print-timeout 25m -p "读 $D/包/$name.md 这一个文件，派活说明、口径、输入稿都在里面。照里面的派活说明把输入稿洗一遍，成稿写到 $OUT/$name.md。不许运行任何终端命令，只读这一个文件，只写这一个文件。" > "$LOG/$name.gemini.log" 2>&1
    if ok "$name"; then echo "写完（Gemini）：$name $(date +%H:%M)"; rm -f "$LOG/_gemini败"; return; fi
    echo x >> "$LOG/_gemini败"
    if [ "$(wc -l < "$LOG/_gemini败")" -ge 3 ]; then touch "$LOG/_gemini停"; echo "Gemini 连着三份没写出来，后面的走 GPT"; fi
  fi
  if [ -n "$CODEX" ]; then
    echo "开始（GPT）：$name $(date +%H:%M)"
    {
      echo "下面是一份派活说明、两份口径和一份输入稿。你不用也不要读写任何文件、不要运行任何命令，材料都在这里了。"
      echo "照派活说明把输入稿洗一遍，把成稿的内容直接当回复输出：从头一行 \`## 旅途同行：…\` 起，照说明「交什么」那一节的格式，末尾加 \`## 备注\`。回复里除了成稿一个字都不要多写，不要在最外头套代码围栏。说明里“写到某个文件”“不运行终端命令”的话对你都换成这一句。"
      cat "$D/包/$name.md"
    } > "$LOG/$name.gpt.prompt.txt"
    "$CODEX" exec --skip-git-repo-check --sandbox read-only -C "$LOG" -c 'model_reasoning_effort="medium"' -o "$LOG/$name.gpt.last.txt" - < "$LOG/$name.gpt.prompt.txt" > "$LOG/$name.gpt.log" 2>&1
    rm -f "$LOG/$name.gpt.prompt.txt"
    if grep -q '^## 旅途同行：' "$LOG/$name.gpt.last.txt" 2>/dev/null; then
      cp "$LOG/$name.gpt.last.txt" "$OUT/$name.md"
      echo "$name" >> "$LOG/_GPT写的.txt"
      echo "写完（GPT）：$name $(date +%H:%M)"; return
    fi
  fi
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
