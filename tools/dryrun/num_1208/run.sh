#!/usr/bin/env bash
# 12-08 数值第三版干跑：tools/dryrun/runs/数值_12-08/ 下三局各跑第二轮（先跑 mk_runs.py 造局）。
# 用法：bash tools/dryrun/num_1208/run.sh [型号] [局名…]      型号默认 gemini-4-neon-high，局名默认三局全跑（并着跑）
cd "$(dirname "$0")/../../.." || exit 1
M="${1:-gemini-4-neon-high}"; shift 2>/dev/null
RUNS=("$@"); [ ${#RUNS[@]} -eq 0 ] && RUNS=(A_刷新 B_同阶 C_传奇)
one() {
  local D="tools/dryrun/runs/数值_12-08/$1" n=2
  local out="$D/轮${n}_回复.txt"
  [ -s "$out" ] && { echo "$1 已有"; return; }
  node tools/dryrun/assemble.mjs "$D" "$n" base=none quiet=1 >/dev/null || { echo "$1 拼提示词失败"; return 1; }
  agy --model "$M" --mode plan --print-timeout 30m -p "读文件 $D/轮${n}_全文.txt 。这是一个角色扮演平台发给你的完整提示词（系统提示、世界书、历史和玩家这一轮的话都在里面）。请你就当自己是那个模型，照它的全部要求写出这一轮的回复。只把回复的原文印出来，从第一行记录写到最后一行，前后不要加任何说明，不要跑命令，不要改任何文件。" > "$out.tmp" 2> "$out.err"
  python -I -X utf8 -c "import io,sys;s=io.open(sys.argv[1],encoding='utf-8',errors='replace').read();i=s.find('§底座');j=s.find('§功能');k=min([x for x in (i,j) if x>=0] or [0]);io.open(sys.argv[2],'w',encoding='utf-8',newline=chr(10)).write(s[k:])" "$out.tmp" "$out"; rm -f "$out.tmp"
  echo "$1 $(wc -c < "$out") 字节"
}
for r in "${RUNS[@]}"; do one "$r" & done
wait
echo 完
