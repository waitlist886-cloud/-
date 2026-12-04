#!/usr/bin/env bash
# 前半生一棵树重写：重写/活/<份名>.json 一份一份交给 Gemini（agy，gemini-4-carbon-high），成稿写到 重写/成稿/<份名>.json。写过的跳过。
#   bash 底稿/门面/第二轮/建档/转生模拟/样张_树/洗稿/run_rw.sh [并几路] [只跑哪几份]
cd /e/aldran_art || exit 1
N="${1:-4}"; shift
D=底稿/门面/第二轮/建档/转生模拟/样张_树/洗稿
mkdir -p "$D/重写/成稿" "$D/重写/日志"
one() {
  j="$1"
  [ -s "$D/重写/成稿/$j.json" ] && { echo "跳过 $j"; return; }
  agy --model gemini-4-carbon-high --mode accept-edits --print-timeout 45m -p "先读文件 $D/派活说明_重写.md 和 $D/重写/命路速查.md ，再读 $D/重写/活/$j.json ，照说明从头写，成稿写进 $D/重写/成稿/$j.json 。只写这一个文件，不要跑终端命令，不要改别的文件。" > "$D/重写/日志/$j.log" 2>&1
  [ -s "$D/重写/成稿/$j.json" ] && echo "交了 $j" || echo "没写出来 $j"
}
export -f one; export D
if [ $# -gt 0 ]; then LIST="$*"; else LIST=$(ls $D/重写/活/*.json | sed 's#.*/##; s#\.json$##'); fi
echo $LIST | tr ' ' '\n' | xargs -P "$N" -I{} bash -c 'one {}'
