#!/usr/bin/env bash
# 模组「队友能力簿」干跑：拿文风_12-08 那一局（A_立队，四位同行）第五轮，在“本体＋这个模组”的卡上跑一回，看模型照不照新写法给每位队友写一组。
# 用法：bash 底稿/队友/run_qd.sh <合好的卡.json> [型号] [标签]
#   合卡：python -I -X utf8 tools/dryrun/merge_mods.py <全本卡> <出卡> out/发布卡_四纪大框/DLC/奥尔德兰模组_队友能力簿_<版本>.json
#   局在 tools/dryrun/runs/文风_12-08/A_立队（mk_runs.py 造的，不进库），回复写 轮5_回复_<标签>.txt
cd "$(dirname "$0")/../.." || exit 1
CARD="$1"; M="${2:-gemini-4-carbon-high}"; T="${3:-队友}"
[ -s "$CARD" ] || { echo "没有卡：$CARD"; exit 1; }
D=tools/dryrun/runs/文风_12-08/A_立队
out="$D/轮5_回复_$T.txt"
[ -s "$out" ] && { echo "已有 $out"; exit 0; }
node tools/dryrun/assemble.mjs "$D" 5 card="$CARD" base=none tag="$T" quiet=1 >/dev/null || { echo "拼提示词失败"; exit 1; }
full="$D/轮5_全文_$T.txt"
grep -c "队友能力簿（模组）" "$full" | sed 's/^/模组那一条在提示词里：/'
agy --model "$M" --mode plan --print-timeout 60m -p "读文件 $full 。这是一个角色扮演平台发给你的完整提示词（系统提示、世界书、历史和玩家这一轮的话都在里面）。请你就当自己是那个模型，照它的全部要求写出这一轮的回复。只把回复的原文印出来，从第一行记录写到最后一行，前后不要加任何说明，不要跑命令，不要改任何文件。" > "$out.tmp" 2> "$out.err"
python -I -X utf8 -c "import io,sys;s=io.open(sys.argv[1],encoding='utf-8',errors='replace').read();i=s.find('§底座');k=i if i>=0 else 0;io.open(sys.argv[2],'w',encoding='utf-8',newline=chr(10)).write(s[k:])" "$out.tmp" "$out"; rm -f "$out.tmp"
echo "$out $(wc -c < "$out") 字节"
grep -c "^§MOD｜队友｜" "$out" | sed 's/^/队友那几行：/'
