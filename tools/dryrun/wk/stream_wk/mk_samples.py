# 列样本单：仓库里攒着的回复样本和真模型回复（开头是 §底座 或 §功能 的，或者带 §面板 的 .txt）。
# 用法：python -I -X utf8 mk_samples.py   出 samples.txt（全部）和 samples_real.txt（去掉整段提示词存档、干跑的上一轮和玩家输入）
import io, os, re
ROOT = os.environ.get('ALDRAN_ROOT', 'E:/aldran_art')
S = os.path.dirname(os.path.abspath(__file__))
ROOTS = ['底稿/状态栏', '底稿/结算', '底稿/演出', '底稿/时刻', '底稿/传讯板', '底稿/相遇日记', '底稿/敌人数值/干跑_12-08', '底稿/主提示词', '底稿/收尾_11-26', '底稿/收尾_11-29',
         '底稿/生活技能', 'tools/dryrun/runs', 'moon/samples', '底稿/难度', '底稿/成长']
HEAD = re.compile('(^|\n)\\s*(```[a-z]*\\s*\n)?§(底座|功能)｜')
SKIP = re.compile('^tools/dryrun/runs/.*/(轮[0-9]+_(上一轮|玩家|提示|拼)|.*提示词)')
out = []
for r in ROOTS:
    for d, _, fs in os.walk(os.path.join(ROOT, r)):
        if 'node_modules' in d or '截图' in d:
            continue
        for f in sorted(fs):
            if not f.endswith('.txt'):
                continue
            p = os.path.join(d, f)
            try:
                if os.path.getsize(p) > 400000:
                    continue
                s = io.open(p, encoding='utf-8').read()
            except Exception:
                continue
            if HEAD.search(s[:3000]) or '\n§面板｜' in s:
                out.append(os.path.relpath(p, ROOT).replace(os.sep, '/'))
real = [p for p in out if '_全文' not in p and not SKIP.match(p)]
io.open(os.path.join(S, 'samples.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
io.open(os.path.join(S, 'samples_real.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(real))
print('样本', len(out), '份，其中回复', len(real), '份')
