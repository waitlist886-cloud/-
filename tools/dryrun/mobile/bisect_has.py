#!/usr/bin/env python3
# 12-05 电脑端打字卡顿：在“带 :has(（作用域前缀 :has(.sz-hud) 以外）”的那几百条规则里二分，哪几条让输入框旁边一处小改动牵动整页重算。
#   python -I -X utf8 tools/dryrun/mobile/bisect_has.py <起> <止> [段数=8] [--keep 起-止,…]   （起止是候选里的编号；--keep 这几段以外的候选全拿掉，只留这几段）
#   python -I -X utf8 tools/dryrun/mobile/bisect_has.py show <起> <止>        印出这几条
import io
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, os.environ.get('BH_SRC', 'css'))          # BH_SRC=css_hs 在改写过的样式上二分
BIG = os.environ.get('BH_BIG') or [f for f in os.listdir(SRC) if f.startswith('aldran_') and '_m_' not in f and '_por_' not in f][0]          # BH_BIG=手机那一份的文件名，BH_MOBILE=1 照手机量
css = io.open(os.path.join(SRC, BIG), encoding='utf-8').read()
RX = re.compile(r'([^{}]*)\{([^{}]*)\}')
ms = list(RX.finditer(css))
cand = [i for i, m in enumerate(ms) if ':has(' in m.group(1).replace(':has(.sz-hud)', '')]
a = sys.argv[1:]
if a and a[0] == 'show':
    for k in range(int(a[1]), int(a[2])):
        print(k, ms[cand[k]].group(1).strip().replace('\n', ' ')[:400])
    sys.exit(0)
if not a:
    print('候选', len(cand))
    sys.exit(0)
x0, x1 = int(a[0]), int(a[1])
k = int(a[2]) if len(a) > 2 and not a[2].startswith('--') else 8          # --only：只留这一段候选，别的候选全拿掉


def write(dirname, drop_idx):
    dd = os.path.join(HERE, dirname)
    os.makedirs(dd, exist_ok=True)
    for f in os.listdir(SRC):
        if f != BIG:
            shutil.copyfile(os.path.join(SRC, f), os.path.join(dd, f))
    drop = {cand[j] for j in drop_idx}
    out, pos = [], 0
    for i in sorted(drop):
        out.append(css[pos:ms[i].start()])
        pos = ms[i].end()
    out.append(css[pos:])
    io.open(os.path.join(dd, BIG), 'w', encoding='utf-8').write(''.join(out))


step = max(1, -(-(x1 - x0) // k))
chunks = [(x, min(x1, x + step)) for x in range(x0, x1, step)]
base = {"css": "x", "asis": 1, "w": 390 if os.environ.get("BH_MOBILE") else 1920, "h": 844 if os.environ.get("BH_MOBILE") else 945, "mobile": bool(os.environ.get("BH_MOBILE")), "cpu": 4, "tabs": False, "scroll": False, "type": 10, "mut": "t"}
cfg = [dict(base, label='warm', cpu=1, type=0), dict(base, label='全套', dir=os.environ.get('BH_SRC', 'css'))]
for i, (x, y) in enumerate(chunks):
    d = 'css_bh%d' % i
    if '--only' in sys.argv:
        write(d, [j for j in range(len(cand)) if not (x <= j < y)])
        cfg.append(dict(base, label='只留 %d-%d' % (x, y), dir=d))
    else:
        write(d, range(x, y))
        cfg.append(dict(base, label='拿掉 %d-%d' % (x, y), dir=d))
json.dump(cfg, open(os.path.join(HERE, 'c_bh.json'), 'w', encoding='utf-8'), ensure_ascii=False)
r = subprocess.run(['node', 'perf.mjs', 'c_bh.json', 'r_bh.json'], cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace')
for ln in r.stdout.splitlines():
    if ln.startswith('TYPE'):
        d = json.loads(ln[5:])
        print('%-14s 每字样式 %5.1f ms  p50 %d' % (d['label'], d['stylePerKey'], d['p50']))
