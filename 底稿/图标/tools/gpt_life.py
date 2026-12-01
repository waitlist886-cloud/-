#!/usr/bin/env python3
# 生活技能 DLC 的背包图标（12-01，方向稿 生活技能DLC_方向稿.md 第十四节第 4 小节）：料理、食材、材料、器具、家具、兵器装备，十六张、一张十二样，192 格。
# 画法、品红平底、抠图、切格照 gpt_generic.py（通用 144 格那一套），这里只换资料、格号（L001 起）和输出目录。
# 资料 底稿/图标/life/sheets.json（一张一节：title、cat、note、theme、items 十二样各有 name、words、look）。
#   <ComfyUI 的 python> 底稿/图标/tools/gpt_life.py list           照资料写 底稿/图标/life/清单.tsv
#   <ComfyUI 的 python> 底稿/图标/tools/gpt_life.py check          跟现有的通用图标（bag_icons 的 NAMES、LATE、WEAPONS）比认它的字，写 底稿/图标/life/抢字.md
#   CODEX_HOME=… <ComfyUI 的 python> 底稿/图标/tools/gpt_life.py gen 张名…    出图，写 out/图标_生活_12-01/sheet_<张名>.png，已有的不重出
#   CODEX_HOME=… <ComfyUI 的 python> 底稿/图标/tools/gpt_life.py one 格号…    某一格画坏了整格单出一张（先改资料里那一格的 look），写 fix_<格号>.png，cut 时盖掉拼图里那一格
#   <ComfyUI 的 python> 底稿/图标/tools/gpt_life.py cut            抠底、切格：格/LNNN.png（192 方格）、life.webp（12 列 16 行，一格 128，没出的张空着）、总览.jpg、对照.jpg
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import gpt_generic as G   # noqa: E402  STYLE、GRID、prompt、key、cut_sheet、fit 都照它

DATA = os.path.join(ROOT, '底稿', '图标', 'life', 'sheets.json')
TSV = os.path.join(ROOT, '底稿', '图标', 'life', '清单.tsv')
CONF = os.path.join(ROOT, '底稿', '图标', 'life', '抢字.md')
OUT = os.path.join(ROOT, 'out', '图标_生活_12-01')
BAGI = os.path.join(ROOT, 'out', '第三轮_背包格子', '上传', 'bagi.webp')
COLS, ROWS = G.COLS, G.ROWS
CELL, BOX = G.CELL, G.BOX


def load():
    return json.load(open(DATA, encoding='utf-8'))


def cells(data):
    n = 0
    for row, (k, s) in enumerate(data.items()):
        for col, it in enumerate(s['items']):
            n += 1
            yield 'L%03d' % n, k, row, col, s, it


def write_list():
    data = load()
    with open(TSV, 'w', encoding='utf-8', newline='\n') as f:
        f.write('格号\t张\t行\t列\t中文名\t认它的字\t类别\t英文外观\n')
        for g, k, row, col, s, it in cells(data):
            f.write('\t'.join([g, k, str(row), str(col), it['name'], it['words'], s['cat'], it['look']]) + '\n')
    n = sum(len(s['items']) for s in data.values())
    print('清单', n, '格 →', TSV)


def words_of(w):
    """认它的字 → (单认的字, 组合)：括号里的说明拿掉；写成“形制＋材质”的是组合，名字里两头各有一个才认。"""
    w = re.sub(r'（[^）]*）', '', w)
    if '＋' in w:
        a, b = w.split('＋')
        return [], (a.split('、'), b.split('、'))
    return [x for x in w.split('、') if x], None


def existing():
    """现有图标认名字的字：(格子的叫法, 字)。旧 72 格写成 旧(列,行)，144 格写成 gNNN。"""
    sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', '大框'))
    import bag_icons as B
    gname = {}
    for g, k, row, col, s, it in G.cells(G.load()):
        gname[(col, B.G0 + row)] = g + ' ' + it['name']

    def lab(xy):
        return gname.get(tuple(xy), '旧72格(%d,%d)' % tuple(xy))
    out = []
    for e in B.NAMES + B.LATE:
        if len(e) > 2:   # 要两样字一起才认的，单字不算抢
            continue
        for w in e[1]:
            out.append((lab(e[0]), w, 'NAMES' if e in B.NAMES else 'LATE'))
    for col, ws, _ in B.WEAPONS:
        for w in ws:
            out.append(('兵器第 %d 列（寻常、精良、附魔三行）' % col, w, 'WEAPONS'))
    # 通用清单上写了、样式里没接的字也算（往后接的时候别撞）
    have = {(lab, w) for lab, w, _ in out}
    for g, k, row, col, s, it in G.cells(G.load()):
        if '＋' in it['words']:
            continue
        for w in re.sub(r'（[^）]*）', '', it['words']).split('、'):
            if w and (g + ' ' + it['name'], w) not in have:
                out.append((g + ' ' + it['name'], w, '通用清单.tsv'))
    return out


