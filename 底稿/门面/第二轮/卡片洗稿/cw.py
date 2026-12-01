#!/usr/bin/env python3
# 门面卡片洗稿（11-30）。卡片源 底稿/门面/卡片/<纪>/<时代 id>.json（时代页上旅伴、相遇那一排卡，点开以前看到的那一层）。
# 在仓库根上跑：python -I -X utf8 底稿/门面/第二轮/卡片洗稿/cw.py <命令>
#   match                 每个人对上全本卡里的条目（旅伴条、背景条、人物条、凡世至强条），写 _cache/match.json，印对不上的
#   lines [--write]       卡片 line 换成世界书台词样例里跟旧 line 最像的那一句（记录 记录/line同步.tsv）
#   stars [--write]       卡片 stars 的名字、品级照旅伴条能力行，text 换成星条头一句描述（太长、带“你”的交给 Gemini 压，记 _cache/star_todo.json）
#   cut [每份几人]        切活：一个卡片文件一份，人多的拆成几份，写 输入/<活名>.json、包/<活名>.md，活名单 活名_全.txt
#   recv [--write]        收 成稿/<活名>.json，逐栏机械核，过的写回卡片源（记录 记录/收稿.tsv）
# 全本卡：out/发布卡_四纪大框/奥尔德兰_四纪大框_全本.json（11-30h）。
import difflib
import glob
import io
import json
import os
import re
import sys

