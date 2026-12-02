#!/usr/bin/env python3
# 12-03 规则之书·核条目单子：每条的出处对没对上，哪些笔记没人认领，器物照笔记并成一件一条。
#   python -I -X utf8 底稿/规则之书/plan.py            核一遍，写 条目单子.tsv、条目单子_总览.md、器物单子.tsv
#   python -I -X utf8 底稿/规则之书/plan.py free       列没人认领的笔记（照文件夹）
#   python -I -X utf8 底稿/规则之书/plan.py of 条名    印这一条认到的出处
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import digest  # noqa: E402
import scan  # noqa: E402

NL = chr(10)
TAB = chr(9)
SPEC = os.path.join(HERE, '条目单子.txt')
TIER = {'〔剧〕': '剧透', '〔真〕': '真相'}


def spec():
    """条目单子.txt → [{层, 组, 名, 档, 扩展, src:[...], 提示}]"""
    out, lay, grp = [], '', ''
    for n, l in enumerate(open(SPEC, encoding='utf-8').read().split(NL), 1):
        l = l.rstrip()
        if not l or l.startswith('#'):
            continue
        if l.startswith('@'):
            lay, grp = [x.strip() for x in l[1:].split('｜', 1)]
            continue
        if l.startswith('!'):
            rest = l[1:].strip()
            out.append({'层': '不收', '组': '', '名': rest.split(' // ')[0].strip(), '档': '明面', '扩展': '',
                        'src': [rest.split(' // ')[0].strip()], '提示': rest.split(' // ')[-1].strip(), 'line': n})
            continue
        if ' :: ' not in l:
            sys.exit('第 %d 行没有 :: ：%s' % (n, l))
        head, rest = l.split(' :: ', 1)
        hint = ''
        if ' // ' in rest:
            rest, hint = rest.split(' // ', 1)
        tier = '明面'
        for k, v in TIER.items():
            if k in head:
                tier, head = v, head.replace(k, '')
        ext = ''
        m = re.search(r'\{([^}]+)\}', head)
        if m:
            ext, head = m.group(1), head.replace(m.group(0), '')
        out.append({'层': lay, '组': grp, '名': head.strip(), '档': tier, '扩展': ext,
                    'src': [s.strip() for s in rest.split(' ; ') if s.strip()], '提示': hint.strip(), 'line': n})
    return out


def span(tok):
    a = tok.split('-')
    return range(int(a[0]), int(a[-1]) + 1)


def resolve(es, ns, raw):
    """给每条添 notes（笔记序号）、raws（原文序号）、files；回 没对上的出处"""
    by = {d['i']: d for d in ns}
    hay = [(d['i'], d['folder'] + '｜' + d['title']) for d in ns]
    bad = []
    for e in es:
        e['notes'], e['raws'], e['files'] = [], [], []
        for s in e['src']:
            if s.startswith('file:'):
                p = s[5:]
                e['files'].append(p)
                if not os.path.exists(os.path.join(ROOT, p)):
                    bad.append((e, s, '文件不在'))
            elif s.startswith('raw:~'):
                rx = re.compile(s[5:])
                got = [i for i, x in raw.items() if rx.search(x['folder'] + '｜' + x['title'])]
                e['raws'] += got
                if not got:
                    bad.append((e, s, '卡里没认到'))
            elif s.startswith('raw:'):
                got = [i for i in span(s[4:]) if i in raw]
                e['raws'] += got
                if not got:
                    bad.append((e, s, '卡里没有这个序号'))
            elif s.startswith('#'):
                got = [i for i in span(s[1:]) if i in by]
                e['notes'] += got
                if not got:
                    bad.append((e, s, '笔记里没有这个序号'))
            else:
                try:
                    rx = re.compile(s)
                except re.error as x:
                    bad.append((e, s, '正则写坏了 %s' % x))
                    continue
                got = [i for i, h in hay if rx.search(h)]
                e['notes'] += got
                if not got:
                    bad.append((e, s, '没认到笔记'))
        e['notes'] = sorted(set(e['notes']))
        e['raws'] = sorted(set(e['raws']))
    return bad


def relics(ns, used=()):
    """器物那一块：同名不同年份窗的并成一件；回 [{名, 档, 品阶?, notes}]"""
    grp = collections.OrderedDict()
    for d in ns:
        if d['block'] != 'B' or d.get('档') == '不收' or d['i'] in used:
            continue
        t = d['title']
        t = re.sub(r'^[^｜]*｜', '', t) if '｜' in t and not t.startswith('遗物') else t
        t = re.sub(r'（[^）]*(?:到|年)[^）]*）$', '', t).strip()
        m = re.search(r'「([^」]+)」', t)
        key = m.group(1) if m else t
        g = grp.setdefault(key, {'名': key, '全名': t, 'notes': [], '档': '明面', '夹': d['folder']})
        g['notes'].append(d['i'])
        if d.get('档') in ('剧透', '真相'):
            g['档'] = d['档']
    return list(grp.values())


