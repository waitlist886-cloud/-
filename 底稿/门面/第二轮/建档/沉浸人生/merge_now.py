#!/usr/bin/env python3
# 沉浸人生·迷宫纪1001年：把 成稿_1001.json 并进 小样_外壳/data/life.json 的 eras.now（整段替掉，别的纪一个字不动）。
#   python -I -X utf8 底稿/门面/第二轮/建档/沉浸人生/merge_now.py            只核对、报差别
#   python -I -X utf8 底稿/门面/第二轮/建档/沉浸人生/merge_now.py --apply    写 life.json
# life.json 是手排的（一项一行），这一支只换 "now": [ … ] 那一截，照同样的排法写；about 那一句末尾补一句沉浸人生的字段。
# 收稿时统一的字（NORM）：gain 里“多不少”写成“多了不少”。
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
SRC = os.path.join(HERE, '成稿_1001.json')
LIFE = os.path.join(FRONT, '小样_外壳', 'data', 'life.json')
BUILD = os.path.join(FRONT, '小样_外壳', 'data', 'build.json')
APPLY = '--apply' in sys.argv
LAYERS = ['birth', 'home', 'child', 'youth', 'depart']
ORDER = ['id', 't', 'd', 'by', 'race', 'gain', 'sheet', 'st', 'al', 'sk', 'item', 'contact', 'hook', 'tilt', 'tier', 'age', 'wish', 'place']
NORM = [('多不少', '多了不少')]
ABOUT_ADD = ('此刻（迷宫纪1001年）那一段是沉浸人生（11-30，成稿 第二轮/建档/沉浸人生/成稿_1001.json，merge_now.py 并进来）：'
             '每项多 id（配图 lifenow_<章>_<id>）、gain（牌上给玩家看的一句收益）、item、contact、hook（进凭证【六】那一节）、'
             'tilt（第八步抽命星时名字带这些字的星多出一点）、by（照出生地的 id 换的 d）、race（照种族换的 d），sk 是本事的整名。')

d = json.load(open(SRC, encoding='utf-8'))
B = json.load(open(BUILD, encoding='utf-8'))
per = B['eras']['maze']['periods'][-1]
SK = [s if isinstance(s, str) else s.get('s') for s in per['skills']]
RACES = set(per['races'])
TIERS = {'启源·初识', '启源·凝华', '启源·临界', '共鸣·寻音', '共鸣·织理', '共鸣·破障'}
BAD_PUNCT = re.compile(r'——|—|；|！|…|\.\.\.')

err = []
births = [o['id'] for o in d['birth']]


def norm(s):
    for a, b in NORM:
        s = s.replace(a, b)
    return s


def walk_text(x, where):
    if isinstance(x, str):
        if BAD_PUNCT.search(x):
            err.append(f'{where} 带了禁用的标点：{x}')
        for w in ('一丝', '一抹', '宿命', '月亮', '月光', '客栈', '掌柜', '时辰', '银子'):
            if w in x:
                err.append(f'{where} 带了禁词 {w}：{x}')
    elif isinstance(x, dict):
        for k, v in x.items():
            walk_text(v, f'{where}.{k}')
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk_text(v, f'{where}[{i}]')


seg = {'name': d['name'], 'say': d['say'], 'intro': d['intro']}
for L in LAYERS:
    out = []
    ids = set()
    for o in d[L]:
        if o['id'] in ids:
            err.append(f'{L} 重了 id {o["id"]}')
        ids.add(o['id'])
        for s in o.get('sk', []):
            if s not in SK:
                err.append(f'{L}.{o["id"]} 本事不在此刻的名单里：{s}')
        for k in o.get('by', {}):
            if L not in ('home', 'child', 'youth'):
                err.append(f'{L}.{o["id"]} 这一层不该有 by')
            if k not in births:
                err.append(f'{L}.{o["id"]} by 的出生地 id 不认得：{k}')
        for k in o.get('race', {}):
            if k not in RACES:
                err.append(f'{L}.{o["id"]} race 的种族键不认得：{k}')
        if L == 'depart' and o.get('tier') not in TIERS:
            err.append(f'{L}.{o["id"]} tier 不认得：{o.get("tier")}')
        if 'gain' in o:
            o['gain'] = norm(o['gain'])
        walk_text(o, f'{L}.{o["id"]}')
        extra = [k for k in o if k not in ORDER]
        if extra:
            err.append(f'{L}.{o["id"]} 有不认得的字段：{extra}')
        out.append({k: o[k] for k in ORDER if k in o})
    seg[L] = out
walk_text(d['say'], 'say')
walk_text(d['intro'], 'intro')


def jd(x):          # { "a": 1, "b": [..] } 照 life.json 的手排样子：花括号里外各一个空格
    s = json.dumps(x, ensure_ascii=False, separators=(', ', ': '))
    return re.sub(r'\{(?=\S)', '{ ', re.sub(r'(?<=\S)\}', ' }', s))


lines = ['    "now": [', '      {', f'        "name": {json.dumps(seg["name"], ensure_ascii=False)},',
         f'        "say": {jd(seg["say"])},', f'        "intro": {jd(seg["intro"])},']
for i, L in enumerate(LAYERS):
    lines.append(f'        "{L}": [')
    for k, o in enumerate(seg[L]):
        lines.append('          ' + jd(o) + (',' if k < len(seg[L]) - 1 else ''))
    lines.append('        ]' + (',' if i < len(LAYERS) - 1 else ''))
lines += ['      }', '    ]']
block = '\n'.join(lines)

t = open(LIFE, encoding='utf-8').read()
m = re.search(r'\n    "now": \[\n.*?\n    \]\n  \}\n\}\s*$', t, re.S)
if not m:
    sys.exit('life.json 里找不到 "now" 那一截（要是末一纪），不改。')
old = json.loads(t)
nt = t[:m.start()] + '\n' + block + '\n  }\n}\n'
if ABOUT_ADD not in nt:
    nt = nt.replace(old['about'], old['about'] + ABOUT_ADD, 1)
new = json.loads(nt)
for k in old['eras']:
    if k != 'now' and old['eras'][k] != new['eras'][k]:
        err.append(f'别的纪 {k} 变了')
if new['eras']['now'] != [seg]:
    err.append('拼回去的 now 跟成稿对不上')

for L in LAYERS:
    print(L, len(seg[L]), '项', ' '.join(o['id'] for o in seg[L]))
print('改了 gain 的字：', sum(1 for L in LAYERS for o in d[L] if '多了不少' in o.get('gain', '')))
if err:
    print('不对的', len(err))
    for e in err:
        print(' ', e)
    sys.exit(1)
print('核对 0 不对')
if APPLY:
    open(LIFE, 'w', encoding='utf-8', newline='\n').write(nt)
    print('写了', LIFE)
else:
    print('没写（加 --apply 才写）')
