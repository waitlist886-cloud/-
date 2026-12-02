#!/usr/bin/env python3
# 12-02 前四纪地标原画提示词第二版：收稿、核、出页面的数据。
#   python -I -X utf8 底稿/地图/原画_四纪/提示词_第二版/make_data.py [--show 编号…]
# 读 交稿/<批名>.md，对着 画单_<纪名>.tsv 核，写 ../页面/prompts.json（一行一处，页面旁边的数据文件）。
# 核不过的那一处照旧进数据，问题印出来由人看；缺的、重的、认不出的也印。
import csv
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..'))
SRC = os.path.join(HERE, '交稿')
OUT = os.path.join(ART, '页面', 'prompts.json')
ERAS = ['月银纪', '纷争纪', '山铜纪', '迷宫纪前传']
NL = chr(10)
TAB = chr(9)

# 页面统一加的东西和卡里禁的东西，画面描述里不该有
HARD = ['moon', 'crescent', 'anime', 'ghibli', 'painterly', 'cinematic', 'concept art', '8k', 'masterpiece',
        '--', 'pagoda', 'torii', 'bamboo', 'neon', 'hologram', 'laser', 'spaceship', 'skyscraper']
# 容易把画面拉回现实老套样子的词，报出来看一眼
SOFT = ['lighthouse', 'beacon', 'searchlight', 'cathedral', 'pyramid', 'great wall', 'windmill', ' like ', 'as if', 'resembling']
LAYERS = ['foreground', 'middle ground', 'distant view']


def rows_of(ji):
    f = os.path.join(ART, '画单_%s.tsv' % ji)
    return list(csv.DictReader(open(f, encoding='utf-8'), delimiter=TAB))


def parse(path):
    s = open(path, encoding='utf-8').read().replace(chr(13), '')
    out = []
    blocks = re.split(r'^### ', s, flags=re.M)[1:]
    for b in blocks:
        head, _, rest = b.partition(NL)
        m = re.match(r'^([msbq]\d{3})[　 ]+(.+?)\s*$', head)
        if not m:
            out.append({'bad': '标题认不出：' + head[:40]})
            continue
        cn = re.search(r'^画面[：:]\s*(.+)$', rest, re.M)
        en = re.search(r'^```[a-z]*\n(.*?)\n```', rest, re.M | re.S)
        av = re.search(r'^不要[：:]\s*(.+)$', rest, re.M)
        out.append({'id': m.group(1), 'name': m.group(2).strip(),
                    'cn': cn.group(1).strip() if cn else '',
                    'en': ' '.join(en.group(1).split()) if en else '',
                    'avoid': av.group(1).strip().rstrip('.。') if av else ''})
    return out


def check(r):
    p = []
    low = ' ' + r['en'].lower() + ' '
    if not r['cn']:
        p.append('没有画面那一句')
    if not r['en']:
        p.append('没有英文')
        return p
    for w in LAYERS:
        if w not in low:
            p.append('缺 ' + w)
    for w in HARD:
        if re.search(r'(?<![a-z])' + re.escape(w) + r'(?![a-z])', low) or (w == '--' and '--' in low):
            p.append('禁词 ' + w)
    if re.search(r'[,.] no [a-z]', low) or low.startswith(' no '):
        p.append('正文里有 no X')
    n = len(r['en'].split())
    if n < 50 or n > 110:
        p.append('词数 %d' % n)
    if re.search(r'[一-鿿]', r['en']):
        p.append('英文里有中文')
    if r['avoid'] and re.search(r'[一-鿿]', r['avoid']):
        p.append('不要那一行有中文')
    if 'moon' in r['avoid'].lower():
        pass
    return p


def soft(r):
    low = ' ' + r['en'].lower() + ' '
    return [w.strip() for w in SOFT if w in low]


def main():
    show = set(sys.argv[sys.argv.index('--show') + 1:]) if '--show' in sys.argv else set()
    got = {}
    probs = []
    files = sorted(f for f in os.listdir(SRC) if f.endswith('.md')) if os.path.isdir(SRC) else []
    if '--match' in sys.argv:   # 只收文件名带这个字的（子任务还在写的那些批先不收）
        key = sys.argv[sys.argv.index('--match') + 1]
        files = [f for f in files if key in f]
    for f in files:
        for r in parse(os.path.join(SRC, f)):
            if 'bad' in r:
                probs.append((f, '', r['bad']))
                continue
            if r['id'] in got:
                probs.append((f, r['id'], '重了，前一份在 ' + got[r['id']]['file']))
                continue
            r['file'] = f
            got[r['id']] = r
    recs = []
    stat = {}
    softs = []
    for tier in '一二三':
        for ji in ERAS:
            rows = [x for x in rows_of(ji) if x['档'] == tier]
            have = 0
            for x in rows:
                r = got.get(x['编号'])
                if not r:
                    continue
                have += 1
                if r['name'] != x['名字']:
                    probs.append((r['file'], r['id'], '名字对不上：交稿「%s」画单「%s」' % (r['name'], x['名字'])))
                for p in check(r):
                    probs.append((r['file'], r['id'] + ' ' + x['名字'], p))
                s = soft(r)
                if s:
                    softs.append((r['id'], x['名字'], s))
                part = '%s · %s 年' % (x['类'], x['年份'])
                recs.append([ji, tier, x['编号'], x['名字'], part, r['cn'], r['en'], r['avoid']])
                if r['id'] in show:
                    print('——', r['id'], x['名字'], NL, r['cn'], NL, r['en'], NL, '不要：', r['avoid'], NL)
            stat[(ji, tier)] = (have, len(rows))
    known = {x['编号'] for ji in ERAS for x in rows_of(ji)}
    for i, r in got.items():
        if i not in known:
            probs.append((r['file'], i, '画单里没有这个编号'))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    body = '[' + NL + (',' + NL).join(json.dumps(r, ensure_ascii=False).replace('<', '\\u003c') for r in recs) + NL + ']' + NL
    open(OUT, 'w', encoding='utf-8', newline=NL).write(body)
    for ji in ERAS:
        print(ji, '  '.join('%s档 %d/%d' % (t, *stat[(ji, t)]) for t in '一二三'))
    print('进数据 %d 处，%.0f KB；硬问题 %d 条，要看一眼的词 %d 处' % (len(recs), len(body.encode('utf-8')) / 1024, len(probs), len(softs)))
    for f, i, p in probs:
        print('  问题', f, i, p)
    if '--soft' in sys.argv:
        for i, n, s in softs:
            print('  看一眼', i, n, '、'.join(s))


if __name__ == '__main__':
    main()
