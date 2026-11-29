#!/usr/bin/env python3
# 坛轮与七柱三枝的数据（11-29，七十二域第二版的方向稿用，用户认了以后铺开也照这一份）。
# 次序、分枝都写在这一个文件里，别处要用就从这里取，别手抄。
#   python -I -X utf8 底稿/神域/tools/tanlun.py check        核七十二域一域不多一域不少、各柱各枝的数对得上全表
#   python -I -X utf8 底稿/神域/tools/tanlun.py wheel        印坛轮的表（markdown）
#   python -I -X utf8 底稿/神域/tools/tanlun.py card         印进卡那一条里「一年怎么转」的十二行
#   python -I -X utf8 底稿/神域/tools/tanlun.py pillars      印七柱的排法和三枝（markdown）
#   python -I -X utf8 底稿/神域/tools/tanlun.py day 初雪 27  查一个日子归哪一域（生辰坛也是这样查）
#   python -I -X utf8 底稿/神域/tools/tanlun.py of 止疫      查一域的坛号、日子、同旬、柱和枝
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TABLE = os.path.join(ROOT, '底稿', '神域', '七十二域全表_第一版.md')
MONTHS = ['萌芽', '花信', '清露', '长曦', '炎潮', '蝉鸣', '金穗', '坠叶', '霜降', '初雪', '寒星', '归寂']
XUN = ['上旬', '中旬', '下旬']
# 一个月六座坛：上旬前五日、后五日，中旬前、后，下旬前、后。一旬的两座是同旬。
WHEEL = {
    '萌芽': ['火种', '初啼', '活水', '回春', '迁群', '地'],
    '花信': ['花信', '破晓', '秘藏', '桥渡', '嫁接', '相逢'],
    '清露': ['元素', '真名', '水镜', '谜形', '矿脉', '解毒'],
    '长曦': ['风', '初阵', '远帆', '骑猎', '先手', '日轮'],
    '炎潮': ['海潮', '雷霆', '命丝', '转机', '风暴', '地怒'],
    '蝉鸣': ['酒', '幸运', '决斗', '鼓号', '合创', '止疫'],
    '金穗': ['麦穗', '膂力', '弓', '盾', '兽乳', '收获'],
    '坠叶': ['锻炉', '盐', '誓约', '命签', '战', '归土'],
    '霜降': ['霜冬', '山岳', '门闩', '攻城', '休兵', '归乡'],
    '初雪': ['雪线', '深洞', '续骨', '安眠', '代痛', '治愈'],
    '寒星': ['星辰', '梦兆', '长眠', '碑铭', '盲暗', '生还'],
    '归寂': ['吉凶', '窃取', '脱缚', '殿后', '气息', '灯火'],
}
# 这一旬卡里现成的日子（节、纪念日、各地的老规矩），照 节庆总纲、五大节、月银纪节与纪念日 那几条。键是 (月, 第几旬)
FEASTS = {
    ('萌芽', 0): '新火日、开印日（上旬一日）',
    ('花信', 0): '花信月头一天开蜂箱，露玫城的花祭，晨曦的黎明日（上旬）',
    ('花信', 1): '黑耀的立国日（中旬六日，桥渡的头一天）',
    ('清露', 1): '碧穹的月鹿祭（清露月，旬不定）',
    ('长曦', 0): '高岚城的风铃祭（上旬头一阵风到的那一天）',
    ('长曦', 2): '一年最长的那一天',
    ('炎潮', 1): '结绳夜、黑耀的红莲夜（中旬）',
    ('蝉鸣', 0): '各城的酿酒节和大庆典（蝉鸣月）',
    ('蝉鸣', 1): '骑士城的白鸢杯、各城的武斗祭（蝉鸣月）',
    ('金穗', 1): '守粮护收的那一旬，龙裔的鳞誓祭（金穗月）',
    ('金穗', 2): '丰盈祭（下旬）',
    ('坠叶', 0): '矮人的誓锤日、兽耳的狩月宴（坠叶月）',
    ('坠叶', 1): '黑耀的契约年审（中旬）',
    ('霜降', 0): '精灵的静林旬（霜降月，旬不定）',
    ('霜降', 2): '停战纪念日、返家旬（下旬，前后错开），朝峰念名字',
    ('初雪', 2): '白烛赠夜、圣堂的白烛夜，一年最长的那一夜（下旬）',
    ('寒星', 1): '七神大祭（中旬）',
    ('归寂', 2): '岁末守夜（末日）',
}
# 七柱：圣堂的排法、本域、（翻页的两座大域）、三枝。枝里的次序就是晨课点烛、拨弦、翻页的次序
PILLARS = [
    ('离弦', '九弦的弓', '弦', '风', [], [('启程', ['破晓', '弓', '远帆']), ('在途', ['骑猎', '迁群', '雪线']), ('松手', ['气息', '风暴', '脱缚'])],
     '风是拨弦的那只手', '现成：璐璐薇的第三份权柄九弦'),
    ('负山', '背上的九重', '重', '地', [], [('根下', ['深洞', '矿脉', '地怒']), ('手上', ['膂力', '锻炉', '碑铭']), ('立着', ['桥渡', '门闩', '山岳'])],
     '地是脊梁', '新排★，照欧巴德斯的第三份权柄负山（立着的都算在祂背上）'),
    ('翻页', '十二页的书', '页', '元素', ['日轮', '海潮'], [('天时', ['星辰', '雷霆', '霜冬']), ('长夜', ['火种', '灯火', '梦兆']), ('名形', ['真名', '水镜', '谜形'])],
     '元素是头一页，日轮、海潮是两页大的', '现成：伊兹帕鲁特的第三份权柄翻页，书是十二页'),
    ('返青', '九辐的岁轮', '辐', '收获', [], [('发', ['活水', '花信', '嫁接']), ('熟', ['麦穗', '兽乳', '酒']), ('归', ['盐', '归土', '回春'])],
     '收获是轮毂', '轮是现成的（库米罗妮的第三份权柄岁轮），九辐新排★'),
    ('立边', '九枚悬着的币', '枚', '幸运', [], [('掷前', ['吉凶', '命签', '先手']), ('在手', ['秘藏', '窃取', '相逢']), ('未了', ['转机', '命丝', '生还'])],
     '幸运是立在边上的那一枚', '新排★，照艾赫卡托尔的神国猫铃岗（悬在半空不落的石子、抛起来没落地的硬币）'),
    ('静光', '九支白烛', '烛', '治愈', [], [('身', ['合创', '续骨', '解毒']), ('夜', ['止疫', '安眠', '盲暗']), ('门', ['初啼', '代痛', '长眠'])],
     '治愈是拢火的那只手', '新排★，照朱亚的神国不熄之夜（望不到头的白烛）'),
    ('不退', '九面旗', '旗', '战', [], [('阵前', ['誓约', '初阵', '鼓号']), ('阵中', ['盾', '攻城', '决斗']), ('阵后', ['殿后', '休兵', '归乡'])],
     '战是旗阵当中没出鞘的那一把刃', '新排★，照耶万的神国断戈原和祂那一系的字（刃、鞘、秤、旗）'),
]
CN = '零一二三四五六七八九十'


