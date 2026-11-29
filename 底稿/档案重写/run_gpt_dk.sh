#!/usr/bin/env bash
# 角色档案和台词交给 GPT 洗（11-29：Gemini 额度用完以后接手的那一路）。
#   bash 底稿/档案重写/run_gpt_dk.sh <单子.tsv> [并几路，默认 3]
# 本机 Codex 无人值守的时候终端和读文件的工具都不回话（11-29 试了两回，一个字读不到），所以不让它自己读写：
# 把派活说明、档案口径、冷笔口径、主提示词「人怎么说话」到示范、输入稿拼成一份提示从标准输入喂进去，
# 它把洗好的整份文件当回复吐出来（-o 存下最后一条），这边核过样子再写到 交稿_Gemini/<名字>.md。
# 已有成稿的跳过；输入稿没有的先抽。写成的名字记进 _日志/_GPT写的.txt。在仓库根上跑。
set -u
LIST="$1"
N="${2:-3}"
OUT=底稿/档案重写/交稿_Gemini
LOG="$OUT/_日志"
CODEX="$(ls -t "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe 2>/dev/null | head -1)"
[ -n "$CODEX" ] || { echo "找不到 codex.exe"; exit 1; }
mkdir -p "$LOG" "$OUT/输入"

one() {
  local name="$1" ids="$2" hint="$3"
  if [ -s "$OUT/$name.md" ]; then echo "已有，跳过：$name"; return; fi
  if [ ! -s "$OUT/输入/$name.md" ]; then
    # shellcheck disable=SC2086
    python -I -X utf8 底稿/档案重写/tools/extract_dk.py "$OUT/输入/$name.md" $ids > "$LOG/$name.extract.log" 2>&1 || { echo "抽不出来：$name"; return; }
  fi
  local PF="$LOG/$name.gpt.prompt.txt"
  {
    echo "下面是一份派活说明、三份要先读的口径、和一份输入稿。你不用也不要读写任何文件、不要运行任何命令，材料都在这里了。"
    echo "照派活说明把输入稿洗一遍，**把洗好的整份文件内容直接当回复输出**：从头一行 \`## #号 标题\` 起，格式跟输入稿一模一样（标题行一字不差，空一行，四个反引号，整条正文，四个反引号），末尾加一节 \`## 备注\`。回复里除了这份文件的内容，一个字都不要多写，不要在最外头再套代码围栏。"
    echo "派活说明里说“写到某某路径”“只用读文件的工具”的地方，对你都换成上面这一句。$hint"
    echo; echo "=================== 派活说明 ==================="
    cat 底稿/档案重写/派活说明_Gemini_台词_11-29.md
    echo; echo "=================== 档案口径 ==================="
    cat 底稿/档案重写/档案口径.md
    echo; echo "=================== 冷笔口径 ==================="
    cat 底稿/洗稿_图书馆/冷笔_口径.md
    echo; echo "=================== 跑卡的模型被要求这样写台词（主提示词节选） ==================="
    sed -n '/^## 人怎么说话/,/^## 设定怎么用/p;/^## 示范/,$p' 底稿/状态栏/大框/主提示词/07_正文怎么写.md
    echo; echo "=================== 输入稿（名字：$name） ==================="
    cat "$OUT/输入/$name.md"
  } > "$PF"
  echo "开始（GPT）：$name $(date +%H:%M)"
  "$CODEX" exec --skip-git-repo-check --sandbox read-only -C "$LOG" -c 'model_reasoning_effort="medium"' -o "$LOG/$name.gpt.last.txt" - < "$PF" > "$LOG/$name.gpt.log" 2>&1
  if grep -q '^## #' "$LOG/$name.gpt.last.txt" 2>/dev/null && [ "$(grep -c '^````' "$LOG/$name.gpt.last.txt")" -ge 2 ]; then
    cp "$LOG/$name.gpt.last.txt" "$OUT/$name.md"
    echo "$name" >> "$LOG/_GPT写的.txt"
    echo "写完（GPT）：$name $(date +%H:%M)"
  else
    echo "没写成：$name $(date +%H:%M)（看 $LOG/$name.gpt.log）"
  fi
  rm -f "$PF"
}

grep -v '^\s*#' "$LIST" | grep -v '^\s*$' | tr -d '\r' > "$LOG/_单_gpt.tsv"
i=0
while IFS=$'\t' read -r name ids hint; do
  one "$name" "$ids" "${hint:-}" &
  i=$((i + 1))
  if [ $((i % N)) -eq 0 ]; then wait; fi
done < "$LOG/_单_gpt.tsv"
wait
echo "这一单跑完了 $(date +%H:%M)"
