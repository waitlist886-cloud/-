#!/usr/bin/env python3
# 12-03 装备三层补的四张图标（sheets.json 的 q1 到 q4，四十八格）：切格、拼成单独一张 gear.webp（12 列 4 行，一格 112），另出一张带名字的总览。
#   <ComfyUI 的 python> 底稿/图标/tools/bake_gear.py
#   出：out/图标_装备_12-03/gear.webp（上图床用）、总览.jpg（给人看）、格/<张>_<序>.png
# 不并进 bagi.webp：那一张 12 列 18 行的行数写在样式里，老卡钉着它的提交。gear.webp 另挂一张（样式里 --isp 换图，跟 life.webp 一个做法），
# 认的字和格子在 底稿/状态栏/大框/bag_icons.py 的 GEAR（读 sheets.json 的 words）。
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import gpt_generic as G   # noqa: E402
from PIL import Image, ImageDraw, ImageFont   # noqa: E402

KEYS = ['q1', 'q2', 'q3', 'q4']
OUT = os.path.join(G.ROOT, 'out', '图标_装备_12-03')
CELL = 112


def main():
    data = G.load()
    os.makedirs(os.path.join(OUT, '格'), exist_ok=True)
    sprite = Image.new('RGBA', (CELL * 12, CELL * len(KEYS)), (0, 0, 0, 0))
    T, LBL = 132, 34
    over = Image.new('RGB', (T * 12 + 16, (T + LBL) * len(KEYS) + 16), (38, 40, 52))
    dr = ImageDraw.Draw(over)
    font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 13)
    for r, k in enumerate(KEYS):
        p = os.path.join(G.OUT, 'sheet_%s.png' % k)
        if not os.path.exists(p):
            print(k, '还没出图')
            continue
        crops, warn = G.cut_sheet(p)
        for w in warn:
            print(k, w)
        for i, c in enumerate(crops):
            cell = G.fit(c, G.BOX, 20)
            cell.save(os.path.join(OUT, '格', '%s_%02d.png' % (k, i + 1)))
            sprite.alpha_composite(cell.resize((CELL, CELL), Image.LANCZOS), (i * CELL, r * CELL))
            tile = Image.new('RGB', (T, T), (58, 62, 82))
            tile.paste(cell.resize((T - 8, T - 8), Image.LANCZOS), (4, 4), cell.resize((T - 8, T - 8), Image.LANCZOS))
            over.paste(tile, (8 + i * T, 8 + r * (T + LBL)))
            dr.text((8 + i * T + 6, 8 + r * (T + LBL) + T + 6), data[k]['items'][i]['name'], fill=(232, 226, 210), font=font)
    sprite.save(os.path.join(OUT, 'gear.webp'), 'WEBP', quality=78, method=6, alpha_quality=85)
    over.save(os.path.join(OUT, '总览.jpg'), quality=90)
    print(os.path.join(OUT, 'gear.webp'), os.path.getsize(os.path.join(OUT, 'gear.webp')) // 1024, 'KB')


if __name__ == '__main__':
    main()
