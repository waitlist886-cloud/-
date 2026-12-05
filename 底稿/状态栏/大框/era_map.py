#!/usr/bin/env python3
# 12-01 前四纪的地图页（方向稿 前四纪地图页_方向稿.md）：月银纪、纷争纪、山铜纪、迷宫纪前传各一张，跟此刻那一张同款。
#   python -I -X utf8 底稿/状态栏/大框/era_map.py <全本卡.json> [--show]
# 出三样：
#   era_map/map_<纪>.json   这一纪的地标、小地方、兜底大片（给人看、给 map_probe 对）
#   era_map/map_<纪>.css    这一纪的地图样式（没加作用域；css_cdn.py 加 .custom-styles、推图床，地址填回规则里的 @MAPCSS_<纪>@）
#   规则：rules() 给 make_rules_frame.py 调，一纪一条「地图页·<纪>」，排在「地图页」后头
# 1001 那一张（modules_css.py 末尾、map_data.json、loc_table.json）一个字不动。这一支照那一段的写法另抄了一份，选择器前头带
#   .sz-map.sz-map.sz-map[data-e="<纪>"]：权重比 1001 那一套高一截，同名的地方照这一纪的坐标；这一纪没写的地名先清掉，
#   不让 1001 那一套的坐标漏进来（这一份 link 在回复里排在大样式前头，同权重会输给大样式，所以一定要高一截）。
# 地点：底稿/地图/地点谱/合表.tsv 这一纪带坐标的；起止年份在 era_map/years_<纪名>.tsv（12-01 子任务照「时段与年份」抽的，主会话核过）。
# 年份怎么认：正则把底座的年份照位数抄进 data-y（a 五位 b 四位 c 三位 d 两位 e 一位，862 年写成 abc862de），
#   一段年份拆成几段前缀（[data-y*="c86"] 这种），不在这一年的地方藏起来，底图也照年份换。元年 data-y 是 abcde，
#   data-ji 记纪名：纷争纪那一条也认山铜纪元年（归寂月那一夜的余下几天，记号规则就这么分的），算纷争纪最末一年；山铜纪那一条认迷宫纪元年，同理。
import csv
import json
import math
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_labels as ML  # noqa: E402
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(HERE, 'era_map')
IMG_BASE = '@MAPIMG@'   # 底图的目录地址，push_era_maps.py 推完写进 era_map/img.json；没有就用这个占位
W0, H0 = 2200, 1400

ERAS = {
    'moon': {'ji': '月银纪', 'y0': 1, 'y1': 10081, 'title': '月银纪的大陆', 'era_re': r'(月银纪)(?!元)', 'next': None,
             'maps': [('moon_base', 1, 6006, '月银纪前六千年的地图'), ('moon_salvis', 6007, 10081, '萨尔维斯末年的地图')]},
    'strife': {'ji': '纷争纪', 'y0': 0, 'y1': 11034, 'title': '纷争纪的大陆', 'era_re': r'(纷争纪|山铜纪(?=元))', 'next': '山铜纪',
               'maps': [('strife_mid', 0, 4500, '约 3600 年的地图'),
                        ('strife_futa', 4501, 11034, '约 7000 年的地图')]},
    'bronze': {'ji': '山铜纪', 'y0': 1, 'y1': 947, 'title': '山铜纪的大陆', 'era_re': r'(山铜纪(?!元)|迷宫纪(?=元))', 'next': '迷宫纪',
               'maps': [('bronze', 1, 947, '约 900 年的地图')]},
    'maze': {'ji': '迷宫纪前传', 'y0': 1, 'y1': 1000, 'title': '迷宫纪前传的大陆', 'era_re': r'(迷宫纪)(?=(?:1000|\d{1,3})年)', 'next': None,
             'maps': [('maze1001', 1, 1000, '借 1001 年的地图')]},
}
SHORT = {'moon': '月银', 'strife': '纷争', 'bronze': '山铜', 'maze': '前传'}

