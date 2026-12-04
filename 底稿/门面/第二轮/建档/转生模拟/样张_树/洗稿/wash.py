# 前半生一棵树的牌面字交 Gemini 洗（12-04）。源稿（mk_tree.py、races/*.py）不动，洗过的字进 定稿.json，mk_tree.py 出页面时套上。
#   python -I -X utf8 洗稿/wash.py cut [一份几条，默认 150]     从源稿抽字，切成 活/<份名>.json（照 src 分组，原文用 NO_WASH=1 跑出来）
#   bash 洗稿/run.sh [并几路] [份名…]                          交 agy gemini-4-carbon-high，成稿写到 成稿/<份名>.json，写过的跳过
#   python -I -X utf8 洗稿/wash.py recv [-v] [份名…]             机器核：漏条、长短、禁用标点、禁词、名字和数字丢没丢、新起的带·的名字
#   python -I -X utf8 洗稿/wash.py show <份名> [条数]             原文、洗后对着印（主会话审稿用）
#   python -I -X utf8 洗稿/wash.py apply [份名…]                 核过的并进 定稿.json（核不过的那一条留原文）；审稿时手改的写进 收稿改动.json，apply 时盖上去
#   python -I -X utf8 洗稿/wash.py stat
import contextlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
JOB = os.path.join(HERE, '活')
OUT = os.path.join(HERE, '成稿')
FINAL = os.path.join(HERE, '定稿.json')
EDITS = os.path.join(HERE, '收稿改动.json')


def load_tree():
    os.environ['NO_WASH'] = '1'
    argv = sys.argv
    sys.argv = ['mk_tree.py', '--check', '__none__']
    ns = {'__file__': os.path.join(TREE, 'mk_tree.py'), '__name__': '__main__'}
    cwd = os.getcwd()
    os.chdir(TREE)
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(io.open('mk_tree.py', encoding='utf-8').read(), 'mk_tree.py', 'exec'), ns)
    os.chdir(cwd)
    sys.argv = argv
    return ns


LAYER = {'place': '出生地', 'org': '谁把你养大', 'omen': '天生的小毛病', 'soul': '魂', 'blood': '血', 'month': '生月'}
AGE = ['六到八岁', '八到十岁', '十到十二岁', '十二到十四岁', '十四到十六岁', '十六到十八岁']
FIELDS = {'place': ['d'], 'omen': ['d'], 'soul': ['d'], 'blood': ['d'], 'month': ['d'], 'org': ['t', 'd', 'hook'],
          'slot': ['t', 'd', 'hook', 'mem', 'b.t', 'b.d', 'b.hook', 'b.mem', 'bond.how', 'bond.me', 'bond.her', 'bond.gift',
                   'b.bond.how', 'b.bond.me', 'b.bond.her', 'b.bond.gift']}


def get(o, f):
    for p in f.split('.'):
        if o is None:
            return None
        o = (o[int(p)] if int(p) < len(o) else None) if p.isdigit() else (o.get(p) if isinstance(o, dict) else None)
    return o


def items(ns):
    N = ns['NODES']
    PL = {o['place']: o['t'] for o in N if o['L'] == 'place'}
    out = []
    for o in N:
        fs = list(FIELDS.get(o['L'], []))
        for i, x in enumerate(o.get('two') or []):
            fs += ['two.%d.t' % i, 'two.%d.s' % i]
        if o['L'] == 'slot':
            nd = o.get('need') or {}
            pl = '、'.join(PL.get(p, p) for p in (nd.get('anyplace') or [])[:3])
            w = '叶子·%s%s%s' % (AGE[o['at'][0]] if o['at'][0] == o['at'][1] else AGE[o['at'][0]].split('到')[0] + '到' + AGE[o['at'][1]].split('到')[1], '·' + pl if pl else '', '·旅伴旧识' if o.get('bond') else '')
        else:
            w = LAYER.get(o['L'], o['L']) + ('·' + o['t'] if o['L'] in ('place', 'omen', 'soul', 'blood', 'month') else '')
        for f in fs:
            x = get(o, f)
            if isinstance(x, str) and x.strip():
                out.append({'k': o['id'] + '|' + f, 'x': x, 'w': w, 'src': o.get('src') or ('base_' + o['L'])})
    for a in ns['ADOPT']:
        out.append({'k': 'adopt:%s|d' % a['k'], 'x': a['d'], 'w': '老传奇捡回去养大·' + a['n'], 'src': 'base_org'})
    for p in ns['paths']:
        out.append({'k': 'path:%s|xian' % p['n'], 'x': p['xian'], 'w': '命路露出来的那一回·' + p['n'], 'src': 'base_path'})
        out.append({'k': 'path:%s|mine' % p['n'], 'x': p['mine'], 'w': '立道时“自己的一句”的例句·' + p['n'], 'src': 'base_path'})
    return out