def check():
    data = load()
    ex = existing()
    same, grab, refine, inner = [], [], [], []
    mine = []
    for g, k, row, col, s, it in cells(data):
        single, combo = words_of(it['words'])
        for w in single:
            mine.append((g + ' ' + it['name'], w))
    for who, w in mine:
        for lab, e, src in ex:
            if w == e:
                same.append((who, w, lab, src))
            elif w in e:
                grab.append((who, w, lab, e, src))
            elif e in w:
                refine.append((who, w, lab, e))
    for a, w1 in mine:
        for b, w2 in mine:
            if a != b and w1 in w2:
                inner.append((a, w1, b, w2))
    L = ['# 生活图标认它的字，跟现有图标比（gpt_life.py check 生成，%d 格）' % len(list(cells(data))), '',
         '认图标是样式里 `[data-n*="字"]`，后写的盖先写的。接进 bag_icons 时分两处放：',
         '- **材料（l9、l10）接在 NAMES 末尾、WEAPONS 之前**：星铁、龙鳞、黑曜这类单认的材质字放在兵器后头，会把“星铁长枪”“黑曜长剑”这些兵器认成锭和碎片（现有的 g094 山铜也是这么放的）。',
         '- **别的五类接在 LATE 后头、专属器物之前，次序：食材 → 器具 → 家具 → 兵器（形制＋材质）→ 料理**。食材在 NAMES 里会被 LATE 的「盐」盖掉；器具要盖住兵器的刀、锤、杖（厨刀、锻锤、擀面杖）；料理放最后，名字里带锅、桌、篮、葡萄、豆子的菜才认成菜。',
         '- 这样排，第三节列的内部先后都满足，第四节的细化都只管更细的那一截。', '']
    L.append('## 一、同一个字（现有那一格要让出来）')
    L += ['- %s 认「%s」，现有 %s（%s）也认，让给生活这一格' % x for x in same] or ['- 没有']
    L.append('')
    L.append('## 二、生活的字更短、会把现有格子认的名字抢走（要改字或让）')
    L += ['- %s 认「%s」，会抢 %s 的「%s」（%s）' % x for x in grab] or ['- 没有']
    L.append('')
    L.append('## 三、生活这一批内部：短字的那一格要排在前头（长的盖短的）')
    L += ['- %s「%s」排在 %s「%s」前头' % x for x in inner] or ['- 没有']
    L.append('')
    L.append('## 四、细化（生活的字包着现有的字，接在后头就只管更细的那一截，不算抢）')
    L += ['- %s「%s」⊃ %s「%s」' % x for x in refine]
    open(CONF, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
    print('同字', len(same), '抢', len(grab), '内部先后', len(inner), '细化', len(refine), '→', CONF)
    for x in same:
        print('  同字', *x)
    for x in grab:
        print('  抢', *x)


def gen(names):
    import gpt_gen
    data = load()
    os.makedirs(OUT, exist_ok=True)

    def job(k):
        try:
            return gpt_gen.gen(os.path.join(OUT, 'sheet_' + k), G.prompt(data[k]))
        except Exception as x:
            return '没成：%s' % str(x)[:300]

    with ThreadPoolExecutor(3) as ex:
        for k, r in zip(names, ex.map(job, names)):
            print(k, r, flush=True)


def one(gs):
    import gpt_gen
    data = load()
    table = {g: (s, it) for g, k, row, col, s, it in cells(data)}
    os.makedirs(OUT, exist_ok=True)

    def job(g):
        s, it = table[g]
        pr = G.STYLE.replace('A sheet of item icons', 'One item icon') + s['theme'].replace('All twelve are', 'It is one of a set of') + ' ' + G.SOLO + 'The object: ' + it['look'] + '.'
        try:
            return gpt_gen.gen(os.path.join(OUT, 'fix_' + g), pr)
        except Exception as x:
            return '没成：%s' % str(x)[:300]

    with ThreadPoolExecutor(3) as ex:
        for g, r in zip(gs, ex.map(job, gs)):
            print(g, r, flush=True)


def solo(path):
    c = G.key(path)
    bb = c.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
    return c.crop(bb) if bb else c


def cut(names):
    from PIL import Image, ImageDraw, ImageFont
    data = load()
    os.makedirs(os.path.join(OUT, '格'), exist_ok=True)
    rows = list(data)
    sprite = Image.new('RGBA', (CELL * COLS * ROWS, CELL * len(rows)), (0, 0, 0, 0))
    T, LBL = 132, 34
    have = [k for k in rows if os.path.exists(os.path.join(OUT, 'sheet_%s.png' % k))]
    over = Image.new('RGB', (T * 12 + 16, (T + LBL) * max(1, len(have)) + 16), (38, 40, 52))
    dr = ImageDraw.Draw(over)
    font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 13)
    small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 11)
    done = 0
    for g, k, row, col, s, it in cells(data):
        p = os.path.join(OUT, 'sheet_%s.png' % k)
        if not os.path.exists(p):
            continue
        orow = have.index(k)
        x, y = 8 + col * T, 8 + orow * (T + LBL)
        dr.rounded_rectangle((x + 3, y + 3, x + T - 3, y + T - 3), 10, fill=(74, 78, 98))
        dr.text((x + 6, y + T - 1), g, font=small, fill=(150, 156, 180))
        room = T - 44   # 名字太长的缩一号，再长就折两行，别叠到下一格
        nm = it['name']
        if dr.textlength(nm, font=font) <= room:
            dr.text((x + 40, y + T - 3), nm, font=font, fill=(226, 224, 214))
        elif dr.textlength(nm, font=small) <= room:
            dr.text((x + 40, y + T - 1), nm, font=small, fill=(226, 224, 214))
        else:
            cut_at = max(i for i in range(1, len(nm)) if dr.textlength(nm[:i], font=small) <= room)
            dr.text((x + 40, y + T - 4), nm[:cut_at], font=small, fill=(226, 224, 214))
            dr.text((x + 40, y + T + 9), nm[cut_at:], font=small, fill=(226, 224, 214))
        if col == 0 and (not names or k in names or not all(os.path.exists(os.path.join(OUT, '格', 'L%03d.png' % (row * 12 + i + 1))) for i in range(12))):
            crops, warn = G.cut_sheet(p)
            for w in warn:
                print(k, w)
            for i, c in enumerate(crops):
                fx = os.path.join(OUT, 'fix_L%03d.png' % (row * 12 + i + 1))
                if os.path.exists(fx):
                    c = solo(fx)
                G.fit(c, BOX, 12).save(os.path.join(OUT, '格', 'L%03d.png' % (row * 12 + i + 1)))
        gp = os.path.join(OUT, '格', g + '.png')
        if os.path.exists(gp):
            c = Image.open(gp).convert('RGBA')
            bb = c.getchannel('A').getbbox()
            c = c.crop(bb) if bb else None
            sprite.alpha_composite(G.fit(c, CELL, 10), (col * CELL, row * CELL))
            ic = G.fit(c, T - 14, 10)
            over.paste(ic, (x + 7, y + 7), ic)
            done += 1
    sprite.save(os.path.join(OUT, 'life.webp'), quality=82, method=6, alpha_quality=90)
    over.save(os.path.join(OUT, '总览.jpg'), quality=90)
    print('切了', done, '格；life.webp', sprite.size, os.path.getsize(os.path.join(OUT, 'life.webp')) // 1024, 'KB；总览.jpg', over.size)
    compare(have)


def compare(have):
    """新出的几张和 bagi 里吃喝的两行（旧 72 格第 3 行、通用 144 格的药剂与食物）并排，看画风接不接得上。底色照背包格子的品阶底（寻常的灰蓝）。"""
    from PIL import Image, ImageDraw, ImageFont
    data = load()
    bagi = Image.open(BAGI).convert('RGBA')
    c0 = bagi.width // 12
    T, LW = 120, 150
    font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
    small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 11)
    rows = [('现有·旧 72 格第 3 行', [bagi.crop((i * c0, 2 * c0, (i + 1) * c0, 3 * c0)) for i in range(12)], None),
            ('现有·通用 f1 药与食', [bagi.crop((i * c0, 14 * c0, (i + 1) * c0, 15 * c0)) for i in range(12)], None)]
    for k in have:
        r = list(data).index(k)
        ims = []
        for i in range(12):
            gp = os.path.join(OUT, '格', 'L%03d.png' % (r * 12 + i + 1))
            ims.append(Image.open(gp).convert('RGBA') if os.path.exists(gp) else None)
        rows.append(('新·%s %s' % (k, data[k]['title']), ims, [it['name'] for it in data[k]['items']]))
    H = T + 22
    img = Image.new('RGB', (LW + T * 12 + 12, H * len(rows) + 12), (34, 36, 48))
    dr = ImageDraw.Draw(img)
    for j, (lab, ims, nm) in enumerate(rows):
        y = 6 + j * H
        dr.text((8, y + T // 2 - 10), lab, font=font, fill=(230, 226, 210))
        for i, im in enumerate(ims):
            x = LW + i * T
            dr.rounded_rectangle((x + 4, y + 4, x + T - 4, y + T - 4), 10, fill=(92, 98, 122))
            if im is not None:
                bb = im.getchannel('A').getbbox()
                ic = G.fit(im.crop(bb) if bb else im, T - 14, 10)
                img.paste(ic, (x + 7, y + 7), ic)
            if nm:
                dr.text((x + 8, y + T - 2), nm[i], font=small, fill=(180, 184, 200))
    img.save(os.path.join(OUT, '对照.jpg'), quality=90)
    print('对照.jpg', img.size)


if __name__ == '__main__':
    cmd, names = (sys.argv[1:2] or ['list'])[0], sys.argv[2:]
    {'list': lambda: write_list(), 'check': lambda: check(), 'gen': lambda: gen(names or list(load())),
     'one': lambda: one(names), 'cut': lambda: cut(names), 'prompt': lambda: print(G.prompt(load()[names[0]]))}.get(cmd, lambda: sys.exit('用法见文件头'))()
