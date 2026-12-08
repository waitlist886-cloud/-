#!/usr/bin/env bash
# 文风试改（叙事者）：两局（A_立队、B_水渠）各跑改前（旧）、改后（新）一回。
# 先跑 mk_runs.py 造局；跑“新”以前先跑 mk_trial.py 出试验卡。
# 用法：ARMS="旧 新" bash 底稿/主提示词/文风_12-08/run_ab.sh [型号] [局名…]
#   型号默认 gemini-4-carbon-high；ARMS 默认两样都跑（另有“终”：拿打好的 12-08d 全本卡跑）；局名默认两局。各回并着跑，已有回复的跳过。
cd "$(dirname "$0")/../../.." || exit 1
M="${1:-gemini-4-carbon-high}"; shift 2>/dev/null
RUNS=("$@"); [ ${#RUNS[@]} -eq 0 ] && RUNS=(A_立队 B_水渠)
ARMS="${ARMS:-旧 新}"
B=tools/dryrun/runs/文风_12-08
one() {
  local D="$B/$1" t="$2" full out
  out="$D/轮5_回复_$t.txt"
  [ -s "$out" ] && { echo "$1 $t 已有"; return; }
  if [ "$t" = 旧 ]; then
    node tools/dryrun/assemble.mjs "$D" 5 base=none quiet=1 >/dev/null || { echo "$1 $t 拼提示词失败"; return 1; }
    full="$D/轮5_全文.txt"
  elif [ "$t" = 终 ]; then
    # 12-08d：打好的卡（全本）本身，叙事者加钟点、分支取向两处都在里头
    node tools/dryrun/assemble.mjs "$D" 5 card="out/发布卡_四纪大框/奥尔德兰_四纪大框_原介绍页_全本.json" base=none tag=终 quiet=1 >/dev/null || { echo "$1 $t 拼提示词失败"; return 1; }
    full="$D/轮5_全文_终.txt"
  else
    [ -s "$B/试验卡.json" ] || { echo "没有试验卡，先跑 mk_trial.py"; return 1; }
    node tools/dryrun/assemble.mjs "$D" 5 card="$B/试验卡.json" base=none tag=新 quiet=1 >/dev/null || { echo "$1 $t 拼提示词失败"; return 1; }
    full="$D/轮5_全文_新.txt"
  fi
  agy --model "$M" --mode plan --print-timeout 60m -p "读文件 $full 。这是一个角色扮演平台发给你的完整提示词（系统提示、世界书、历史和玩家这一轮的话都在里面）。请你就当自己是那个模型，照它的全部要求写出这一轮的回复。只把回复的原文印出来，从第一行记录写到最后一行，前后不要加任何说明，不要跑命令，不要改任何文件。" > "$out.tmp" 2> "$out.err"
  python -I -X utf8 -c "import io,sys;s=io.open(sys.argv[1],encoding='utf-8',errors='replace').read();i=s.find('§底座');k=i if i>=0 else 0;io.open(sys.argv[2],'w',encoding='utf-8',newline=chr(10)).write(s[k:])" "$out.tmp" "$out"; rm -f "$out.tmp"
  echo "$1 $t $(wc -c < "$out") 字节"
}
for r in "${RUNS[@]}"; do for t in $ARMS; do one "$r" "$t" & done; done
wait
echo 完
