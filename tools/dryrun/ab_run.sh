#!/usr/bin/env bash
# 改前改后对照（12-03）：同一个开局，拿玩家实际在用的 Gemini 写回复，给人比文风和 NPC 像不像人。
#   bash tools/dryrun/ab_run.sh <标签> [卡.json] [型号=gemini-4-neon-high]
#     标签：改前、改后……回复写到 tools/dryrun/runs/对照_12-03/<开局>/轮N_回复_<标签>.txt
#     卡不写就是现行的全本（lib.mjs 的 CARD_FULL）。
# 三个开局在 tools/dryrun/runs/对照_12-03/ 底下（A_井环 两轮，B_研究院 一轮）；玩家的话是固定的，两边一样。
# 作者后台看到玩家用得最多的是 gemini-4-argon，agy 里单独调不到 argon，用第二多的 neon。
# agy 一回几分钟；它只读拼好的全文、把回复原样印出来，不许它跑命令改文件。
set -u
cd "$(dirname "$0")/../.."
TAG="${1:?标签}"; CARD="${2:-}"; MODEL="${3:-gemini-4-neon-high}"
BASE="tools/dryrun/runs/对照_12-03"
ask() {  # 局目录 轮号
  local d="$1" n="$2" full="$1/轮$2_全文_${TAG}.txt" out="$1/轮$2_回复_${TAG}.txt"
  if [ -s "$out" ]; then echo "已有 $out"; return; fi
  if [ -n "$CARD" ]; then node tools/dryrun/assemble.mjs "$d" "$n" card="$CARD" base=none tag="$TAG" brief=1 quiet=1 >/dev/null
  else node tools/dryrun/assemble.mjs "$d" "$n" base=none tag="$TAG" brief=1 quiet=1 >/dev/null; fi
  [ -s "$full" ] || { echo "没拼出来 $full"; return; }
  agy --model "$MODEL" --mode plan --print-timeout 25m -p "读文件 $full 。这是一个角色扮演平台发给你的完整提示词（系统提示、世界书、历史和玩家这一轮的话都在里面）。请你就当自己是那个模型，照它的全部要求写出这一轮的回复。只把回复的原文印出来，从第一行记录写到最后一行，前后不要加任何说明，不要跑命令，不要改任何文件。" > "$out.tmp" 2> "$out.err"
  # agy 有时在前后带一两行自己的话；只留从 §底座 起的部分
  python -I -X utf8 - "$out.tmp" "$out" <<'PY'
import io, sys
s = io.open(sys.argv[1], encoding='utf-8', errors='replace').read()
i = s.find('§底座')
io.open(sys.argv[2], 'w', encoding='utf-8', newline=chr(10)).write(s[i:] if i >= 0 else s)
print(sys.argv[2], len(s), '字', '（没找到 §底座）' if i < 0 else '')
PY
  rm -f "$out.tmp"
}
# A：快速开局，井环。头一轮开场，第二轮主角找人搭话求助。第二轮的历史用这一个标签自己的头一轮回复。
A="$BASE/A_井环"
ask "$A" 1
if [ -s "$A/轮1_回复_${TAG}.txt" ]; then cp "$A/轮1_回复_${TAG}.txt" "$A/轮1_回复.txt"; ask "$A" 2; fi
# B：研究院做委托，碰上玛丽贝尔（有档案的人）
ask "$BASE/B_研究院" 1
echo "完 $TAG"
