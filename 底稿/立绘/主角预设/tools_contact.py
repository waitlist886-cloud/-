# 主角预设查图的总览（11-30）：一族一张，本人的设定图（sheet.png）缩小排成格，底下写键；战斗装一人一张（23 格）。
#   python -X utf8 底稿/立绘/主角预设/tools_contact.py
import os, glob, json, re, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.getcwd()
SRC = os.path.join(ROOT, '底稿/状态栏/comfy/out/立绘_主角')
OUT = os.path.join(ROOT, '底稿/状态栏/comfy/out/主角查图_1130')
os.makedirs(OUT + '/战斗装', exist_ok=True)
try:
    FONT = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 22)
except Exception:
    FONT = ImageFont.load_default()
names = {}
for f in glob.glob(os.path.join(ROOT, '底稿/状态栏/comfy/cast/主角/*.json')):
    for e in json.load(open(f, encoding='utf-8')):
        names[e['en']] = e['name']
dirs = sorted(d for d in os.listdir(SRC) if d.startswith('pc_'))
by = {}
for d in dirs:
    race = re.match(r'pc_([a-z]+)_', d).group(1)
    by.setdefault(race, []).append(d)
for race, ds in by.items():
    base = [d for d in ds if os.path.exists(os.path.join(SRC, d, 'faces.png'))]
    other = [d for d in ds if d not in base]
    for tag, lst in (('本人', base), ('换族属', other)):
        if not lst:
            continue
        tw, th = 900, 520
        cols = 3
        rows = (len(lst) + cols - 1) // cols
        im = Image.new('RGB', (cols * tw, rows * (th + 30)), (40, 40, 48))
        dr = ImageDraw.Draw(im)
        for i, d in enumerate(lst):
            p = os.path.join(SRC, d, 'sheet.png')
            if not os.path.exists(p):
                continue
            s = Image.open(p).convert('RGB')
            s.thumbnail((tw, th))
            x, y = (i % cols) * tw, (i // cols) * (th + 30)
            im.paste(s, (x, y + 30))
            dr.text((x + 6, y + 2), '%s %s' % (d, names.get(d, '')), fill=(255, 230, 160), font=FONT)
        im.save(os.path.join(OUT, '%s_%s.jpg' % (race, tag)), quality=82)
    for d in base:
        cells = sorted(glob.glob(os.path.join(SRC, d, 'cell_b_*.png')))
        if not cells:
            continue
        cw, ch = 260, 390
        cols = 8
        rows = (len(cells) + cols - 1) // cols
        im = Image.new('RGB', (cols * cw, rows * (ch + 24)), (40, 40, 48))
        dr = ImageDraw.Draw(im)
        for i, c in enumerate(cells):
            s = Image.open(c).convert('RGBA')
            bg = Image.new('RGBA', s.size, (70, 70, 80, 255)); bg.alpha_composite(s); s = bg.convert('RGB')
            s.thumbnail((cw, ch))
            x, y = (i % cols) * cw, (i // cols) * (ch + 24)
            im.paste(s, (x, y + 24))
            dr.text((x + 4, y + 2), os.path.basename(c)[7:-4], fill=(255, 230, 160), font=FONT)
        im.save(os.path.join(OUT, '战斗装', '%s.jpg' % d), quality=80)
print('写到', OUT)
