#!/usr/bin/env bash
# 11-30 月银纪十六位主线对手的立绘：三套各跑一回 gpt_sheet.py（设定图、艺术照、九格表情，已有的不重出）。
#   CODEX_HOME=C:/Users/waitl/.codex_b bash 底稿/立绘/月银纪对手_11-30/run_cast.sh [键…]
cd "$(dirname "$0")/../../状态栏/comfy" || exit 1
PY="/c/Users/waitl/AppData/Local/Comfy-Desktop/ComfyUI-Installs/ComfyUI (1)/ComfyUI/.venv/Scripts/python.exe"
export CODEX_HOME="${CODEX_HOME:-C:/Users/waitl/.codex_b}" CAST_WORKERS="${CAST_WORKERS:-3}"
ALL="ge2r_corwin ge4r_tassos ge15r_lanvo zg1r_ernst zg1r_magnus zg2r_roldan zg2r_rudger zg3r_ghislain zg5r_kerb zg6r_hartmann sa1r_ottmar sa2r_vesselius sa3r_egnatius sa4r_severin sa5r_avitus sa6r_decimus"
KEYS="${*:-$ALL}"
for pre in ge:月银纪史诗 zg:诸国期 sa:萨尔维斯; do
  p=${pre%%:*}; s=${pre#*:}
  ks=$(for k in $KEYS; do case $k in $p*) echo -n "$k ";; esac; done)
  [ -z "$ks" ] && continue
  echo "== $s：$ks"
  CAST_SET=$s "$PY" -I -X utf8 gpt_sheet.py $ks
done
echo "== 完"
