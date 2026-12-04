# 一处出生地一棵树（12-04 夜，用户：“让gemini从0开始重新搭建这一个个从根部长出来的树。然后每个选择之后就不要有别的分支了，就只是这个枝桠上长出来的”）。
# Gemini 照 派活说明.md 从零搭一处出生地的十二年（六格），每一片只长在上一格挑的那一片上（两条枝可以长回同一片）；机制照预算表，我拿脚本核。
#   python -I -X utf8 树/tree.py pack <出生地编号…>     出 料/<编号>.md（这一处的人家、卡里的人和事、旧叶子当料、旅伴、记号、本事名册、命路）
#   bash 树/run.sh [并几路] [编号…]                    交 agy，成稿 成稿/<编号>.json
#   python -I -X utf8 树/tree.py check [编号…]          核：结构、每片至少两枝、点数、本事名册、命路名、走法模拟、禁词鱼八股
#   成稿过了就由 mk_tree.py 读进来（树/成稿/*.json），页面上这一处只长树上的叶子。
import collections
import contextlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
LIAO = os.path.join(HERE, '料')
OUT = os.path.join(HERE, '成稿')
sys.path.insert(0, os.path.join(TREE, '洗稿'))
import wash  # noqa: E402

AGE = ['六到八岁', '八到十岁', '十到十二岁', '十二到十四岁', '十四到十六岁', '十六到十八岁']
STK = ['STR', 'DEX', 'MANA', 'MIND', 'VGR', 'FTH']
STN = dict(zip(STK, ['力量', '敏捷', '魔力', '精神', '体魄', '感应']))
MIAO = {'fire': '火', 'light': '光', 'wind': '风', 'dark': '暗', 'ear': '耳', 'nose': '鼻', 'hand': '手', 'earth': '地', 'beast': '兽', 'mind': '记', 'body': '身', 'heart': '人'}


def load():
    argv = sys.argv
    sys.argv = ['mk_tree.py', '--check', '__none__']
    os.environ['NO_TREE'] = '1'
    ns = {'__file__': os.path.join(TREE, 'mk_tree.py'), '__name__': '__main__'}
    cwd = os.getcwd()
    os.chdir(TREE)
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(io.open('mk_tree.py', encoding='utf-8').read(), 'mk_tree.py', 'exec'), ns)
    os.chdir(cwd)
    sys.argv = argv
    os.environ.pop('NO_TREE', None)
    return ns


def roster(ns):
    return [x for p_ in ns['B']['eras']['maze']['periods'] for x in (p_.get('skills') or []) if isinstance(x, dict) and x.get('g')]


def who_can(o, ns):
    nd = o.get('need') or {}
    R = ns['RACES']
    out = []
    for r in nd.get('race', []):
        out.append(R.get(r, {}).get('name', r))
    for s in nd.get('sub', []):
        out.append('人类·' + s if s in ('晨曦', '蔷薇', '圣堂', '月镜', '风铃', '黑耀', '井口长大的', '墙下村的', '公国岭的') else s)
    for r in nd.get('orrace', []):
        out.append(R.get(r, {}).get('name', r))
    return '、'.join(out)


def org_ok(o, place, race_subs):
    nd = o.get('need') or {}
    if nd.get('notplace') and place in nd['notplace']:
        return False
    if nd.get('race') and not any(r in nd['race'] for r, _ in race_subs):
        return False
    anys = [k for k in ('anyplace', 'anysub', 'anyfl', 'anyorg') if nd.get(k)]
    if anys and not any((k == 'anyplace' and place in nd[k]) or (k == 'anysub' and any(s in nd[k] for _, s in race_subs)) or k == 'anyfl' for k in anys):
        return False
    return True


