#!/usr/bin/env python3
# 前半生·一棵树长到别的纪（12-10 起：迷宫纪前传）。由 mk_tree.py 调：
#   python -I -X utf8 底稿/门面/第二轮/建档/转生模拟/样张_树/mk_tree.py --era maze_pre
# 不带 --era 的 mk_tree.py 照旧出 1001 那一页，这一支一行都不碰它的输出。
# 做法（铺开四纪/前传/引擎说明.md）：
#   1. 数据另搭一套：出生地、养大的人家、十二年的叶子照 铺开四纪/<纪>/料/ 和 成稿/ 出（成稿有几份算几份，缺的出生地先不长）；
#      魂、种族、支系、名字、样子、誓心照 1001 那一套；血、生月、兆头、星、赐物、老家族照 纪元表.json 和年份挡。
#   2. 页面源稿 tree_src.html 不动：先照 1001 一样套界面字（洗稿/界面字.json），再套这里 PATCHES 那一串换字（每一处断言命中次数），
#      页面头上塞 const ERA（纪元表）和开局年份 YR，节点带 ys（开局年份窗）的照 YR 长不长。
#   3. 出 本地看的 样张_树/<纪元表 local>、嵌进外壳的 小样_外壳/tree/<纪元表 file>，外壳的清单 小样_外壳/data/tree_eras.json，
#      对不上的单子 铺开四纪/<纪>/引擎_单子.md（每回重写）。
import io
import json
import os
import re
import shutil

ERA_DIR = {'maze_pre': '前传', 'bronze': '山铜纪', 'strife': '纷争纪', 'moon': '月银纪'}


def _read(p):
    return io.open(p, encoding='utf-8').read()


def _secs(s):
    out = {}
    for m in re.finditer(r'^## (.+?)\n(.*?)(?=^## |\Z)', s, re.M | re.S):
        out[m.group(1).strip()] = m.group(2)
    return out


def _sec(S, head):
    for k, v in S.items():
        if k.startswith(head):
            return v
    return ''


def _noparen(s):
    for _ in range(3):
        s = re.sub(r'（[^（）]*）|\([^()]*\)', '', s)
    return s


def _split_top(s, sep='、'):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch in '（(':
            depth += 1
        elif ch in '）)':
            depth = max(0, depth - 1)
        if ch == sep and depth == 0:
            out.append(cur)
            cur = ''
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def own_pools(G, book, SYS):
    """照 mk_tree.py 搭池子那一段，换成 book 那一纪：没有这一纪那一版的不收，名字、注照这一纪的；痕苗照 树/星_痕苗.json 盖"""
    full_of, miao_of = G['full_of'], G['miao_of']
    SP, PS = [], []
    ok = lambda st: not st.get('eras') or isinstance(st['eras'].get(book), dict)
    for st in G['STARS']['stars']:
        if st['type'] not in ('Special', 'Passive') or not ok(st):
            continue
        m = (st.get('eras') or {}).get(book) or {}
        mz = (st.get('eras') or {}).get('maze') or {}
        tag, path = miao_of(st)
        o = {'id': st['id'], 'n': m.get('name') or st['name'], 't': m.get('tier') or st['tier'], 'd': m.get('note') or st.get('brief', ''), 'miao': tag, 'path': path, 'base': st['name']}
        if isinstance(mz, dict) and mz.get('name'):
            o['mz'] = mz['name']
        if st.get('need'):
            o['need'] = st['need']
        full_of(o, st)
        (SP if st['type'] == 'Special' else PS).append(o)
    AR = [full_of({'id': st['id'], 'n': ((st.get('eras') or {}).get(book) or {}).get('name') or st['name'], 't': st['tier'], 'ty': st['type'], 'd': ((st.get('eras') or {}).get(book) or {}).get('note') or st.get('brief', '')}, st)
          for st in G['STARS']['stars'] if st['type'] in ('Art', 'Active') and ok(st)]
    hm_f = os.path.join(G['HERE'], '树', '星_痕苗.json')
    if os.path.exists(hm_f):
        HM = json.load(io.open(hm_f, encoding='utf-8'))
        for o in SP + PS + AR:
            v = HM.get(str(o['id']))
            if isinstance(v, dict):
                for f in ('path', 'miao'):
                    if v.get(f):
                        o[f] = v[f]
    out = []
    for lst in (SP, PS, AR):
        l2 = []
        for x in lst:
            x2 = dict(x)
            if str(x['id']) in SYS:
                x2['ys'] = SYS[str(x['id'])]
            l2.append(x2)
        out.append(l2)
    return out


def legends_of(SHELL, E):
    """老传奇的名单（short、full、title、rose、died，年份是这一纪的）。前传照迷宫纪那一本的 legends.json；
    山铜纪那一本没有这一份，照它的图鉴（atlas.json 里在哪几页是传奇）和 life.json（哪一年到传奇、哪一年死）推"""
    if E.get('legends') == 'strife_list':
        return strife_legends(SHELL, E)
    if E.get('legends') == 'moon_life':
        return moon_legends(SHELL, E)
    if E.get('legends') != 'bronze_atlas':
        return json.load(io.open(os.path.join(SHELL, '..', '小样_迷宫纪书', 'legends.json'), encoding='utf-8'))['legends']
    BK = os.path.join(SHELL, '..', '小样_山铜纪书', 'data')
    A = json.load(io.open(os.path.join(BK, 'atlas.json'), encoding='utf-8'))
    LF = json.load(io.open(os.path.join(BK, 'life.json'), encoding='utf-8'))['people']
    seg = {'p%d' % (i + 1): (a, b) for i, (_, a, b) in enumerate(E['seg'])}
    by = {}
    for p in A['people']:
        for pg, kind in (p.get('at') or {}).items():
            if kind == '传奇' and pg in seg:
                r = by.setdefault(p['n'], {'pages': set(), 't': ''})
                r['pages'].add(pg)
                r['t'] = r['t'] or p.get('t') or ''
    out = []
    for n, r in by.items():
        pg = sorted(r['pages'])
        a0, b0 = seg[pg[0]][0], seg[pg[-1]][1]
        lf = LF.get(n) or {}
        kr = [y - E['abs'] for y, k in lf.get('k') or [] if k == '传奇']
        rose = None if pg[0] == 'p1' and (not kr or kr[0] <= 2) else (kr[0] if kr and kr[0] <= seg[pg[0]][1] else a0)
        died = lf['d'] - E['abs'] if lf.get('d') else (None if pg[-1] == 'p6' else b0)
        out.append({'short': n.split('·')[0], 'full': n, 'title': r['t'] or '传奇', 'rose': rose, 'died': died})
    return out


STRIFE_KINGS = {'诺伦·晨曦', '乌尔德·缪恩米洛', '诗蔻蒂·罗森戴尔', '薇儿丹蒂·岚身'}          # 四位开国之君不当“老传奇捡回去的孩子”的人选（纪元表第十一节）


def strife_legends(SHELL, E):
    """纷争纪：名单照 tools/strife_legends.py 的 L（名号·名字、族、起头那一张、末一张），到传奇、死的年份先照 小样_纷争纪书/data/life.json，
    那里没有的照牌的年份（strife.json 的 eras[].years）"""
    import runpy
    root = os.path.normpath(os.path.join(SHELL, '..', '..', '..'))
    L = runpy.run_path(os.path.join(root, 'tools', 'strife_legends.py'), run_name='strife_legends')['L']
    BK = os.path.join(SHELL, '..', '小样_纷争纪书', 'data')
    cards = json.load(io.open(os.path.join(BK, 'strife.json'), encoding='utf-8'))['eras']
    LF = json.load(io.open(os.path.join(BK, 'life.json'), encoding='utf-8'))['people']
    AT = {p['n'] for p in json.load(io.open(os.path.join(BK, 'atlas.json'), encoding='utf-8'))['people']}
    win = []
    for e in cards:
        y = e['years']
        nums = [int(x) for x in re.findall(r'\d+', y)]
        if y.startswith('元年'):
            a, b = 1, (nums[-1] if nums else 1)
        else:
            a, b = nums[0], (E['to'] if '山铜纪' in y else nums[-1])
        win.append((a, b))
    out = []
    for nm, race, c0, c1 in L:
        base = re.sub(r'（[^）]*）', '', nm)
        parts = base.split('·')
        if base in LF or base in AT or len(parts) == 1:
            title, full = '', base
        else:
            title, full = parts[0], '·'.join(parts[1:])
        if full in STRIFE_KINGS:
            continue
        lf = LF.get(full) or {}
        kr = [y - E['abs'] for y, k in lf.get('k') or [] if k == '传奇']
        rose = kr[0] if kr else win[c0 - 1][0]
        died = (lf['d'] - E['abs']) if lf.get('d') else (None if c1 is None else win[c1 - 1][1])
        if died is not None and died >= E['to']:
            died = None
        out.append({'short': full.split('·')[0], 'full': full, 'title': title or '传奇', 'rose': rose, 'died': died, 'race': race})
    return out


def moon_legends(SHELL, E):
    """月银纪：名单照 小样_月银纪书/data/life.json（k 里有“传奇”那一年的人），死的年份照 d；料里点名的才捡孩子，名字照 life.json 的写法"""
    LF = json.load(io.open(os.path.join(SHELL, '..', '小样_月银纪书', 'data', 'life.json'), encoding='utf-8'))['people']
    out = []
    for full, v in LF.items():
        kr = [y for y, k in v.get('k') or [] if k == '传奇']
        if not kr:
            continue
        nm = re.sub(r'（[^）]*）', '', full)
        out.append({'short': nm.split('·')[0], 'full': nm, 'title': '传奇', 'rose': kr[0], 'died': v.get('d'), 'race': v.get('r', '')})
    return out