# 类 → 图例那六种
KIND = [('capital', '巨城', '#E1B85C', r'^巨城'), ('city', '城与港', '#5CD6D2', r'^(?:城|段城|营城|港|城内)'), ('town', '镇与村', '#A78BFA', r'^(?:镇|村|分区)'),
        ('danger', '迷宫遗迹与险地', '#C96A6A', r'^(?:迷宫|遗迹|险地|战场)'), ('holy', '圣地与塔', '#85E6A8', r'^(?:圣地|塔|地标)'), ('geo', '山川与路', '#9AA0C0', r'')]


def kind_of(k):
    for z, _, _, rx in KIND:
        if re.search(rx, k or ''):
            return z
    return 'geo'


# ---------- 年份 → 选择器 ----------
def _cover(lo, hi, top=True):
    if lo == hi:
        return [lo]
    if not top and set(lo) == {'0'} and set(hi) == {'9'}:
        return ['']
    if lo[0] == hi[0]:
        return [lo[0] + x for x in _cover(lo[1:], hi[1:], False)]
    res = [lo[0] + x for x in _cover(lo[1:], '9' * (len(lo) - 1), False)]
    res += [str(d) for d in range(int(lo[0]) + 1, int(hi[0]))]
    res += [hi[0] + x for x in _cover('0' * (len(hi) - 1), hi[1:], False)]
    return res


MARK = {5: 'a', 4: 'b', 3: 'c', 2: 'd', 1: 'e'}


def year_sels(a, b, E):
    """[a, b] 这几年的 data-y 选择器（一串，逗号隔开，给 :is() 用）"""
    out = []
    for L in range(1, 6):
        lo, hi = max(a, 0 if L == 1 else 10 ** (L - 1)), min(b, 10 ** L - 1)
        if lo > hi:
            continue
        for p in _cover(str(lo).zfill(L), str(hi).zfill(L)):
            out.append('[data-y*="%s%s"]' % (MARK[L], p))
    if a <= E['y0']:
        out.append('[data-y="abcde"][data-ji="%s"]' % E['ji'][:3])
    if b >= E['y1'] and E['next']:
        out.append('[data-ji="%s"]' % E['next'])
    return ','.join(out)


# ---------- 数据 ----------
def load_years(ji):
    f = os.path.join(OUT, 'years_%s.tsv' % ji)
    if not os.path.exists(f):
        return {}
    return {r['名字']: (int(r['from']), int(r['to']), r.get('note', '')) for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t')}


def clean(s):
    s = (s or '').replace('；', '，').replace('：', '，').replace('"', '＂').replace('\\', '').replace('\n', ' ')
    return re.sub(r'，+', '，', s).strip('，')


def trim(s, n=120):
    if len(s) <= n:
        return s
    cut = s[:n]
    i = max(cut.rfind('。'), cut.rfind('，'))
    return (cut[:i] if i > 40 else cut).rstrip('，') + '。'   # 卡面不用省略号


def years_text(a, b, E):
    yn = lambda y: '元年' if y == 0 else '%d 年' % y
    if a <= E['y0'] and b >= E['y1']:
        return '这一纪一直都在'
    if b >= E['y1']:
        return '%s起' % yn(a)
    if a <= E['y0']:
        return '到 %s为止' % yn(b)
    return '%s至 %s' % (yn(a), yn(b))


def pins_of(key):
    E = ERAS[key]
    ys = load_years(E['ji'])
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, '底稿', '地图', '地点谱', '合表.tsv'), encoding='utf-8'), delimiter='\t')
            if r['纪'] == E['ji'] and re.fullmatch(r'[\d.]+', r['地图x'] or '') and re.fullmatch(r'[\d.]+', r['地图y'] or '')]
    pins, seen = [], set()
    for r in rows:
        full = r['名字'].strip()
        m = re.match(r'^([^（(]+)[（(]([^）)]*)[）)]\s*$', full)
        name, alias = (m.group(1).strip(), [a for a in re.split(r'[、，,]', m.group(2)) if 2 <= len(a) <= 8]) if m else (full, [])
        if name in seen:
            name = full
        seen.add(name)
        a, b, note = ys.get(full, (E['y0'], E['y1'], ''))
        a, b = max(a, E['y0']), min(b, E['y1'])
        z = kind_of(r['类'])
        main = r['统一主次'] == '主要'
        tier = 0 if z == 'capital' else (1.5 if main and z in ('city', 'holy', 'town') and len(name) <= 6 else 3)   # 放大那一档只标城、圣地、镇村里主要的短名，山川和长名字细看才标
        keys = [name] + [p for p in re.split(r'·', name) if len(p) >= 2 and p != name] + alias
        pins.append({'n': name, 'full': full, 'x': round(float(r['地图x']) / W0 * 100, 2), 'y': round(float(r['地图y']) / H0 * 100, 2),
                     'z': z, 't': tier, 'k': (r['类'] or '').split('（')[0], 'main': main, 'a': a, 'b': b,
                     'd': trim(clean(r['位置'])), 'keys': list(dict.fromkeys(keys))})
    return pins


