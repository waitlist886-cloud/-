#!/usr/bin/env python3
# 命星池第二遍（11-29，用户：“属性加成和强度也注意一下要与稀有度匹配”）。牌面洗完、写回 stars.json 以后再跑。
#   python -I -X utf8 …/audit_stars.py stat                    各类各档的属性加成是多少、对不上标准的几颗
#   python -I -X utf8 …/audit_stars.py fixnum [--apply]        写错的数照标准改（脚本改，不经模型）；不加 --apply 只报
#   python -I -X utf8 …/audit_stars.py cut [每批几颗=40]        切批（批2/）
#   python -I -X utf8 …/audit_stars.py run <gpt|gemini> [批号 …] [-j 并几路=4]   补缺的那一条加成、审强度（照 派活说明_加成与强度.md）
#   python -I -X utf8 …/audit_stars.py check                   机器核
#   python -I -X utf8 …/audit_stars.py apply                   核过的写回 stars.json，偏弱偏强的单子写 交稿2/_调过的.md
# 标准：Special Rare +10 / Epic +15 / Legend +40 / Unique +100；Passive Rare +10 / Epic +20 / Legend +30 / Unique +100。
import glob
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import run_stars as R

BATCH, OUT = os.path.join(HERE, '批2'), os.path.join(HERE, '交稿2')
BRIEF = os.path.join(HERE, '派活说明_加成与强度.md')
STD = {('Special', 'Rare'): 10, ('Special', 'Epic'): 15, ('Special', 'Legend'): 40, ('Special', 'Unique'): 100,
       ('Passive', 'Rare'): 10, ('Passive', 'Epic'): 20, ('Passive', 'Legend'): 30, ('Passive', 'Unique'): 100}
A = 'STR|DEX|MANA|MIND|VGR|FTH|全属性|六维'
PAT = re.compile(r'((?:%s)(?:\s*[／/、和与]\s*(?:%s))*)(\s*(?:各)?\s*)(\+\s*\d+\s*[%%％]|巨额加成)' % (A, A))


def bonus(desc):
    return [re.sub(r'\s', '', m.group(3)) for m in PAT.finditer(desc)]


def state(s):
    """对 / 错数 / 缺 / 不管（Art、Active）"""
    k = (s['type'], s['tier'])
    if k not in STD:
        return '不管'
    v = bonus(s['desc'])
    if not v:
        return '缺'
    std = STD[k]
    for x in v:
        if x == '巨额加成':
            if k[1] != 'Unique':
                return '错数'
        elif k[1] == 'Unique':
            if int(re.sub(r'\D', '', x)) < 100:
                return '错数'
        elif x != '+%d%%' % std:
            return '错数'
    return '对'


def fix(s):
    k = (s['type'], s['tier'])
    std = STD[k]

    def rep(m):
        v = re.sub(r'\s', '', m.group(3))
        if v == '巨额加成':
            return m.group(0) if k[1] == 'Unique' else m.group(1) + ' +%d%%' % std
        if k[1] == 'Unique' and int(re.sub(r'\D', '', v)) >= 100:
            return m.group(0)
        return m.group(1) + m.group(2) + '+%d%%' % std
    return PAT.sub(rep, s['desc'])


def one(who, bid):
    # 借 run_stars.one 的派法，只换说明和目录
    R.BATCH, R.OUT, R.BRIEF = BATCH, OUT, BRIEF
    R.LOG = os.path.join(HERE, '_日志2')
    return R.one(who, bid)


