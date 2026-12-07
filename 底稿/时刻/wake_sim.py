#!/usr/bin/env python3
# 拿现成的样本回复试时刻各条醒不醒（在仓库根上跑）：python -I -X utf8 底稿/时刻/wake_sim.py
import io, re, sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import sk_lore
E = sk_lore.entries()
fs = sorted(glob.glob('底稿/状态栏/大框/样本_*.txt') + glob.glob('底稿/结算/样本_*.txt') + glob.glob('底稿/状态栏/大框/第三轮/样本_主角头像_预设*.txt') + glob.glob('底稿/状态栏/大框/发布/试写/*.txt'))
for f in fs:
    s = io.open(f, encoding='utf-8').read()
    m = re.search('纪元：[^·｜\n]{2,14}', s)
    hit = []
    for e in E[1:]:
        ok = [bool(re.search(w.strip('/'), s)) for w in e['triggerWords']]
        if (all(ok) if e['triggerWordsType'] == 'AND' else any(ok)):
            hit.append(e['content'].split('\n')[0].split('｜')[-1])
    print('%-34s %-18s %s' % (os.path.basename(f)[:34], m.group(0) if m else '-', '、'.join(hit) or '（一条没醒）'))