GENERIC = {'城区', '外城', '内城', '上城', '下城', '外环', '内环', '码头', '港口', '城门', '旧址', '营地', '北段', '南段', '中段', '墙后', '墙外'}
# 12-01 收的时候拿掉的：方位、年代、泛称，挂错了地方的（模型写了这几个词，不该把旗插到那一处上）
DROP = {'北边', '繁荣的西边', '繁荣的东边', '黑潮的年月', '垂暮的年月', '共约的末尾', '各地的井', '各地的迷宫', '深层', '航路', '沿线', '营城', '魔族的营', '烬河',
        '黑耀东境', '东西大水道', '车站', '东边的工坊', '东边的河', '口子', '光复以后的井', '菌光地宫往下', '骸影', '高座', '林海', '粮原', '下沉的海湾',
        '浅层的三个层带', '渊月电网', '西北的峭壁', '黑耀运河', '墙那一边的营垒', '墙下的村子', '墙后的驿站', '西海的三座港', '西边的度假地', '黑耀的前线',
        '西境的旧地', '曙辉平原的镇', '黑耀南部的山', '潮里上来的东西', '原初之森南缘', '列车的总枢纽', '王座厅', '野机兵', '沉了的浮塔'}
DROP_BY = {'bronze': {'西海'}, 'strife': {'天脊'}}


def subs_of(key, pins, card):
    """卡里这一纪的地点、城邦、城区、禁区、遗迹、迷宫条：地点谱里没有的叫法，挂到正文头一处提到的地标旁边。"""
    E = ERAS[key]
    tag = '迷宫纪' if key == 'maze' else E['ji']
    k2p = {}
    for p in pins:
        for k in p['keys']:
            k2p.setdefault(k, p)
    keys = sorted(k2p, key=len, reverse=True)

    def first(text):
        best = None
        for k in keys:
            if len(k) < 2:
                continue
            i = text.find(k)
            if i >= 0 and (best is None or i < best[0] or (i == best[0] and len(k) > len(best[1]))):
                best = (i, k)
        return k2p[best[1]] if best else None
    out = {}
    for e in card['prompt']['lorebook']:
        t = e.get('content') or ''
        head = t.split('\n', 1)[0]
        m = re.match(r'#+ %s·(地点|城邦|城区|禁区|遗迹|迷宫)｜(.+)$' % tag, head)
        if not m:
            continue
        if key == 'maze' and re.search(r'1001', head):
            continue
        title = re.sub(r'（[^）]*）', '', m.group(2)).strip()
        body = t[len(head):]
        names = [n.strip() for n in re.split(r'[·、]|与|和', title) if n.strip()]
        parent = first(title) or first(body[:400])
        if not parent:
            continue
        for n in names:
            if len(n) < 2 or len(n) > 9 or n in k2p or n in GENERIC or n in DROP or n in DROP_BY.get(key, ()) or re.search(r'的$|^(?:几|两|这|那|各)|的年月$', n):
                continue
            out.setdefault(n, parent['n'])
        if m.group(1) == '城区':
            for line in body.split('\n'):
                h = re.match(r'#{2,3} (?:[一二三四五六七八九十]+[、·])?([^\n（(：]{2,10})', line)
                if h:
                    for n in re.split(r'[·、]|与|和', h.group(1)):
                        n = n.strip()
                        if 2 <= len(n) <= 8 and n not in k2p and n not in GENERIC and n not in DROP and not re.search(r'规矩|怎么|锁|关系|势力|调用|设置|分法|一天|玩家', n):
                            out.setdefault(n, parent['n'])
    # 一个名字是另一个名字的一截、又挂在别处的，短的拿掉
    for n in list(out):
        if any(n != o and n in o and out[o] != out[n] for o in out):
            del out[n]
    byn = {p['n']: p for p in pins}
    rows, cnt = [], {}
    for n in sorted(out, key=lambda n: (out[n], n)):
        P = byn[out[n]]
        i = cnt.get(P['n'], 0)
        cnt[P['n']] = i + 1
        ring = i // 6
        a = (i % 6) * math.pi / 3 + ring * math.pi / 6
        r = 0.45 + ring * 0.35
        rows.append({'k': n, 'x': round(P['x'] + r * math.cos(a), 2), 'y': round(P['y'] + r * math.sin(a) * 8000 / 5091, 2), 'p': P['n']})
    return rows


