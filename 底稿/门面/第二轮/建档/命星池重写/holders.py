# 建档池里旅伴带进来的 Unique，各是谁的、哪一纪生、卒年、到没到传奇。在仓库根上跑：
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池重写/holders.py
# 写出同目录 持有者_Unique.tsv。数据从四本书的 data/life.json 取（年份是总纪年）。
# status(行, 总纪年) 给出那一年的状态：存世、已故、下落不明。门面往后照这个算。
import json, re, sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = '底稿/门面/第二轮/建档/命星池重写/'
OFF = [('迷宫纪', 22059), ('山铜纪', 21113), ('纷争纪', 10080), ('月银纪', 0)]
TAB = chr(9)
NL = chr(10)


def era_year(y):
    for name, off in OFF:
        if y > off or name == '月银纪':
            return name, y - off


def load_life():
    L = {}
    for name, _ in reversed(OFF):
        d = json.load(open('底稿/门面/小样_%s书/data/life.json' % name, encoding='utf-8'))
        for k, v in d['people'].items():
            L.setdefault(k, []).append((name, v))
        for a, k in d.get('alias', {}).items():
            if isinstance(k, str) and k in d['people']:
                L.setdefault(a, []).append((name, d['people'][k]))
    return L


def rows():
    L = load_life()
    out = []
    for s in json.load(open('底稿/门面/小样_外壳/data/stars.json', encoding='utf-8'))['stars']:
        if s['tier'] != 'Unique' or not s.get('src'):
            continue
        who = ''
        for e in s['eras'].values():
            m = re.search('带着这颗星：([^，。]+)', e.get('note', '') if isinstance(e, dict) else '')
            if m:
                who = m.group(1)
        recs = L.get(who) or []
        if not recs:
            for k, v in L.items():
                if who and (k.startswith(who) or who.startswith(k.split('·')[0])):
                    recs = v
                    break
        if not recs:
            out.append({'star': s['name'], 'who': who, 'miss': 1})
            continue
        b = min(r[1]['b'] for r in recs if 'b' in r[1])
        d = max([r[1]['d'] for r in recs if r[1].get('d')] or [0])
        how = recs[-1][1].get('h', '')
        out.append({'star': s['name'], 'who': who, 'b': b, 'd': d, 'how': how,
                    'legend': any('l' in r[1] for r in recs), 'books': '+'.join(dict.fromkeys(r[0] for r in recs))})
    return out


def status(r, year):
    if r.get('d') and r['d'] <= year:
        return '已故'
    if re.search('失踪|不详|不裁定', r.get('how', '')) and not r.get('d'):
        return '下落不明'
    if r.get('how') == '战死' and not r.get('d'):
        return '已故'          # 生卒表里写了战死、没给年份的（诺伦）
    return '存世'


if __name__ == '__main__':
    R = rows()
    NOW = 22059 + 1001
    lines = ['星' + TAB + '持有者' + TAB + '哪一纪生' + TAB + '生年' + TAB + '卒年' + TAB + '到过传奇' + TAB + '1001年的状态' + TAB + '生卒表里的记法' + TAB + '在哪几本书里有记录']
    for r in R:
        if r.get('miss'):
            lines.append(r['star'] + TAB + r['who'] + TAB + '没对上')
            continue
        e, y = era_year(r['b'])
        dy = '%s%d年' % era_year(r['d']) if r['d'] else ''
        lines.append(TAB.join([r['star'], r['who'], e, '%d年' % y, dy, '是' if r['legend'] else '', status(r, NOW), r['how'], r['books']]))
    open(HERE + '持有者_Unique.tsv', 'w', encoding='utf-8', newline=NL).write(NL.join(lines) + NL)
    import collections
    print(len(R), '颗', collections.Counter(status(r, NOW) for r in R if not r.get('miss')))
