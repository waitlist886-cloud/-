# 前半生一棵树的牌面字交 Gemini 从头写（12-04 夜起；第二版：全部铺开，加两面牌的选项、旧识那几栏、命路的老话、界面字）。
# 机制（编号、长在哪、接在哪一片、给什么）锁住，Gemini 只写字；事情可以换成同方向更有意思的。牌的字并进 洗稿/定稿.json（from 是源稿原文），
# 界面字并进 洗稿/界面字.json（[{from, to}]，mk_tree.py 出页面时在 tree_src.html 上整段替换）。
#   python -I -X utf8 洗稿/rewrite.py cut [族 src…] [一份几张，默认 40]   不写族就切全部（含 base、旧识、命路、养父母），另出 重写/命路速查.md
#   python -I -X utf8 洗稿/rewrite.py ui                                  从 tree_src.html 抽界面字，切成 重写/活/ui.json
#   bash 洗稿/run_rw.sh [并几路] [份名…]                                 交 agy，成稿 重写/成稿/<份名>.json
#   python -I -X utf8 洗稿/rewrite.py recv [-v] [份名…]                    机器核
#   python -I -X utf8 洗稿/rewrite.py compare <src> [输出.md]               新旧对照（旧的是现在页面上的字）；要在 apply 以前出
#   python -I -X utf8 洗稿/rewrite.py stat [src]                           数鱼八股的句式，新旧各一遍
#   python -I -X utf8 洗稿/rewrite.py apply [份名…]                        核过的并进 定稿.json、界面字.json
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
UIF = os.path.join(HERE, '界面字.json')
sys.path.insert(0, HERE)
import wash  # noqa: E402

AGE = ['六到八岁', '八到十岁', '十到十二岁', '十二到十四岁', '十四到十六岁', '十六到十八岁']
STN = {'STR': '力量', 'DEX': '敏捷', 'MANA': '魔力', 'MIND': '精神', 'VGR': '体魄', 'FTH': '感应'}
BASIC = {'place': ['d'], 'omen': ['d'], 'soul': ['d'], 'blood': ['d'], 'month': ['d'], 'org': ['t', 'd', 'hook'],
         'slot': ['t', 'd', 'hook', 'mem', 'b.t', 'b.d', 'b.hook', 'b.mem', 'bond.how', 'bond.me', 'bond.her', 'bond.gift', 'b.bond.how', 'b.bond.me', 'b.bond.her', 'b.bond.gift']}
LABEL = {'t': '牌名', 'd': '一句', 'hook': '背着的事', 'mem': '记忆', 'pick': '这一面的选项', 'b.t': '那一面·牌名', 'b.d': '那一面·一句', 'b.hook': '那一面·背着的事',
         'b.mem': '那一面·记忆', 'b.pick': '那一面的选项', 'bond.how': '旧识·在哪认得', 'bond.me': '旧识·我对她', 'bond.her': '旧识·她对我', 'bond.gift': '旧识·信物',
         'xian': '露出来的那一下', 'hua': '老话', 'mine': '自己的一句（例）'}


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


def fields(o):
    fs = [f for f in BASIC.get(o['L'], []) if isinstance(wash.get(o, f), str) and wash.get(o, f).strip()]
    if o['L'] == 'slot' and o.get('b'):
        fs += ['pick', 'b.pick']
    return fs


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
    if o.get('bond'):
        g.append('照过面的旅伴：' + o['bond']['n'] + ('（再见面）' if o['bond'].get('again') else '（头一回照面）'))
    return '｜'.join(g)