REGION_WORDS = ['东陆', '西陆', '北境', '极北', '南原', '死域', '沙海', '墙西', '墙东', '墙后', '盐海', '盐原', '落星洼', '公国岭', '曙辉平原', '星坑盆地', '白石平原', '黑曜平原',
                '灰高原', '熔原', '雪原', '北海', '南海', '东海', '西海', '内海', '赤原', '断岭', '环山']


def regions_of(pins):
    regs = []
    names = {k for p in pins for k in p['keys']}
    for w in REGION_WORDS:
        if w in names:
            continue
        mem = [p for p in pins if w in p['d'][:10]]
        if len(mem) >= 2:
            regs.append({'k': w, 'x': round(sum(p['x'] for p in mem) / len(mem), 2), 'y': round(sum(p['y'] for p in mem) / len(mem), 2), 'n': len(mem)})
    return regs


# ---------- 样式 ----------
def cs(v):
    return '"%s"' % v.replace('\\', '').replace('"', '＂').replace('\n', ' ')


def build_css(key, pins, subs, regs, img_base):
    E = ERAS[key]
    S = '.sz-map.sz-map.sz-map[data-e="%s"]' % key
    out = []
    w = out.append
    w('/* 奥尔德兰·%s的地图页（era_map.py 出的；1001 年那一张在大样式里） */' % E['ji'])
    # 底图、页名：照年份换
    m0 = E['maps'][0]
    w('%s{--map-img:url("%s/%s.webp");--mt:%s;--hx:initial;--hy:initial;--tx:initial;--ty:initial;--hd:none;--hl:"";--z0:1}' % (S, img_base, m0[0], cs(m0[3])))
    for mid, a, b, sub in E['maps'][1:]:
        w('%s:is(%s){--map-img:url("%s/%s.webp");--mt:%s}' % (S, year_sels(a, b, E), img_base, mid, cs(sub)))
    w('%s .mwhere::after{content:var(--mt, "");margin-left:auto;padding-left:10px;text-align:right;font-size:11.5px;letter-spacing:.04em;color:var(--fm-ink2)}' % S)
    w('%s .mwhere{flex-wrap:wrap}' % S)
    w('@media (max-width:639px){%s .mwhere::after{flex-basis:100%%;margin-left:0;padding-left:0;text-align:left}}' % S)
    for z, _, c, _ in KIND:
        w('%s :is(.ml,.mxs) [data-z="%s"]{--c:%s}' % (S, z, c))
    w('\n'.join(ML.zone_filter(S, [k[0] for k in KIND])))
    af = os.path.join(OUT, 'art.json')      # 12-02 地标原画（era_map_art.py push 写的）：有图的地点卡片左边出画
    arts = json.load(open(af, encoding='utf-8')).get(key, {}) if os.path.exists(af) else {}
    # 12-05 夜：地点介绍（底稿/地图/介绍洗稿/era_wash.py apply 写的，核过的才进），没有的照旧出地点谱那一句位置
    nf = os.path.join(OUT, 'intro_%s.json' % key)
    intro = json.load(open(nf, encoding='utf-8')) if os.path.exists(nf) else {}

    def cd(v):
        return '"%s"' % v.strip().replace('\\', '').replace('"', '＂').replace('\n\n', '\\A\\A ').replace('\n', ' ')
    # 12-05 夜：标签照电脑、手机上的实际大小提前算好放大到多少倍才露，不叠（map_labels.py）
    _pri = sorted(pins, key=lambda p: (p['t'], not p['main'], pins.index(p)))
    _pp = [(p['n'], p['x'], p['y'], p['t']) for p in _pri]
    LT, LTM = ML.thresholds(_pp, ML.DESK), ML.thresholds(_pp, ML.MOB)
    for p in pins:
        w('%s .m[data-l="%s"]{--x:%s%%;--y:%s%%;--c:%s;--t:%s;--lt:%s;--ltm:%s}' % (S, p['n'], p['x'], p['y'], dict((k[0], k[2]) for k in KIND)[p['z']], p['t'], LT[p['n']], LTM[p['n']]))
        w('%s:has(:is(.m,.mx)[data-l="%s"] input:checked){--fx:%s;--fy:%s;--n:%s;--r:%s;--lv:%s;--d:%s;%s}' % (
            S, p['n'], round(p['x'] / 100, 4), round(p['y'] / 100, 4), cs(p['n']), cs(p['k'] + ' · ' + ('主要' if p['main'] else '次要')), cs(years_text(p['a'], p['b'], E)), cd(intro[p['n']]) if p['n'] in intro else cs(p['d']),
            '--art:url("%s");--ad:block' % arts[p['n']] if p['n'] in arts else '--ad:none'))
    # 照年份藏：同一段年份的几处并一条
    by = {}
    for p in pins:
        if p['a'] > E['y0'] or p['b'] < E['y1']:
            by.setdefault((p['a'], p['b']), []).append(p['n'])
    for (a, b), ns in sorted(by.items()):
        w('%s:not(:is(%s)) :is(%s){display:none}' % (S, year_sels(a, b, E), ','.join(':is(.m,.mx)[data-l="%s"]' % n for n in ns)))
    w(ML.list_on(S, [p['n'] for p in pins]))
    # 玩家在哪：先兜底的大片，再小地方，再地标（后写的盖先写的）
    for r in regs:
        w('%s[data-loc*="%s"]{--hx:%s;--hy:%s;--z0:1.4;--hd:block;--hl:" · 大致在%s一带"}' % (S, r['k'], round(r['x'] / 100, 4), round(r['y'] / 100, 4), r['k']))
    SEPS = ('往', '→', '去', '至')
    allk = {p['n']: p['keys'] for p in pins}
    byn = {p['n']: p for p in pins}

    def nd(k, n):
        xs = ','.join('[data-loc*="%s%s"]' % (sp, k2) for k2 in allk[n] if k in k2 for sp in SEPS)
        return ':where(:not(%s))' % xs if xs else ''
    for r in subs:
        w('%s[data-loc*="%s"]%s{--hx:%s;--hy:%s;--z0:2;--hd:block;--hl:""}' % (S, r['k'], nd(r['k'], r['p']), round(r['x'] / 100, 4), round(r['y'] / 100, 4)))
    seen = {}
    for p in sorted(pins, key=lambda p: (p['z'] != 'geo', p['t'] < 3)):     # 山川最泛先写，地标后写
        for k in sorted(p['keys'], key=len):
            seen[k] = p
    for k, p in seen.items():
        w('%s[data-loc*="%s"]%s{--hx:%s;--hy:%s;--z0:2;--hd:block;--hl:""}' % (S, k, nd(k, p['n']), round(p['x'] / 100, 4), round(p['y'] / 100, 4)))
    for r in subs:
        ks = byn[r['p']]['keys']
        w('%s[data-loc*="%s"][data-loc*="%s"]%s{--hx:%s;--hy:%s}' % (S, min(ks, key=len), r['k'], nd(r['k'], r['p']), round(r['x'] / 100, 4), round(r['y'] / 100, 4)))
    for p in pins:
        if p['z'] == 'geo' and not p['main']:
            continue
        dest = ','.join('[data-loc*="%s%s"]' % (sp, k) for k in allk[p['n']] for sp in SEPS)
        w('%s:is(%s){--tx:%s;--ty:%s;--z0:1.6;--hd:block;--hl:" · 往%s的路上"}' % (S, dest, round(p['x'] / 100, 4), round(p['y'] / 100, 4), p['n']))
    return '\n'.join(out) + '\n'


