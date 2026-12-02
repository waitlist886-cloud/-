#!/usr/bin/env python3
# 规则之书的数据（12-03）：条目单子加成稿 → 底稿/门面/共用/data/rule/。
#   python -I -X utf8 底稿/规则之书/build_book.py [--stat]
# 出的东西：
#   index.json      章、组、每条的名字、别名、一句话、档、扩展包、写没写；名词表；组徽的格号。书一开就取。
#   c_<章>.json     这一章各条的正文（怎么用、例子、剧透、相关，器物另有品阶、纪元、来历）。翻到那一章才取，搜正文时在后台取齐。
#   c_truth.json    真相那一章和真相档的名词，点了第二道开关确认以后才取。
# 没写出来的条照样占位（w:0），页面上是“这一条还在写”。成稿改了、单子改了，重跑这一支再 sync.py copy。
# 出处、给写手的提示不进数据。正文是成稿的 Markdown 转的 HTML（段、表、粗体、列表），页面照原样放，别的标签一律转义。
import collections
import glob
import html
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import write as W  # noqa: E402

OUT = os.path.join(ROOT, '底稿', '门面', '共用', 'data', 'rule')
ART = os.path.join(ROOT, '底稿', '门面', '共用', 'assets', 'rule')
NL = chr(10)

# 章：键、层名、章名、副题、一段话。次序就是目录的次序。
CHAPS = [
    ('intro', '入门', '入门', '推门以前', '头一回来，从这里读起。这张卡是什么，怎么开始，一轮怎么玩，手边有哪些开关。五分钟看完，剩下的用到哪条查哪条。'),
    ('rule', '规矩', '规则', '路上用得着的', '角色身上的数、一件事成不成、怎么变强、跟人怎么处、钱和东西、委托和迷宫、赶路、安家、信神、手艺。日常玩的时候翻得最多的一章。'),
    ('deep', '深处', '深处', '走远了才碰到的', '传奇、史诗战、神之领域、真龙、十兆。玩到中后期才用得上，早早读了也不碍事。'),
    ('world', '世界', '世界', '脚下这颗星', '奥尔德兰有多大，魔法和科技是怎么回事，神、种族、命路、流派、迷宫，还有眼下的国与势力。'),
    ('era', '纪元', '纪元', '五段年月', '每一纪的钱、历法、地图、势力和规矩都不一样。你在哪一纪开局，就翻哪一纪。'),
    ('relic', '器物', '器物', '有名字的东西', '遗物、神器和有来历的名器。每一件写它做得到什么、是哪一纪的东西、从哪里来。'),
    ('truth', '真相', '真相', '最后才该知道的', '世界的底。这是整个故事最后才该知道的事，顶上第二道开关开了才看得到。'),
]
GROUP_ORDER = {'器物': ['月银纪', '纷争纪', '山铜纪', '迷宫纪', '凡世至强与传奇']}
TIER = {'明面': 0, '剧透': 1, '真相': 2}
# 收稿时改的档：笔记标的是剧透，整条讲的其实是真相层的事（见 收稿改动.py 开头）
TIER_FIX = {'千风之种': '真相'}
# 12-03 用户定：书里那一层叫“规则”不叫“规矩”。单子和成稿里的层名、条名照旧（内部的键），页面上显示的章名和条名换；正文里当寻常话用的“规矩”不动
SHOW = lambda n: n.replace('规矩', '规则')
ESC = html.escape


def inline(s):
    s = ESC(s.replace('`', ''), quote=False)      # 成稿里偶尔带 Markdown 的反引号，页面上不要
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return s