def card_of(o, BY, PL, OR):
    if o['L'] == 'slot':
        a, b = o['at']
        lay = '叶子·' + (AGE[a] if a == b else AGE[a].split('到')[0] + '到' + AGE[b].split('到')[1])
        if o.get('year'):
            lay += '·那一年（卡里真发生过的事）'
        nd = o.get('need') or {}
        where = '、'.join(PL.get(p, p) for p in (nd.get('anyplace') or [])) or '、'.join(OR.get(x, x) for x in (nd.get('anyorg') or [])) or ''
        up = []
        for f in o.get('fr') or []:
            if f.startswith('p_'):
                up.append('出生地：' + PL.get(f[2:], f))
            elif f.startswith('o_'):
                up.append('养大的人家：' + OR.get(f[2:], f))
            elif f.startswith('m_'):
                up.append('身上有某种小毛病的孩子')
            elif BY.get(f):
                up.append(f + '「' + BY[f]['t'] + '」')
    else:
        lay = {'place': '出生地', 'org': '谁把你养大', 'omen': '天生的小毛病', 'soul': '魂', 'blood': '血', 'month': '生月'}[o['L']] + ('·' + o['t'] if o['L'] != 'org' else '')
        where, up = '', []
    old = {f: wash.get(o, f) for f in fields(o) if f not in ('pick', 'b.pick')}
    c = {'id': o['id'], '层': lay, '长在': where, '接在': up, '给': give(o), '原': old, '写': fields(o)}
    if o.get('b'):
        c['层'] += '｜两面牌：点开以后两个选项，pick 是这一面你怎么做，b.pick 是那一面你怎么做；b.t、b.d 是那一面的结果'
    return c


def cut(srcs, size):
    ns = load(True)
    N = ns['NODES']
    BY = {o['id']: o for o in N}
    PL = {o['place']: o['t'] for o in N if o['L'] == 'place'}
    OR = {o['id'][2:]: o['t'] for o in N if o['L'] == 'org'}
    os.makedirs(JOB, exist_ok=True)
    io.open(os.path.join(RW, '命路速查.md'), 'w', encoding='utf-8').write(
        '# 二十三条命路：在孩子身上露出来是什么样（牌上给了哪一条的痕，那张牌的事就往那一条的方向偏）\n\n' + '\n'.join('- %s：%s' % (p['n'], p['xian']) for p in ns['paths']) + '\n')
    allsrc = sorted({o.get('src') or 'base' for o in N if o['L'] in BASIC})
    want = srcs or allsrc
    n = 0
    for src in want:
        mine = [o for o in N if (o.get('src') or 'base') == src and o['L'] in BASIC]
        groups = collections.OrderedDict()
        for o in mine:
            nd = o.get('need') or {}
            if o['L'] in ('org',):
                k = o['id']
            elif o['L'] in ('soul', 'blood', 'month', 'omen'):
                k = '_' + o['L']
            else:
                k = o.get('place') or (nd.get('anyplace') or [None])[0] or ('o_' + nd['anyorg'][0] if nd.get('anyorg') else None) or ('fl_' + nd['fl'][0] if nd.get('fl') else None) or '其他'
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
    if not srcs or 'paths' in srcs:
        P = []
        for p in ns['paths']:
            P.append({'id': 'path:' + p['n'], '层': '命路·' + p['n'], '长在': '学处：' + p['xue'] + '｜引路人：' + p['who'], '接在': [], '给': '',
                      '原': {'xian': p['xian'], 'hua': p['hua'], 'mine': p['mine']}, '写': ['xian', 'hua', 'mine']})
        for a in ns['ADOPT']:
            P.append({'id': 'adopt:' + a['k'], '层': '被一位老传奇捡回去养大·' + a['n'] + '（' + a['title'] + '）', '长在': '', '接在': [], '给': '', '原': {'d': a['d']}, '写': ['d']})
        io.open(os.path.join(JOB, 'paths.json'), 'w', encoding='utf-8').write(json.dumps(P, ensure_ascii=False, indent=1))
        n += 1
    print('切了 %d 份' % n)