def pack(places):
    ns = load()
    N = ns['NODES']
    BY = {o['id']: o for o in N}
    os.makedirs(LIAO, exist_ok=True)
    R = ns['RACES']
    for place in places:
        P = BY.get('p_' + place)
        if not P:
            print('没有这一处', place)
            continue
        nd = P.get('need') or {}
        rs = []
        for r, v in R.items():
            for s in (v.get('subs') or [{'name': None}]):
                if r in nd.get('race', []) or s['name'] in nd.get('sub', []) or r in nd.get('orrace', []):
                    rs.append((r, s['name']))
        orgs = [o for o in N if o['L'] == 'org' and org_ok(o, place, rs)]
        leaves = [o for o in N if o['L'] == 'slot' and place in ((o.get('need') or {}).get('anyplace') or [])]
        bonds = [o for o in leaves if o.get('bond')]
        years = [o for o in leaves if o.get('year')]
        L = ['# 料：%s（编号 %s）' % (P['t'], place), '']
        L += ['## 这一处', '', P.get('d') or '', '', '长得出这一处的：' + who_can(P, ns) + '。', '']
        L += ['## 谁把你养大（这一处挑得到的人家，编号不带 o_；写 org 根的时候 from 写 "o_编号"）', '']
        for o in orgs:
            cond = ''
            if (o.get('need') or {}).get('fl') or (o.get('need') or {}).get('anyfl'):
                cond = '（要先挑过某样魂或血才出现）'
            L.append('- %s｜%s｜%s%s' % (o['id'][2:], o['t'], o.get('d') or '', cond))
        L += ['', '## 记号（need 里写 {"fl": ["记号"]} 的叶子，只给身上有这样记号的孩子长）', '',
              '- 小毛病带的苗：' + '、'.join('m_%s（%s）' % (k, v) for k, v in MIAO.items()),
              '- 魂：earth（带着另一个世界的记忆，异界魂穿）；不写就是本地第一次出生的寻常的魂',
              '- 血：' + '、'.join('%s（%s）' % ((o.get('fl') or ['?'])[0], o['t']) for o in N if o['L'] == 'blood' and o.get('fl')), '']
        L += ['## 原来这一处的叶子（只当料：卡里的人、地方、规矩从这里取；写法和事情你重新来）', '']
        for o in leaves:
            if o.get('bond'):
                continue
            a, b = o['at']
            extra = []
            if o.get('who'):
                extra.append('认得：' + o['who'])
            if o.get('year'):
                extra.append('卡里真发生过的事')
            L.append('- 【%s】（%s）%s%s' % (o['t'], AGE[a] + ('' if a == b else '到' + AGE[b]), o.get('d') or '', '｜' + '｜'.join(extra) if extra else ''))
        gb = [(k.split('|')[0], v) for k, v in ns['guide_by'].items() if k.split('|')[1] == place]
        if gb:
            L += ['', '## 这一处认得出命路的人（叶子里写到他们可以，引路人那一步页面自己出）', ''] + ['- %s：%s' % x for x in gb]
        if bonds:
            L += ['', '## 这一处碰得上的旅伴（往后 1001 年的同伴；至多写成旧识，不给好感，未满十八岁不写恋爱）', '']
            for o in bonds:
                b = o['bond']
                L.append('- %s（k=%s）：原来写过的一面是“%s”。%s' % (b['n'], b['k'], o['t'], b.get('how') or ''))
        L += ['', '## 本事名册（sk 只能从这里挑，原样写）', '', '、'.join(x['s'] for x in roster(ns)), '']
        L += ['## 二十三条命路（mk 的键只能是这二十三个名字；命路是什么样看 重写/命路速查.md）', '', '、'.join(p['n'] for p in ns['paths']), '']
        notes = []
        for key, m in ns['RACE_MOD'].items():
            if place in json.dumps([r[0] for r in m.get('PLACES', [])]) or ns['OWN'].get(place) == key:
                notes.append(m.get('NOTES', ''))
        if notes:
            L += ['## 写这一处的人留下的出处和锁（照守）', ''] + notes
        io.open(os.path.join(LIAO, place + '.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
        print('料', place, '人家 %d，旧叶子 %d，旅伴 %d' % (len(orgs), len(leaves), len(bonds)))


FISH = [r'立住', r'立起来', r'立起', r'往后', r'后头', r'前头', r'照旧', r'作数', r'认了', r'头一回', r'头一张', r'头一道', r'那一(回|天|夜|年|下|次|片|声|样|条|位|枝)', r'这一(回|行|路|手|样)',
        r'一样东西', r'本钱', r'(?<![公账])账(?!碑|本|册)', r'一下午', r'一整夜', r'一个(夏|冬|春|秋)天', r'看了你一眼', r'(什么|谁)也没', r'不知不觉', r'后来才知道', r'惊得', r'张大了嘴', r'刮目相看', r'锁死', r'裁定']


def read(place):
    p = os.path.join(OUT, place + '.json')
    if not os.path.exists(p):
        return None
    s = re.sub(r'^```(?:json)?\s*|\s*```$', '', io.open(p, encoding='utf-8').read().strip())
    return json.loads(s)


def check(places, verbose=True, ns=None):
    ns = ns or load()
    SK = {x['s'] for x in roster(ns)}
    PN = {p['n'] for p in ns['paths']}
    BONDK = {'aria', 'sylphy', 'fiona', 'camellia', 'sid', 'mia', 'saville', 'eleanor', 'rin', 'fern', 'tifa', 'alice', 'sisne', 'twins'}
    NM = wash.names(ns)
    tot = 0
    for place in places:
        T = read(place)
        if T is None:
            print(place, '还没交')
            continue
        iss = []
        nodes = T.get('nodes') or []
        ids = collections.Counter(n.get('id') for n in nodes)
        iss += ['编号重了 ' + i for i, c in ids.items() if c > 1]
        by = {n['id']: n for n in nodes}
        kids = collections.defaultdict(list)
        for n in nodes:
            s = n.get('slot')
            if s not in range(6):
                iss.append('%s 格写错 %s' % (n['id'], s))
                continue
            for f in n.get('from') or []:
                if f.startswith(('p_', 'o_')):
                    if s != 0:
                        iss.append('%s 不在第 0 格却从 %s 长' % (n['id'], f))
                    if f.startswith('p_') and f != 'p_' + place:
                        iss.append('%s from 写错出生地 %s' % (n['id'], f))
                elif f in by:
                    if by[f].get('slot') != s - 1:
                        iss.append('%s 接的 %s 不在上一格' % (n['id'], f))
                    kids[f].append(n)
                else:
                    iss.append('%s from 指到不存在的 %s' % (n['id'], f))
            if not n.get('from'):
                iss.append('%s 没写 from' % n['id'])
            st = n.get('st') or {}
            if any(k not in STK for k in st) or sum(st.values()) != 4:
                iss.append('%s 属性要合计 4 点、键用六维：%s' % (n['id'], st))
            for x in n.get('sk') or []:
                if x not in SK:
                    iss.append('%s 本事不在名册：%s' % (n['id'], x))
            if len(n.get('sk') or []) > 1:
                iss.append('%s 本事至多一门' % n['id'])
            mk = n.get('mk') or {}
            if not mk or any(k not in PN for k in mk) or sum(mk.values()) > 2:
                iss.append('%s 命路的痕要一到两道、名字对：%s' % (n['id'], mk))
            b = n.get('bond')
            if b and (b.get('k') not in BONDK):
                iss.append('%s 旧识的 k 不对：%s' % (n['id'], b.get('k')))
            txt = json.dumps({k: v for k, v in n.items() if k in ('t', 'd', 'pick', 'hook', 'mem', 'b', 'who', 'bond')}, ensure_ascii=False)
            bare = re.sub(r'“[^”]*”', '', txt)
            for w in ['——', '—', '；', '…', '！']:
                if w in bare:
                    iss.append('%s 标点 %s' % (n['id'], w))
            for w in wash.BW:
                if w in txt:
                    iss.append('%s 禁词 %s' % (n['id'], w))
            for p in FISH:
                if re.search(p, txt):
                    iss.append('%s 鱼八股 %s' % (n['id'], p))
            if len(n.get('t') or '') > 14 or len(n.get('d') or '') > 90:
                iss.append('%s 太长' % n['id'])
            if n.get('b') and not (n.get('pick') and n['b'].get('pick') and n['b'].get('t')):
                iss.append('%s 两面牌要 pick、b.pick、b.t' % n['id'])
        roots = [n for n in nodes if n.get('slot') == 0 and ('p_' + place) in (n.get('from') or []) and not n.get('need') and not n.get('bond')]
        if len(roots) < 3:
            iss.append('第 0 格从出生地直接长的（不带条件）只有 %d 片，要三片往上' % len(roots))
        for n in nodes:
            if n.get('slot', 5) < 5:
                plain = [k for k in kids[n['id']] if not k.get('need') and not k.get('bond')]
                if len(plain) < 2:
                    iss.append('%s 底下不带条件的枝只有 %d 条（要两条往上）' % (n['id'], len(plain)))
        # 走法：从不带条件的根走到第 5 格，数命路攒没攒够、本事、阅历
        routes = []

        def walk(n, path):
            if len(routes) > 20000:
                return
            path = path + [n]
            if n['slot'] == 5:
                routes.append(path)
                return
            for k in kids[n['id']]:
                if not k.get('need') and not k.get('bond'):
                    walk(k, path)
        for r in roots:
            walk(r, [])
        if routes:
            got3 = 0
            skc = []
            for rt in routes:
                m = collections.Counter()
                ok = False
                for n in rt[:4]:
                    m.update(n.get('mk') or {})
                    if max(m.values() or [0]) >= 3:
                        ok = True
                got3 += ok
                skc.append(sum(len(n.get('sk') or []) for n in rt))
            info = '走法 %d 条，第十四岁以前攒够一条命路三道痕的 %d%%，一条走法学到的本事 %d 到 %d 门' % (len(routes), 100 * got3 // len(routes), min(skc), max(skc))
        else:
            info = '没有一条走得到第 5 格'
            iss.append(info)
        per = collections.Counter(n.get('slot') for n in nodes)
        print('%s：%d 片（各格 %s），两面牌 %d，旧识 %d，%s，问题 %d' % (place, len(nodes), [per[i] for i in range(6)], sum(1 for n in nodes if n.get('b')), sum(1 for n in nodes if n.get('bond')), info, len(iss)))
        if verbose:
            for x in iss[:60]:
                print('   ', x)
        tot += len(iss)
    return tot


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    rest = a[1:]
    if cmd == 'pack':
        pack(rest)
    elif cmd == 'check':
        if not rest:
            rest = [f[:-5] for f in sorted(os.listdir(OUT)) if f.endswith('.json')] if os.path.isdir(OUT) else []
        check(rest)
