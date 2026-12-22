#!/usr/bin/env bash
# 《异兽志》调研派给 GPT（12-22）。bash run_gpt_diaoyan.sh <同时几份> <份号 A B C D E…>；写好的跳过，每份限时五十分钟。
cd "$(dirname "$0")" || exit 1
CX=$(ls -t "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe | head -1)
D="E:/aldran_art/底稿/DLC/异兽志/调研"; LOG=E:/claudeuse_wt/_日志; mkdir -p "$LOG"
par=$1; shift
SB=()   # HAO=b：换第二个号（~/.codex_b）
if [ "${HAO:-a}" = b ]; then export CODEX_HOME=C:/Users/waitl/.codex_b; SB=(-c windows.sandbox=elevated -c sandbox_workspace_write.exclude_tmpdir_env_var=true -c sandbox_workspace_write.exclude_slash_tmp=true); fi
one() {
  local id=$1 out="调研/$1.md"
  if [[ $(stat -c %s "$out" 2>/dev/null || echo 0) -gt 1500 ]]; then echo "跳过 $id"; return; fi
  local SM=说明_调研.md; [[ $id > E ]] && SM=说明_调研二.md   # F 起照第二份说明
  local P="先整份读 $D/$SM，照它做分份里的 $id 那一份。写到 $D/$id.md，只动这一个文件，不跑 git，不改别的。最后一条回复五行以内。"
  timeout 3000 "$CX" exec --ephemeral --skip-git-repo-check --sandbox workspace-write -C E:/aldran_art -c 'model_reasoning_effort="high"' -c 'tools.web_search=true' "${SB[@]}" \
    -o "$LOG/异兽志_$id.last.txt" "$P" </dev/null > "$LOG/异兽志_$id.log" 2>&1
  if [[ -s "$out" ]]; then echo "写完 $id $(date +%H:%M)"; else echo "没写成 $id $(date +%H:%M)"; fi
}
for id in "$@"; do
  while (( $(jobs -rp | wc -l) >= par )); do sleep 5; done
  one "$id" & sleep 25
done
wait; echo "队列跑完 $(date +%H:%M)"
