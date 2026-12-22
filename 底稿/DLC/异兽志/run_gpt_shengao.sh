#!/usr/bin/env bash
# 《异兽志》审稿派给 GPT（12-22）。bash run_gpt_shengao.sh 本地卷|来客卷 [份…]   不给份就整卷；用第二个号（~/.codex_b）
cd "$(dirname "$0")" || exit 1
CX=$(ls -t "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe | head -1); export CODEX_HOME=C:/Users/waitl/.codex_b
v=$1; shift; D="E:/aldran_art/底稿/DLC/异兽志"; tag=${1:+_$1}; out="$D/审稿/$v$tag.md"
P="先整份读 $D/审稿/说明_审稿.md，照它审 $v${1:+ 的这几份：$*}。写到 $out，只动这一个文件，不跑 git，不改别的。最后一条回复五行以内。"
timeout 3000 "$CX" exec --ephemeral --skip-git-repo-check --sandbox workspace-write -c windows.sandbox=elevated -c sandbox_workspace_write.exclude_tmpdir_env_var=true -c sandbox_workspace_write.exclude_slash_tmp=true \
  -C E:/aldran_art -c 'model_reasoning_effort="high"' "$P" </dev/null > "E:/claudeuse_wt/_日志/异兽志_审_$v$tag.log" 2>&1
[ -s "$out" ] && echo "写完 $v$tag $(date +%H:%M)" || echo "没写成 $v$tag"