def names(ns):
    S = set()
    for o in ns['NODES']:
        for w in [o.get('who') or ''] + [((o.get('b') or {}).get('who') or '')]:
            n = w.split('（')[0]
            if len(n) >= 2:
                S.add(n)
        if o['L'] == 'place':
            S.add(o['t'])
            S.update(x for x in re.split('[·（）]', o['t']) if len(x) >= 2)
        b = o.get('bond')
        if b:
            S.add(b['n'])
            S.update(x for x in re.split('[·、]', b['n']) if len(x) >= 2)
    for a in ns['ADOPT']:
        S.add(a['n'])
        S.add(a['n'].split('·')[0])
    for p in ns['paths']:
        S.add(p['n'])
    return S


def cut(size):
    ns = load_tree()
    its = items(ns)
    os.makedirs(JOB, exist_ok=True)
    groups = {}
    for it in its:
        groups.setdefault(it['src'], []).append(it)
    n = 0
    for g, L in sorted(groups.items()):
        k = (len(L) + size - 1) // size
        per = (len(L) + k - 1) // k
        for i in range(k):
            part = L[i * per:(i + 1) * per]
            name = g if k == 1 else '%s_%d' % (g, i + 1)
            io.open(os.path.join(JOB, name + '.json'), 'w', encoding='utf-8').write(json.dumps([{x: it[x] for x in ('k', 'w', 'x')} for it in part], ensure_ascii=False, indent=1))
            n += 1
    print('切了 %d 份，%d 条，%d 字' % (n, len(its), sum(len(it['x']) for it in its)))


BW = []
_src = io.open(os.path.join(TREE, '..', '..', '..', '..', '..', '..', 'tools', 'check_people_v7.py'), encoding='utf-8').read()
_m = re.search(r'BAN_W = \[(.*?)\]', _src, re.S)
if _m:
    BW = re.findall(r"'([^']+)'", _m.group(1))
BW += ['一丝', '一抹', '宿命', '命运的齿轮', '月亮', '月光', '满月', '新月', '时辰', '客栈', '掌柜', '银子', '铜钱', '爹', '娘亲', '仿佛在诉说', '空气中弥漫', '嘴角勾起', '眸中闪过', '不由得', '下意识']
BP = ['——', '—', '；', '…', '...', '！', '!', ';']
LIMIT = {'t': (12, 3), 'mem': (12, 4)}


def read_out(name):
    p = os.path.join(OUT, name + '.json')
    if not os.path.exists(p):
        return None
    s = io.open(p, encoding='utf-8').read().strip()
    s = re.sub(r'^```(?:json)?\s*|\s*```$', '', s)
    try:
        return json.loads(s)
    except Exception as e:
        return {'__bad__': str(e)}


def check_one(it, y, NM):
    x = it['x']
    f = it['k'].split('|', 1)[1].split('.')[-1]
    bad = []
    if not isinstance(y, str) or not y.strip():
        return ['空了']
    cap, add = LIMIT.get(f, (0, 0))
    if cap:
        if len(y) > max(cap, len(x) + add):
            bad.append('太长 %d→%d' % (len(x), len(y)))
    elif len(y) > max(len(x) * 1.5, len(x) + 18):
        bad.append('太长 %d→%d' % (len(x), len(y)))
    if len(y) < len(x) * 0.45:
        bad.append('太短 %d→%d' % (len(x), len(y)))
    bare = re.sub(r'“[^”]*”', '', y)
    for w in BP:
        if w in bare and w not in x:
            bad.append('标点 ' + w)
    if '：' in y and '：' not in x:
        bad.append('标点 ：')
    for w in BW:
        if w in y and w not in x:
            bad.append('禁词 ' + w)
    for t in re.findall(r'【[^】]+】|《[^》]+》|「[^」]+」|\d+', x):
        if t not in y:
            bad.append('丢了 ' + t)
    for n in NM:
        if n in x and n not in y:
            bad.append('丢了名字 ' + n)
    for n in re.findall(r'[一-鿿]{1,6}·[一-鿿]{1,6}', y):
        if n not in x and n not in NM and not any(k in n for k in NM if '·' in k) and not any(k in n for k in re.findall(r'[一-鿿]{1,6}·[一-鿿]{1,6}', x)):
            bad.append('新起的名字 ' + n)
    return bad