# ---------------- 界面字 ----------------
RUN = r'[一-鿿　-〿！-～“”‘’·…—0-9A-Za-z ]*[一-鿿][一-鿿　-〿！-～“”‘’·…—0-9A-Za-z ]*'
UI_SKIP = ['希尔妲', '珀拉', '卡兰缇娅', '坎黛丝', '托芙', '朵薇', '蕾娃', '苏海拉', '阿卡夏', '米蕾卡', '守序善良', '中立善良', '混乱善良', '守序中立', '绝对中立', '混乱中立', '守序邪恶', '中立邪恶', '混乱邪恶']
# 系统的叫法和代码里拿来比的字，不交出去洗（六维、命路命星本事、比对用的那几样）
UI_KEEP = ['一处寻常的城镇', '六到八岁', '八到十岁', '十到十二岁', '十八岁那天', '启源·初识', '（启源·初识）', 'Special · 天赋', 'Passive · 小毛病', '十二到十四岁', '十四到十六岁', '十六到十八岁', '前半生 · 一棵树（样张）', '前半生 · 样张']
# 五个字以下只洗这几样（按钮、徽记、层名里带鱼八股的）
UI_SHORT = ['那一年', '交给命运', '从头来', '立道', '接住它', '压下去', '露出来：', '有人认出来：', '去学：', '露了出来', '把它压了下去', '接着长', '露出来', '有人认出来', '还没认路', '交给她',
            '就这一枝', '头一道门', '先不认', '就这样定下', '已留', '留下了', '还没认路的', '转了路的', '活过一次的', '前半生立的', '兼修的苗头', '沾上的那几条一点点亮', '只是旧识，至多两位', '那一回，', '他说这一路叫', '的头几课', '它给什么', '给的是', '保留经历，自己定', '照灰字那一句']


def ui_frags():
    src = io.open(os.path.join(TREE, 'tree_src.html'), encoding='utf-8').read()
    body = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
    body = re.sub(r'(?m)^\s*//.*$|(?<=[;,{}])\s*//[^\n]*', '', body)
    s0 = body.find('const Lc = [')
    s1 = body.find('];', s0)
    lc = body[s0:s1] if s0 >= 0 else ''
    seen, out = set(), []
    for m in re.finditer(RUN, body):
        x = m.group(0).strip()
        cj = len(re.findall(r'[一-鿿]', x))
        if cj < 2 or x in seen or x in UI_SKIP or x in UI_KEEP or (cj < 5 and x not in UI_SHORT):
            continue
        if lc and x in lc and body.count(x) == lc.count(x):
            continue          # 凭证的栏名照旧（卡里认这几栏）
        seen.add(x)
        a = body.rfind('\n', 0, m.start()) + 1
        b = body.find('\n', m.end())
        ctxl = body[a:b].strip()
        out.append({'k': 'ui_%03d' % len(out), 'x': x, 'w': ctxl[:220]})
    return out


def ui_cut():
    os.makedirs(JOB, exist_ok=True)
    F = ui_frags()
    io.open(os.path.join(JOB, 'ui.json'), 'w', encoding='utf-8').write(json.dumps(F, ensure_ascii=False, indent=1))
    print('界面字 %d 段' % len(F))


# ---------------- 核 ----------------
def read_out(name):
    p = os.path.join(OUT, name + '.json')
    if not os.path.exists(p):
        return None
    s = re.sub(r'^```(?:json)?\s*|\s*```$', '', io.open(p, encoding='utf-8').read().strip())
    try:
        return json.loads(s)
    except Exception as e:
        return {'__bad__': str(e)}


FISH = [r'立住', r'立起来', r'立起', r'往后', r'后头', r'前头', r'照旧', r'作数', r'认了', r'头一回', r'头一张', r'头一道', r'那一(回|天|夜|年|下|次|片|声|样|条|位|枝)', r'这一(回|行|路|手|样)',
        r'一样东西', r'本钱', r'(?<![公账])账(?!碑|本|册)', r'一下午', r'一整夜', r'一个(夏|冬|春|秋)天', r'看了你一眼', r'(什么|谁)也没', r'不知不觉', r'后来才知道', r'惊得', r'张大了嘴', r'刮目相看', r'锁死', r'裁定']


