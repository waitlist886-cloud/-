# 前半生一棵树的牌面字交 Gemini 从头写（12-04 夜，用户嫌洗过以后八股还重，“可以，试一下吧”）。
# 机制（编号、长在哪、接在哪一片、给什么）锁住，Gemini 只写字；事情可以换成同方向更有意思的。结果并进 洗稿/定稿.json（from 还是源稿原文）。
#   python -I -X utf8 洗稿/rewrite.py cut <族 src…> [一份几张，默认 40]   切成 重写/活/<份名>.json，另出 重写/命路速查.md
#   bash 洗稿/run_rw.sh [并几路] [份名…]                                 交 agy，成稿 重写/成稿/<份名>.json
#   python -I -X utf8 洗稿/rewrite.py recv [-v] [份名…]                    机器核
#   python -I -X utf8 洗稿/rewrite.py compare <src> [输出.md]               出新旧对照（旧的是洗过的那一版），一处出生地一节
#   python -I -X utf8 洗稿/rewrite.py stat <src>                           数八股的句式，新旧各一遍
#   python -I -X utf8 洗稿/rewrite.py apply [份名…]                        核过的并进 定稿.json
import collections
import contextlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
RW = os.path.join(HERE, '重写')
JOB = os.path.join(RW, '活')
OUT = os.path.join(RW, '成稿')
FINAL = os.path.join(HERE, '定稿.json')
sys.path.insert(0, HERE)
import wash  # noqa: E402

AGE = ['六到八岁', '八到十岁', '十到十二岁', '十二到十四岁', '十四到十六岁', '十六到十八岁']
STN = {'STR': '力量', 'DEX': '敏捷', 'MANA': '魔力', 'MIND': '精神', 'VGR': '体魄', 'FTH': '感应'}
FIELDS = {'place': ['d'], 'omen': ['d'], 'org': ['t', 'd', 'hook'], 'slot': ['t', 'd', 'hook', 'mem', 'b.t', 'b.d', 'b.hook', 'b.mem']}


def load(washed):
    if washed:
        os.environ.pop('NO_WASH', None)
    else:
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


def give(o):
    g = []
    if o.get('st'):
        g.append(' '.join('%s+%d' % (STN.get(k, k), v) for k, v in o['st'].items()))
    if o.get('sk'):
        g.append('学会：' + '、'.join(o['sk']))
    if o.get('mk'):
        g.append('命路的痕：' + '、'.join(o['mk']))
    if o.get('xp', 1) >= 2:
        g.append('阅历多一点')
    if o.get('ox'):
        g.append('誓心偏' + {'L': '守序', 'C': '混乱', 'G': '善良'}.get(o['ox'], o['ox']))
    if o.get('who'):
        g.append('认得的人：' + o['who'])
    return '｜'.join(g)


def card_of(o, BY, PL, OR):
    if o['L'] == 'slot':
        a, b = o['at']
        lay = '叶子·' + (AGE[a] if a == b else AGE[a].split('到')[0] + '到' + AGE[b].split('到')[1])
        nd = o.get('need') or {}
        where = '、'.join(PL.get(p, p) for p in (nd.get('anyplace') or [])) or '、'.join(OR.get(x, x) for x in (nd.get('anyorg') or [])) or ''
        up = []
        for f in o.get('fr') or []:
            x = BY.get(f) or BY.get('p_' + f[2:]) if f.startswith('p_') else BY.get(f)
            if f.startswith('p_'):
                up.append('出生地：' + PL.get(f[2:], f))
            elif f.startswith('o_'):
                up.append('养大的人家：' + OR.get(f[2:], f))
            elif f.startswith('m_'):
                up.append('身上有某种小毛病的孩子')
            elif x:
                up.append(f + '「' + x['t'] + '」')
    else:
        lay = {'place': '出生地', 'org': '谁把你养大', 'omen': '天生的小毛病'}[o['L']] + ('·' + o['t'] if o['L'] in ('place', 'omen') else '')
        where, up = '', []
    old = {}
    for f in FIELDS[o['L']]:
        v = wash.get(o, f)
        if isinstance(v, str) and v.strip():
            old[f] = v
    if o.get('b') and o['L'] == 'slot':
        lay += '｜两面牌：b 是另一面（另一种结果）'
    return {'id': o['id'], '层': lay, '长在': where, '接在': up, '给': give(o), '原': old}