def run(G, key):
    HERE, SHELL, NL, js = G['HERE'], G['SHELL'], G['NL'], G['js']
    ED = os.path.normpath(os.path.join(HERE, '..', '铺开四纪', ERA_DIR[key]))
    E = json.load(io.open(os.path.join(ED, '纪元表.json'), encoding='utf-8'))
    ST, LIST = E.get('key') in ('strife', 'moon'), E.get('legends') in ('strife_list', 'moon_life')          # 月银纪照纷争纪那几样走（料的写法一样）
    TIEF, WEST18 = E.get('e18_tief') is not None, E.get('e18_west') is not None
    BIG = E.get('big', 9999)          # 纷争纪：年份过了 9999，“没有上限”换成 99999（别的纪照旧 9999，一个字节不变）
    LIAO, GAO = os.path.join(ED, '料'), os.environ.get('ERA_GAO') or os.path.join(ED, '成稿')          # ERA_GAO：走查时拿一份试验的成稿目录顶上
    B = G['B']
    RACES = B['eras'][E['book']]['races']
    RN = {v['name']: k for k, v in RACES.items()}
    RN.update({'人鱼': 'merfolk', '兽人': 'beastkin', '海民': 'merfolk', '真龙': 'truedragon', '真龙幼崽': 'truedragon', '矮人族': 'dwarf', '精灵族': 'elf'})
    SUBS = {k: [s['name'] for s in v.get('subs') or []] for k, v in RACES.items()}
    SUB2R = {}
    for k, v in SUBS.items():
        for s in v:
            SUB2R.setdefault(s, k)
    SUBFROM = {s['name']: s.get('from') for v in RACES.values() for s in v.get('subs') or [] if s.get('from')}
    SUBTO = {s['name']: s.get('to') for v in RACES.values() for s in v.get('subs') or [] if s.get('to')}          # 山铜纪：灰雨城支到 661、往西的车队 661 到 861
    ALLR = [k for k in RACES if k not in ('truedragon',)]
    REP = {'pin_miss': [], 'grow_bad': [], 'grow_note': [], 'org_bad': [], 'org_year': [], 'org_note': [], 'adopt': [], 'guide_bad': [], 'omen_add': [], 'adopt_all': [], 'no_gao': [], 'gao_bad': [], 'cover': [], 'omen_drop': [], 'e18': [], 'west': []}
    OUT_IMG = os.path.join(HERE, 'img')
    have_img = lambda n: os.path.exists(os.path.join(OUT_IMG, n + '.webp'))

    def name_of(seg, cur):
        """一段“族·支”或“族”或“支”→ (race, sub)；认不出回 None"""
        seg = seg.strip(' 。；，')
        if '·' in seg:
            r, sb = [x.strip() for x in seg.split('·', 1)]
            if r in SUB2R:          # 木精灵·翠冠、暗精灵·幽阶：前一截就是支系，后一截是家
                return (SUB2R[r], r)
            rk = RN.get(r)
            if not rk:
                return None
            if sb in SUBS[rk]:
                return (rk, sb)
            if sb + '精灵' in SUBS[rk]:          # 精灵·木、精灵·暗
                return (rk, sb + '精灵')
            if rk == 'custom' or sb in ('全部', '各支', '各系', ''):
                return (rk, None)
            REP['grow_note'].append(('', '支系认不出，照整族收：' + seg))
            return (rk, None)
        if seg == '魔族各系':
            return ('demon', None)
        if seg in RN:
            return (RN[seg], None)
        if cur and seg in SUBS.get(cur, []):
            return (cur, seg)
        if seg in SUB2R:
            return (SUB2R[seg], seg)
        return None

    def parse_grow(pl, body):
        races, subs = set(), set()
        m = re.search(r'长得出这一处的(?:（[^）]*）)?[：:](.*?)(?=这一处的年份窗|\Z)', body, re.S)
        if not m:
            REP['grow_bad'].append((pl, '没有“长得出这一处的”那一段'))
            return races, subs
        txt = m.group(1)
        lines = [ln.strip()[2:].strip() for ln in txt.splitlines() if ln.strip().startswith('- ')]
        if not lines and txt.strip():
            lines = [txt.strip()]
        for ln in lines:
            main = _noparen(ln)
            main = re.split(r'[，。；：]|——', main)[0]
            if re.search(r'不在|没有|不长|^别的族|拿不准|卡里没写|不列', main):
                REP['grow_note'].append((pl, '没收（写的是不在这一处）：' + ln[:60]))
                continue
            if re.search(r'年起|年以后|拿不准', ln):
                REP['grow_note'].append((pl, '带年份或拿不准，照全程收：' + ln[:70]))
            cur = None
            for seg in _split_top(main):
                got = name_of(seg, cur)
                if not got:
                    REP['grow_bad'].append((pl, seg + '　｜　' + ln[:60]))
                    continue
                cur = got[0]
                if got[1]:
                    subs.add(got[1])
                else:
                    races.add(got[0])
        return races, subs

    def years_of(s):
        a = b = None
        m = re.search(r'(\d+)\s*年?\s*(?:到|至|－|-|–|~)\s*约?\s*(\d+)', s)
        if m:
            return int(m.group(1)), int(m.group(2))
        m = re.search(r'(\d+)\s*年[^，。；、\d（）]{0,6}?(?:起|以后|之后)', s) or re.search(r'(\d+)\s*(?:起|以后|之后)', s)
        if m:
            a = int(m.group(1))
        m = re.search(r'(\d+)\s*年[^，。；\d]{0,4}?(?:以前|之前|为止)', s) or re.search(r'(\d+)\s*(?:以前|之前|为止)', s)
        if m:
            b = int(m.group(1))
        return a, b

    def org_years(note):
        first = re.split(r'[，。；（(｜]', note.strip())[0].strip()
        m = re.match(r'^(?:只在)?\s*约?\s*(\d+)\s*年?\s*(?:到|至)\s*约?\s*(\d+)', first)
        if m:
            return int(m.group(1)), int(m.group(2))
        m = re.match(r'^到\s*约?\s*(\d+)', first)
        if m:
            return None, int(m.group(1))
        if re.match(r'^约?\s*\d', first):
            return years_of(first)
        return None, None

    def e18_cond(pl, S):
        """纷争纪的十八岁那一刻：[起, 止, 一句, 条件]；条件是 {'race': […]} 或 {'sub': […]}，空的是这一处谁都算"""
        got, ANY = [], []
        SUBN = sorted({s for v in SUBS.values() for s in v}, key=len, reverse=True)
        LNS = _sec(S, '十八岁那一刻').splitlines()
        if E.get('e18_bad'):          # 月银纪：缩进的几条（照出身挑）接进上一条，一条一句
            L2 = []
            for ln in LNS:
                mm = re.match(r'^\s{2,}- (.+)$', ln)
                if mm and L2:
                    one = re.sub(r'^([^：:]{1,14})[：:]', r'\1，', mm.group(1).strip())
                    L2[-1] = L2[-1].rstrip('：: ') + ('：' if L2[-1].rstrip().endswith(('：', ':')) else '') + one + '。'
                else:
                    L2.append(ln)
            LNS = L2
        for ln in LNS:
            m = re.match(r'^- ([^：:]{1,24})[：:](.+)$', ln.strip())
            if not m:
                continue
            head, txt = m.group(1).strip(), re.sub(r'\s+', '', _noparen(m.group(2))).replace('★', '').strip('，；。 ')
            BADW = r'卡里没写|不编|拿不准|主会话|纪元表|引擎|倾向写|照留|叶子' + ('|' + E['e18_bad'] if E.get('e18_bad') else '')
            if re.search(BADW, txt) and E.get('e18_bad'):          # 月银纪：一句里夹着写给人看的话，冒号后头那一截干净的留下，剩下的整句去掉；头上剩个“或者”的拿掉
                keep = []
                for x in re.split(r'(?<=。)', txt + '。'):
                    if not x or x == '。':
                        continue
                    if re.search(BADW, x):
                        x = x.split('：', 1)[1] if '：' in x and not re.search(BADW, x.split('：', 1)[1]) else ''
                    if x:
                        keep.append(x)
                txt = re.sub(r'^或者', '', ''.join(keep)).strip('，；。 ')
            elif re.search(BADW, txt):          # 一句里夹着写给人看的话：去掉那几句，剩下的照收
                txt = ''.join(x for x in re.split(r'(?<=。)', txt + '。') if x and not re.search(BADW, x)).strip('，；。 ')
            if len(txt) < 3:
                REP['e18'].append((pl, '读着是写给人看的话，没收：' + ln.strip()[:50]))
                continue
            if _noparen(head).strip() in ('全程', '全窗', '全段', '全纪') or head.startswith(('照', '或者')):
                got.append([-9999, BIG, txt + '。', {}])
                continue
            a, b = years_of(head)
            if E.get('e18_bad') and a is None and b is None:          # 月银纪：“开局 1 年”这种只写一年的
                mm = re.search(r'(\d+)\s*年', head)
                if mm:
                    a = b = int(mm.group(1))
            h0 = _noparen(head)
            cond = {}
            rr = [k for k, v in RN.items() if k in h0 and len(k) >= 2]
            if '生角' in h0:
                rr.append('魔族')
            ss = [x for x in SUBN if x in h0 or (len(x) >= 3 and re.sub(r'(的孩子|的人家|的|家)$', '', h0) and x.startswith(re.sub(r'(的孩子|的人家|的|家)$', '', h0)))]
            if re.match(r'^(墙那边|营里|魔族那边|魔族那一边)', h0):
                cond['race'] = ['demon', 'tiefling']
            elif re.match(r'^墙这边', h0):
                cond['race'] = [x for x in ALLR if x not in ('demon',)]
            elif ss:
                cond['sub'] = ss[:1]
            elif rr:
                rk = sorted({RN[x] for x in rr})
                cond['race'] = rk
            if a is None and b is None and not cond and E.get('e18_bad') and not re.search(r'成年', head):          # 月银纪：头一截是人家、出身（守火人家的孩子：……），当这一处谁都算的“或者”，至多三样并成一句
                ANY.append(re.sub(r'(的孩子|人家)$', r'\1', _noparen(head).strip()) + '，' + txt)
                REP['e18'].append((pl, '头一截是人家、出身，并进“或者”：' + ln.strip()[:50]))
                continue
            if a is None and b is None and not cond:
                REP['e18'].append((pl, '头一截不是年份、也不是族和支系，没收：' + ln.strip()[:50]))
                continue
            a = a if a is not None else -9999
            b = b if b is not None else BIG
            if cond:
                REP['e18'].append((pl, '照%s收：%s' % ('支系 ' + '、'.join(cond['sub']) if cond.get('sub') else '族 ' + '、'.join(cond['race']), ln.strip()[:50])))
            got.append([a, b, txt + '。', cond])
        if ANY:
            got.append([-9999, BIG, '。或者'.join(ANY[:3]) + '。', {}])
        return got

    # ---------------- 地图上的钉：era_map 那一纪的 map_<纪>.json（跟 1001 同一张底图、同一套坐标） ----------------
    EM = os.path.normpath(os.path.join(SHELL, '..', '..', '状态栏', '大框', 'era_map'))
    MAPJ = json.load(io.open(os.path.join(EM, 'map_%s.json' % E['book']), encoding='utf-8'))
    ART = (json.load(io.open(os.path.join(EM, 'art.json'), encoding='utf-8')).get(E['book']) or {})
    CAND = []
    for p in MAPJ['pins']:
        for nm in {p['n'], p.get('full') or p['n'], *(p.get('keys') or [])}:
            if nm and len(nm) >= 2:
                CAND.append((nm, p['n'], p['x'], p['y'], p.get('a'), p.get('b'), p['n']))
    for s in MAPJ.get('subs') or []:
        if s.get('k') and len(s['k']) >= 2 and '井下' not in (s.get('p') or ''):          # 井下那几层的不当出生地
            CAND.append((s['k'], s['k'], s['x'], s['y'], None, None, None))

    def pin_of(pl, title, about, yrs):
        def pick(text):
            hits = [c for c in CAND if c[0] in text and (c[4] is None or not yrs or (c[4] <= yrs[1] and (c[5] or 99999) >= yrs[0]))]
            return max(hits, key=lambda c: (len(c[0]), c[6] is not None)) if hits else None
        h = pick(title)
        how = '标题'
        if not h:
            h = pick(about[:80])
            how = '这一处头一句'
        if not h:
            REP['pin_miss'].append((pl, title))
            return None, None
        return {'land': h[1], 'x': h[2], 'y': h[3]}, (ART.get(h[6]) if h[6] else None, how, h[0])

    # ---------------- 1001 那一套里照搬的层 ----------------
    OUT0 = G['NODES_OUT']
    keep_L = {'soul', 'race', 'sub', 'heart'}
    NODES = []
    OMEN_CHK, MONTH_EW = [], []
    for o in OUT0:
        if o['L'] in keep_L:
            o2 = dict(o)
            if o['L'] == 'sub' and (o2.get('sub') in SUBFROM or o2.get('sub') in SUBTO):
                o2['ys'] = [SUBFROM.get(o2['sub'], -9999), SUBTO.get(o2['sub'], BIG)]
            NODES.append(o2)
        elif o['L'] == 'blood' and o['id'] in E['blood_keep']:
            o2 = dict(o)
            if E['blood_keep'][o['id']]:
                o2['ys'] = E['blood_keep'][o['id']]
            if (E.get('blood_need') or {}).get(o['id']):          # 山铜纪：老姓底下的血落在哪几支，照这一纪的
                o2['need'] = E['blood_need'][o['id']]
            if (E.get('blood_t') or {}).get(o['id']):          # 月银纪：“金血”这个名字这一纪没有
                o2['t'] = E['blood_t'][o['id']]
            var = (E.get('blood_var') or {}).get(o['id'])
            if var:          # 山铜纪：这一纪的说法，照开局年份分几段（头一段用原来的 id）
                for j, (a, b, d) in enumerate(var):
                    o3 = dict(o2, d=d, id=o['id'] if j == 0 else '%s%d' % (o['id'], j + 1))
                    if (a, b) != (-9999, BIG):
                        o3['ys'] = [a, b]
                    NODES.append(o3)
                continue
            NODES.append(o2)
        elif o['L'] == 'omen':
            o2 = dict(o)
            o2.pop('boost', None)
            if o2.get('passive') in E['omen_ys']:
                o2['ys'] = E['omen_ys'][o2['passive']]
            if E.get('star_pool') == 'own':
                OMEN_CHK.append(o2)          # 这一纪池子里没有的那一颗，兆头不挂（星的池子搭好以后再挡）
            NODES.append(o2)
        elif o['L'] not in ('place', 'org', 'slot', 'month', 'blood', 'omen'):
            NODES.append(dict(o))
    if E.get('own_subs'):          # 山铜纪：支系照这一纪 build 里的（灰雨城、往西的车队这些；半身人、半兽人这一纪不分支），1001 那几支不带过来
        old = {(o['need']['race'][0], o['sub']): o for o in NODES if o['L'] == 'sub'}
        NODES[:] = [o for o in NODES if o['L'] != 'sub']
        at = next(i for i, o in enumerate(NODES) if o['L'] == 'race') + sum(1 for o in NODES if o['L'] == 'race')
        new = []
        for rk, rv in RACES.items():
            for j, sb in enumerate(rv.get('subs') or []):
                b0 = old.get((rk, sb['name']))
                o = dict(b0) if b0 else {'id': 's_%s_%d' % (rk, j), 'L': 'sub', 't': sb['name'], 'd': sb.get('note', ''), 'need': {'race': [rk]}, 'sub': sb['name']}
                o['id'], o['d'] = 's_%s_%d' % (rk, j), sb.get('note') or o.get('d', '')
                o.pop('ys', None)
                if sb.get('from') is not None or sb.get('to') is not None:
                    o['ys'] = [sb.get('from') if sb.get('from') is not None else -9999, sb.get('to') if sb.get('to') is not None else BIG]
                if sb['name'] in (E.get('sub_ys') or {}):          # 月银纪：矮人三支 1500 起、兽耳八支 1001 起，暗精灵、深潮裔不给
                    o['ys'] = list(E['sub_ys'][sb['name']])
                for q, (a0, b0_, t0, d0) in enumerate((E.get('sub_alias') or {}).get(sb['name']) or []):          # 纷争纪：系名叫开以前照样子叫
                    o2 = dict(o, id='s_%s_%d%s' % (rk, j, chr(97 + q)), t=t0, d=d0, ys=[a0, b0_])
                    new.append(o2)
                    lo, hi = o.get('ys') or [-9999, BIG]
                    o['ys'] = [max(lo, b0_ + 1), hi]
                new.append(o)
        NODES[at:at] = new
    for o in [o for o in NODES if o['L'] == 'race']:          # 纷争纪：哪一族哪几年长得出（真龙幼体 200 到 296），叫法哪一年起（提夫林 1051 起）
        rk = o.get('race')
        if rk in (E.get('race_ys') or {}):
            o['ys'] = list(E['race_ys'][rk])
        if rk in (E.get('race_alias') or {}):
            y1, t0, d0 = E['race_alias'][rk]
            lo, hi = o.get('ys') or [-9999, BIG]
            NODES.insert(NODES.index(o), dict(o, id=o['id'] + '_a', t=t0, d=d0, ys=[lo, y1 - 1]))
            o['ys'] = [max(lo, y1), hi]
    MIAO_OK = set(G.get('MIAO', {}).values()) | {'fire', 'light', 'wind', 'dark', 'ear', 'nose', 'hand', 'earth', 'beast', 'mind', 'body', 'heart'}
    # 生月：一月一样事，年份不到的那一句换成这个月的节（照出生那一年 = 开局年份 − 18 算）
    mo0 = {o['id']: o for o in OUT0 if o['L'] == 'month'}
    if E.get('month_fmt'):          # 山铜纪：挂节不挂神；一月几段（出生那一年的窗），东西两套（西边照魔族那一边的节，出生地认出来以后再挂 need）
        for side, MS in (('e', E['months']), ('w', E.get('months_west') or [])):
            for j, vs in enumerate(MS):
                base = mo0['mo_%d' % j]
                for k, (ev, a, b, *_t) in enumerate(vs):
                    o = dict(base, d=E['month_fmt'] % ev, id='mo_%d%s%s' % (j, '' if side == 'e' else 'w', '' if k == 0 else chr(97 + k)))
                    if len(vs[k]) > 3:          # 月银纪：月名照这一段（祭火数冬天、万兽当地的月名、诸国坛轮）
                        o['t'] = vs[k][3]
                    if (a, b) != (-9999, BIG):
                        o['ys'] = [a + 18 if a > -9999 else -9999, b + 18 if b < BIG else BIG]
                    if E.get('months_west'):
                        MONTH_EW.append((side, o))
                    NODES.append(o)
    for j, (t0, d0, a, b) in enumerate(E.get('month_extra') or []):          # 月银纪：添的那一天（几年一回加在一年末尾）
        NODES.append(dict(mo0['mo_11'], id='mo_x%d' % j, t=t0, d=d0, ys=[a + 18, BIG]))
    for j, (ev, frm, fb) in enumerate([] if E.get('month_fmt') else E['months']):
        base = mo0['mo_%d' % j]
        mn = base['t']
        mk_d = lambda e: '%s。家里小神坛供%s，小名照祂的名字起个谐音。' % (e, base['god'])
        a = dict(base, d=mk_d(ev))
        if frm:
            a['ys'] = [frm + 18, BIG]
            b2 = dict(base, id='mo_%dx' % j, d=mk_d(fb), ys=[-9999, frm + 17])
            NODES.extend([a, b2])
        else:
            NODES.append(a)
    # ---------------- 星：照建档的池子，带开局年份窗（eras.maze 的 from、to，跟外壳 starPool 一样） ----------------
    SYS = {}
    for st in G['STARS']['stars']:
        e = (st.get('eras') or {}).get(E['book'])
        if isinstance(e, dict) and (e.get('from') is not None or e.get('to') is not None):
            SYS[str(st['id'])] = [e.get('from') if e.get('from') is not None else -9999, e.get('to') if e.get('to') is not None else BIG]
        if str(st['id']) in (E.get('star_from_fix') or {}):          # 月银纪：第一歌六位的生来星 stars.json 写着 1001 起，引擎这一头先照纪元表改（stars.json 没动）
            SYS[str(st['id'])] = [E['star_from_fix'][str(st['id'])], (SYS.get(str(st['id'])) or [0, BIG])[1]]
    def with_ys(lst):
        out = []
        for x in lst:
            x2 = dict(x)
            if str(x['id']) in SYS:
                x2['ys'] = SYS[str(x['id'])]
            out.append(x2)
        return out
    if E.get('star_pool') == 'own':          # 山铜纪：照这一纪那一版另搭三个池子（跟外壳 starPool 一个口径：没有这一纪那一版的不收，名字和注照这一纪的）
        SPECIALS, PASSIVES, ARTS = own_pools(G, E['book'], SYS)
        have = {x.get('base') or x['n'] for x in PASSIVES} | {x['n'] for x in PASSIVES} | {x['mz'] for x in PASSIVES if x.get('mz')}
        base_n = {k: x for x in PASSIVES for k in (x.get('base'), x.get('mz'), x['n']) if k}
        for o in OMEN_CHK:
            if o.get('passive') not in have:
                NODES.remove(o)
                REP['omen_drop'].append(o['passive'])
            else:
                st = base_n.get(o['passive'])
                if st and str(st['id']) in SYS:
                    o['ys'] = SYS[str(st['id'])]
    else:
        SPECIALS, PASSIVES, ARTS = with_ys(G['SPECIALS']), with_ys(G['PASSIVES']), with_ys(G['ARTS'])
    PS_N = {x['n']: x for x in PASSIVES}
    PS_N.update({x['base']: x for x in PASSIVES if x.get('base') and x['base'] not in PS_N})
    # ---------------- 出生地、养大的人家、叶子：一份成稿一处 ----------------
    O1001 = {o['id'][2:]: o for o in G['NODES'] if o['L'] == 'org'}
    ADB = {a['n']: a for a in G['ADOPT']}
    LEG = legends_of(SHELL, E)
    LEG = [r for r in LEG if r['short'] not in (E.get('pupil_skip') or [])]          # 月银纪：住在水底的珀拉、凯尔萨斯不当养大孩子的人
    LEG = sorted(LEG, key=lambda r: -len(r['full']))
    ADOPT, PINS, GUIDE, XUE, PEND = {}, {}, {}, {}, []
    DUPORG = {}
    WEST, E18_BY = [], {}
    places, TREES = [], {}
    liao_files = sorted(f[:-3] for f in os.listdir(LIAO) if f.endswith('.md'))
    gao_files = sorted(f[:-5] for f in os.listdir(GAO) if f.endswith('.json')) if os.path.isdir(GAO) else []
    REP['no_gao'] = [p for p in liao_files if p not in gao_files]
    n_leaf = 0
    for pl in gao_files:
        try:
            T = json.loads(re.sub(r'^```(?:json)?\s*|\s*```$', '', _read(os.path.join(GAO, pl + '.json')).strip()))
        except Exception as ex:          # 还在写的那一份读不了，先跳过
            REP['gao_bad'].append((pl, '读不了：%s' % ex))
            continue
        if not os.path.exists(os.path.join(LIAO, pl + '.md')):
            REP['gao_bad'].append((pl, '没有料'))
            continue
        L = _read(os.path.join(LIAO, pl + '.md'))
        S = _secs(L)
        head = re.search(r'^# 料：(.+)$', L, re.M).group(1).strip()
        title = re.split(r'（', head)[0].strip()
        about = _sec(S, '这一处')
        about1 = next((ln.strip() for ln in about.splitlines() if ln.strip()), '')
        yrs = T.get('years')
        if not yrs:
            m = re.search(r'年份窗[：:]\s*\[(\d+),\s*(\d+)\]', L)
            yrs = [int(m.group(1)), int(m.group(2))] if m else None
        if pl.endswith('elsewhere') and E.get('else_parse'):          # 月银纪：别处那几棵也照料里“长得出这一处的”认（只认到族；认不出的照寻常的几族）
            rs, ss = parse_grow(pl, about)
            rr0 = sorted(set(rs) | {SUB2R[x] for x in ss if x in SUB2R})
            need = {'race': rr0 or [x for x in ALLR if x not in ('demon', 'tiefling')]}
            REP.setdefault('else_race', []).append((pl, '、'.join(RACES[x]['name'] for x in need['race'])))
        elif pl.endswith('elsewhere'):
            need = {'race': list(ALLR)}
        else:
            rs, ss = parse_grow(pl, about)
            need = {k: sorted(v) for k, v in (('race', rs), ('sub', ss)) if v}
            if not need and pl not in (E.get('need_fix') or {}):
                REP['gao_bad'].append((pl, '料里认不出一样长得出的种族支系，这一处不长'))
                continue
        if pl in (E.get('need_fix') or {}):          # 月银纪：料里那一段写得散、认不全的，照纪元表 need_fix（出生地单子和纪元表第十一节）
            REP.setdefault('need_fix', []).append((pl, json.dumps(need, ensure_ascii=False), json.dumps(E['need_fix'][pl], ensure_ascii=False)))
            need = dict(E['need_fix'][pl])
        headc = re.sub(r'[，,]\s*编号[^）]*', '', head)          # 标题括号里“编号 q…，段名”那一截不拿来对钉（段名里有“黑潮”）
        if E.get('guide_loose'):
            headc = re.sub(r'（编号[^）]*）', '', headc)          # 山铜纪的写法：（编号 b1_…，段名），段名不拿来对钉（前传那一页照旧，一个字不动）
        pin, art = (None, None) if pl.endswith('elsewhere') else pin_of(pl, headc, about1, yrs)
        P = {'id': 'p_' + pl, 'L': 'place', 't': title, 'd': _noparen(T.get('d') or about1[:80]).replace('★', '').strip(), 'need': need, 'place': pl, 'src': 'pre'}
        if yrs:
            P['ys'] = list(yrs)
        if art and art[0]:
            P['img'] = art[0]
        if pin:
            PINS[pl] = pin
            REP['cover'].append((pl, title, pin['land'], art[1], art[2], bool(art[0])))
        if pl in (E.get('west_fixed') or []):          # 纷争纪：出生地单子备注写着“魔族那一边”的
            WEST.append(pl)
            REP['west'].append((pl, title, '出生地单子的备注写着“魔族那一边”' + ('（链船那一头是墙这边，混住）' if pl in (E.get('mix_places') or []) else '')))
        if E.get('west_kw'):          # 山铜纪：墙那边的出生地（生月挂魔族那一边的节，十八岁那一刻照西边的）
            wtxt = title + about1[:120]
            hit = [k for k in E['west_kw'] if k in wtxt]
            if hit and '墙东' not in wtxt:
                WEST.append(pl)
                REP['west'].append((pl, title, '标题或“这一处”头一句里有：' + '、'.join(hit)))
        if TIEF:          # 纷争纪：头一截可以是族、支系（提夫林、暗精灵、白鸢（46 起）……），写成第四格的条件
            got = e18_cond(pl, S)
            if got:
                E18_BY[pl] = got
            else:
                REP['e18'].append((pl, '料里没有“十八岁那一刻”，照年份档'))
        elif WEST18:          # 山铜纪：料里 ## 十八岁那一刻 一行一段，照开局年份挑
            got = []
            for ln in _sec(S, '十八岁那一刻').splitlines():
                m = re.match(r'^- ([^：:]{1,24})[：:](.+)$', ln.strip())
                if not m:
                    continue
                txt = re.sub(r'\s+', '', _noparen(m.group(2))).replace('★', '').strip('，；。 ')
                if re.search(r'卡里没写|不编|拿不准|主会话|纪元表', txt):
                    REP['e18'].append((pl, '读着是写给人看的话，没收：' + ln.strip()[:50]))
                    continue
                if '全程' in m.group(1):
                    a, b = -9999, BIG
                else:
                    a, b = years_of(m.group(1))
                    if a is None and b is None:
                        REP['e18'].append((pl, '头一截不是年份，没收：' + ln.strip()[:50]))
                        continue
                    a = a if a is not None else -9999
                    b = b if b is not None else BIG
                got.append([a, b, txt + '。'])
            if got:
                E18_BY[pl] = got
            else:
                REP['e18'].append((pl, '料里没有“十八岁那一刻”，照年份档'))
        NODES.append(P)
        places.append(pl)
        TREES[pl] = T
        # 养大的人家：料里 ## 谁把你养大，id 照成稿里 o_ 开头的根；同 id 的照 1001 那一家给的东西
        ORG_LINES = _sec(S, '谁把你养大').splitlines()
        for li, ln in enumerate(ORG_LINES):
            m = re.match(r'^- ([a-z][a-z0-9_]*)｜(.+)$', ln.strip())
            if m and LIST and m.group(1) == 'legend_pupil':          # 纷争纪：“点开挑：”后头一行一位写在下面几行
                more = []
                for ln2 in ORG_LINES[li + 1:]:
                    if re.match(r'^- ([a-z][a-z0-9_]*)｜', ln2.strip()) or ln2.startswith('#'):
                        break
                    if ln2.strip().startswith('- '):
                        more.append(ln2.strip()[2:])
                if more:
                    ln = ln.rstrip() + '；' + '；'.join(more)
                    m = re.match(r'^- ([a-z][a-z0-9_]*)｜(.+)$', ln.strip())
            if not m:
                if ln.strip().startswith('- '):
                    REP['org_bad'].append((pl, ln.strip()[:70]))
                continue
            ok, parts = m.group(1), m.group(2).split('｜')
            if len(parts) < 2:
                REP['org_bad'].append((pl, ln.strip()[:70]))
                continue
            nm, d, note = parts[0].strip(), parts[1].strip(), '｜'.join(parts[2:]).strip()
            nm_raw = nm
            if E.get('org_only_name'):          # 纷争纪：“（只给真龙幼体）”写在名字的括号里，名字上不给玩家看
                nm = _noparen(nm).replace('★', '').strip()
            if not re.search(r'\d', note):                     # 年份写在说明的括号里的，拿来当年份
                note = ' '.join(x for x in re.findall(r'（[^（）]*）', d) if re.search(r'\d+ ?年', x)) or note
            d = _noparen(d).replace('★', '').strip()          # 出处、拿不准这些括号注不给玩家看
            if E.get('org_bad'):          # 月银纪：说明里夹着写给人看的话（卡里没写、点开时写成、只给某族……），那几句不给玩家看
                d0 = d
                d = ''.join(x for x in re.split(r'(?<=。)', d) if x and not re.search(E['org_bad'], x)).strip() or re.split(r'[。]', d)[0] + '。'
                if d != d0:
                    REP.setdefault('org_trim', []).append((pl, ok, d0[:80]))
            base = O1001.get(ok) or {}
            o = {'id': 'o_%s__%s' % (pl, ok), 'L': 'org', 't': nm, 'd': d, 'ok': ok, 'src': 'pre'}
            if ST and any(x['id'] == o['id'] for x in NODES):          # 纷争纪：一处料里墙这边、墙那边各写了一家同名的（z8_elsewhere 两家 legend_pupil），后一家另起 id，叶子两家都接
                o['id'] += '_2'
                DUPORG.setdefault(pl, {}).setdefault(ok, []).append(o['id'])
                REP.setdefault('dup_org', []).append((pl, ok))
            for f in ('st', 'sk', 'mk', 'fl', 'star'):          # 人和债是 1001 那一家的，不搬
                if base.get(f):
                    o[f] = base[f]
            if not base:
                o['st'] = {'VGR': 2, 'MIND': 2}
                if re.search(r'孤儿|无父无母|捡回|捡来|没爹没娘', nm + d):
                    o['fl'] = ['orphan']
                o['star'] = 1
            if have_img('torg_' + ok):
                o['img'] = 'torg_' + ok
            nd = {'anyplace': [pl]}
            if base.get('need', {}).get('notrace'):
                nd['notrace'] = base['need']['notrace']
            if ST:          # 纷争纪：只认说明头一截写的年份（“233年起”“约 60 起”“到 168”“只在 9631 到 9752”），括号里、后半句里提到的年份不算；捡孩子那一家照各位传奇自己的
                a, b = (None, None) if ok == 'legend_pupil' else org_years(note)
            else:
                a, b = years_of(note)
            if a is not None or b is not None:
                o['ys'] = [(a if a is not None else -9999) + 12, (b if b is not None else BIG) + 12]
                if ST and yrs and (o['ys'][0] > yrs[1] or o['ys'][1] < yrs[0]):
                    REP['org_note'].append((pl, ok, '说明头一截的年份 %s 跟这一处的窗 %s 叠不上，照全程：%s' % (o['ys'], yrs, note[:50])))
                    o.pop('ys')
                else:
                    REP['org_year'].append((pl, ok, note[:50], o['ys']))
            elif re.search(r'\d', note):
                REP['org_note'].append((pl, ok, '年份没认出来，照全程：' + note[:60]))
            m2 = re.search(r'只给([^。；，]+)', note)
            if not m2 and E.get('org_only_name'):
                m2 = re.search(r'只给([^。；，（）]+)', nm_raw)
            if m2:
                rr, ssb = [], []
                for seg in _split_top(_noparen(m2.group(1))):
                    seg = re.sub(r'(的孩子|的人家|人家|的)$', '', seg.strip())
                    got = name_of(seg, None)
                    if got and got[1]:
                        ssb.append(got[1])
                    elif got:
                        rr.append(got[0])
                    else:
                        REP['org_note'].append((pl, ok, '只给哪一族认不出：' + seg))
                if rr:
                    nd['race'] = rr
                if ssb:
                    nd['anysub'] = ssb
            elif note and not re.search(r'\d', note):
                REP['org_note'].append((pl, ok, '没管：' + note[:60]))
            if ST and ok == 'legend_pupil' and re.search(r'只在魔族|魔族林子|只挑魔族|魔族的传奇|魔族传奇', nm + d + note):
                nd['race'] = ['demon', 'tiefling']
            o['need'] = nd
            if ok == 'legend_pupil':          # 老传奇捡回去的：料里点到的那几位（照迷宫纪那一本的传奇名单认名字，年份照他成传奇、故去的那一年挡）
                txt = d + '；' + note
                hits = []
                for r in LEG:
                    for nm in {r['full'], r['short']}:
                        for mm in re.finditer(re.escape(nm), txt):
                            if not any(h[0] <= mm.start() < h[1] for h in hits):
                                hits.append((mm.start(), mm.start() + len(nm), r))
                hits.sort(key=lambda h: h[0])
                ks = []
                for j, (i0, i1, r) in enumerate(hits):
                    nx = hits[j + 1][0] if j + 1 < len(hits) else len(txt)
                    win = re.split(r'[；。、]', txt[i1:nx])[0] if not txt[i1:i1 + 1] == '（' else txt[i1:nx]
                    if re.search(r'不放|收不收|没写他收孩子|没写她收孩子', win):
                        REP['adopt'].append((pl, '料里写了不放进来：' + r['full']))
                        continue
                    k = r['full']
                    if k not in ADOPT:
                        b0 = {} if LIST else (ADB.get(r['full']) or ADB.get(r['short']) or {})
                        par = re.match(r'^（([^）]*)）', txt[i1:nx])
                        ADOPT[k] = dict(k=k, n=k, title=b0.get('title') or r['title'], d=b0.get('d') or (_noparen(par.group(1)).replace('★', '').strip('，；。 ') if par and LIST else par.group(1) if par else r['title'] + ('，这一段在世的传奇。' if LIST else '，一位不上名录的老传奇。')),
                                        need=b0.get('need'), ys=[(r['rose'] if r.get('rose') else -9999) + 12, (r['died'] if r.get('died') else BIG) + 12])
                        if '她' in win and '他' not in win:
                            ADOPT[k]['f'] = 1
                    if k not in ks:
                        ks.append(k)
                if ks:
                    o['ad'] = ks
                elif LIST and re.search(r'不给|没有住在|没有老传奇|没有在世', txt):          # 纷争纪：料里写了这一段没有、不给的，这一枝不长
                    REP['adopt'].append((pl, '料里写了这一段没有在世的传奇、不给，这一家不长'))
                    REP.setdefault('_dropped_org', []).append({'pl': pl, 'ok': ok})
                    continue
                elif LIST:          # 纷争纪：没点名的照这一纪那一年在世的全部名单（四位开国之君除外）
                    REP['adopt_all'].append(pl)
                    for r in LEG:
                        k = r['full']
                        if k not in ADOPT:
                            ADOPT[k] = dict(k=k, n=k, title=r['title'], d=r['title'] + '，这一段在世的传奇。', need=(['demon', 'tiefling'] if r.get('race') == '魔族' else [x for x in ALLR if x != 'demon']),
                                            ys=[(r['rose'] if r.get('rose') is not None else -9999) + 12, (r['died'] if r.get('died') is not None else BIG) + 12])
                        ks.append(k)
                    o['ad'] = ks
                else:
                    REP['adopt_all'].append(pl)
                o['d'] = E.get('pupil_d') or '没有那一份血。一位不上名录的老传奇把你捡了回去。点开挑是谁。'
                PEND.append(o)
            NODES.append(o)
        if ST:
            have_o = {o['ok'] for o in NODES if o['L'] == 'org' and o['id'].startswith('o_%s__' % pl)} | {o['ok'] for o in REP.get('_dropped_org', []) if o['pl'] == pl}
            roots = sorted({f[2:] for n in T.get('nodes') or [] for f in n.get('from') or [] if f.startswith('o_')})
            for r0 in roots:
                fx = (E.get('org_fix') or {}).get(pl, {}).get(r0)
                if fx:
                    REP.setdefault('o_fix', []).append((pl, r0, fx))
                elif r0 not in have_o:
                    REP.setdefault('o_bad', []).append((pl, r0, sum(1 for n in T.get('nodes') or [] if 'o_' + r0 in (n.get('from') or []))))
            if E.get('org_root_only'):          # 月银纪：成稿里没有根的那一家，页面上不给；有根的照根那几片长得出的开局年份收窄
                for o in [o for o in NODES if o['L'] == 'org' and o['id'].startswith('o_%s__' % pl)]:
                    if o['ok'] not in roots:
                        NODES.remove(o)
                        if o in PEND:
                            PEND.remove(o)
                        REP.setdefault('org_noroot', []).append((pl, o['ok'], o['t']))
                        continue
                    rs0 = [n for n in T.get('nodes') or [] if int(n.get('slot', 0)) == 0 and 'o_' + o['ok'] in (n.get('from') or [])]
                    if rs0 and all(n.get('yr') for n in rs0):
                        lo, hi = min(n['yr'][0] for n in rs0) + 12, max(n['yr'][-1] for n in rs0) + 12
                        y0 = o.get('ys') or [-9999, BIG]
                        o['ys'] = [max(lo, y0[0]), min(hi, y0[1])]
                        REP.setdefault('org_rooty', []).append((pl, o['ok'], o['t'], o['ys']))
            ry = (E.get('race_ys') or {}).get('truedragon') or [-9999, BIG]
            if 'truedragon' in (need.get('race') or []) and (not yrs or (yrs[0] <= ry[1] and yrs[1] >= ry[0])) and not any(o['L'] == 'org' and o['id'].startswith('o_%s__' % pl) and 'truedragon' in ((o.get('need') or {}).get('race') or []) for o in NODES):
                o = {'id': 'o_%s__dragon' % pl, 'L': 'org', 't': '雪坡上那一枚卵', 'd': '没有谁把你孵出来。你在山腹的热里自己破了壳，龙裔的人家远远看着，不敢走近。', 'ok': 'dragon', 'src': 'pre',
                     'st': {'VGR': 2, 'FTH': 2}, 'star': 1, 'need': {'anyplace': [pl], 'race': ['truedragon']}}
                NODES.append(o)
                REP.setdefault('dragon_org', []).append(pl)
        # 认得出命路的人、去哪里学：头一截是一条命路名的才收，引路人和学处都写头一句
        PNS = {p['n'] for p in G['paths']}
        for ln in _sec(S, '认得出命路').splitlines():
            m = re.match(r'^- ([^｜]+)｜(.+)$', ln.strip())
            if not m:
                continue
            heads = [h.strip() for h in re.split(r'[、,，]', m.group(1)) if h.strip()]
            if not heads or not all(h in PNS for h in heads):
                continue
            txt = m.group(2)
            if '拿不准' in txt:
                REP['guide_bad'].append((pl, m.group(1), '拿不准，没收'))
                continue
            first = re.split(r'[，；。]', _noparen(txt))[0].strip()
            first = re.sub(r'【[^】]*】', '', first).strip('，、 ')
            if len(first) < 3:
                REP['guide_bad'].append((pl, m.group(1), txt[:40]))
                continue
            a, _b = years_of(txt)
            for h in heads:
                GUIDE[h + '|' + pl] = [first[:28], a if (a and yrs and a > yrs[0]) else 0]
                XUE[h + '|' + pl] = [first[:28], a if (a and yrs and a > yrs[0]) else 0]
        if E.get('path_seg'):          # 月银纪：料里“这一处的路叫什么”那张表，学处照这一处的叫法（引路人照各段的，在纪元表 path_seg）
            PMg = E.get('path_merge') or {}
            for ln in _sec(S, '这一处的路叫什么').splitlines():
                m = re.match(r'^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|', ln.strip())
                if not m or set(m.group(1)) <= set('-: '):
                    continue
                heads = [PMg.get(h.strip(), h.strip()) for h in re.split(r'[、,，]', m.group(1)) if h.strip()]
                if not heads or not all(h in PNS for h in heads):
                    continue
                txt = re.sub(r'【[^】]*】', '', _noparen(m.group(2)))
                name = re.split(r'[：:，；。]', txt)[0].strip(' 、')
                a, _b = years_of(m.group(2))
                if len(name) < 2:
                    continue
                for h in heads:
                    if h + '|' + pl not in XUE:
                        XUE[h + '|' + pl] = [name[:28], a if (a and yrs and a > yrs[0]) else 0]
                        REP.setdefault('xue_moon', []).append((pl, h, name[:28], a or ''))
        if E.get('guide_loose'):          # 山铜纪的料：一行头一截是人或地方（守门人、碑匠、白烛殿），后头写着“X那一路”的，引路人取头一截、学处取后头头一句
            for ln in _sec(S, '认得出命路').splitlines():
                m = re.match(r'^- ([^：｜]{2,24})[：｜](.+)$', ln.strip())
                if not m:
                    continue
                head0, txt = _noparen(m.group(1)).strip(' ，、'), m.group(2)
                if all(h.strip() in PNS for h in re.split(r'[、,，]', m.group(1)) if h.strip()):
                    continue
                if re.search(r'拿不准|对手|不当引路人|只写|不写谁', ln):
                    REP['guide_bad'].append((pl, head0, '拿不准、是对手或者只写一句，没收'))
                    continue
                ps = []
                for mm in re.finditer(r'(%s)(?:那一路|的苗头|那条路|一路)' % '|'.join(sorted(PNS, key=len, reverse=True)), _noparen(txt)):
                    if mm.group(1) not in ps:
                        ps.append(mm.group(1))
                if not ps or len(head0) < 2:
                    continue
                first = re.split(r'[，；。]', re.sub(r'【[^】]*】', '', _noparen(txt)))[0].strip('，、 ')
                a, _b = years_of(head0 + '，' + txt)
                a = a if (a and yrs and a > yrs[0]) else 0
                for h in ps:
                    if h + '|' + pl not in GUIDE:
                        GUIDE[h + '|' + pl] = [head0[:28], a]
                        XUE[h + '|' + pl] = [(first if len(first) >= 3 else head0)[:28], a]
                        REP['guide_bad'].append((pl, h, '收了（照这一纪的写法认的）：引路人 %s｜学处 %s%s' % (head0[:20], XUE[h + '|' + pl][0], '｜%d 年起' % a if a else '')))
        # 记号里写着的体质，池子里有这一颗 Passive 的，挂成这一处的兆头
        seen = {o.get('passive') for o in NODES if o['L'] == 'omen'}
        for j, ln in enumerate(_sec(S, '记号').splitlines()):
            m = re.match(r'^- ([^：:｜（(]+)[：:｜]?(.*)$', ln.strip())
            if not m:
                continue
            for nm in [x.strip() for x in m.group(1).split('、') if x.strip()]:
                st = PS_N.get(nm)
                if not st:
                    continue
                key = 'om_%s_%s' % (pl, nm)
                if any(o['id'] == key for o in NODES):
                    continue
                dd = re.sub(r'\s+', '', _noparen(m.group(2)))
                dd = re.split(r'[。]', dd)[0].strip('，、：:。 ')
                if len(dd) < 4:
                    dd = st.get('d') or nm
                o = {'id': key, 'L': 'omen', 't': '【%s】' % nm, 'd': dd + '。', 'passive': nm, 'src': 'pre', 'need': {'anyplace': [pl]}}
                if st.get('path'):
                    o['mk'] = {st['path']: 1}
                if st.get('miao'):
                    o['miao'] = st['miao']
                    o['fl'] = ['m_' + st['miao']]
                if str(st['id']) in SYS:
                    o['ys'] = SYS[str(st['id'])]
                m3 = re.search(r'只给([^。；，（]+)', m.group(2))
                if m3:
                    got = name_of(m3.group(1), None)
                    if got and got[1]:
                        o['need']['anysub'] = [got[1]]
                    elif got:
                        o['need']['race'] = [got[0]]
                NODES.append(o)
                REP['omen_add'].append((pl, nm))
        # 叶子
        pre = 't_%s_' % pl
        seen_leaf = set()
        OWNR = sorted({r for n in T.get('nodes') or [] for r in ((n.get('need') or {}).get('race') or [])} & set(E.get('race_own_chain') or []))          # 月银纪：魔族在人家里那几棵，魔族的孩子只走带 need 的那一串
        for n in T.get('nodes') or []:
            if n.get('id') in seen_leaf:          # 成稿里同一个 id 写了两回：留头一片，报出来
                REP['gao_bad'].append((pl, '叶子 id 重了，只留头一片：' + str(n.get('id'))))
                continue
            seen_leaf.add(n.get('id'))
            s = int(n.get('slot', 0))
            fr = []
            for f in n.get('from') or []:
                if f.startswith('o_'):
                    f2 = (E.get('org_fix') or {}).get(pl, {}).get(f[2:], f[2:])          # 纷争纪：成稿根上写的编号跟料对不上、看得出是同一家的
                    fr.append('o_%s__%s' % (pl, f2))
                    fr.extend(DUPORG.get(pl, {}).get(f2, []))
                elif f.startswith(('p_', 'm_')):
                    fr.append(f)
                else:
                    fr.append('c_' + pre + f)
            need = dict(n.get('need') or {})
            for k0, v0 in (n.get('not') or {}).items():          # 纷争纪起：叶子可以带 not（写法跟 need 一样），race→notrace、place→notplace、fl→notfl
                need['not' + k0] = v0
                REP.setdefault('not', []).append((pl, n['id'], n.get('t', ''), json.dumps(v0, ensure_ascii=False)))
            for k0, v0 in (n.get('need') or {}).items():
                if k0 not in ('race', 'fl', 'sub', 'anysub'):
                    REP.setdefault('need_bad', []).append((pl, n['id'], '%s %s' % (k0, v0)))
                elif k0 == 'fl':
                    for f0 in v0:
                        if not (f0 == 'earth' or (f0 == 'gold' and E.get('key') == 'moon') or f0.startswith('bd_') or (f0.startswith('m_') and f0[2:] in MIAO_OK)):
                            REP.setdefault('need_bad', []).append((pl, n['id'], 'fl ' + f0))
            need['anyplace'] = [pl]
            if OWNR and not need.get('race'):
                need['notrace'] = sorted(set(need.get('notrace') or []) | set(OWNR))
                REP.setdefault('own_chain', {}).setdefault(pl, [0, OWNR])[0] += 1
            c = {'id': 'c_' + pre + n['id'], 'L': 'slot', 't': n['t'], 'd': n.get('d', ''), 'at': [s, s], 'need': need, 'fr': fr,
                 'st': n.get('st'), 'sk': n.get('sk'), 'mk': n.get('mk'), 'mem': n.get('mem') or n['t'], 'tr': pl, 'src': 'tree'}
            for k in ('who', 'hook', 'xp', 'ox', 'b', 'pick', 'year'):
                if n.get(k):
                    c[k] = n[k]
            if n.get('item'):
                it = n['item']
                c['item'] = it.get('n') if isinstance(it, dict) else it
            if n.get('bond'):
                bd = dict(n['bond'])
                full = bd.get('n') or ''
                for w in ([n['who']] if isinstance(n.get('who'), str) else n.get('who') or []):
                    nm0 = w.split('（')[0]
                    if full and nm0.startswith(full) and len(nm0) > len(full):
                        full = nm0
                bd['n'] = full
                txt = ''.join(str(bd.get(k) or '') for k in ('how', 'me', 'her')) + n.get('d', '')
                bd['ta'] = '他' if txt.count('他') > txt.count('她') else '她'
                c['bond'] = bd
            if n.get('yr'):
                a, b = n['yr'][0], n['yr'][-1]
                c['ys'] = [a + 12 - 2 * s, b + 12 - 2 * s]
            NODES.append({k: v for k, v in c.items() if v not in (None, [], {}, '')})
            n_leaf += 1
    MIX = [p0 for p0 in (E.get('mix_places') or []) if p0 in places]
    PURE = [p0 for p0 in WEST if p0 not in MIX]
    for side, o in MONTH_EW:          # 生月东西两套：西边那一套只给墙那边的出生地
        if E.get('mix_places') is not None:          # 纷争纪：墙那边的照西边的；混住的几处两套都给，西边那一套只给魔族和提夫林的孩子
            if side == 'w':
                o['need'] = dict(o.get('need') or {}, anyplace=list(PURE))
                if MIX:
                    NODES.insert(NODES.index(o) + 1, dict(o, id=o['id'] + 'm', need=dict(o.get('need') or {}, anyplace=list(MIX), race=['demon', 'tiefling'])))
            elif PURE:
                o['need'] = dict(o.get('need') or {}, notplace=list(PURE))
            continue
        if side == 'w':
            if WEST:
                o['need'] = dict(o.get('need') or {}, anyplace=list(WEST))
            else:
                NODES.remove(o)
        elif WEST:
            o['need'] = dict(o.get('need') or {}, notplace=list(WEST))
    # 老传奇捡回去的那一家：料里没点名的，照各处点过的全部名单加 1001 那一套，年份照他成传奇、故去那一年挡；这一处这几年一位也挑不着的，这一家不长
    for a in G['ADOPT']:
        if a['n'] in ADOPT:
            continue
        r = next((r for r in LEG if a['n'] in (r['full'], r['short'])), None)
        ADOPT[a['n']] = dict(a, ys=[(r['rose'] if r and r.get('rose') else -9999) + 12, (r['died'] if r and r.get('died') else BIG) + 12] if r else [983, BIG])
    for o in PEND:
        pool = [ADOPT[k] for k in (o.get('ad') or ADOPT)]
        lo, hi = min(a['ys'][0] for a in pool), max(a['ys'][1] for a in pool)
        y0 = o.get('ys') or [-9999, BIG]
        lo, hi = max(lo, y0[0]), min(hi, y0[1])
        P0 = next(x for x in NODES if x['id'] == 'p_' + o['need']['anyplace'][0])
        if P0.get('ys'):
            lo, hi = max(lo, P0['ys'][0]), min(hi, P0['ys'][1])
        if lo > hi:
            NODES.remove(o)
            REP['adopt'].append((o['need']['anyplace'][0], '这一处这几年一位也挑不着，这一家不长'))
        elif (lo, hi) != tuple(y0):
            o['ys'] = [lo, hi]
    PATHS_E, GOLD_E = G['paths'], G['GOLD']
    if E.get('path_merge'):          # 纷争纪：铁律、解构整纪没走成路，痕并进断罪、真理，页面上只摆二十一条
        PM = E['path_merge']
        PATHS_E = [p0 for p0 in G['paths'] if p0['n'] not in PM]
        def _mk(m):
            if not isinstance(m, dict):
                return m
            out = {}
            for k0, v0 in m.items():
                out[PM.get(k0, k0)] = out.get(PM.get(k0, k0), 0) + v0
            return out
        for o in NODES:
            if o.get('mk'):
                o['mk'] = _mk(o['mk'])
            if isinstance(o.get('b'), dict) and o['b'].get('mk'):
                o['b'] = dict(o['b'], mk=_mk(o['b']['mk']))
        for lst in (SPECIALS, PASSIVES, ARTS):
            for x in lst:
                if x.get('path') in PM:
                    x['path'] = PM[x['path']]
        for D0 in (GUIDE, XUE):
            for k0 in list(D0):
                h0, pl0 = k0.split('|', 1)
                if h0 in PM:
                    v0 = D0.pop(k0)
                    D0.setdefault(PM[h0] + '|' + pl0, v0)
    if E.get('path_alias'):
        E['alias'] = E['path_alias']
    if E.get('path_seg'):          # 月银纪：整纪没有路名，页面上一律照各段的叫法（静态这一份只是垫底，页面上 MOON_JS 照开局年份换）
        E['alias'] = {p0['n']: [p0['n'], BIG + 1, ''] for p0 in PATHS_E}
    if E.get('path_who'):          # 纷争纪：料里没写引路人、学处的，二十一条照这一纪的老兵、残卷术士、夜医、领路人……（1001 那一套写着公会、星坠、高岚城）
        PATHS_E = [dict(p0, who=E['path_who'][p0['n']][0], xue=E['path_who'][p0['n']][1]) if p0['n'] in E['path_who'] else p0 for p0 in PATHS_E]
    if E.get('gold'):          # 纷争纪：神亲照 gold.json 纷争纪那一段，挑出生那一年还没倒下的（开局年份 < 倒下那一年 + 18）
        GD = json.load(io.open(os.path.join(SHELL, 'data', 'gold.json'), encoding='utf-8'))['eras'][E['gold']]['gods']
        GOLD_E = []
        for g in GD:
            if g.get('off'):
                continue
            x = dict(n=g['n'], tag=g.get('tag', ''), star=g.get('star', ''), rule=g.get('rule', ''))
            if E.get('gold_since') is not None:          # 月银纪：神亲从孩子出生那一年已经聚成的神里挑（gold.json 的 fell 是纷争纪的年份，这一纪不用）
                sn = g.get('since') if g.get('since') is not None else E['gold_since'].get(g['n'])
                if sn is None:
                    REP.setdefault('gold_miss', []).append(g['n'])
                    continue
                if g.get('since') is None:
                    REP.setdefault('gold_fill', []).append((g['n'], sn))
                x['ys'] = [max(sn, E.get('gold_min', -9999)) + 18, BIG]
                GOLD_E.append(x)
                continue
            if g.get('fell'):
                x['ys'] = [-9999, g['fell'] + 17]
            GOLD_E.append(x)
    if E.get('key') == 'moon':          # 月银纪：一处给了某一族，这一族在窗里哪几年从第 0 格走得到第 5 格（走不通的年份这一处不给这一族，页面上 PRY 挡）
        E['prys'] = moon_prys(NODES, TREES, BIG, REP, E.get('race_own_chain') or ())
    # 1001 那几处出生地的 id 撞不撞（不该撞）
    ids = [o['id'] for o in NODES]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    assert not dup, ('节点 id 重了', dup[:8])
    # ---------------- 赐物、老家族：带年份窗 ----------------
    GIFTS = []
    for g in G['_G'].get('gifts', []) + G['_G'].get('relics', []):
        av = g.get('avail')
        if av is not None and av.get(E['book']) is None:
            continue
        if g in G['_G'].get('relics', []) and not av:
            continue
        g2 = dict(g, kind='relic' if g in G['_G'].get('relics', []) else 'gift')
        if av:
            g2['ys'] = [av[E['book']], BIG]
        GIFTS.append(g2)
    KIN = {}
    for rk, rv in RACES.items():
        for s in rv.get('subs') or []:
            k2 = [dict(n=k['name'], d=k.get('note', ''), blood=k.get('blood', ''), **({'ys': [k['from'], BIG]} if k.get('from') else {})) for k in (s.get('kin') or [])]
            if k2:
                KIN[rk + '|' + s['name']] = k2
    # ---------------- 页面 ----------------
    if WEST18:          # 山铜纪：十八岁那一刻照出生地（料里那一段）、墙那边照西边的年份档
        E['e18_by'], E['west_places'] = E18_BY, WEST
    if E.get('maps'):          # 纷争纪：底图照开局年份换（约 3600 年那一张到 4500，以后是约 7000 年那一张）
        E['maps_js'] = [[m0[0], m0[1], m0[2]] for m0 in E['maps']]
    pre_js = ('const ERA = %s;%slet YR = ERA.y0, WISH_ON = false;%s' % (js(E), NL, NL)
              + 'const yOk = (n) => !n || !n.ys || (YR >= n.ys[0] && YR <= n.ys[1]);' + NL
              + 'const ET = (k) => { for (const t of ERA.tiers) if (YR >= t.from && YR <= t.to && t[k] != null) return t[k]; return ERA.tx[k] != null ? ERA.tx[k] : \'\'; };' + NL
              + 'const wishesOf = () => ERA.wishes.filter((w) => YR >= w[2] && YR <= w[3]).map((w) => [w[0], w[1]]);' + NL
              + "const IMGU = (x) => (/^https?:/.test(x) ? x : 'img/' + x + '.webp');" + NL
              + 'function setYR(y) { y = Math.round(+y); YR = y >= ERA.from && y <= ERA.to ? y : ERA.y0; if (WISH_ON) WISHES = wishesOf(); }' + NL
              + "try { const q = new URLSearchParams(location.search).get('y'); if (q) setYR(q); } catch (e) {}" + NL
              + 'window.__setYR = setYR; window.__YR = () => YR;' + NL
              + (EXTRA_JS2 if TIEF else EXTRA_JS if WEST18 or E.get('alias') else ''))
    gp = lambda D: 'new Proxy(%s, { get: (t, k) => { const v = t[k]; return v && (!v[1] || YR >= v[1]) ? v[0] : undefined; } })' % js(D)
    data = pre_js + ('const PINS = %s;%sconst GIFTS = %s;%sconst GOLD = %s;%sconst FOLK = %s;%sconst BODIES = %s;%sconst KIN = %s;%sconst ADOPT = %s;%s'
                     % (js(PINS), NL, js(GIFTS), NL, js(GOLD_E), NL, js(G['FOLK']), NL, js(G['BODIES']), NL, js(KIN), NL, js(list(ADOPT.values())), NL)
                     + 'const NODES = %s;%sconst PATHS = %s;%sconst GUIDE_BY = %s;%sconst XUE_BY = %s;%sconst LEGEND_BY = {};%sconst SPECIALS = %s;%sconst PASSIVES = %s;%sconst ARTS = %s;%sconst PATH_ARTS = %s;%sconst RATES = %s;%s'
                     % (js(NODES), NL, js(PATHS_E), NL, gp(GUIDE), NL, gp(XUE), NL, NL, js(SPECIALS), NL, js(PASSIVES), NL, js(ARTS), NL, js(G['PATH_ARTS']), NL, js(G['RATES']), NL)
                     + (MOON_JS if E.get('path_seg') else ''))
    src = _read(os.path.join(HERE, 'tree_src.html'))
    UI_FILE = os.path.join(HERE, '洗稿', '界面字.json')
    if os.path.exists(UI_FILE):
        for r in sorted(json.load(io.open(UI_FILE, encoding='utf-8')), key=lambda r: -len(r['from'])):
            if r['from'] in src:
                src = src.replace(r['from'], r['to'])
    for i, (a, b, cnt) in enumerate(PATCHES):
        if isinstance(a, re.Pattern):
            got = len(a.findall(src))
            assert got == cnt, ('补丁 %d 命中 %d 处，要 %d 处' % (i, got, cnt), a.pattern[:80])
            src = a.sub(lambda m: b, src)
        else:
            got = src.count(a)
            assert got == cnt, ('补丁 %d 命中 %d 处，要 %d 处' % (i, got, cnt), a[:80])
            src = src.replace(a, b)
    for i, (a, b, cnt) in enumerate(extra_patches(E)):          # 别的纪多出来的换字（前传没有，一个字不动）
        got = src.count(a)
        assert got == cnt, ('%s 补丁 %d 命中 %d 处，要 %d 处' % (E['key'], i, got, cnt), a[:80])
        src = src.replace(a, b)
    src = src.replace('<title>前半生·一棵树（样张）</title>', '<title>%s</title>' % E['title'])
    assert src.count('/*DATA*/') == 1
    page = src.replace('/*DATA*/', data)
    io.open(os.path.join(HERE, E['local']), 'w', encoding='utf-8', newline=NL).write(page)
    TD = os.path.join(SHELL, 'tree')
    os.makedirs(TD, exist_ok=True)
    MI = E.get('map_img') or 'map_now.webp'          # 底图：前传借 1001 那一张，山铜纪用 era_map 那一纪的（拷进 img/ 和 tree/）
    for m0 in E.get('maps') or []:          # 纷争纪：几张都拷
        msrc = os.path.normpath(os.path.join(SHELL, '..', m0[3]))
        for dst in (os.path.join(HERE, 'img', m0[0]), os.path.join(TD, m0[0])):
            if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(msrc):
                shutil.copyfile(msrc, dst)
    if E.get('map_src'):
        msrc = os.path.normpath(os.path.join(SHELL, '..', E['map_src']))
        for dst in (os.path.join(HERE, 'img', MI), os.path.join(TD, MI)):
            if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(msrc):
                shutil.copyfile(msrc, dst)
    emb = page.replace('img/' + MI, '@@TR@@' + MI).replace("const MAPD = 'img/';", "const MAPD = '@@TR@@';").replace('img/', '@@BX@@')
    io.open(os.path.join(TD, E['file']), 'w', encoding='utf-8', newline=NL).write(emb)
    if not os.path.exists(os.path.join(TD, 'map_now.webp')):
        shutil.copyfile(os.path.join(HERE, 'img', 'map_now.webp'), os.path.join(TD, 'map_now.webp'))
    # 外壳的清单：哪一本、哪几年开这一页
    MF = os.path.join(SHELL, 'data', 'tree_eras.json')
    man = json.load(io.open(MF, encoding='utf-8')) if os.path.exists(MF) else {}
    man = {k: v for k, v in man.items() if not k.startswith('om_')}          # 早先这里误用了记号循环里的 key，写出过 om_… 这样的键
    man[E['key']] = {'book': E['book'], 'from': E['from'], 'to': E['to'], 'file': 'tree/' + E['file']}
    for k0, v0 in (E.get('also') or {}).items():          # 月银纪：纷争纪那一本元年开局也开这一页（off 是加到外壳年份上的数）
        man[k0] = dict(v0, file='tree/' + E['file'])
    io.open(MF, 'w', encoding='utf-8', newline=NL).write(json.dumps(man, ensure_ascii=False, indent=1) + NL)
    # 缺图：页面上用到的图在 img/ 里要有（本地那一份照 img/ 取，嵌进外壳的照 assets/bx/ 取）
    miss = sorted({o['img'] for o in NODES if o.get('img') and not str(o['img']).startswith('http') and not have_img(o['img'])})
    # ---------------- 单子 ----------------
    write_report(ED, E, REP, places, liao_files, NODES, RACES, n_leaf, miss)
    cnt = {}
    for o in NODES:
        cnt[o['L']] = cnt.get(o['L'], 0) + 1
    print('%s：出生地 %d 处（料 %d 份，成稿 %d 份），叶子 %d 片，钉 %d 处；节点 %s' % (E['title'], len(places), len(liao_files), len(gao_files), n_leaf, len(PINS), cnt))
    print('本地那一份：', os.path.join(HERE, E['local']), '｜嵌进外壳那一份：', os.path.join(TD, E['file']), len(emb) // 1024, 'KB')
    if miss:
        print('缺图', miss)


def moon_prys(NODES, TREES, BIG, REP, OWN=()):
    """每一处、给了的每一族：开局年份一年一年试（长的窗隔几年试一回，叶子 yr 的边上都试），从出生地或者这一族养得大的人家长出来的根，
    一格一格往下接（只认没挂 need 的、或者 need 里有这一族的叶子；要 fl、sub 的当长不出），接得到第 5 格算走得通。走不通的年份连成段，记成这一族在这一处长得出的窗"""
    out = {}
    PL = {o['place']: o for o in NODES if o['L'] == 'place'}
    for pl, T in TREES.items():
        P = PL.get(pl)
        if not P:
            continue
        ys = P.get('ys') or [1, 10081]
        races = sorted(set((P['need'].get('race') or [])) | {r for r in ()})
        N = T.get('nodes') or []
        OWNR = {r for n in N for r in ((n.get('need') or {}).get('race') or [])} & set(OWN)
        Ys = set(range(ys[0], ys[1] + 1, max(1, (ys[1] - ys[0]) // 80))) | {ys[0], ys[1]}
        for n in N:
            for e in n.get('yr') or []:
                for d in (-1, 0, 1):
                    y = e + 12 - 2 * int(n.get('slot', 0)) + d
                    if ys[0] <= y <= ys[1]:
                        Ys.add(y)
        orgs = {o['ok']: o for o in NODES if o['L'] == 'org' and o['id'].startswith('o_%s__' % pl)}
        for R in races:
            ok_y = []
            for Y in sorted(Ys):
                def av(n):
                    yr = n.get('yr')
                    if yr and not (yr[0] <= Y - 12 + 2 * int(n.get('slot', 0)) <= yr[-1]):
                        return False
                    nd = n.get('need') or {}
                    if set(nd) - {'race'} or (nd.get('race') and R not in nd['race']):
                        return False
                    if R in OWNR and not nd.get('race'):
                        return False
                    if R in ((n.get('not') or {}).get('race') or []):
                        return False
                    return True
                def org_ok(k):
                    o = orgs.get(k)
                    if not o:
                        return False
                    nd = o.get('need') or {}
                    if nd.get('race') and R not in nd['race']:
                        return False
                    if nd.get('notrace') and R in nd['notrace']:
                        return False
                    w = o.get('ys') or [-99999, 999999]
                    return w[0] <= Y <= w[1] and k not in ('legend_pupil',)
                reach = {n['id'] for n in N if int(n.get('slot', 0)) == 0 and av(n) and any(f.startswith('p_') or (f.startswith('o_') and org_ok(f[2:])) for f in n.get('from') or [])}
                for sl in range(1, 6):
                    reach = {n['id'] for n in N if int(n.get('slot', 0)) == sl and av(n) and any(f in reach for f in n.get('from') or [])}
                ok_y.append((Y, bool(reach)))
            if all(v for _, v in ok_y):
                continue
            wins, a = [], None
            for j, (Y, v) in enumerate(ok_y):
                if v and a is None:
                    a = Y
                if not v and a is not None:
                    wins.append([a, ok_y[j - 1][0]])
                    a = None
            if a is not None:
                wins.append([a, ys[1]])
            out.setdefault(pl, {})[R] = wins
            REP.setdefault('prys', []).append((pl, R, wins, [Y for Y, v in ok_y if not v][:8]))
    return out


def moon_report(E, REP, NODES, ED):
    L = ['## 七、月银纪：料、成稿那一头对不上的，引擎这一头怎么收的', '']
    L += ['### 长得出这一处的种族支系：料里那一段认不全、认错的，照纪元表 need_fix 定（出生地单子、纪元表第九、十一节）', ''] + (['- %s｜料里认出来的 %s｜定成 %s' % x for x in REP.get('need_fix', [])] or ['- 没有']) + ['']
    L += ['### 别处那几棵长得出的族（照料认，只认到族）', ''] + (['- %s｜%s' % x for x in REP.get('else_race', [])] or ['- 没有']) + ['']
    L += ['### 料里有、成稿里没有根的人家（这一处页面上不给）', ''] + (['- %s｜%s｜%s' % x for x in REP.get('org_noroot', [])] or ['- 没有']) + ['']
    L += ['### 根自己挂着年份的人家（照根那几片长得出的开局年份收窄）', ''] + (['- %s｜%s｜%s｜开局 %s' % x for x in REP.get('org_rooty', [])] or ['- 没有']) + ['']
    L += ['### 成稿根上的 o_ 编号，料里没有这一家（那一串叶子长不出来）', ''] + (['- %s｜o_%s｜根上接着它的叶子 %d 片' % x for x in REP.get('o_bad', [])] or ['- 没有']) + ['']
    L += ['### 引擎认不得的 need（那一片先不长）', ''] + (['- %s｜%s｜%s' % x for x in REP.get('need_bad', [])] or ['- 没有']) + ['']
    L += ['### 加了 not 的叶子', ''] + (['- %s｜%s｜%s｜not %s' % x for x in REP.get('not', [])] or ['- 没有']) + ['']
    L += ['### 给了某一族、可这一族在某些开局年份从第 0 格走不到第 5 格的（这几年这一处不给这一族，页面上 PRY 挡）', '',
          '算法：开局年份照窗隔几年试一回、叶子 yr 的边上都试；只认没挂 need 或 need 里有这一族的叶子（要 fl、sub 的当长不出），根从出生地或这一族养得大的人家长出来。', ''] + (['- %s｜%s｜长得出的开局年份 %s｜走不通的（头几个）%s' % (a, b, json.dumps(c, ensure_ascii=False), d) for a, b, c, d in REP.get('prys', [])] or ['- 没有']) + ['']
    L += ['### 魔族的孩子只走带 need 的那一串（race_own_chain）：这几棵里没挂 need 的寻常叶子挂上 notrace', ''] + (['- %s｜%d 片｜%s' % (k, v[0], '、'.join(v[1])) for k, v in (REP.get('own_chain') or {}).items()] or ['- 没有']) + ['']
    L += ['另外 race_min：魔族 %s 年、魔族跟人的孩子 %s 年以前开局，哪一处都不给（身穿的不管）。' % (E['race_min'].get('demon'), E['race_min'].get('tiefling')), '']
    L += ['### 学处照这一处的叫法（料里“这一处的路叫什么”那张表）', ''] + (['- %s｜%s｜%s%s' % (a, b, c, '｜%s 年起' % d if d else '') for a, b, c, d in REP.get('xue_moon', [])] or ['- 没有']) + ['']
    L += ['### 黄金裔的神亲：gold.json 里 since 空着的，引擎这一头照纪元表 gold_since 补的数（gold.json 没改，主会话定了再写回去）', '',
          '、'.join('%s %s' % x for x in REP.get('gold_fill', [])) or '没有', '', '补不出、没进的：' + ('、'.join(REP.get('gold_miss', [])) or '没有'),
          '', '520 年以前生的孩子不长“血是金的”这一枝（开局 %s 年起）；gold.json 的 fell 是纷争纪的年份，这一纪不用。' % (E.get('gold_min', 520) + 18), '']
    L += ['### 第一歌六位的生来星（stars.json 没改）', '',
          'c_moon_a_001 到 c_moon_a_012 是第一歌六位的十二颗生来星，stars.json 里 eras.moon.from 都写着 1001，所以祭火、长夜那一段的池子里一颗也抽不到。引擎这一头照纪元表 star_from_fix 把 002 到 012 当 1 年起（001 永燃之心是希尔妲的 Unique，照旧 1001 起）。'
          '要写回 stars.json 的话：这十一颗的 eras.moon.from 改成 1（或者拿掉 from），常规建档那一步也就抽得到了。', '']
    BD = {}
    for o in NODES:
        if o.get('bond') and o.get('tr'):
            BD.setdefault((o['tr'], o['bond'].get('k')), []).append(o)
    dup = [(k[0], k[1], len(v), sum(1 for x in v if x['bond'].get('again'))) for k, v in BD.items() if len([x for x in v if not x['bond'].get('again')]) > 1]
    L += ['### 同一位旧识在一棵树里有两片“头一回认识”的', '', '页面上认了一回以后，同一位的第二片“头一回”就不长（grows 里 bd_<键> 那一道），两片都留在树上，玩家只碰得上先长出来的那一片：', ''] + (['- %s｜%s｜%d 片（其中再见面 %d 片）' % x for x in sorted(dup)] or ['- 没有']) + ['']
    L += ['## 八、月银纪：新写的界面字（都在 纪元表.json，往后交 Gemini 洗）', '']
    L += ['- 二十一条路各段的叫法、说明、认得出孩子的人、去哪里学（path_seg，表里没给、我起的标 ★）：']
    for n, rows in E['path_seg'].items():
        L.append('  - %s：' % n + '；'.join('%s 到 %s 年 %s（%s｜%s｜%s）' % (r[0] if r[0] > -9999 else '起', r[1] if r[1] < E['big'] else '末', r[2], r[3], r[4], r[5]) for r in rows))
    L += ['- 页面上换掉的字（moon_words，从长到短一条一条换，页面上整页盯着换，凭证那几行也换）：' + '；'.join('%s→%s' % (a, b) for a, b in E['moon_words'])]
    L += ['- 十八岁那一刻照年份的那几档、担保、书记、书名（tiers、tx）：' + '；'.join('%d 到 %d：%s' % (t['from'], t['to'], t['e18']) for t in E['tiers'])]
    L += ['- 生月：祭火数冬天（%s），万兽（%s），诸国坛轮（%s），6082 年起十二个天时月；另添一样“添的那一天”' % ('、'.join(sorted({v[3] for m in E['months'] for v in m if v[2] <= 982})), '、'.join(sorted({v[3] for m in E['months'] for v in m if v[1] == 983})), '、'.join(sorted({v[3] for m in E['months'] for v in m if v[1] == 2983})))]
    L += ['- 初心：' + '；'.join('%s（%s 到 %s）' % (w[0], w[2], w[3] if w[3] < E['big'] else '末') for w in E['wishes'])]
    L += ['- 血：“血是金的”一枝的名字和一句（blood_t、blood_var）；魔族跟人的孩子、龙裔四支猎鳞以前的叫法（race_alias、sub_alias）']
    L += ['- 纷争纪那一本元年开局，十八岁那一刻“那一夜以后”的几句（s1_e18_def 和 m8 四处 s1_e18）：' + E['s1_e18_def'] + '｜' + '｜'.join('%s：%s' % kv for kv in E['s1_e18'].items())]
    L += ['- 老传奇捡回去的那一家一句（pupil_d）：' + E['pupil_d'], '- 出师那一页“法门与手艺”一栏的小字：饮血、呼吸、冥想 1001 年起才有', '']
    L += ['### 拿不准、留给主会话的', ''] + ['- ' + x for x in E.get('_拿不准') or []] + ['']
    WK = os.path.join(ED, '走查记录.md')          # 走查的数另写一份（真跑出来的），出单子时接在末尾
    if os.path.exists(WK):
        L += [io.open(WK, encoding='utf-8').read().rstrip(), '']
    return L


def write_report(ED, E, REP, places, liao_files, NODES, RACES, n_leaf, miss):
    L = ['# 引擎单子（%s）' % E['title'], '',
         '`python -I -X utf8 底稿/门面/第二轮/建档/转生模拟/样张_树/mk_tree.py --era %s` 每回重写这一份，别手改。' % E['key'], '',
         '出生地 %d 处有成稿、挂上了（料 %d 份），叶子 %d 片。' % (len(places), len(liao_files), n_leaf), '']
    L += ['## 一、还没有成稿、这一回不长的出生地', '', '、'.join(REP['no_gao']) or '没有', '']
    if REP['gao_bad']:
        L += ['成稿读不了、或者料里认不出种族的：', ''] + ['- %s｜%s' % x for x in REP['gao_bad']] + ['']
    L += ['## 二、出生地和地图上的钉', '', '照料的标题（带括号里补的那一截）去对 era_map %s的钉和小地方' % E['ji'] + '，对不上再拿“这一处”头一句对；年份要跟钉的年份窗叠得上。地标原画照钉的名字取 art.json，没有就空着。', '',
          '| 出生地 | 料里叫 | 落在哪个钉 | 怎么对上的 | 对上的字 | 有原画 |', '|---|---|---|---|---|---|']
    L += ['| %s | %s | %s | %s | %s | %s |' % (a, b, c, d, e, '有' if f else '没有') for a, b, c, d, e, f in REP['cover']]
    L += ['', '对不上钉的（地图上不画，选的时候排在图底下那一排）：', ''] + (['- %s｜%s' % x for x in REP['pin_miss']] or ['- 没有']) + ['']
    L += ['## 三、解析不了、没管的料', '', '### 长得出这一处的种族支系', ''] + (['- %s｜%s' % x for x in REP['grow_bad']] or ['- 都认出来了']) + ['']
    L += ['照全程收的、没收的（看一眼就行）：', ''] + ['- %s｜%s' % x for x in REP['grow_note']] + ['']
    L += ['### 谁把你养大', ''] + (['- %s｜%s' % x for x in REP['org_bad']] or ['- 格式都对']) + ['']
    L += ['年份照第 0 格那一年（开局 − 12）算，认出来的：', ''] + ['- %s｜%s｜%s｜开局年份窗 %s' % x for x in REP['org_year']] + ['']
    L += ['年份、限给哪一族没认出来或者没管的：', ''] + ['- %s｜%s｜%s' % x for x in REP['org_note']] + ['']
    L += ['老传奇捡回去的（点名那几位）：', ''] + (['- %s｜%s' % x for x in REP['adopt']] or ['- 都认出来了']) + ['']
    L += ['料里没点名、照全部名单（各处点过的加 1001 那一套）给的：' + ('、'.join(REP['adopt_all']) or '没有'), '']
    L += ['### 认得出命路的人', '', '头一截是命路名的才收，引路人和学处都取那一行头一句；拿不准的没收：', ''] + (['- %s｜%s｜%s' % x for x in REP['guide_bad']] or ['- 没有']) + ['']
    L += ['### 记号挂成兆头的', '', '、'.join('%s（%s）' % (b, a) for a, b in REP['omen_add']) or '没有', '']
    if REP['omen_drop']:
        L += ['### 1001 那一套兆头里这一纪池子没有的（不挂）', '', '、'.join(REP['omen_drop']), '']
    if E.get('west_kw'):
        L += ['### 墙那边的出生地（生月挂魔族那一边的节，十八岁那一刻没写的照西边的年份档）', ''] + (['- %s｜%s｜%s' % x for x in REP['west']] or ['- 没有']) + ['']
    if E.get('e18_west') is not None:
        L += ['### 十八岁那一刻（料里那一段）', ''] + (['- %s｜%s' % x for x in REP['e18']] or ['- 都认出来了']) + ['']
    # 各族各支长不长得出
    L += ['## 四、各族各支在哪一段长得出（照料，不算“别处”那一处）', '']
    segs = E['seg']
    by = {o['place']: o for o in NODES if o['L'] == 'place'}
    rows = []
    for rk, rv in RACES.items():
        for sb in [s['name'] for s in rv.get('subs') or []] or [None]:
            cells = []
            for sg, a, b in segs:
                hit = [p for p, o in by.items() if not p.endswith('elsewhere') and o.get('ys', [a, b])[0] <= b and o.get('ys', [a, b])[1] >= a and (rk in o['need'].get('race', []) or (sb and sb in o['need'].get('sub', [])))]
                els = any(p.endswith('elsewhere') and p.startswith(sg) for p in by)
                cells.append(str(len(hit)) if hit else ('别处' if els and rk != 'truedragon' else '—'))
            rows.append('| %s%s | %s |' % (rv['name'], '·' + sb if sb else '', ' | '.join(cells)))
    L += ['| 族·支 | ' + ' | '.join(s[0] for s in segs) + ' |', '|---|' + '---|' * len(segs)] + rows + ['', '“—”是这一段一处也长不出（那一段的“别处”还没有成稿，或者这一族连别处也不走，比如真龙幼体）。', '']
    L += ['## 五、新写的界面字（往后交 Gemini 洗）', '', '都在 `铺开四纪/%s/纪元表.json`：' % ED.replace(os.sep, '/').rsplit('/', 1)[-1], '',
          '- 生月那一句里的事：' + ('、'.join(m[0] + ('／' + m[2] if m[2] else '') for m in E['months']) if not E.get('month_fmt') else
                                  '、'.join(v[0] for m in E['months'] + (E.get('months_west') or []) for v in m)),
          '- 初心：' + '；'.join('%s（%s 到 %s 年）' % (w[0], w[2], w[3]) for w in E['wishes'] if w[2] > 2 or w[3] < 1000),
          '- 各档换的字（tiers）：' + '；'.join('%d 到 %d 年：%s' % (t['from'], t['to'], '、'.join(k for k in t if k not in ('from', 'to'))) for t in E['tiers']),
          '- 页面上新添的：结果页“十八岁那一刻：……”一行、凭证预览里“十八岁那一刻”一行、“命路倾向”这个叫法（420 年以前）、老传奇捡回去的那一家统一的一句“没有那一份血。一位不上名录的老传奇把你捡了回去 ★。点开挑是谁。”', '']
    if E.get('e18_west') is not None:
        L += ['- 这一纪另起的：tx 各句（%s）；十八岁那一刻西边三段；血两句（%s）；%s；老传奇那一家一句“%s”' % (
            '、'.join(E['tx'][k] for k in ('starq', 'clerk', 'yin1', 'why') if E['tx'].get(k)), '、'.join(v[2][:12] + '……' for vs in (E.get('blood_var') or {}).values() for v in vs),
            '、'.join('%s 在 %d 年以前叫“%s”' % (k, v[1], v[0]) for k, v in (E.get('alias') or {}).items()), E.get('pupil_d') or ''), '']
    if E.get('key') == 'strife':          # 纷争纪多出来的几样
        L += ['## 七、纷争纪：成稿那一头对不上的', '', '### 成稿根上的 o_ 编号，料里没有这一家（那一串叶子长不出来）', '']
        L += (['- %s｜o_%s｜根上接着它的叶子 %d 片' % x for x in REP.get('o_bad', [])] or ['- 没有']) + ['']
        L += ['对得上同一家、引擎那一头照料改了编号接上的（成稿没动）：', ''] + (['- %s｜o_%s → %s' % x for x in REP.get('o_fix', [])] or ['- 没有']) + ['']
        L += ['### 引擎认不得的 need', '', '认得的：race、fl（earth 是胎穿，bd_<旧识> 是先认得那一位，m_<苗> 是带着那一样苗的星），sub、anysub。', '']
        L += (['- %s｜%s｜%s' % x for x in REP.get('need_bad', [])] or ['- 没有']) + ['']
        L += ['### 加了 not 的叶子（not 认成 notrace 这一类）', ''] + (['- %s｜%s｜%s｜not %s' % x for x in REP.get('not', [])] or ['- 没有']) + ['']
        L += ['### 真龙幼体：料里没有只给真龙的人家，引擎补了一家“雪坡上那一枚卵”', '', '、'.join(REP.get('dragon_org', [])) or '没有', '']
        L += ['### 一处料里同名的两家（后一家另起 id，叶子两家都接）', '', '、'.join('%s（%s）' % x for x in REP.get('dup_org', [])) or '没有', '']
        L += ['## 八、纷争纪：新写的界面字、拿不准的', '', '### 新写的界面字（都在 纪元表.json，往后交 Gemini 洗）', '',
              '- 二十一条路叫开以前的叫法：' + '、'.join('%s→%s（%d 起）' % (k, v[0], v[1]) for k, v in E['path_alias'].items()),
              '- 定下命路那一页“这时候”那一格的说明：二十一句，在 path_alias 第三栏',
              '- 魔族各系叫开以前的叫法：' + '、'.join('%s→%s' % (k, v[0][2]) for k, v in E['sub_alias'].items()) + '；提夫林 1051 年以前叫“%s”' % E['race_alias']['tiefling'][1],
              '- 1104 年以前“命路”换成“%s”；定下命路那一层的标题、按钮照 tiers 的 daoh' % E['ming'][1],
              '- 十八岁那一刻：墙这边 tiers 十档、墙那边 e18_west 三档、提夫林 e18_tief 三档',
              '- 初心十四条（wishes），生月东西两套（months、months_west）',
              '- 血两句（blood_var）、老传奇那一家一句（pupil_d）、引擎补的真龙那一家（“雪坡上那一枚卵”和一句说明）',
              '- tx 和 tiers 里的担保、书记、书名几句（上路那天谁替你说一声、领头的书记、今天跟着队伍上了路……）', '']
        L += ['### 拿不准、留给主会话的', ''] + ['- ' + x for x in E.get('_拿不准') or []] + ['']
    if E.get('key') == 'moon':          # 月银纪多出来的几样
        L += moon_report(E, REP, NODES, ED)
    if miss:
        L += ['## 六、缺图', '', '、'.join(miss), '']
    io.open(os.path.join(ED, '引擎_单子.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')


# ---------------- 山铜纪起：页面上多出来的几个函数和换字（前传那一页不套） ----------------
EXTRA_JS = (
    "const E18 = (c) => { const pick = (L) => { let best = null; for (const r of L || []) if (YR >= r[0] && YR <= r[1] && (!best || r[0] >= best[0])) best = r; return best; };"
    " const pl = c && c.place, own = pick(((ERA.e18_by || {})[pl] || []).filter((r) => r[0] > -9999 || r[1] < 9999)), all = pick(((ERA.e18_by || {})[pl] || []).filter((r) => r[0] === -9999 && r[1] === 9999));"
    " if (own) return own[2] + (all ? '或者：' + all[2] : ''); if (all) return all[2];"
    " if ((ERA.west_places || []).includes(pl)) { const w = pick(ERA.e18_west); if (w) return w[2]; } return ET('e18'); };\n"
    "const PNM = (n) => { const a = ERA.alias && ERA.alias[n]; return a && YR < a[1] ? a[0] : n; };\n"
    "const PNA = (n) => { const a = ERA.alias && ERA.alias[n]; return a && YR < a[1] ? `<dt>这时候</dt><dd>${a[2]}</dd>` : ''; };\n")


EXTRA_JS2 = (
    "const E18 = (c) => { const ok = (r) => YR >= r[0] && YR <= r[1] && (!r[3] || ((!r[3].race || r[3].race.includes(c && c.race)) && (!r[3].sub || r[3].sub.includes(c && c.sub))));"
    " const best = (A) => A.reduce((b, r) => (!b || r[0] >= b[0] ? r : b), null), full = (r) => r[0] <= -9999 && r[1] >= ERA.big, has = (r) => r[3] && (r[3].race || r[3].sub);"
    " const pl = c && c.place, L = ((ERA.e18_by || {})[pl] || []).filter(ok), own = best(L.filter(has)) || best(L.filter((r) => !has(r) && !full(r))), all = best(L.filter((r) => !has(r) && full(r)));"
    " if (own) return own[2] + (all ? '或者：' + all[2] : ''); if (all) return all[2];"
    " const w = (ERA.west_places || []).includes(pl) && !(ERA.mix_places || []).includes(pl), mx = (ERA.mix_places || []).includes(pl), yk = (A) => best((A || []).filter((r) => YR >= r[0] && YR <= r[1]));"
    " if (c && c.race === 'tiefling' && (w || mx)) { const t = yk(ERA.e18_tief); if (t) return t[2]; }"
    " if (w || (mx && c && c.race === 'demon')) { const t = yk(ERA.e18_west); if (t) return t[2]; } return ET('e18'); };\n"
    "const PNM = (n) => { const a = ERA.alias && ERA.alias[n]; return a && YR < a[1] ? a[0] : n; };\n"
    "const PNA = (n) => { const a = ERA.alias && ERA.alias[n]; return a && YR < a[1] ? `<dt>这时候</dt><dd>${a[2]}</dd>` : ''; };\n"
    "const PDIM = (n, c) => { const a = ERA.alias && ERA.alias[n]; return a && YR < a[1] && !((ERA.path_lit_demon || []).includes(n) && c && c.race === 'demon') ? ' dim' : ''; };\n"
    "const MW = (s) => (ERA.ming && YR < ERA.ming[0] ? String(s).split('命路').join(ERA.ming[1]) : s);\n"
    "const MAPD = 'img/';\n"
    "const MAPI = () => { for (const m of ERA.maps_js || []) if (YR >= m[1] && YR <= m[2]) return m[0]; return (ERA.maps_js || [['map_now.webp']])[0][0]; };\n")


MOON_JS = (
    "/* 月银纪：整纪没有路名，也没有“命路”这个说法。路的叫法、引路人、学处照开局年份那一段（ERA.path_seg）；页面上的字过一遍 moon_words（MFIX，盯着整页改） */\n"
    "const MSEG = (n) => { for (const r of ((ERA.path_seg || {})[n] || [])) if (YR >= r[0] && YR <= r[1]) return r; return null; };\n"
    "(() => { const AL = {}; for (const n of Object.keys(ERA.path_seg)) Object.defineProperty(AL, n, { enumerable: true, get: () => { const r = MSEG(n); return [r ? r[2] : n, ERA.big + 1, r ? r[3] : '']; } }); ERA.alias = AL;"
    " for (const p of PATHS) { const n = p.n; const g = (i) => ({ enumerable: true, configurable: true, get: () => { const r = MSEG(n); return r ? r[i] : ''; } }); Object.defineProperty(p, 'hua', g(3)); Object.defineProperty(p, 'who', g(4)); Object.defineProperty(p, 'xue', g(5)); p.mine = ''; } })();\n"
    "const PRY = (r, c) => { if (!c || isIsk(c)) return false; if ((ERA.race_min || {})[r] && YR < ERA.race_min[r]) return true; const L = ((ERA.prys || {})[c.place] || {})[r]; return !!L && !L.some((w) => YR >= w[0] && YR <= w[1]); };\n"
    "const MWX = (s) => { s = String(s); for (const [a, b] of ERA.moon_words || []) s = s.split(a).join(b); return s; };\n"
    "const MPN = new RegExp(Object.keys(ERA.path_seg).sort((a, b) => b.length - a.length).join('|'), 'g');\n"
    "const MLINES = (L, F) => { const out = L.map(MWX); if (F && F.path && F.path !== '*' && ERA.path_seg[F.path]) out.push('（只给 AI）这一手往后的人归进' + F.path + '那一路；这一纪没有这个叫法，不说给玩家听。'); return out; };\n"
    "const ME18 = (c) => (typeof EMB !== 'undefined' && EMB && EMB.book === 'strife' && YR >= ERA.to ? ((ERA.s1_e18 || {})[c && c.place] || ERA.s1_e18_def) : E18(c));\n"
    "function MFIX(root) { if (!root) return; if (root.nodeType === 3) { const p = root.parentNode; if (p && !/^(SCRIPT|STYLE|TEXTAREA)$/.test(p.nodeName)) { const v = MWX(root.nodeValue); if (v !== root.nodeValue) root.nodeValue = v; } return; }"
    " if (root.nodeType !== 1 || /^(SCRIPT|STYLE|TEXTAREA)$/.test(root.nodeName)) return; const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let t; while ((t = tw.nextNode())) MFIX(t);"
    " for (const e of [root, ...root.querySelectorAll('[title],[placeholder],[aria-label]')]) for (const k of ['title', 'placeholder', 'aria-label']) { const v0 = e.getAttribute(k); if (v0) { const v = MWX(v0.replace(MPN, (m) => PNM(m))); if (v !== v0) e.setAttribute(k, v); } } }\n"
    "(() => { const go = () => { MFIX(document.body); new MutationObserver((ms) => { for (const m of ms) { if (m.type === 'characterData') MFIX(m.target); else if (m.type === 'attributes') MFIX(m.target.nodeType === 1 ? m.target : null); else m.addedNodes.forEach(MFIX); } })"
    ".observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['title', 'placeholder', 'aria-label'] }); }; if (document.body) go(); else document.addEventListener('DOMContentLoaded', go); })();\n")


def extra_patches(E):
    out = []
    if E.get('e18_west') is not None:
        out += [("十八岁那一刻：${esc(ET('e18'))}", "十八岁那一刻：${esc(E18(c))}", 1),
                ("['十八岁那一刻：' + ET('e18')]", "['十八岁那一刻：' + E18(c)]", 1)]
    if E.get('map_img'):
        out += [("img/map_now.webp", "img/" + E['map_img'], 1)]
    if E.get('alias'):          # 铁律 862 年以前还没走成一条路：页面上照年份换叫法，痕照旧记在铁律上
        out += [("t: '命路初显：' + n,", "t: '命路初显：' + PNM(n),", 1),
                ("mem: '身上显出' + n + '的苗头'", "mem: '身上显出' + PNM(n) + '的苗头'", 1),
                ("这条命路名叫' + n + '。", "这条命路名叫' + PNM(n) + '。", 1),
                ("'（引你走' + n + '的人）', mem: '得知这条命路叫' + n,", "'（引你走' + PNM(n) + '的人）', mem: '得知这条命路叫' + PNM(n),", 1),
                ("<span>${p.n}</span>", "<span>${PNM(p.n)}</span>", 2),
                ("letter-spacing:.3em\">${sel}</b>", "letter-spacing:.3em\">${PNM(sel)}</b>", 1),
                ("<dt>晋阶试炼</dt>", "${PNA(sel)}<dt>晋阶试炼</dt>", 1),
                ("<b>${p.n}</b></span>", "<b>${PNM(p.n)}</b></span>", 1),
                ("站在了${P.n}的门口", "站在了${PNM(P.n)}的门口", 1),
                ("${P ? P.n + '的' : '自己的'}", "${P ? PNM(P.n) + '的' : '自己的'}", 1),
                ("<b>${esc(P.n)}</b>", "<b>${esc(PNM(P.n))}</b>", 1),
                ("ET('pl') + '：' + P.n", "ET('pl') + '：' + PNM(P.n)", 1),
                ("命路缘起：${P.n}", "命路缘起：${PNM(P.n)}", 1),
                ("命路：${P.n}，落地以后", "命路：${PNM(P.n)}，落地以后", 1)]
        if E.get('key') == 'bronze':          # 12-13 山铜纪：叶子牌上“痕”那一枚小签也过 PNM（862 年以前不露“铁律”）；纷争纪、月银纪在各自那一档里换
            out += [("<i>痕</i>${esc(p)}", "<i>痕</i>${esc(PNM(p))}", 1)]
    if E.get('e18_tief') is not None:          # 纷争纪
        out += [('src="img/map_now.webp"', 'src="${MAPD}${MAPI()}"', 1),
                ("GOLD.map((g) =>", "GOLD.filter(yOk).map((g) =>", 1),
                ("$('#lay').innerHTML = h;", "$('#lay').innerHTML = MW(h);", 1),
                ("fruitH += '</div>';", "fruitH = MW(fruitH + '</div>');", 1),
                ("t: '命路初显：' + PNM(n),", "t: MW('命路初显：') + PNM(n),", 1),
                ("n.kind === 'xian' ? '命路萌芽'", "n.kind === 'xian' ? MW('命路萌芽')", 1),
                ("h: '定下命路'", "get h() { return ET('daoh'); }", 1),
                ("class=\"pe${sel === p.n ? ' on' : ''}\"", "class=\"pe${sel === p.n ? ' on' : ''}${PDIM(p.n, c)}\"", 1),
                ("class=\"pe${F.path === p.n ? ' on' : ''}\"", "class=\"pe${F.path === p.n ? ' on' : ''}${PDIM(p.n, c)}\"", 1),
                ("c.who.push('未入名录的传奇（你的'", "c.who.push(ET('unlisted') + '传奇（你的'", 1),
                ("是一位不上名录的传奇 ★", "是一位${ET('unlisted')}传奇 ★", 1),
                ("为什么不上名录（", "为什么${ET('unlisted')}（", 1),
                ("'那一位的家名不上名录，填你自己常用的吧'", "'那一位的家名歌里没唱过，填你自己常用的吧'", 1),
                ("${esc(x.path)}", "${esc(PNM(x.path))}", 8),
                ("<i>痕</i>${esc(p)}", "<i>痕</i>${esc(PNM(p))}", 1),          # 12-13 叶子牌、两面牌上“痕”那一枚小签也过 PNM（原来路名叫开以前也露真名）
                ("plate(x, y - 34, P ? P.n : '未定命路',", "plate(x, y - 34, P ? PNM(P.n) : MW('未定命路'),", 1),
                ("window.__tree.cred = Lc.join('\\n');", "window.__tree.cred = MW(Lc.join('\\n'));", 1),
                ("n.b.t + '（' + n.path + '）'", "n.b.t + '（' + PNM(n.path) + '）'", 1),
                ("'｜兼修方向：' + F.second", "'｜兼修方向：' + PNM(F.second)", 1),
                ("if (L.k === 'dao') me = F.path || '未定命路';", "if (L.k === 'dao') me = F.path ? PNM(F.path) : MW('未定命路');", 1),
                ("window.__tree.lines = lines;", "window.__tree.lines = lines.map(MW);", 1),
                ("<dd>${second ? second[0] : '—'}</dd>", "<dd>${second ? PNM(second[0]) : '—'}</dd>", 1),
                ("data-tie=\"${n}\">${n}</button>", "data-tie=\"${n}\">${PNM(n)}</button>", 1),
                ("</style>", ".pe.dim{filter:grayscale(1);opacity:.55}.pe.dim.on{filter:none;opacity:1}\n</style>", 1)]
    if E.get('path_seg'):          # 月银纪（照纷争纪那一串换过以后再换）
        out += [("</style>", ".pe.dim{filter:none!important;opacity:1!important}\n</style>", 1),
                ("function raceFits(r, c) { if (isIsk(c)) return r !== 'truedragon'; const nd = placeNeed(c);", "function raceFits(r, c) { if (isIsk(c)) return r !== 'truedragon'; if (PRY(r, c)) return false; const nd = placeNeed(c);", 1),
                ("if (L.k === 'sub') return !NODES.some((n) => n.L === 'sub' && has((n.need || {}).race, c.race));", "if (L.k === 'sub') return !NODES.some((n) => n.L === 'sub' && yOk(n) && has((n.need || {}).race, c.race));", 1),
                ("十八岁那一刻：${esc(E18(c))}", "十八岁那一刻：${esc(ME18(c))}", 1),
                ("['十八岁那一刻：' + E18(c)]", "['十八岁那一刻：' + ME18(c)]", 1),
                ("window.__tree.lines = lines.map(MW);", "window.__tree.lines = MLINES(lines.map(MW), F);", 1),
                ("window.__tree.cred = MW(Lc.join('\\n'));", "window.__tree.cred = MLINES(MW(Lc.join('\\n')).split('\\n'), F).join('\\n');", 1),
                ("weapon: dz.weapon || '',", "weapon: dz.weapon || '', style: F.path && F.path !== '*' ? PNM(F.path) : '', school: F.path && c.fl.has('g_' + F.path) ? (GUIDE_BY[F.path + '|' + c.place] || (PBY[F.path] || {}).who || '') : '', marts: dz.marts || '',", 1),
                ("ws = (WPN[sel] || [])", "ws = (ERA.mwpn ? ERA.mwpn.filter((w) => YR >= w[1] && YR <= w[2]).map((w) => w[0]) : (WPN[sel] || []))", 1),
                ("<div><label>${ET('guar')}</label>", "<div${ET('guar') ? '' : ' hidden'}><label>${ET('guar')}</label>", 1),
                ("＋${esc(pathCard(XTRA[L.k].id, cA).path)}", "＋${esc(PNM(pathCard(XTRA[L.k].id, cA).path))}", 1),
                ("(L.k === 'dao' ? { t: p.path || '未定命路' }", "(L.k === 'dao' ? { t: p.path ? PNM(p.path) : '未定命路' }", 1),
                ("n.kind === 'xian' ? MW('命路萌芽') : n.kind === 'yin' ? '引路人' : n.kind === 'xue' ? '学处'", "n.kind === 'xian' ? '认兵' : n.kind === 'yin' ? '拜师' : n.kind === 'xue' ? '成式'", 1),
                ("<div><label>初心<small>", "${ERA.marts ? `<div><label>法门与手艺<small>饮血、呼吸、冥想 1001 年起才有</small></label>${ch('marts', ERA.marts.filter((w) => YR >= w[1] && YR <= w[2]).map((w) => w[0]))}</div>` : ''}<div><label>初心<small>", 1)]
    return out


# ---------------- 页面换字：(原文, 换成, 命中几处)；原文是套过 洗稿/界面字.json 以后的 tree_src.html ----------------
PATCHES = [
    # 星那一层的问话照年份（面板 420 年起，十六岁觉醒 420 到 979，980 以后十八岁）
    ("q: '你生来就带着两样说不清的特质，家里人只当是运气好或是怪毛病，要到十八岁觉醒那天，才叫得出它们的名字。",
     "get q() { return '你生来就带着两样说不清的特质，家里人只当是运气好或是怪毛病，' + ET('starq') + '", 1),
    (re.compile(r"(?<=会有几片叶子顺着它长出来。)' \},"), "'; } },", 1),
    # 初心照年份
    (re.compile(r"const WISHES = \[\[.*?\]\];", re.S), "let WISHES = wishesOf(); WISH_ON = true;", 1),
    # 养大的人家：同一个 id 在各处是各处的一家（o_<出生地>__<id>），页面上认 ok（原来那个 id）
    ("c.org = n.id.replace(/^o_/, '');", "c.org = n.ok || n.id.replace(/^o_/, ''); c.orgId = n.id;", 1),
    ("f === 'o_' + c.org", "f === c.orgId", 2),
    ("if (n.id === 'o_legend') return", "if ((n.ok || n.id.slice(2)) === 'legend') return", 1),
    ("if (n.id === 'o_legend_pupil') return Object.assign({}, n, { two: ADOPT.filter((a) => !a.need || a.need.includes(c.race))",
     "if ((n.ok || n.id.slice(2)) === 'legend_pupil') return Object.assign({}, n, { two: ADOPT.filter((a) => (!a.need || a.need.includes(c.race)) && (!n.ad || n.ad.includes(a.k)) && yOk(a))", 1),
    ("养${/^(希尔妲|", "养${c.adopter.f || /^(希尔妲|", 1),
    # 人脉：成稿里 who 可以是一串
    ("if (o.who) { const nm = o.who.split('（')[0], j = c.who.findIndex((x) => x.split('（')[0] === nm); if (j >= 0) c.who[j] = o.who.length > c.who[j].length ? o.who : c.who[j]; else c.who.push(o.who); }",
     "for (const ow of [].concat(o.who || [])) { const nm = ow.split('（')[0], j = c.who.findIndex((x) => x.split('（')[0] === nm); if (j >= 0) c.who[j] = ow.length > c.who[j].length ? ow : c.who[j]; else c.who.push(ow); }", 1),
    # 长不长：带 ys 的照开局年份
    ("function grows(n, c, L) {\n  const nd = n.need || {};", "function grows(n, c, L) {\n  if (!yOk(n)) return false;\n  if (n.ok === 'legend_pupil' && !ADOPT.some((a) => (!a.need || a.need.includes(c.race)) && (!n.ad || n.ad.includes(a.k)) && yOk(a))) return false;          // 这几年、这一族一位也挑不着\n  const nd = n.need || {};", 1),
    ("if (c.race === 'custom') return n.id === 'p_elsewhere';", "if (c.race === 'custom') return /elsewhere$/.test(n.id);", 1),
    ("function treePl(c) { return TREE_PL.has(c.place) ? c.place : TREE_PL.has('elsewhere') ? 'elsewhere' : c.place; }",
     "function treePl(c) { if (TREE_PL.has(c.place)) return c.place; const e = [...TREE_PL].find((p) => /elsewhere$/.test(p) && BY['p_' + p] && yOk(BY['p_' + p])); return e || c.place; }", 1),
    ("const ok = (k) => BY['p_' + k] && TREE_PL.has(k);", "const ok = (k) => BY['p_' + k] && TREE_PL.has(k) && yOk(BY['p_' + k]);", 1),
    ("const starOk = (x, c) => !x.need || x.need.some((r) => r === c.race || r === c.race + ':' + c.sub);",
     "const starOk = (x, c) => yOk(x) && (!x.need || x.need.some((r) => r === c.race || r === c.race + ':' + c.sub));", 1),
    ("if (k === 'A') return ARTS.map(itA);", "if (k === 'A') return ARTS.filter(yOk).map(itA);", 1),
    ("const kinOf = (c) => KIN[c.race + '|' + (c.sub || '')] || [];", "const kinOf = (c) => (KIN[c.race + '|' + (c.sub || '')] || []).filter(yOk);", 1),
    ("const a = GIFTS.slice();", "const a = GIFTS.filter(yOk);", 1),
    # 学处照料（没写的照二十三条的老样子）
    ("const [, kind, n] = id.match(/^p([xyz]2?)_(.+)$/), P = PBY[n];",
     "const [, kind, n] = id.match(/^p([xyz]2?)_(.+)$/), P = Object.assign({}, PBY[n], c && XUE_BY[n + '|' + c.place] ? { xue: XUE_BY[n + '|' + c.place] } : {});", 1),
    # Unique 的原主人存世已故照开局那一年
    ("const abs = 22059 + 1001;", "const abs = ERA.abs + YR;", 1),
    ("<h5>在迷宫纪1001年</h5>", "<h5>在${ERA.ji}</h5>", 1),
    # 觉醒、公会、按印的说法照年份
    ("等觉醒后再说。'", "' + ET('later') + '。'", 1),
    ("<h5>觉醒那天</h5><p>它终于有了名字，是一颗 Passive：", "<h5>${ET('omh')}</h5><p>${ET('omp')}", 1),
    ("<label>按印那天谁替你担保<small>公会的挂号册上有这一栏</small></label>", "<label>${ET('guar')}</label>", 1),
    ("who.concat(['公会的书记'])", "who.concat([ET('clerk')])", 2),
    ("《觉醒前毫无异禀的我，", "《${ET('nb')}，", 1),
    ("今天到大迷宫井口按下了旅印》", "${ET('yin1')}》", 1),
    ("十八岁的我只想靠自己的名字去按旅印》", "${ET('yin2')}》", 1),
    ("（多半是踏进传奇以后再没去公会照过）", "（${ET('why')}）", 1),
    # 结果页：十八岁那一刻、420 年以前只定命路倾向
    ("<div class=\"sxs\">${star('Special · 天赋', F.spec)}", "${isk ? '' : `<p class=\"note\">十八岁那一刻：${esc(ET('e18'))}</p>`}<div class=\"sxs\">${star('Special · 天赋', F.spec)}", 1),
    ("P ? '命路：' + P.n : '命路：未定命路'];", "P ? ET('pl') + '：' + P.n : ET('pl') + '：未定命路', ...(isk ? [] : ['十八岁那一刻：' + ET('e18')])];", 1),
    # 出生地的画可以是地标原画的整地址
    ("'img/' + lpic + '.webp'", "IMGU(lpic)", 1),
    ("<i class=\"pic${n.kind ? ' em' : ''}\" style=\"background-image:url('img/${n.img}.webp')\">", "<i class=\"pic${n.kind ? ' em' : ''}\" style=\"background-image:url('${IMGU(n.img)}')\">", 1),
    ("nx.style.backgroundImage = `url('img/${name}.webp')`;", "nx.style.backgroundImage = `url('${IMGU(name)}')`;", 1),
    ("href=\"img/${PN.img}.webp\"", "href=\"${IMGU(PN.img)}\"", 1),
    # 真龙幼体：1001 那一棵只长在风眼（lake）；前传照料里写了真龙的那一处的树长，养大的人家只挑给真龙的那几家
    ("if (c.race === 'truedragon' && (L.k === 'org' || L.slot != null) && !(has(nd.race, 'truedragon') || has(nd.anyplace, 'lake'))) return false;",
     "if (c.race === 'truedragon' && L.k === 'org' && !has(nd.race, 'truedragon')) return false;", 1),
    ("if (c.race === 'truedragon') list = list.filter((n) => has((n.need || {}).anyplace, 'lake'));", "", 1),
    ("book = '《在风眼破壳的幼龙，满十八岁的今天第一次化作了人形》';", "book = `《在${place || '雪坡上'}破壳的幼龙，满十八岁的今天第一次化作了人形》`;", 1),
    # 嵌在外壳里：开局年份由外壳带进来
    ("EMB = m || {}; LAND_PL = landPl(EMB.land, EMB.site);", "EMB = m || {}; if (EMB.year) setYR(EMB.year); LAND_PL = landPl(EMB.land, EMB.site);", 1),
]
