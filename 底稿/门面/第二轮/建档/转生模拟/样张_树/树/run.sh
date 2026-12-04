#!/usr/bin/env bash
# 一处出生地一棵树：树/料/<编号>.md 一处一份交 Gemini（agy，gemini-4-carbon-high）从零搭，成稿 树/成稿/<编号>.json。写过的跳过。
#   bash 底稿/门面/第二轮/建档/转生模拟/样张_树/树/run.sh [并几路] [编号…]
cd /e/aldran_art || exit 1
N="${1:-4}"; shift
D=底稿/门面/第二轮/建档/转生模拟/样张_树
mkdir -p "$D/树/成稿" "$D/树/日志"
one() {
  j="$1"
  [ -s "$D/树/成稿/$j.json" ] && { echo "跳过 $j"; return; }
  agy --model gemini-4-carbon-high --mode accept-edits --print-timeout 50m -p "先读 $D/树/派活说明.md ，再读它点名的 $D/洗稿/派活说明_重写.md （鱼八股、想要的样子、这个世界的规矩三节）和 $D/洗稿/重写/命路速查.md ，然后读 $D/树/料/$j.md ，照说明从零搭这一处的树，成稿写进 $D/树/成稿/$j.json 。只写这一个文件，不要跑终端命令，不要改别的文件。" > "$D/树/日志/$j.log" 2>&1
  [ -s "$D/树/成稿/$j.json" ] && echo "交了 $j" || echo "没写出来 $j"
}
export -f one; export D
if [ $# -gt 0 ]; then LIST="$*"; else LIST=$(ls $D/树/料/*.md | sed 's#.*/##; s#\.md$##'); fi
echo $LIST | tr ' ' '\n' | xargs -P "$N" -I{} bash -c 'one {}'