# ---------- 规则 ----------
def rules(cell, back):
    """给 make_rules_frame.py：一纪一条。cell 是底格那一格的 HTML，back 是返回钮。"""
    R = []
    for key, E in ERAS.items():
        d = json.load(open(os.path.join(OUT, 'map_%s.json' % key), encoding='utf-8'))
        # 12-05 夜：跟 1001 那一张一起改版（缩放钮挪出地图、标签不叠、分区加一排地名可点着跳），HTML 的几截在 map_labels.py
        zo = [k[0] for k in KIND]
        order = sorted(d['pins'], key=lambda p: (zo.index(p['z']), p['t'], not p['main'], d['pins'].index(p)))
        html = ('</ol></details></div></div></div></div></section><section class="sz-page sz-pane p-map"><div class="sz-pane-head"><i></i><b class="mtt">' + E['title'] + '</b>' + back + '</div><div class="sz-pane-body">'
                '<div class="sz-map" data-e="' + key + '" data-ji="$2" data-y="a$3b$4c$5d$6e$7" data-loc="$8">' + ML.bar_html('$8') +
                '<div class="mv"><div class="mi"><div class="mg">' + cell * 60 + '</div>' + ML.pin_html([p['n'] for p in d['pins']]) + '<i class="mhere"><b>你在这里</b></i></div></div>'
                + ML.find_html([(z, n) for z, n, _, _ in KIND], [(p['n'], p['z']) for p in order]) + ML.CARD + '</div>'
                '<link rel="stylesheet" data-aldran-map="' + key + '" href="@MAPCSS_' + key + '@">')
        rx = (r'/^((?:[\s\S]*\n|)§底座｜(?:纪元：)?' + E['era_re'] + r'(?:(\d{5})|(\d{4})|(\d{3})|(\d{2})|(\d)|元)年[^\s\n]{0,40} · \d{1,2}[:：]\d{2}\s?[^\n·]{0,20}· '
              r'((?:[^\s"]| (?!· )){1,90}) · [\s\S]*)\n([ⓂⓈⒷ]?)ⓩ\s*$/')
        R.append({'name': '地图页·' + SHORT[key], 'regex': rx, 'replaceString': '$1\n' + html + 'ⓔ\n$9ⓩ', 'enabled': True, 'messageRole': 'assistant', 'applyMode': 'front-end'})
    return R


