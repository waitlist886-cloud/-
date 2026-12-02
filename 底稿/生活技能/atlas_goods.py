#!/usr/bin/env python3
# 门面「此刻」那一本的图鉴添一页：名产与名锅（12-01，生活技能 DLC 方向稿第十八节第 10 条）。
# 从 底稿/生活技能/成稿/ 的名产、锅火两份里抽，写进 底稿/门面/小样_此刻书/data/atlas.json 的 goods。
# 图标照背包那一套（底稿/状态栏/大框/bag_icons.py 的生活图标，认名字里的字，后认的盖先认的），图是图床上那一张 life.webp。
# 小样_此刻书/build_data.py 写完 atlas.json 以后会调它；单独跑：python -I -X utf8 底稿/生活技能/atlas_goods.py
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
ENT = os.path.join(HERE, '成稿')
ATLAS = os.path.join(ROOT, '底稿', '门面', '小样_此刻书', 'data', 'atlas.json')
HOST = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '图床', 'gh_st4_life.json')
sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', '大框'))
NL = chr(10)
SRC = [('名产_量产', '名产'), ('锅火_锅火炉台', '名锅与炉火')]
SKIP = ('【调用】', '> 触发')


def icon_order():
    import bag_icons as B
    cells = B.life_cells()
    seq = B._life_order([c for c in cells if c['cat'] == '材料'])
    for cat in B.LIFE_LATE:
        seq += B._life_order([c for c in cells if c['cat'] == cat])
    return seq


def icon_of(name, seq):
    hit = None
    for c in seq:
        if any(w in name for w in c['w']) and (not c['also'] or any(w in name for w in c['also'])):
            hit = c
    return [hit['x'], hit['y']] if hit else None


def parse(body):
    lines = [l for l in body.split(NL)[1:] if l.strip() and not l.startswith(SKIP)]
    what, sec, tr = '', [], []
    for l in lines:
        if l.startswith('【'):
            tr.append(l.strip())
            continue
        m = re.match(r'^([^｜：:]{1,8})[｜：:](.*)$', l)
        if m and m.group(2).strip():
            sec.append([m.group(1).strip(), m.group(2).strip()])
        elif not what and not m:
            what = l.strip()
    return what, sec[:8], tr[:12]


def goods():
    seq = icon_order()
    out = []
    for fn, kind in SRC:
        t = open(os.path.join(ENT, fn + '.md'), encoding='utf-8').read()
        for blk in t.split(NL + '## ')[1:]:
            head = blk.split(NL)[0]
            m = re.match(r'^迷宫纪·生活｜[^·]+·(.+)$', head)
            if not m:
                continue
            n = m.group(1).strip()
            what, sec, tr = parse(blk)
            x = dict(n=n, kind=kind, what=what, sec=sec, tr=tr, at=['now'])
            ic = icon_of(n, seq) or icon_of(' '.join(s[1] for s in sec[:1]) + what, seq)
            if ic:
                x['ic'] = ic
            out.append(x)
    return out


def apply(path=ATLAS):
    a = json.load(open(path, encoding='utf-8'))
    a['goods'] = goods()
    a['lifeimg'] = json.load(open(HOST, encoding='utf-8'))['life.webp']['url']
    json.dump(a, open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    print('atlas.json：名产与名锅', len(a['goods']), '（带图标的', sum(1 for g in a['goods'] if g.get('ic')), '）')


if __name__ == '__main__':
    apply()