def md(text):
    """成稿里一栏的 Markdown → HTML：空行分段，| 起头的是表，- 或 1. 起头的是列表。"""
    out = []
    lines = [l.rstrip() for l in (text or '').split(NL)]
    i = 0
    while i < len(lines):
        l = lines[i].strip()
        if not l:
            i += 1
            continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip())
                i += 1
            cells = [[c.strip() for c in r.strip('|').split('|')] for r in rows]
            cells = [c for c in cells if not all(re.fullmatch(r':?-{2,}:?', x or '-') for x in c)]
            if not cells:
                continue
            h = '<div class="rb-tw"><table><thead><tr>' + ''.join('<th>%s</th>' % inline(c) for c in cells[0]) + '</tr></thead><tbody>'
            for r in cells[1:]:
                h += '<tr>' + ''.join('<td>%s</td>' % inline(c) for c in r) + '</tr>'
            out.append(h + '</tbody></table></div>')
            continue
        m = re.match(r'(-|\d+[.、])\s+', l)
        if m:
            tag = 'ul' if m.group(1) == '-' else 'ol'
            items = []
            while i < len(lines):
                mm = re.match(r'\s*(-|\d+[.、])\s+(.*)', lines[i])
                if not mm:
                    break
                items.append(mm.group(2))
                i += 1
            out.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(x) for x in items), tag))
            continue
        para = [l]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith('|') and not re.match(r'\s*(-|\d+[.、])\s+', lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append('<p>%s</p>' % inline(''.join(para)))
    return ''.join(out)


def none(s):
    s = (s or '').strip()
    return '' if s in ('', '无', '无。', '没有', '暂无') else s


def split_bar(s):
    return [x.strip() for x in re.split(r'[｜|]', s or '') if x.strip() and x.strip() not in ('无', '无。')]


def main():
    es, by, src = W.load()
    drafts = {}
    for f in sorted(glob.glob(os.path.join(HERE, '成稿', '*.md'))):
        for k, v in W.parse(open(f, encoding='utf-8').read()).items():
            drafts.setdefault(k, v)

    chap_of = {c[1]: i for i, c in enumerate(CHAPS)}
    groups = [collections.OrderedDict() for _ in CHAPS]
    for e in es:
        groups[chap_of[e['层']]].setdefault(e['组'], [])
    for ci, c in enumerate(CHAPS):
        want = GROUP_ORDER.get(c[1])
        if want:
            groups[ci] = collections.OrderedDict((k, []) for k in sorted(groups[ci], key=lambda k: want.index(k) if k in want else 99))

    # 次序：章、组、单子里的先后
    order = sorted(range(len(es)), key=lambda i: (chap_of[es[i]['层']], list(groups[chap_of[es[i]['层']]]).index(es[i]['组']), i))
    ents, bodies, name_at = [], [dict() for _ in CHAPS], {}
    for n, i in enumerate(order):
        e = es[i]
        ci = chap_of[e['层']]
        gi = list(groups[ci]).index(e['组'])
        groups[ci][e['组']].append(n)
        d = drafts.get(e['名'])
        t = TIER.get(TIER_FIX.get(e['名'], e['档']), 0)
        row = {'n': SHOW(e['名']), 'c': ci, 'g': gi, 't': t, 'w': 1 if d else 0}
        if e.get('扩展'):
            row['x'] = e['扩展']
        if d:
            al = [a for a in split_bar(d.get('别名')) if a != e['名'] and a != SHOW(e['名'])]
            if al:
                row['a'] = al
            if t == 0:
                row['s'] = (d.get('一句话') or '').strip()
            if d.get('品阶'):
                row['k'] = d['品阶'].strip()
        ents.append(row)
        name_at[e['名']] = n
    alias_at = {}
    for n, r in enumerate(ents):
        for a in r.get('a', []):
            alias_at.setdefault(a, n)

    def find(name):
        return name_at.get(name, alias_at.get(name))

    gloss, gloss_truth, seen = [], [], set()
    for n, r in enumerate(ents):
        d = drafts.get(r['n'])
        if not d:
            continue
        b = {}
        if r['t'] > 0:
            b['s'] = (d.get('一句话') or '').strip()
        if 'k' in r:      # 器物
            b['era'] = (d.get('纪元') or '').strip()
            b['b'] = md(d.get('做得到什么'))
            b['o'] = md(d.get('来历'))
        else:
            b['b'] = md(d.get('怎么用'))
            if none(d.get('例子')):
                b['e'] = md(d.get('例子'))
        if none(d.get('剧透')):
            b['sp'] = md(d.get('剧透'))
        rel = []
        for x in split_bar(d.get('相关')):
            j = find(x)
            if j is not None and j != n and j not in rel:
                rel.append(j)
        if rel:
            b['r'] = rel
        bodies[r['c']][str(n)] = b
        for item in split_bar(d.get('名词')):
            m = re.match(r'(.+?)[＝=](.+)', item)
            if not m:
                continue
            k, v = m.group(1).strip(), m.group(2).strip()
            if k in seen or len(k) > 14:
                continue
            if r['t'] == 1:
                continue          # 剧透档的条，名词的解释也可能带剧透，不进公开的名词表
            seen.add(k)
            (gloss_truth if r['t'] == 2 else gloss).append([k, v, n])

    meds = {}
    mp = os.path.join(ART, 'meds.json')
    if os.path.exists(mp):
        mj = json.load(open(mp, encoding='utf-8'))
        meds = {k: mj['at'][v] for k, v in mj['of'].items() if v in mj['at']}
    # 章的副题和介绍照 界面字/界面字.json（apply_ui.py 管）；那一份里没有的才用上头 CHAPS 写的
    ui = {}
    up = os.path.join(HERE, '界面字', '界面字.json')
    if os.path.exists(up):
        ui = json.load(open(up, encoding='utf-8'))
    chaps = []
    for ci, c in enumerate(CHAPS):
        c = (c[0], c[1], c[2], ui.get('chap.%s.sub' % c[0], c[3]), ui.get('chap.%s.d' % c[0], c[4]))
        gs = []
        for g, ids in groups[ci].items():
            row = {'n': g, 'e': ids}
            if (c[1] + '｜' + g) in meds:
                row['m'] = meds[c[1] + '｜' + g]
            gs.append(row)
        chaps.append({'id': c[0], 'n': c[2], 'sub': c[3], 'd': c[4], 'g': gs,
                      'ban': 1 if os.path.exists(os.path.join(ART, 'ban_%s.webp' % c[0])) else 0})
    art = {k: 1 for k in ('hero', 'tome', 'seal_spoil', 'seal_truth', 'meds', 'ban_gloss') if os.path.exists(os.path.join(ART, k + '.webp'))}
    extra = {k: meds[k] for k in ('名词表', '检索', '扩展包') if k in meds}
    idx = {'v': 1, 'chaps': chaps, 'ents': ents, 'gloss': gloss, 'art': art, 'med': extra}

    if '--stat' in sys.argv:
        for ci, c in enumerate(CHAPS):
            ids = [n for g in groups[ci].values() for n in g]
            print(c[2], len(groups[ci]), '组', len(ids), '条，写了', sum(ents[n]['w'] for n in ids))
        print('名词', len(gloss), '真相档名词', len(gloss_truth))
        return
    os.makedirs(OUT, exist_ok=True)

    def dump(name, obj):
        p = os.path.join(OUT, name)
        json.dump(obj, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(name, os.path.getsize(p) // 1024, 'KB')

    dump('index.json', idx)
    for ci, c in enumerate(CHAPS):
        if c[0] == 'truth':
            dump('c_truth.json', {'e': bodies[ci], 'gloss': gloss_truth})
        else:
            dump('c_%s.json' % c[0], {'e': bodies[ci]})
    w = sum(r['w'] for r in ents)
    print('条', len(ents), '写了', w, '占位', len(ents) - w, '名词', len(gloss), '组徽', len(meds))


if __name__ == '__main__':
    main()