if (sys.stdout.encoding or '').lower() not in ('utf-8', 'utf8'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
FRONT = os.path.join(ROOT, '底稿', '门面')
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')
BOOK = {'月银纪': ('小样_月银纪书', 'moon.json'), '纷争纪': ('小样_纷争纪书', 'strife.json'),
        '山铜纪': ('小样_山铜纪书', 'bronze.json'), '迷宫纪': ('小样_迷宫纪书', 'maze.json')}
CACHE = os.path.join(HERE, '_cache')
REC = os.path.join(HERE, '记录')
os.makedirs(CACHE, exist_ok=True)
os.makedirs(REC, exist_ok=True)
sys.path.insert(0, os.path.join(FRONT, '卡片', '工具'))
import fmt_cards  # noqa: E402
sys.path.insert(0, HERE)


# ---------------------------------------------------------------- 世界书
def load_wb():
    cp = os.path.join(CACHE, 'wb.json')
    mt = os.path.getmtime(CARD)
    if os.path.exists(cp):
        d = json.load(open(cp, encoding='utf-8'))
        if d['mt'] == mt:
            for e in d['ents']:
                e['names'] = names_of(e['title'])
            return d['ents']
    c = json.load(open(CARD, encoding='utf-8'))
    ents = []
    for i, e in enumerate(c['prompt']['lorebook']):
        t = e.get('content')
        if not isinstance(t, str):
            continue
        ents.append({'i': i, 'f': e['folder'], 'title': t.split('\n', 1)[0], 'text': t})
    json.dump({'mt': mt, 'ents': ents}, open(cp, 'w', encoding='utf-8'), ensure_ascii=False)
    return ents


def names_of(title):
    t = re.sub(r'^#+\s*', '', title)
    t = re.sub(r'^(?:\S{2,4}纪·)?(?:旅途同行·背景|旅途同行|凡世至强·已故|凡世至强|任务人物|人物)[：｜]', '', t)
    if ' · ' in t:
        t = t.split(' · ')[-1]
    t = re.sub(r'（[^）]*）', '', t)
    return [p.strip() for p in re.split(r'[，、｜]|和', t) if p.strip()]


def calls_of(text):
    m = re.search(r'(?m)^【调用】(.*)$', text)
    return m.group(1) if m else ''


def name_hit(N, e):
    parts = e['names']
    fn = N.split('·')[0]
    if N in parts:
        return 5
    if len(fn) >= 2:
        for p in parts:
            if p.split('·')[0] == fn:
                return 4
    if len(N) >= 3 and N in e['title']:
        return 3
    txt = e['text']
    if '【独立声口｜' + N + '】' in txt or re.search(r'(?m)^\s*- ' + re.escape(N) + r'(·[^｜\n]*)?｜', txt):
        return 3
    if fn != N and len(fn) >= 2 and ('【独立声口｜' + fn + '】' in txt or re.search(r'(?m)^\s*- ' + re.escape(fn) + r'(·[^｜\n]*)?｜', txt)):
        return 2
    return 0


def is_bg(e):
    return '旅途同行·背景：' in e['title']


def is_travel(e):
    return '旅途同行：' in e['title'] and not is_bg(e)


PFOLD = re.compile(r'^(46|47|51)·')


def ji_ents(ents, ji):
    return [e for e in ents if ji in e['f'] and PFOLD.match(e['f'])]


def era_keys(era):
    ln = [l['name'] for l in era.get('lines', [])]
    keys = set(ln) | {era['title']}
    pages = set()
    for n in ln:
        if '·' in n:
            a, b = n.split('·', 1)
            pages.add(a)
            keys.add(b)
    return keys, pages


def seg_of(era, name):
    for c in era.get('cast', []):
        if c['name'] == name:
            s = c.get('seg')
            return set(s if isinstance(s, list) else ([s] if s else []))
    return set()


def score(N, e, era, keys, pages, segs, kind=''):
    h = name_hit(N, e)
    if not h:
        return -99
    s = h * 2
    m = re.search(r'（\S{2,4}纪·([^）]+)）', e['title'])
    if m:
        allseg = segs or {x for c in era.get('cast', []) for x in (c.get('seg') if isinstance(c.get('seg'), list) else [c.get('seg')]) if x}
        s += 4 if set(m.group(1).split('、')) & allseg else -4
    m = re.search(r'｜([^｜（]+)$', e['title'])
    if is_bg(e) and m:
        s += 3 if m.group(1).strip() in pages | keys else -3
    c = calls_of(e['text'])
    if any(k and k in c for k in keys):
        s += 2
    if kind == 'cast' and is_travel(e):
        s += 3
    return s


def match_all(ents=None):
    ents = ents or load_wb()
    out = {}
    for ji, (d, f) in BOOK.items():
        D = json.load(open(os.path.join(FRONT, d, 'data', f), encoding='utf-8'))
        eras = {e['id']: e for e in D['eras']}
        je = ji_ents(ents, ji)
        for e in je:
            e['names'] = names_of(e['title'])
        for fp in sorted(glob.glob(os.path.join(FRONT, '卡片', ji, '*.json'))):
            k = os.path.basename(fp)[:-5]
            if k not in eras:
                continue
            era = eras[k]
            keys, pages = era_keys(era)
            shown = {c['name'] for c in era.get('cast', [])} | {c['name'] for c in era.get('meet', [])}
            C = json.load(open(fp, encoding='utf-8'))
            for N, p in C.get('people', {}).items():
                segs = seg_of(era, N)
                sc = sorted(((score(N, e, era, keys, pages, segs, p.get('kind')), e['i']) for e in je if not is_bg(e)), reverse=True)
                sc = [x for x in sc if x[0] > 0]
                bg = sorted(((score(N, e, era, keys, pages, segs), e['i']) for e in je if is_bg(e)), reverse=True)
                bg = [x for x in bg if x[0] >= 8]
                out['%s|%s|%s' % (ji, k, N)] = {'shown': N in shown, 'kind': p.get('kind'),
                                                'prim': sc[0][1] if sc else None, 'pscore': sc[0][0] if sc else 0,
                                                'alt': [x[1] for x in sc[1:4]], 'bg': bg[0][1] if bg else None}
    json.dump(out, open(os.path.join(CACHE, 'match.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return out


def get_match():
    p = os.path.join(CACHE, 'match.json')
    if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(os.path.join(CACHE, 'wb.json')):
        return json.load(open(p, encoding='utf-8'))
    return match_all()


# ---------------------------------------------------------------- 台词
def samples_for(N, text, strong):
    fn = N.split('·')[0]
    cur = None
    found, anon = [], []
    for l in text.split('\n'):
        m = re.search(r'【独立声口｜([^】]+)】', l)
        if m:
            cur = m.group(1)
        if '台词样例' not in l:
            continue
        body = l.split('台词样例', 1)[1].lstrip('：: ')
        who = cur
        m2 = re.match(r'^\s*- (\S+?)的台词样例', l)
        if m2:
            who = m2.group(1)
        ss = [s.strip() for s in body.split('／') if s.strip()]
        if who and (who == N or who.split('·')[0] == fn or who in N):
            found += ss
        elif not who:
            anon += ss
    if not found and strong and anon:
        found = anon
    return found


def norm(s):
    return re.sub(r'[^一-鿿0-9A-Za-z]', '', s)


def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def cards_iter():
    for ji, (d, f) in BOOK.items():
        D = json.load(open(os.path.join(FRONT, d, 'data', f), encoding='utf-8'))
        eras = {e['id']: e for e in D['eras']}
        for fp in sorted(glob.glob(os.path.join(FRONT, '卡片', ji, '*.json'))):
            k = os.path.basename(fp)[:-5]
            if k in eras:
                yield ji, k, eras[k], fp


def cmd_lines(write):
    ents = load_wb()
    byi = {e['i']: e for e in ents}
    M = get_match()
    rows = [['纪', '时代', '人', '相似', '去处', '旧', '新', '条目']]
    stat = {'同步': 0, '本来一样': 0, '像得太低换头一句': 0, '没有样例': 0, '没有line': 0}
    for ji, k, era, fp in cards_iter():
        C = json.load(open(fp, encoding='utf-8'))
        ch = False
        for N, p in C.get('people', {}).items():
            old = p.get('line')
            if not old:
                stat['没有line'] += 1
                continue
            m = M.get('%s|%s|%s' % (ji, k, N))
            if not m or m['prim'] is None:
                stat['没有样例'] += 1
                rows.append([ji, k, N, '', '没对上条目', old, '', ''])
                continue
            best = None
            for idx, ii in enumerate([m['prim']] + m['alt']):
                e = byi[ii]
                if idx and m['pscore'] - 0 > 0 and idx > 0 and best and best[0] >= 0.3:
                    break
                ss = samples_for(N, e['text'], name_hit(N, e) >= 4)
                for s in ss:
                    r = sim(old, s)
                    if not best or r > best[0]:
                        best = (r, s, e['title'], idx)
                if idx == 0 and best and best[0] >= 0.3:
                    break
            if not best:
                stat['没有样例'] += 1
                rows.append([ji, k, N, '', '条目里没有台词样例', old, '', byi[m['prim']]['title']])
                continue
            r, s, t, idx = best
            if r < 0.3:
                bs = s
                prim_ss = samples_for(N, byi[m['prim']]['text'], name_hit(N, byi[m['prim']]) >= 4)
                clean = [x for x in prim_ss if x.startswith('“') and not re.match(r'^\S{1,8}：', x)]
                if clean or prim_ss:
                    s, t = (clean or prim_ss)[0], byi[m['prim']]['title']
                rows.append([ji, k, N, '%.2f' % r, '像得太低换头一句', old, s, t + '｜最像的一句：' + bs])
                stat['像得太低换头一句'] += 1
            elif s == old:
                stat['本来一样'] += 1
                continue
            else:
                rows.append([ji, k, N, '%.2f' % r, '同步', old, s, t])
                stat['同步'] += 1
            if s != old:
                p['line'] = s
                ch = True
        if ch and write:
            fmt_cards.save(fp, C)
    with open(os.path.join(REC, 'line同步.tsv'), 'w', encoding='utf-8', newline='\n') as w:
        for r in rows:
            w.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n')
    print(stat, '（写了）' if write else '（没写，加 --write）')


# ---------------------------------------------------------------- 命星
STAR = re.compile(r'(Special|Passive|Art|Active|Ability)【([^】]+)】\((Common|Normal|Rare|Epic|Legend|Unique)')


def abil_of(text):
    m = re.search(r'(?m)^能力[：:](.*)$', text)
    if not m:
        return []
    line = m.group(1)
    out = []
    for mm in STAR.finditer(line):
        j, depth = mm.end(), 1
        while j < len(line) and depth:
            depth += {'(': 1, ')': -1}.get(line[j], 0)
            j += 1
        text = line[mm.end():j - 1].lstrip('，, ')
        tier = mm.group(3)
        st = re.match(r'^·([^，,]{1,24})[，,]?', text)
        if st:
            tier, text = tier + '·' + st.group(1), text[st.end():]
        out.append({'kind': mm.group(1), 'name': mm.group(2), 'tier': tier, 'text': text})
    return out


SHEAD = re.compile(r'^#+ (.+?) \((Special|Passive|Art|Active|Ability) \| (\w+)\)')


def star_index(ents):
    idx = {}
    for e in ents:
        m = SHEAD.match(e['title'])
        if m and ('命星' in e['f']):
            idx.setdefault(re.sub(r'（[^）]*）', '', m.group(1)).strip(), []).append(e)
    return idx


def desc_of(name, text):
    for l in text.split('\n'):
        if l.startswith('【' + name + '】'):
            s = l[len(name) + 2:]
            s = re.split(r'(?<=。)', s)[0]
            s = re.sub(r'^是', '', s).rstrip('。')
            return s
    body = [l.strip() for l in text.split('\n')[1:] if l.strip()]
    for l in body:
        if l.startswith('【调用】') or l.startswith('- ') or l.startswith('#') or l.startswith('>'):
            continue
        l = re.sub(r'^【[^】]+】', '', l)
        return re.sub(r'^是', '', re.split(r'(?<=。)', l)[0]).rstrip('。')
    return ''


def true_set():
    d = json.load(open(os.path.join(FRONT, '共用', 'data', 'star_true.json'), encoding='utf-8'))
    s = set()
    for x in d.get('stars', []):
        if x.get('n') and x.get('tn') and x['n'] != x['tn']:
            s.add((x.get('who', ''), x['n']))
            s.add(('*', x['n']))
    return s


def rename_map():
    p = os.path.join(FRONT, '第二轮', '建档', '命星池重写', '改名表.tsv')
    out = {}
    for l in open(p, encoding='utf-8').read().splitlines()[1:]:
        a = l.split('\t')
        if len(a) >= 2:
            out[a[0]] = a[1]
    return out


def cmd_stars(write):
    ents = load_wb()
    byi = {e['i']: e for e in ents}
    M = get_match()
    SI = star_index(ents)
    TS = true_set()
    RN = rename_map()
    rows = [['纪', '时代', '人', '去处', '旧名', '新名', '旧档', '新档', '旧说明', '新说明']]
    todo = {}
    st = {'颗': 0, '改名': 0, '改档': 0, '改说明': 0, '交Gemini压': 0, '俗称留给star_true': 0, '能力行里找不到': 0, '没有星条': 0, '没对上旅伴条': 0}
    for ji, k, era, fp in cards_iter():
        C = json.load(open(fp, encoding='utf-8'))
        ch = False
        for N, p in C.get('people', {}).items():
            stars = p.get('stars') or []
            if not stars:
                continue
            m = M.get('%s|%s|%s' % (ji, k, N))
            prim = byi.get(m['prim']) if m and m['prim'] is not None else None
            ab = abil_of(prim['text']) if prim else []
            if not ab:
                for s in stars:
                    st['颗'] += 1
                    st['没对上旅伴条'] += 1
                    rows.append([ji, k, N, '没对上旅伴条的能力行', s['name'], '', s.get('tier', ''), '', s.get('text', ''), ''])
                continue
            used = set()
            fn = N.split('·')[0]
            for s in stars:
                st['颗'] += 1
                nm = s['name']
                if (N, nm) in TS or (fn, nm) in TS or ('*', nm) in TS and not any(a['name'] == nm for a in ab):
                    st['俗称留给star_true'] += 1
                    rows.append([ji, k, N, '俗称留给star_true', nm, '', s.get('tier', ''), '', s.get('text', ''), ''])
                    continue
                hit = [a for a in ab if a['name'] == nm]
                if not hit and RN.get(nm):
                    hit = [a for a in ab if a['name'] == RN[nm]]
                if not hit:
                    same = [a for a in ab if a['kind'] == s.get('kind') and a['name'] not in used and a['name'] not in {x['name'] for x in stars}]
                    if len(same) == 1:
                        hit = same
                if not hit:
                    st['能力行里找不到'] += 1
                    rows.append([ji, k, N, '能力行里找不到', nm, '', s.get('tier', ''), '', s.get('text', ''), ' ｜ '.join(a['kind'] + a['name'] for a in ab)])
                    continue
                a = hit[0]
                used.add(a['name'])
                new = dict(s)
                new['name'] = a['name']
                new['tier'] = a['tier']
                if a['kind'] != s.get('kind') and a['kind'] in ('Special', 'Passive', 'Art'):
                    new['kind'] = a['kind']
                cands = SI.get(a['name'], [])
                pick = [e for e in cands if ji in e['f'] and fn in calls_of(e['text'])] or [e for e in cands if ji in e['f']] or [e for e in cands if fn in calls_of(e['text'])] or cands
                old_t = s.get('text', '')
                desc = desc_of(a['name'], pick[0]['text']) if pick else ''
                how = []
                if not desc:
                    st['没有星条'] += 1
                    how.append('没有星条')
                else:
                    if old_t.endswith('。') and not desc.endswith('。'):
                        desc += '。'
                    lim = max(len(old_t) * 1.4, 46)
                    if '你' in desc or len(desc) > lim:
                        todo.setdefault('%s|%s' % (ji, k), {}).setdefault(N, {})[a['name']] = {'old': old_t, 'desc': desc, 'abil': a['text'], 'max': max(len(old_t) + 8, 40)}
                        st['交Gemini压'] += 1
                        how.append('交Gemini压')
                    elif desc != old_t:
                        new['text'] = desc
                        st['改说明'] += 1
                        how.append('改说明')
                if new['name'] != nm:
                    st['改名'] += 1
                    how.append('改名')
                if new['tier'] != s.get('tier'):
                    st['改档'] += 1
                    how.append('改档')
                rows.append([ji, k, N, '、'.join(how) or '没变', nm, new['name'], s.get('tier', ''), new['tier'], old_t, new.get('text', '') if '交Gemini压' not in how else '（交 Gemini）' + desc])
                if new != s:
                    s.clear()
                    s.update(new)
                    ch = True
        if ch and write:
            fmt_cards.save(fp, C)
    with open(os.path.join(REC, 'stars同步.tsv'), 'w', encoding='utf-8', newline='\n') as w:
        for r in rows:
            w.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')
    json.dump(todo, open(os.path.join(CACHE, 'star_todo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(st, '（写了）' if write else '（没写，加 --write）')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__ if __doc__ else open(__file__, encoding='utf-8').read()[:1500])
        sys.exit()
    w = '--write' in a
    if a[0] == 'match':
        M = match_all()
        import collections
        c = collections.Counter()
        for key, m in M.items():
            c[(m['kind'], m['shown'], m['prim'] is not None, m['bg'] is not None)] += 1
        for x, n in sorted(c.items(), key=str):
            print(x, n)
        for key, m in M.items():
            if m['shown'] and m['prim'] is None:
                print('没对上', key)
    elif a[0] == 'lines':
        cmd_lines(w)
    elif a[0] == 'stars':
        cmd_stars(w)
    else:
        import cw_job
        cw_job.main(a)
