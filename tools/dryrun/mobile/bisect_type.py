#!/usr/bin/env python3
# 12-05 电脑端打字卡顿：二分大样式里哪几条规则让“输入框旁边一处小改动”牵动整页重算。
# 规则取最里层的 选择器{声明}（媒体查询里的也算），按次序编号；给一个编号区间，切成 k 段，每段出一个拿掉那一段的样式目录，跑 perf.mjs 量打字，印每段拿掉以后每个字的样式重算。
#   python -I -X utf8 tools/dryrun/mobile/bisect_type.py <起> <止> [段数=8]      （起止是规则编号，止不含；先跑 0 全部）
import io
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'css')
BIG = [f for f in os.listdir(SRC) if f.startswith('aldran_') and '_m_' not in f and '_por_' not in f][0]
css = io.open(os.path.join(SRC, BIG), encoding='utf-8').read()
RX = re.compile(r'([^{}]*)\{([^{}]*)\}')
spans = [(m.start(), m.end()) for m in RX.finditer(css)]
if len(sys.argv) < 3:
    print('规则', len(spans))
    sys.exit(0)
a, b = int(sys.argv[1]), int(sys.argv[2])
k = int(sys.argv[3]) if len(sys.argv) > 3 else 8
step = max(1, -(-(b - a) // k))
chunks = [(x, min(b, x + step)) for x in range(a, b, step)]
cfg = [{"label": "warm", "css": "x", "asis": 1, "w": 1920, "h": 945, "mobile": False, "cpu": 1, "tabs": False, "scroll": False}]
cfg.append({"label": "全套", "css": "x", "asis": 1, "dir": "css", "w": 1920, "h": 945, "mobile": False, "cpu": 4, "tabs": False, "scroll": False, "type": 12, "mut": "t"})
for i, (x, y) in enumerate(chunks):
    d = 'css_bs%d' % i
    dd = os.path.join(HERE, d)
    os.makedirs(dd, exist_ok=True)
    for f in os.listdir(SRC):
        if f != BIG:
            shutil.copyfile(os.path.join(SRC, f), os.path.join(dd, f))
    out, pos = [], 0
    for s, e in spans[x:y]:
        out.append(css[pos:s])
        pos = e
    out.append(css[pos:])
    io.open(os.path.join(dd, BIG), 'w', encoding='utf-8').write(''.join(out))
    cfg.append({"label": "拿掉 %d-%d" % (x, y), "css": "x", "asis": 1, "dir": d, "w": 1920, "h": 945, "mobile": False, "cpu": 4, "tabs": False, "scroll": False, "type": 12, "mut": "t"})
json.dump(cfg, open(os.path.join(HERE, 'c_bisect.json'), 'w', encoding='utf-8'), ensure_ascii=False)
r = subprocess.run(['node', 'perf.mjs', 'c_bisect.json', 'r_bisect.json'], cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace')
for ln in r.stdout.splitlines():
    if ln.startswith('TYPE'):
        d = json.loads(ln[5:])
        print('%-16s 每字样式 %5.1f ms  p50 %d' % (d['label'], d['stylePerKey'], d['p50']))