def main():
    card = json.load(open(sys.argv[1], encoding='utf-8'))
    os.makedirs(OUT, exist_ok=True)
    img = IMG_BASE
    f = os.path.join(OUT, 'img.json')
    if os.path.exists(f):
        img = json.load(open(f, encoding='utf-8'))['base']
    for key, E in ERAS.items():
        pins = pins_of(key)
        subs = subs_of(key, pins, card)
        regs = regions_of(pins)
        json.dump({'ji': E['ji'], 'pins': pins, 'subs': subs, 'regions': regs}, open(os.path.join(OUT, 'map_%s.json' % key), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        css = build_css(key, pins, subs, regs, img)
        open(os.path.join(OUT, 'map_%s.css' % key), 'w', encoding='utf-8', newline='\n').write(css)
        cut = sum(1 for p in pins if p['a'] > E['y0'] or p['b'] < E['y1'])
        print('%s 地标 %d（照年份藏的 %d）小地方 %d 兜底 %d 样式 %d 字' % (E['ji'], len(pins), cut, len(subs), len(regs), len(css)))
        if '--show' in sys.argv:
            for r in subs:
                print('   ', r['k'], '→', r['p'])
            print('   大片', [(r['k'], r['n']) for r in regs])


if __name__ == '__main__':
    main()
