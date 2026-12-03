#!/usr/bin/env bash
# 器物补全铺开：把 活/<活名>.md 一份一份交给 Gemini（agy，gemini-4-carbon-high），成稿写到 成稿/<活名>.md。写过的跳过，断了可以接着跑。
#   bash 底稿/器物补全/run_pukai.sh [并几路] [只跑哪几份，空格隔开]
cd /e/aldran_art || exit 1
N="${1:-4}"; shift
D=底稿/器物补全
one() {
  j="$1"
  [ -s "$D/成稿/$j.md" ] && { echo "跳过 $j"; return; }
  agy --model gemini-4-carbon-high --mode accept-edits --print-timeout 40m -p "读文件 $D/活/$j.md ，照它的要求做，成稿写进 $D/成稿/$j.md 。只写这一个文件，不要跑终端命令，不要改别的文件。" > "$D/活/_$j.log" 2>&1
  [ -s "$D/成稿/$j.md" ] && echo "交了 $j" || echo "没写出来 $j"
}
export -f one; export D
if [ $# -gt 0 ]; then LIST="$*"; else LIST=$(ls $D/活/*.md | sed 's#.*/##; s#\.md$##' | grep -v '^_'); fi
echo $LIST | tr ' ' '\n' | xargs -P "$N" -I{} bash -c 'one {}'