def cut(srcs, size):
    ns = load(True)
    N = ns['NODES']
    BY = {o['id']: o for o in N}
    PL = {o['place']: o['t'] for o in N if o['L'] == 'place'}
    OR = {o['id'][2:]: o['t'] for o in N if o['L'] == 'org'}
    os.makedirs(JOB, exist_ok=True)
    io.open(os.path.join(RW, '命路速查.md'), 'w', encoding='utf-8').write(
        '# 二十三条命路：在孩子身上露出来是什么样（牌上给了哪一条的痕，那张牌的事就往那一条的方向偏）\n\n' + '\n'.join('- %s：%s（这一行的老话：%s）' % (p['n'], p['xian'], p['hua']) for p in ns['paths']) + '\n')
    n = 0
    for src in srcs:
        mine = [o for o in N if o.get('src') == src and o['L'] in FIELDS]
        groups = collections.OrderedDict()
        for o in mine:
            nd = o.get('need') or {}
            k = o.get('place') or (nd.get('anyplace') or [None])[0] or ('o_' + (nd.get('anyorg') or [''])[0] if nd.get('anyorg') else None) or (o['id'] if o['L'] == 'org' else '其他')
            if o['L'] == 'org':
                k = o['id']
            groups.setdefault(k, []).append(o)
        jobs, cur = [], []
        for k, L in groups.items():
            if cur and len(cur) + len(L) > size:
                jobs.append(cur)
                cur = []
            cur += L
        if cur:
            jobs.append(cur)
        for i, L in enumerate(jobs):
            name = '%s_%d' % (src, i + 1)
            io.open(os.path.join(JOB, name + '.json'), 'w', encoding='utf-8').write(json.dumps([card_of(o, BY, PL, OR) for o in L], ensure_ascii=False, indent=1))
            n += 1
    print('切了 %d 份' % n)


def read_out(name):
    p = os.path.join(OUT, name + '.json')
    if not os.path.exists(p):
        return None
    s = re.sub(r'^```(?:json)?\s*|\s*```$', '', io.open(p, encoding='utf-8').read().strip())
    try:
        return json.loads(s)
    except Exception as e:
        return {'__bad__': str(e)}


BAD_PAT = [r'惊得', r'张大了嘴', r'刮目相看', r'锁死', r'一下午', r'一整夜', r'一整天', r'一个(夏|冬|春|秋)天', r'^头一回', r'看了你一眼', r'(什么|谁)也没', r'不知不觉', r'后来才知道', r'那一(回|天|夜|年|下|次)']


def check(it, f, y, NM):
    bad = []
    if not isinstance(y, str) or not y.strip():
        return ['空了']
    lim = {'t': 14, 'mem': 12, 'hook': 28, 'b.t': 14, 'b.mem': 12, 'b.hook': 28}.get(f, 90)
    if len(y) > lim:
        bad.append('太长 %d' % len(y))
    bare = re.sub(r'“[^”]*”', '', y)
    for w in wash.BP:
        if w in bare:
            bad.append('标点 ' + w)
    if '：' in y and '：' not in (it['原'].get(f) or ''):
        bad.append('标点 ：')
    for w in wash.BW:
        if w in y and w not in (it['原'].get(f) or ''):
            bad.append('禁词 ' + w)
    for p in BAD_PAT:
        if re.search(p, y):
            bad.append('八股句式 ' + p)
    who = re.split('[（(]', it['给'].split('认得的人：')[1])[0] if '认得的人：' in it['给'] else ''
    if who and f == 'd' and who.split('·')[0] not in y and who not in ''.join(it['原'].values()):
        pass
    for n in re.findall(r'[一-鿿]{1,6}·[一-鿿]{1,6}', y):
        if not any(k in n for k in NM) and not any(n in v or k in n for v in it['原'].values() for k in re.findall(r'[一-鿿]{1,6}·[一-鿿]{1,6}', v)):
            bad.append('新起的名字 ' + n)
    return bad


def recv(names_, verbose):
    ns = load(True)
    NM = wash.names(ns)
    for fn in sorted(os.listdir(JOB)):
        name = fn[:-5]
        if names_ and name not in names_:
            continue
        job = json.load(io.open(os.path.join(JOB, fn), encoding='utf-8'))
        Y = read_out(name)
        if Y is None:
            print('%-18s 还没交' % name)
            continue
        if '__bad__' in Y:
            print('%-18s 读不出：%s' % (name, Y['__bad__'][:80]))
            continue
        miss, probs = [], []
        for it in job:
            for f in it['原']:
                k = it['id'] + '|' + f
                if k not in Y:
                    miss.append(k)
                    continue
                b = check(it, f, Y[k], NM)
                if b:
                    probs.append((k, Y[k], b))
        print('%-18s %3d 张：核不过 %d，漏了 %d' % (name, len(job), len(probs), len(miss)))
        if verbose:
            for k, y, b in probs:
                print('    %s  %s：%s' % (k, '、'.join(b), y))
            if miss:
                print('    漏：' + '、'.join(miss[:20]))


def outs():
    Y = {}
    for fn in os.listdir(OUT) if os.path.isdir(OUT) else []:
        y = read_out(fn[:-5])
        if y and '__bad__' not in y:
            Y.update(y)
    return Y