def check_batch(bid):
    src = json.load(open(os.path.join(BATCH, bid + '.json'), encoding='utf-8'))
    p = os.path.join(OUT, bid + '.json')
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding='utf-8'))
    rows = d['rows']
    if [str(r.get('id')) for r in rows] != [str(s['id']) for s in src]:
        return ['颗数或 id 对不上（原 %d，交 %d）' % (len(src), len(rows))], d.get('by'), [], []
    probs, moved, added = [], [], []
    for s, r in zip(src, rows):
        fit, n = r.get('fit'), r.get('desc') or ''
        x = []
        if fit not in ('合', '偏弱', '偏强'):
            x.append('fit 不认：%r' % fit)
        need = state(s) == '缺'
        if need and not n:
            x.append('缺加成没补')
        if n:
            t = dict(s, desc=n)
            if state(t) not in ('对', '不管'):
                x.append('加成不合标准 %s' % bonus(n))
            if not n.startswith(s['desc'].split('。')[0] + '。'):
                x.append('开头的类别变了')
            bad = [w for w in R.BAD if w in n] + (['你'] if '你' in n else [])
            if bad:
                x.append('禁用的字 ' + '、'.join(bad))
            if R.han(n) > R.han(s['desc']) * 1.2 + 14:
                x.append('长了 %d→%d' % (R.han(s['desc']), R.han(n)))
            if fit == '合':
                # 只该添一条加成：数字除了新添的那一个，别的要跟输入一样
                a, b = R.nums(s['desc']), R.nums(n)
                extra = list(b)
                for v in a:
                    if v in extra:
                        extra.remove(v)
                if len(extra) > 1 or [v for v in a if v not in b]:
                    x.append('判了合却动了别的数 %s → %s' % (a, b))
                if R.han(n) > R.han(s['desc']) + 12 or R.han(n) < R.han(s['desc']) - 4:
                    x.append('判了合却改了字 %d→%d' % (R.han(s['desc']), R.han(n)))
                if need:
                    added.append(s['id'])
        if fit in ('偏弱', '偏强'):
            if not n:
                x.append('判了%s没给改稿' % fit)
            moved.append((s, r))
        if x:
            probs.append('%s %s：%s' % (s['id'], s['name'], '；'.join(x)))
    return probs, d.get('by'), moved, added


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    args = sys.argv[2:]
    data = R.load_stars()
    ss = data['stars']
    if cmd == 'stat':
        import collections
        c = collections.Counter((s['type'], s['tier'], state(s)) for s in ss)
        for k in sorted(c):
            print(k, c[k])
    elif cmd == 'fixnum':
        n = 0
        for s in ss:
            if state(s) == '错数':
                new = fix(s)
                print('%s %s（%s·%s）%s → %s' % (s['id'], s['name'], s['type'], s['tier'], bonus(s['desc']), bonus(new)))
                if '--apply' in args:
                    s['desc'] = new
                n += 1
        if '--apply' in args:
            json.dump(data, open(R.STARS, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
        print('错数', n, '颗', '（已改）' if '--apply' in args else '（没写，加 --apply）')
    elif cmd == 'cut':
        n = int(args[0]) if args and args[0].isdigit() else 40
        os.makedirs(BATCH, exist_ok=True)
        if '--missing' in args:
            # 写回以后还缺加成的另切一批（9 开头的批号），再跑一回
            rows = [{k: s[k] for k in ('id', 'name', 'type', 'tier', 'desc')} for s in ss if state(s) == '缺']
            for b in range(0, len(rows), 40):
                json.dump(rows[b:b + 40], open(os.path.join(BATCH, '9%02d.json' % (b // 40 + 1)), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('还缺加成的', len(rows), '颗，另切了', (len(rows) + 39) // 40, '批'); return
        if glob.glob(os.path.join(BATCH, '*.json')):
            print('批2 已经切过了，不重切'); return
        order = sorted(range(len(ss)), key=lambda i: (ss[i]['tier'] == 'Rare', i))
        for b in range(0, len(order), n):
            rows = [{k: ss[i][k] for k in ('id', 'name', 'type', 'tier', 'desc')} for i in order[b:b + n]]
            json.dump(rows, open(os.path.join(BATCH, '%03d.json' % (b // n + 1)), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('切了', (len(order) + n - 1) // n, '批')
    elif cmd == 'run':
        who = args[0]
        j = 4
        if '-j' in args:
            j = int(args[args.index('-j') + 1]); args = args[:args.index('-j')]
        ids = args[1:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(BATCH, '*.json')))]
        with ThreadPoolExecutor(j) as ex:
            for bid, msg in ex.map(lambda b: one(who, b), ids):
                print(bid, msg, flush=True)
    elif cmd in ('check', 'apply'):
        by_id = {str(s['id']): s for s in ss}
        bad = nm = na = nw = 0
        md = ['# 第二遍调过强度的命星\n']
        for f in sorted(glob.glob(os.path.join(OUT, '[0-9]*.json'))):
            bid = os.path.basename(f)[:-5]
            probs, by, moved, added = check_batch(bid)
            print('%s（%s）要看的 %d 颗，判偏弱偏强 %d 颗，补加成 %d 颗' % (bid, by, len(probs), len(moved), len(added)))
            for x in probs:
                print('   ', x)
            bad += len(probs); nm += len(moved); na += len(added)
            skip = {x.split(' ')[0] for x in probs}
            for s, r in moved:
                md.append('## %s（%s · %s）%s\n\n%s\n\n- 原：%s\n- 调：%s\n' % (s['name'], s['type'], s['tier'], r.get('fit'), r.get('why') or '', s['desc'], r.get('desc') or '（没给）'))
            if cmd == 'apply':
                src = json.load(open(os.path.join(BATCH, bid + '.json'), encoding='utf-8'))
                for s, r in zip(src, json.load(open(f, encoding='utf-8'))['rows']):
                    k = str(s['id'])
                    if k in skip or not r.get('desc') or k not in by_id:
                        continue
                    if r.get('fit') == '偏强' and '--no-nerf' in args:
                        continue   # 11-29：判偏强的不往下收（用户的口径是不硬往下压），只列单子
                    if by_id[k]['desc'] != r['desc']:
                        by_id[k]['desc'] = r['desc']; nw += 1
        print('合计：要看的 %d，偏弱偏强 %d，补加成 %d' % (bad, nm, na))
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, '_调过的.md'), 'w', encoding='utf-8').write('\n'.join(md))
        if cmd == 'apply':
            json.dump(data, open(R.STARS, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
            print('写回', nw, '颗')
    else:
        print('用法见文件头')


if __name__ == '__main__':
    main()
