#!/usr/bin/env bash
# 12-05 升级新规矩干跑：tools/dryrun/runs/升级_12-05/C_越阶 第三、四轮（越阶打巨蜥；回旅店吃一顿睡一觉）。
cd "$(dirname "$0")/../.."
D=tools/dryrun/runs/升级_12-05/C_越阶; CARD=out/发布卡_四纪大框/奥尔德兰_四纪大框_全本.json; M="${1:-gemini-4-neon-high}"
for n in 3 4 5; do
  out="$D/轮${n}_回复.txt"; [ -s "$out" ] && continue
  node tools/dryrun/assemble.mjs "$D" "$n" card="$CARD" base=none quiet=1 >/dev/null || exit 1
  agy --model "$M" --mode plan --print-timeout 25m -p "读文件 $D/轮${n}_全文.txt 。这是一个角色扮演平台发给你的完整提示词（系统提示、世界书、历史和玩家这一轮的话都在里面）。请你就当自己是那个模型，照它的全部要求写出这一轮的回复。只把回复的原文印出来，从第一行记录写到最后一行，前后不要加任何说明，不要跑命令，不要改任何文件。" > "$out.tmp" 2> "$out.err"
  python -I -X utf8 -c "import io,sys;s=io.open(sys.argv[1],encoding='utf-8',errors='replace').read();i=s.find('§底座');io.open(sys.argv[2],'w',encoding='utf-8',newline=chr(10)).write(s[i:] if i>=0 else s)" "$out.tmp" "$out"; rm -f "$out.tmp"
  echo "轮$n $(wc -c < $out) 字节"
done
