#!/usr/bin/env bash
# 角色档案和台词交给 Gemini 洗（11-29 用户定的：Gemini 洗，额度不够丢给 GPT，主会话只审稿）。
#   bash 底稿/档案重写/run_gemini_dk.sh <单子.tsv> [并几路，默认 3]
# 单子一行一份：名字<TAB>#号 #号…<TAB>一句提示（可空）。# 起头的行不算。
# 一份：先从底卡洗稿层抽出此刻的样子（tools/extract_dk.py → 交稿_Gemini/输入/<名字>.md），再叫 agy（Gemini 4 Argon，中档思考）
# 照 派活说明_Gemini_台词_11-29.md 洗到 交稿_Gemini/<名字>.md。已有成稿的跳过。
# agy 没写出东西（额度到了、报错）就转给本机 Codex（GPT），同一份说明，沙箱只许写工作区。两头都没写出来的记进日志，回头补。
# 在仓库根上跑。
set -u
LIST="$1"
N="${2:-3}"
OUT=底稿/档案重写/交稿_Gemini
LOG="$OUT/_日志"
MODEL="${GEMINI_MODEL:-gemini-4-carbon-medium}"
CODEX="$(ls -t "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe 2>/dev/null | head -1)"
mkdir -p "$LOG" "$OUT/输入"

one() {
  local name="$1" ids="$2" hint="$3"
  if [ -s "$OUT/$name.md" ]; then echo "已有，跳过：$name"; return; fi
  # shellcheck disable=SC2086
  python -I -X utf8 底稿/档案重写/tools/extract_dk.py "$OUT/输入/$name.md" $ids > "$LOG/$name.extract.log" 2>&1 || { echo "抽不出来：$name（看 $LOG/$name.extract.log）"; return; }
  local P="照 底稿/档案重写/派活说明_Gemini_台词_11-29.md 干活，先把它读完。不许运行任何终端命令。你这一份的名字是 $name：输入稿 $OUT/输入/$name.md，洗好的写到 $OUT/$name.md。$hint"
  echo "开始：$name $(date +%H:%M)"
  agy --model "$MODEL" --mode accept-edits --print-timeout 25m -p "$P" > "$LOG/$name.gemini.log" 2>&1
  if [ -s "$OUT/$name.md" ]; then echo "写完（Gemini）：$name $(date +%H:%M)"; return; fi
  if [ -n "$CODEX" ]; then
    echo "Gemini 没写出来，转 GPT：$name $(date +%H:%M)"
    # Codex 读文件只有终端这一条路：照搬“不许运行任何终端命令”它一个字都读不到（11-29 头一回十七份全白跑），所以这一头要把那一条明着解开
    local PG="照 底稿/档案重写/派活说明_Gemini_台词_11-29.md 干活，先把它读完。你这一份的名字是 $name：输入稿 $OUT/输入/$name.md，洗好的写到 $OUT/$name.md。$hint"
    printf '%s\n（说明里“不运行任何终端命令”那一条是写给另一个工具的，对你不作数：你照常用终端命令读文件、用补丁或终端把洗好的那一份写到上面说的路径，文件用 UTF-8。不要运行 git，不要改别的文件，不要跑仓库里的脚本。）\n' "$PG" |"$CODEX" exec --skip-git-repo-check --sandbox workspace-write -C . -c 'model_reasoning_effort="medium"' -o "$LOG/$name.gpt.last.txt" - > "$LOG/$name.gpt.log" 2>&1
    if [ -s "$OUT/$name.md" ]; then echo "写完（GPT）：$name $(date +%H:%M)"; echo "$name" >> "$LOG/_GPT写的.txt"; return; fi
  fi
  echo "没写成：$name $(date +%H:%M)"
}

grep -v '^\s*#' "$LIST" | grep -v '^\s*$' | tr -d '\r' > "$LOG/_单.tsv"
i=0
while IFS=$'\t' read -r name ids hint; do
  one "$name" "$ids" "${hint:-}" &
  i=$((i + 1))
  if [ $((i % N)) -eq 0 ]; then wait; fi
done < "$LOG/_单.tsv"
wait
echo "这一单跑完了 $(date +%H:%M)"
