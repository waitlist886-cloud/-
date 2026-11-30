#!/usr/bin/env python3
# 月银纪那一本图鉴「主线对手」的图（11-30）：照 小样_月银纪书/src/rivals.json，
#   人：out/立绘_<纪>/<键>/cell_battle.png（立绘战斗格，透明底 640×960）→ assets/rv/<键>.webp（透明，原尺寸）
#   兽：out/门面_月银纪对手/<id>.png（原画）→ assets/rv/<id>.webp（宽 800，2:3）
# 要带 PIL 的 Python。跑完再 build_atlas.py moon、prep_atlas_thumbs.py moon。
#   python -I -X utf8 底稿/立绘/月银纪对手_11-30/prep_rivals.py
import json
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
COMFY = os.path.join(ROOT, '底稿', '状态栏', 'comfy')
BOOK = os.path.join(ROOT, '底稿', '门面', '小样_月银纪书')
SETS = {'ge': '月银纪史诗', 'zg': '诸国期', 'sa': '萨尔维斯'}
OUT = os.path.join(BOOK, 'assets', 'rv')
os.makedirs(OUT, exist_ok=True)
n = 0
for r in json.load(open(os.path.join(BOOK, 'src', 'rivals.json'), encoding='utf-8'))['rivals']:
    k = r['key']
    if r.get('beast'):
        src = os.path.join(COMFY, 'out', '门面_月银纪对手', k + '.png')
    else:
        src = os.path.join(COMFY, 'out', '立绘_' + SETS[k[:2]], k, 'cell_battle.png')
    if not os.path.exists(src):
        print('没有图', r['n'], src)
        continue
    im = Image.open(src)
    if r.get('beast'):
        im = im.convert('RGB')
        w = 800
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(os.path.join(OUT, k + '.webp'), 'WEBP', quality=82, method=6)
    else:
        im = im.convert('RGBA')
        im.save(os.path.join(OUT, k + '.webp'), 'WEBP', quality=85, method=6)
    n += 1
print('烘了', n, '张 →', OUT)