def check(it, f, y, NM):
    bad = []
    if not isinstance(y, str) or not y.strip():
        return ['空了']
    o = (it.get('原') or {}).get(f, '') if isinstance(it.get('原'), dict) else it.get('x', '')
    lim = {'t': 14, 'mem': 12, 'hook': 28, 'b.t': 14, 'b.mem': 12, 'b.hook': 28, 'pick': 14, 'b.pick': 14, 'hua': 20, 'mine': 30, 'bond.gift': 24, 'bond.me': 34, 'bond.her': 40, 'bond.how': 60}.get(f, 90)
    if f.startswith('ui'):
        lim = max(len(o) * 2 + 10, 12)
    if len(y) > lim:
        bad.append('太长 %d' % len(y))
    bare = re.sub(r'“[^”]*”', '', y)
    for w in wash.BP:
        if w in bare and w not in o:
            bad.append('标点 ' + w)
    if '：' in y and '：' not in o:
        bad.append('标点 ：')
    for w in wash.BW:
        if w in y and w not in o:
            bad.append('禁词 ' + w)
    for p in FISH:
        if re.search(p, y) and not re.search(p, o or ''):
            bad.append('鱼八股 ' + p)
    for t in re.findall(r'【[^】]+】|《[^》]+》', o or ''):
        if t not in y:
            bad.append('丢了 ' + t)
    for n in re.findall(r'[一-鿿]{1,6}·[一-鿿]{1,6}', y):
        if not any(k in n for k in NM if len(k) >= 2) and n not in (o or ''):
            bad.append('新起的名字 ' + n)
    return bad


def job_items(name):
    J = json.load(io.open(os.path.join(JOB, name + '.json'), encoding='utf-8'))
    if name == 'ui':
        return [(it, it['k'], 'ui') for it in J]
    return [(it, it['id'] + '|' + f, f) for it in J for f in it['写']]


def recv(names_, verbose):
    ns = load(True)
    NM = wash.names(ns)
    tot = bad_n = 0
    for fn in sorted(os.listdir(JOB)):
        name = fn[:-5]
        if names_ and name not in names_:
            continue
        Y = read_out(name)
        if Y is None:
            print('%-20s 还没交' % name)
            continue
        if '__bad__' in Y:
            print('%-20s 读不出：%s' % (name, Y['__bad__'][:80]))
            continue
        miss, probs = [], []
        for it, k, f in job_items(name):
            if k not in Y:
                miss.append(k)
                continue
            b = check(it, f, Y[k], NM)
            if b:
                probs.append((k, Y[k], b))
        n = len(job_items(name))
        tot += n
        bad_n += len(probs) + len(miss)
        print('%-20s %4d 条：核不过 %d，漏了 %d' % (name, n, len(probs), len(miss)))
        if verbose:
            for k, y, b in probs:
                print('    %s  %s：%s' % (k, '、'.join(b), y))
            if miss:
                print('    漏：' + '、'.join(miss[:20]))
    print('合计 %d 条，有毛病 %d' % (tot, bad_n))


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
    N = [o for o in ns['NODES'] if (o.get('src') or 'base') == src and o['L'] in BASIC]
    PL = {o['place']: o['t'] for o in ns['NODES'] if o['L'] == 'place'}
    L = ['# 重写：%s（旧的是现在页面上的字，新的是 Gemini 从头写的；机制一样）' % src, '']
    last = None
    for o in N:
        nd = o.get('need') or {}
        g = o['t'] if o['L'] == 'place' else PL.get((nd.get('anyplace') or [''])[0], '') or ('养大的人家' if o['L'] == 'org' or nd.get('anyorg') else '小毛病' if o['L'] == 'omen' else '')
        if g != last:
            L += ['', '## ' + (g or '别的'), '']
            last = g
        for f in fields(o):
            if f in ('mem', 'b.mem'):
                continue
            v = wash.get(o, f) if f not in ('pick', 'b.pick') else ''
            y = Y.get(o['id'] + '|' + f)
            tag = LABEL.get(f, f)
            L.append('- %s　旧：%s' % (tag, v or '（原来没有）'))
            L.append('  %s　新：%s' % ('　' * len(tag), y if y else '（没写）'))
    io.open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('写了', path)