def recv(names_, verbose):
    ns = load_tree()
    NM = names(ns)
    tot = ok = 0
    for fn in sorted(os.listdir(JOB)):
        if not fn.endswith('.json'):
            continue
        name = fn[:-5]
        if names_ and name not in names_:
            continue
        job = json.load(io.open(os.path.join(JOB, fn), encoding='utf-8'))
        Y = read_out(name)
        if Y is None:
            print('%-22s 还没交' % name)
            continue
        if '__bad__' in Y:
            print('%-22s 读不出 JSON：%s' % (name, Y['__bad__'][:80]))
            continue
        miss = [it['k'] for it in job if it['k'] not in Y]
        probs = []
        same = 0
        for it in job:
            if it['k'] not in Y:
                continue
            if Y[it['k']] == it['x']:
                same += 1
                continue
            b = check_one(it, Y[it['k']], NM)
            if b:
                probs.append((it, Y[it['k']], b))
        tot += len(job)
        ok += len(job) - len(miss) - len(probs)
        print('%-22s %3d 条：没改 %d，核不过 %d，漏了 %d' % (name, len(job), same, len(probs), len(miss)))
        if verbose:
            for it, y, b in probs:
                print('    %s  %s\n      原：%s\n      洗：%s' % (it['k'], '、'.join(b), it['x'], y))
            if miss:
                print('    漏：' + '、'.join(miss[:12]))
    print('合计 %d 条，过了 %d' % (tot, ok))


def show(name, lim):
    job = json.load(io.open(os.path.join(JOB, name + '.json'), encoding='utf-8'))
    Y = read_out(name) or {}
    for it in job[:lim]:
        y = Y.get(it['k'], '（漏）')
        print('%s ｜%s\n  原：%s\n  洗：%s' % (it['k'], it['w'], it['x'], y if y != it['x'] else '（没改）'))


def apply(names_):
    ns = load_tree()
    NM = names(ns)
    F = json.load(io.open(FINAL, encoding='utf-8')) if os.path.exists(FINAL) else {}
    E = json.load(io.open(EDITS, encoding='utf-8')) if os.path.exists(EDITS) else {}
    NOW = {it['k'] for it in items(ns)}          # 源稿里已经拿掉的牌，定稿里那几条一起拿掉
    F = {k: v for k, v in F.items() if k in NOW}
    add = skip = 0
    for fn in sorted(os.listdir(JOB)):
        name = fn[:-5]
        if not fn.endswith('.json') or (names_ and name not in names_):
            continue
        Y = read_out(name)
        if not Y or '__bad__' in Y:
            continue
        for it in json.load(io.open(os.path.join(JOB, fn), encoding='utf-8')):
            if it['k'] not in NOW:
                continue
            y = E.get(it['k'], Y.get(it['k']))
            if y is None or y == it['x']:
                continue
            if it['k'] not in E and check_one(it, y, NM):
                skip += 1
                continue
            F[it['k']] = {'from': it['x'], 'to': y}
            add += 1
    io.open(FINAL, 'w', encoding='utf-8').write(json.dumps(F, ensure_ascii=False, indent=1))
    print('定稿.json：这一回并进 %d 条，核不过留原文 %d 条，合计 %d 条' % (add, skip, len(F)))


def stat():
    n = len([f for f in os.listdir(JOB) if f.endswith('.json')])
    d = len([f for f in os.listdir(OUT) if f.endswith('.json')]) if os.path.isdir(OUT) else 0
    F = json.load(io.open(FINAL, encoding='utf-8')) if os.path.exists(FINAL) else {}
    print('活 %d 份，交了 %d 份，定稿 %d 条' % (n, d, len(F)))


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else 'stat'
    rest = [x for x in a[1:] if not x.startswith('-')]
    if cmd == 'cut':
        cut(int(rest[0]) if rest else 150)
    elif cmd == 'recv':
        recv(rest, '-v' in a)
    elif cmd == 'show':
        show(rest[0], int(rest[1]) if len(rest) > 1 else 999)
    elif cmd == 'apply':
        apply(rest)
    else:
        stat()
