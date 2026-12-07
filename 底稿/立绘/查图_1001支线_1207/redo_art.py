#!/usr/bin/env python3
# 12-07 1001 支线人物立绘独立查图以后的重出（结果_GH.md、结果_IJ.md；用户回“照倾向定”）。
# 只追明显的毛病：四位的艺术照整张重出（莉拉竖瞳、米拉贝尔四根指头、杜尔卡两把钥匙、埃莉泽旗上像月牙），希格露恩正装格左边两小块碎屑擦掉。
# 小毛病那一档和安洁的发饰（三张一致）不追。
#   python -I -X utf8 底稿/立绘/查图_1001支线_1207/redo_art.py prep     资料里补 art_extra，旧艺术照挪进备选，擦碎屑（要带 PIL 的 python）
#   python -X utf8 底稿/状态栏/comfy/gpt_sheet.py t_lila t_mirabel t_durka t_elise      缺艺术照的那四位重出
#   CAST_BAKE=v3 <ComfyUI 的 python> 底稿/状态栏/comfy/cast_bake.py t_lila t_mirabel t_durka t_elise t_sigrun
import io
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
COMFY = os.path.join(ROOT, '底稿', '状态栏', 'comfy')
OUT = os.path.join(COMFY, 'out', '立绘_v3')
BAK = os.path.join(COMFY, 'out', '立绘_v3_备选')
TAG = '查图前_1207'
EXTRA = {
    't_lila': 'Her pupils are round, ordinary human pupils; NOT slit, NOT cat-like, NOT vampire eyes.',
    't_mirabel': 'The reaching hand is drawn correctly with FIVE digits, a thumb and four fingers, all clearly separated. Her ears are short but clearly pointed at the tip.',
    't_durka': 'There is only ONE key in the picture: the key he raises is the same key from his neck chain, pulled up on its chain; nothing hangs at his chest.',
    't_elise': 'The flag emblem is a broad square sail seen from the front, billowing like a rounded rectangle, above a spiral drill bit. NOT a crescent, NOT an arc, no letter shapes.',
}
CRUMB = ('t_sigrun', 'cell_formal.png', (80, 455, 112, 532))     # 结果_IJ：x 88 到 103、y 467 到 522，四周放宽几个像素


def prep():
    left = dict(EXTRA)
    for f in 'GHIJ':
        p = os.path.join(COMFY, 'cast', 'cast_%s.json' % f)
        d = json.load(io.open(p, encoding='utf-8'))
        hit = 0
        for c in d:
            x = left.pop(c['en'], None)
            if x and x not in c.get('art_extra', ''):
                c['art_extra'] = (c.get('art_extra', '') + ' ' + x).strip()
                hit += 1
        if hit:
            json.dump(d, io.open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
            io.open(p, 'a', encoding='utf-8', newline='\n').write('\n')
            print('资料', os.path.basename(p), '补了', hit, '位')
    assert not left, left
    for k in EXTRA:
        dst = os.path.join(BAK, k, TAG)
        os.makedirs(dst, exist_ok=True)
        for n in ('art.png', 'art.log'):
            s = os.path.join(OUT, k, n)
            if os.path.exists(s) and not os.path.exists(os.path.join(dst, n)):
                shutil.move(s, os.path.join(dst, n))
                print('挪走', k, n)
    from PIL import Image
    k, n, box = CRUMB
    src = os.path.join(OUT, k, n)
    dst = os.path.join(BAK, k, TAG)
    os.makedirs(dst, exist_ok=True)
    if not os.path.exists(os.path.join(dst, n)):
        shutil.copy(src, os.path.join(dst, n))
    im = Image.open(src).convert('RGBA')
    px = im.load()
    cnt = 0
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if px[x, y][3]:
                px[x, y] = (0, 0, 0, 0)
                cnt += 1
    assert cnt < 400, ('擦的像素太多，不像碎屑', cnt)
    im.save(src)
    print('擦碎屑', k, n, cnt, '个像素')


if __name__ == '__main__':
    if sys.argv[1:2] == ['prep']:
        prep()