def cn(n):
    if n <= 10:
        return CN[n]
    if n < 20:
        return '十' + CN[n - 10]
    return CN[n // 10] + '十' + (CN[n % 10] if n % 10 else '')


def slots():
    """[(坛号, 月, 旬, 前后, 域)]"""
    out = []
    for m in MONTHS:
        for k, d in enumerate(WHEEL[m]):
            out.append((len(out) + 1, m, XUN[k // 2], '前五日' if k % 2 == 0 else '后五日', d))
    return out


def table_domains():
    t = open(TABLE, encoding='utf-8').read()
    out, pillar = {}, ''
    for ln in t.split('\n'):
        m = re.match(r'## (\S+?)十二?域（', ln)
        if m:
            pillar = m.group(1)
        m = re.match(r'\*\*(\S+?)之域\*\*（(\S+?)份', ln)
        if m:
            out[m.group(1)] = (pillar, m.group(2))
    return out


def where(d):
    for p, shape, unit, home, big, branches, center, src in PILLARS:
        if d == home:
            return p, '本域', ''
        if d in big:
            return p, '大域', '第%s页' % cn(2 + big.index(d))
        n = 1 + len(big)
        for bn, ds in branches:
            for x in ds:
                n += 1
                if x == d:
                    k = n if p == '翻页' else n - 1
                    return p, bn + '三' + unit, '第%s%s' % (cn(k), unit)
    raise KeyError(d)


def mate(no):
    s = slots()
    return s[no][4] if no % 2 == 1 else s[no - 2][4]


def check():
    doms = table_domains()
    s = slots()
    used = [x[4] for x in s]
    assert len(used) == 72 and len(set(used)) == 72, ('坛轮', len(used), len(set(used)))
    assert set(used) == set(doms), (set(doms) - set(used), set(used) - set(doms))
    for p, shape, unit, home, big, branches, center, src in PILLARS:
        mine = [home] + big + [x for _, ds in branches for x in ds]
        want = [d for d, (pp, _) in doms.items() if pp == p]
        assert sorted(mine) == sorted(want), (p, set(mine) ^ set(want))
        assert all(len(ds) == 3 for _, ds in branches) and len(branches) == 3, p
        assert doms[home][1] == '两', (p, home)
        for b in big:
            assert doms[b][1] == '三', b
    # 现成的日子要对得上
    of = {x[4]: x for x in s}
    assert of['火种'][:4] == (1, '萌芽', '上旬', '前五日')
    assert of['花信'][1:4] == ('花信', '上旬', '前五日')
    assert of['治愈'][1:3] == ('初雪', '下旬') and of['代痛'][1:3] == ('初雪', '下旬')
    assert of['收获'][1:3] == ('金穗', '下旬')
    assert of['命丝'][1:3] == ('炎潮', '中旬')
    assert of['休兵'][1:4] == ('霜降', '下旬', '前五日') and of['归乡'][1:4] == ('霜降', '下旬', '后五日')
    assert of['长眠'][1:3] == ('寒星', '中旬')
    assert of['灯火'][0] == 72 and of['气息'][0] == 71
    assert of['治愈'][0] - of['日轮'][0] == 36      # 最长的一天和最长的一夜正对着
    print('对：七十二座坛一域不多一域不少，七柱各枝的数对得上全表，现成的日子都落在自己那一旬')


def cmd_wheel():
    s = slots()
    print('| 坛号 | 日子 | 域 | 柱 | 在柱里 | 同旬的 | 这一旬卡里现成的日子 |')
    print('|---|---|---|---|---|---|---|')
    for no, m, x, half, d in s:
        p, kind, pos = where(d)
        days = {('上旬', '前五日'): '一到五日', ('上旬', '后五日'): '六到十日', ('中旬', '前五日'): '十一到十五日',
                ('中旬', '后五日'): '十六到二十日', ('下旬', '前五日'): '二十一到二十五日', ('下旬', '后五日'): '二十六到三十日'}[(x, half)]
        feast = FEASTS.get((m, XUN.index(x)), '') if half == '前五日' else ''
        print('| %d | %s月%s | %s | %s | %s | %s | %s |' % (no, m, days, d, p, (kind + ('，' + pos if pos else '')), mate(no), feast))


def cmd_card():
    for m in MONTHS:
        w = WHEEL[m]
        print('  - %s月：%s、%s｜%s、%s｜%s、%s' % (m, w[0], w[1], w[2], w[3], w[4], w[5]))


def cmd_pillars():
    print('| 柱 | 圣堂的排法 | 本域 | 三枝 | 出处 |')
    print('|---|---|---|---|---|')
    for p, shape, unit, home, big, branches, center, src in PILLARS:
        br = '；'.join('%s三%s：%s' % (bn, unit, '、'.join(ds)) for bn, ds in branches)
        if big:
            br = '两页大的：%s；' % '、'.join(big) + br
        print('| %s | %s | %s，%s | %s | %s |' % (p, shape, home, center, br, src))


def cmd_day(m, day):
    day = int(day)
    k = (day - 1) // 5
    d = WHEEL[m][k]
    no = MONTHS.index(m) * 6 + k + 1
    p, kind, pos = where(d)
    print('%s月%d日：第%s坛，%s之域（%s，%s%s），同旬的是%s之域' % (m, day, cn(no), d, p, kind, '，' + pos if pos else '', mate(no)))


def cmd_of(d):
    for no, m, x, half, dd in slots():
        if dd == d:
            p, kind, pos = where(d)
            print('%s之域：第%s坛，%s月%s的%s，同旬的是%s之域；%s一柱，%s%s' % (d, cn(no), m, x, half, mate(no), p, kind, '，' + pos if pos else ''))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'check':
        check()
    elif a[0] == 'wheel':
        cmd_wheel()
    elif a[0] == 'card':
        cmd_card()
    elif a[0] == 'pillars':
        cmd_pillars()
    elif a[0] == 'day':
        cmd_day(a[1], a[2])
    elif a[0] == 'of':
        cmd_of(a[1])