def main(a):
    ns = digest.notes()
    src = {e['i']: e for e in scan.entries()}
    for d in ns:
        d['folder'] = src[d['i']]['folder'] if d['i'] in src else '?'
        d['block'] = d['pack'][0]
    es = spec()
    bad = resolve(es, ns, src)
    drop = set(i for e in es if e['层'] == '不收' for i in e['notes'])
    es = [e for e in es if e['层'] != '不收']
    by = {d['i']: d for d in ns}
    if a and a[0] == 'of':
        for e in es:
            if any(w in e['名'] for w in a[1:]):
                print('%s｜%s｜%s（%s）' % (e['层'], e['组'], e['名'], e['档']))
                for i in e['notes']:
                    print('   #%d %s  [%s] %d 字' % (i, by[i]['title'], by[i].get('档', '?'), len(by[i].get('要点', ''))))
                for i in e['raws']:
                    print('   raw #%d %s  %d 字' % (i, src[i]['title'], len(src[i]['text'])))
                for p in e['files']:
                    print('   file ' + p)
        return
    used = collections.Counter(i for e in es for i in e['notes'])
    rel = relics(ns, used)
    rel_ids = set(i for g in rel for i in g['notes'])
    free = [d for d in ns if d['i'] not in used and d['i'] not in rel_ids and d['i'] not in drop and d.get('档') != '不收']
    if a and a[0] == 'free':
        g = collections.OrderedDict()
        for d in free:
            g.setdefault(d['folder'], []).append(d)
        for f, ds in g.items():
            print('【%s】%d' % (f, len(ds)))
            for d in ds:
                print('   #%d %s ∥ %s' % (d['i'], d['title'][:30], d.get('一句', '')[:40]))
        return
    # 明面的条认了剧透、真相档的笔记：提醒
    leak = []
    for e in es:
        if e['档'] == '明面':
            for i in e['notes']:
                if by[i].get('档') in ('剧透', '真相'):
                    leak.append((e['名'], i, by[i]['title'], by[i]['档']))
    names = collections.Counter(e['名'] for e in es)
    dup = [n for n, c in names.items() if c > 1]
    with open(os.path.join(HERE, '条目单子.tsv'), 'w', encoding='utf-8', newline=NL) as w:
        w.write(TAB.join(['层', '组', '条名', '档', '扩展', '笔记数', '笔记要点字数', '原文数', '文件数', '笔记序号', '原文序号', '提示']) + NL)
        for e in es:
            w.write(TAB.join(str(v) for v in [
                e['层'], e['组'], e['名'], e['档'], e['扩展'], len(e['notes']),
                sum(len(by[i].get('要点', '')) for i in e['notes']), len(e['raws']), len(e['files']),
                ' '.join(map(str, e['notes'])), ' '.join(map(str, e['raws'])), e['提示']]) + NL)
    with open(os.path.join(HERE, '器物单子.tsv'), 'w', encoding='utf-8', newline=NL) as w:
        w.write(TAB.join(['条名', '全名', '档', '文件夹', '笔记序号']) + NL)
        for g in rel:
            w.write(TAB.join([g['名'], g['全名'], g['档'], g['夹'], ' '.join(map(str, g['notes']))]) + NL)
    lay = collections.OrderedDict()
    for e in es:
        lay.setdefault(e['层'], collections.OrderedDict()).setdefault(e['组'], []).append(e)
    with open(os.path.join(HERE, '条目单子_总览.md'), 'w', encoding='utf-8', newline=NL) as w:
        w.write('# 规则之书·条目单子总览' + NL + NL)
        w.write('plan.py 照 条目单子.txt 出的，别直接改这一份。条名后头〔剧〕〔真〕是剧透档，花括号里是要装的扩展包。' + NL + NL)
        for L, gs in lay.items():
            n = sum(len(v) for v in gs.values())
            w.write('## %s（%d 条）' % (L, n) + NL + NL)
            for G, v in gs.items():
                w.write('- **%s**（%d）：' % (G, len(v)) + '｜'.join(
                    e['名'] + {'明面': '', '剧透': '〔剧〕', '真相': '〔真〕'}[e['档']] + ('{%s}' % e['扩展'] if e['扩展'] else '')
                    for e in v) + NL)
            w.write(NL)
        w.write('## 器物（%d 件，照器物的笔记并的，同名不同年份窗并成一件）' % len(rel) + NL + NL)
        gf = collections.OrderedDict()
        for g in rel:
            gf.setdefault(re.sub(r'^\d+·', '', g['夹']), []).append(g)
        for f, v in gf.items():
            w.write('- **%s**（%d）：' % (f, len(v)) + '｜'.join(g['名'] + {'明面': '', '剧透': '〔剧〕', '真相': '〔真〕'}[g['档']] for g in v) + NL)
    c = collections.Counter(e['层'] for e in es)
    print('条目 %d：%s；器物 %d 件' % (len(es), '、'.join('%s %d' % kv for kv in c.items()), len(rel)))
    print('出处没对上 %d' % len(bad))
    for e, s, why in bad:
        print('   第 %d 行 %s :: %s  （%s）' % (e['line'], e['名'], s, why))
    if dup:
        print('条名重了：' + '、'.join(dup))
    print('明面的条认了剧透或真相的笔记 %d' % len(leak))
    for x in leak:
        print('   %s ← #%d %s [%s]' % x)
    empty = [e['名'] for e in es if not e['notes'] and not e['raws'] and not e['files']]
    if empty:
        print('一样出处都没有：' + '、'.join(empty))
    fc = collections.Counter(d['folder'] for d in free)
    print('没人认领的笔记 %d：' % len(free) + '、'.join('%s %d' % (re.sub(r'^\d+·', '', k), v) for k, v in fc.most_common()))
    heavy = sorted(es, key=lambda e: -sum(len(by[i].get('要点', '')) for i in e['notes']))[:12]
    print('出处最重的：' + '、'.join('%s %d条%d字' % (e['名'], len(e['notes']), sum(len(by[i].get('要点', '')) for i in e['notes'])) for e in heavy))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1:])