def compare(src, path):
    ns = load(True)
    Y = outs()
    N = [o for o in ns['NODES'] if o.get('src') == src and o['L'] in FIELDS]
    PL = {o['place']: o['t'] for o in ns['NODES'] if o['L'] == 'place'}
    L = ['# 重写试稿：%s（左边是洗过的那一版，右边是 Gemini 从头写的；机制一样）' % src, '']
    last = None
    for o in N:
        nd = o.get('need') or {}
        g = o['t'] if o['L'] == 'place' else PL.get((nd.get('anyplace') or [''])[0], '') or ('养大的人家' if o['L'] == 'org' or nd.get('anyorg') else '小毛病' if o['L'] == 'omen' else '')
        if g != last:
            L += ['', '## ' + (g or '别的'), '']
            last = g
        for f in FIELDS[o['L']]:
            v = wash.get(o, f)
            if not isinstance(v, str) or not v.strip():
                continue
            y = Y.get(o['id'] + '|' + f)
            tag = {'t': '牌名', 'd': '一句', 'hook': '背着的事', 'mem': '记忆', 'b.t': '另一面·牌名', 'b.d': '另一面·一句', 'b.hook': '另一面·背着的事', 'b.mem': '另一面·记忆'}.get(f, f)
            if f in ('mem', 'b.mem'):
                continue
            L.append('- %s　旧：%s' % (tag, v))
            L.append('  %s　新：%s' % ('　' * len(tag), y if y else '（没写）'))
    io.open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('写了', path)


def stat(src):
    PATS = [('了一下午', r'一下午'), ('一个夏天冬天', r'一个(夏|冬|春|秋)天'), ('头一回', r'头一回|头一次|第一次'), ('看了你一眼', r'看了你一眼'), ('什么也没 谁也没', r'(什么|谁)也(没|不)'), ('不知不觉 后来才知道', r'不知不觉|后来才知道'), ('那一回天夜年', r'那一(回|天|夜|年|下|次)'),
            ('却', r'却'), ('数字', r'[一二三四五六七八九十两\d]+(夜|天|年|遍|回|个|枚|节|张|页|步)'), ('带台词', r'“'), ('句末收在不说破', r'(没|不)(说|问|吭声|回头)[^，。]{0,4}。?$')]
    ns = load(True)
    Y = outs()
    N = [o for o in ns['NODES'] if o.get('src') == src and o['L'] == 'slot']
    old = [o.get('d') or '' for o in N]
    new = [Y.get(o['id'] + '|d', '') for o in N]
    print('%s 叶子 %d 张（牌面那一句）' % (src, len(N)))
    for nm, p in PATS:
        a = sum(1 for x in old if re.search(p, x))
        b = sum(1 for x in new if x and re.search(p, x))
        print('  %-14s 旧 %3d　新 %3d' % (nm, a, b))
    ot = collections.Counter(o['t'][:2] for o in N).most_common(5)
    nt = collections.Counter(Y.get(o['id'] + '|t', '')[:2] for o in N).most_common(5)
    print('  牌名开头最多 旧', ot, '新', nt)


def apply(names_):
    ns0 = load(False)
    src_of = {}
    for o in ns0['NODES']:
        for f in FIELDS.get(o['L'], []):
            v = wash.get(o, f)
            if isinstance(v, str):
                src_of[o['id'] + '|' + f] = v
    ns = load(True)
    NM = wash.names(ns)
    F = json.load(io.open(FINAL, encoding='utf-8')) if os.path.exists(FINAL) else {}
    add = skip = 0
    for fn in sorted(os.listdir(JOB)):
        name = fn[:-5]
        if names_ and name not in names_:
            continue
        Y = read_out(name)
        if not Y or '__bad__' in Y:
            continue
        for it in json.load(io.open(os.path.join(JOB, fn), encoding='utf-8')):
            for f in it['原']:
                k = it['id'] + '|' + f
                y = Y.get(k)
                if not y or k not in src_of:
                    continue
                if check(it, f, y, NM):
                    skip += 1
                    continue
                F[k] = {'from': src_of[k], 'to': y}
                add += 1
    io.open(FINAL, 'w', encoding='utf-8').write(json.dumps(F, ensure_ascii=False, indent=1))
    print('定稿.json：重写并进 %d 条，核不过留洗过的那一版 %d 条' % (add, skip))


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    rest = [x for x in a[1:] if not x.startswith('-')]
    if cmd == 'cut':
        size = int(rest[-1]) if rest and rest[-1].isdigit() else 40
        cut([x for x in rest if not x.isdigit()], size)
    elif cmd == 'recv':
        recv(rest, '-v' in a)
    elif cmd == 'compare':
        compare(rest[0], rest[1] if len(rest) > 1 else os.path.join(RW, '对照_%s.md' % rest[0]))
    elif cmd == 'stat':
        stat(rest[0])
    elif cmd == 'apply':
        apply(rest)
