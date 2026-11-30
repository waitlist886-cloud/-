#!/usr/bin/env bash
# 月银纪人物条扩写交 Gemini（只走 Gemini，不转别的模型）。在仓库根上跑：
#   bash 底稿/补写_11-30/月银纪人物/run.sh <活名单.txt> [并几路，默认 6]
# 先 pipe.py list、cut 切活；收稿 pipe.py recv。已有成稿的跳过，没写出来的当场重派一回。
# 日志里见到额度用完的话，touch _日志/_额度停，后面的活都不派了，留给主会话。
set -u
LIST="$1"
N="${2:-6}"
D=底稿/补写_11-30/月银纪人物
OUT="$D/成稿"
LOG="$D/_日志"
MODEL="${GEMINI_MODEL:-gemini-4-carbon-high}"
mkdir -p "$OUT" "$LOG"

ok() { [ -s "$OUT/$1.md" ] && grep -q '<<<完>>>' "$OUT/$1.md"; }
quota() { grep -qiE 'quota|resource.?exhausted|rate.?limit|429|额度|exceeded your' "$1" 2>/dev/null; }

one() {
  local name="$1" try
  if ok "$name"; then echo "已有，跳过：$name"; return; fi
  for try in 1 2; do
    if [ -e "$LOG/_额度停" ]; then echo "额度停了，不派：$name"; return; fi
    echo "开始（第 $try 回）：$name $(date +%H:%M)"
    agy --model "$MODEL" --mode accept-edits --print-timeout 25m -p "读 $D/包/$name.md 这一个文件，派活说明、范本、材料、输入稿都在里面，先把派活说明整个读完。照派活说明把输入稿里的人物条扩写好，成稿写到 $OUT/$name.md。不许运行任何终端命令，只读这一个包文件，只写这一个成稿文件，别的文件一个都不许改。" > "$LOG/$name.gemini.$try.log" 2>&1
    if ok "$name"; then echo "写完：$name $(date +%H:%M)"; return; fi
    if quota "$LOG/$name.gemini.$try.log"; then touch "$LOG/_额度停"; echo "额度用完了（$name），停"; return; fi
  done
  echo "没写成：$name $(date +%H:%M)"
}

export D OUT LOG MODEL
export -f one ok quota
grep -v '^\s*#' "$LIST" | grep -v '^\s*$' | tr -d '' | xargs -P "$N" -I{} bash -c 'one "$1"' _ {}
echo "这一单跑完了 $(date +%H:%M)"