def stat(src):
    PATS = [('鱼八股词', '|'.join(FISH)), ('数字', r'[一二三四五六七八九十两\d]+(夜|天|年|遍|回|个|枚|节|张|页|步)'), ('带台词', r'“'), ('结尾落在大人反应', r'(笑|夸|乐|点头|拍(了拍)?你)[^。]{0,12}。?$')]
    ns = load(True)
    Y = outs()
    N = [o for o in ns['NODES'] if o['L'] == 'slot' and (not src or (o.get('src') or 'base') == src)]
    old = [o.get('d') or '' for o in N]
    new = [Y.get(o['id'] + '|d', '') for o in N]
    print('%s 叶子 %d 张（牌面那一句；新的写了 %d 张）' % (src or '全部', len(N), sum(1 for x in new if x)))
    for nm, p in PATS:
        a = sum(1 for x in old if re.search(p, x))
        b = sum(1 for x in new if x and re.search(p, x))
        print('  %-14s 旧 %4d　新 %4d' % (nm, a, b))


def apply(names_):
    ns0 = load(False)
    src_of = {}
    for o in ns0['NODES']:
        for f in fields(o):
            src_of[o['id'] + '|' + f] = wash.get(o, f) if f not in ('pick', 'b.pick') else None
    for p in ns0['paths']:
        for f in ('xian', 'hua', 'mine'):
            src_of['path:%s|%s' % (p['n'], f)] = p[f]
    for a in ns0['ADOPT']:
        src_of['adopt:%s|d' % a['k']] = a['d']
    ns = load(True)
    NM = wash.names(ns)
    F = json.load(io.open(FINAL, encoding='utf-8')) if os.path.exists(FINAL) else {}
    U = []
    add = skip = 0
    for fn in sorted(os.listdir(JOB)):
        name = fn[:-5]
        if names_ and name not in names_:
            continue
        Y = read_out(name)
        if not Y or '__bad__' in Y:
            continue
        for it, k, f in job_items(name):
            y = Y.get(k)
            if not y:
                continue
            if check(it, f, y, NM):
                skip += 1
                continue
            if name == 'ui':
                if y != it['x']:
                    U.append({'from': it['x'], 'to': y})
                continue
            if k not in src_of:
                continue
            F[k] = {'from': src_of[k], 'to': y}
            add += 1
    io.open(FINAL, 'w', encoding='utf-8').write(json.dumps(F, ensure_ascii=False, indent=1))
    if U:
        io.open(UIF, 'w', encoding='utf-8').write(json.dumps(U, ensure_ascii=False, indent=1))
    print('定稿.json 并进 %d 条，界面字 %d 段，核不过留原来那一版 %d 条' % (add, len(U), skip))


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    rest = [x for x in a[1:] if not x.startswith('-')]
    if cmd == 'cut':
        size = int(rest[-1]) if rest and rest[-1].isdigit() else 40
        cut([x for x in rest if not x.isdigit()], size)
    elif cmd == 'ui':
        ui_cut()
    elif cmd == 'recv':
        recv(rest, '-v' in a)
    elif cmd == 'compare':
        compare(rest[0], rest[1] if len(rest) > 1 else os.path.join(RW, '对照_%s.md' % rest[0]))
    elif cmd == 'stat':
        stat(rest[0] if rest else '')
    elif cmd == 'apply':
        apply(rest)
