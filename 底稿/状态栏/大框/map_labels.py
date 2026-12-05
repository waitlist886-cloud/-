# 12-05 夜：地图页地名标签不叠（群里玩家：“小地图真的很阴间，尤其是点地点的时候，标会重叠”）。
# 页面里只有样式、没有脚本，躲不开就提前算：照地图在电脑（宽约 584px）、手机（宽约 318px）上的实际大小，
# 一处一处排（重要的先排），算出“放大到多少倍以后这一处的名字跟已经露出来的名字、跟别处的圆点都不叠”，写成 --lt（电脑）、--ltm（手机）。
# 地图放大时圆点和名字不跟着变大（.m 反向缩放），两处之间的距离跟着倍数变大，所以每一对都有一个“分得开”的倍数。
# 1001 年那一张（modules_css.py）和前四纪四张（era_map.py）都用它。
import re

ASPECT = 5091 / 8000
DESK = {'W': 570, 'font': 11.0, 'tq': 1.0}      # 1920×945 量的 584，留一点余量
MOB = {'W': 310, 'font': 10.5, 'tq': 1.0}       # 390×844 量的 318；原来手机上 --t 乘 1.6（怕叠），能躲开以后不用再压
PAD = 10        # 标签左右内边距合计
GAP = 3         # 两块之间至少留的空
OFF = 9         # 标签顶边在圆点中心往下几像素（.m 22px 高，标签 top: calc(100% - 2px)）
DOT = 3         # 次要地方的名字不压别处圆点的正中（大地方 t=0 不躲圆点，不然全图时一个名字都露不出来）
NEVER = 99


def short(n):
    """标签只写名字最后一截（迷宫都市·阿卡迪亚 → 阿卡迪亚），卡片上照旧写全名"""
    return n.split('·')[-1] if '·' in n else n


def text_w(s, font):
    w = 0.0
    for ch in s:
        if ch == '·':
            w += font * .5
        elif re.match(r'[\x00-\x7f]', ch):
            w += font * .6
        else:
            w += font * 1.02
    return w + PAD


def thresholds(pins, dev):
    """pins：[(名, x%, y%, t)]，照重要的先排。回 {名: 放大到多少倍起露名字}"""
    W = dev['W']
    H = W * ASPECT
    h = dev['font'] * 1.35 + 2
    lab = []
    out = {}
    for n, x, y, t in pins:
        w = text_w(short(n), dev['font'])
        lt = t * dev['tq']
        # 跟已经排好的名字比
        for (n2, x2, y2, w2, lt2) in lab:
            dx, dy = abs(x - x2) / 100, abs(y - y2) / 100
            zx = ((w + w2) / 2 + GAP) / (dx * W) if dx else float('inf')
            zy = (h + GAP) / (dy * H) if dy else float('inf')
            zs = min(zx, zy)
            if zs > max(lt, lt2):
                lt = max(lt, zs)
        # 跟别处的圆点比（名字在自己圆点下面，只会压到下面的点）
        for n2, x2, y2, _ in pins:
            if n2 == n or t == 0:
                continue
            dx, dy = abs(x - x2) / 100, (y2 - y) / 100
            if dy <= 0:
                continue
            zx = (w / 2 + DOT) / (dx * W) if dx else float('inf')
            zy = (OFF + h + DOT) / (dy * H)
            zs = min(zx, zy)
            if zs > lt:
                lt = zs
        lt = round(lt, 2) if lt < 9 else NEVER
        out[n] = lt
        lab.append((n, x, y, w, lt))
    return out


# ---------- 页面那一截的 HTML（1001 年和前四纪共用）----------
# 缩放钮从地图上挪到“此刻在”那一行（原来压在地图上头，手机上还压着“你在这里”）；
# 图例改成可点的分区，底下一排地名（手机一行横划，电脑几行），点哪一个地图就移过去、放大、出卡片：页面不跑脚本，打字检索做不了，照分区挑名字就是检索；
# 卡片的介绍挪出名字那一格，手机上画缩成一张小图、介绍占满一行
ZB = ''.join('<label class="mzb mz-%d"><input type="radio" name="sz-mz"><b>%s</b></label>' % (i + 1, t) for i, t in enumerate(['全图', '放大', '细看']))


def pin_html(names):
    return ''.join('<label class="m" data-l="%s" data-s="%s"><input type="radio" name="sz-mp"></label>' % (n, short(n)) for n in names)


def bar_html(where):
    return ('<div class="mbar"><div class="mwhere"><small>此刻在</small><b>%s</b></div>'
            '<div class="mz">%s<label class="mzb mme"><input type="radio" name="sz-mp"><b>我在哪</b></label></div></div>' % (where, ZB))


def find_html(zones, entries):
    """zones：[(区, 名)]；entries：[(地名, 区)]，照想排的次序"""
    chips = ('<b class="mft">找地方</b><label class="mr" data-z="all"><input type="radio" name="sz-mr"><b>全部</b></label>'
             + ''.join('<label class="mr" data-z="%s"><input type="radio" name="sz-mr"><i></i><b>%s</b></label>' % zn for zn in zones))
    xs = ''.join('<label class="mx" data-l="%s" data-s="%s" data-z="%s"><input type="radio" name="sz-mp"></label>' % (n, short(n), z) for n, z in entries)
    return '<div class="mfind"><div class="ml">%s</div><div class="mxs">%s</div></div>' % (chips, xs)


CARD = '<div class="mc"><label class="mcx"><input type="radio" name="sz-mp">×</label><i class="mc-a"></i><span class="mc-t"><b class="mc-n"></b><small class="mc-r"></small><em class="mc-lv"></em></span><span class="mc-d"></span></div>'

# 从底下那一排点了某一处：地图上那一点照点中的样子亮（圆点、名字、压在最上头）
ON = '--mzi:7;--mo:1;--mks:0 0 0 2.5px var(--fm-acc2), 0 0 16px 5px color-mix(in srgb, var(--fm-acc2) 60%, transparent);--mlc:#fff;--mlb:inset 0 0 0 1px var(--fm-acc)'


def list_on(sel, names):
    """一条规则：从底下那一排点中的那一处，地图上的点亮起来。sel 是 .sz-map 的选择器（前四纪带纪名那一串）"""
    return ','.join('%s:has(.mx[data-l="%s"] input:checked) .m[data-l="%s"]' % (sel, n, n) for n in names) + '{' + ON + '}'


def zone_filter(sel, zones):
    return ['%s .mfind:has(.mr[data-z="%s"] input:checked) .mx:not([data-z="%s"]){display:none}' % (sel, z, z) for z in zones]


def report(pins):
    """各档放大倍数下露几个名字，跟原来只看 --t 的比"""
    rows = []
    for name, dev in (('电脑', DESK), ('手机', MOB)):
        th = thresholds(pins, dev)
        for z in (1, 1.4, 2, 3.4):
            old = sum(1 for _, _, _, t in pins if z >= t * dev['tq'] - .01)
            new = sum(1 for v in th.values() if z >= v - .01)
            rows.append('%s 放大%s倍：原来露 %d 个，现在 %d 个' % (name, z, old, new))
    return rows
