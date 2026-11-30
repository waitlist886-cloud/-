# 快速建档（11-30）的数据：五处开局（此刻、月银纪、纷争纪、山铜纪、迷宫纪前传）各有哪些起点，和每一处的模版。
# 写 底稿/门面/小样_外壳/data/quick.json。在仓库根上跑：
#   python -I -X utf8 底稿/门面/第二轮/建档/tools/build_quick.py            quick.json、地标原画、纹样
#   python -I -X utf8 底稿/门面/第二轮/建档/tools/build_quick.py --heads    四纪票面（gen_qk_heads.py 出的原图）转进外壳
# 起点照四本书的 data/<书>.json（时代 id、标题、主线名、年份、ti，跟书里“从这里进”交给外壳的那几样一样）和此刻那一本的 data/now.json（sites）。
# 模版是主会话照方向稿（根目录 建档三档_方向稿.md 第三节）写的，一张写成一个人，不写成职业；姓名、性别留给玩家。
# 模版里的种族、命路、兵器、起点这里逐一核：对不上就报错停下。
import json, os, sys

sys.stdout.reconfigure(encoding='utf-8')
G = '底稿/门面/'
NL = chr(10)
BOOKS = [('moon', '月银纪', '小样_月银纪书/data/moon.json'), ('strife', '纷争纪', '小样_纷争纪书/data/strife.json'),
         ('bronze', '山铜纪', '小样_山铜纪书/data/bronze.json'), ('maze', '迷宫纪', '小样_迷宫纪书/data/maze.json')]
# 开局钮（four_era_prompt.OPENERS）用的是井环，此刻那一本的起点里没有，添在头一个（11-29p：开局先给奇观和热闹，别从最破的那一圈起）
EXTRA_SITES = [{'n': '阿卡迪亚·井环', 't': '大迷宫井口那一圈城区', 'd': '井口四周的城区，公会的旅印大厅、委托板和酒馆都在这一圈，下井的队一早在这里集合，深夜才回来。'}]

TPL = [
    # 此刻：迷宫纪1001年
    dict(at='now', n='新登记的冒险者', d='在井口边长大，今天头一回去公会按印', start='阿卡迪亚·井环', soul='native', race='human', age='18', path='摧锋',
         char='胆子大，嘴硬，饭量也大', bg='在阿卡迪亚井口边长大，从小看着一队一队的人下井。今天满了年纪，头一回去旅印大厅按印、觉醒面板。', wish='下到没人到过的那一层'),
    dict(at='now', n='研究院跑腿的学徒', d='在黑耀的研究院给导师抄算式、搬样品', start='烬灭之都·法务院外', soul='native', race='halfling', age='19', path='真理',
         char='手巧，好奇，话多', bg='在黑耀帝国自然科学与工程研究院给一位导师跑腿，抄算式、搬样品，偷看过几张不该看的图纸。'),
    dict(at='now', n='外环棚区的孩子', d='替人跑腿、捡井里漏出来的东西换饭吃', start='阿卡迪亚·外环棚区', soul='native', race='beastkin', age='18', path='绝影',
         char='机灵，警觉，护着自己人', bg='在阿卡迪亚外环的棚屋里长大，替人跑腿、捡井里漏出来的东西换饭吃，认得每一条能钻的巷子。', wish='在井口有一扇自己的门'),
    dict(at='now', n='异世界落下来的人', d='醒来时已经站在井口边上', start='阿卡迪亚·井环', soul='isekai', race='human', age='22', path='',
         char='冷静，爱琢磨', bg='在原来的世界是个普通人，一觉醒来，已经站在一座陌生巨城的井口边上。', world='另一个世界里一座寻常的城市'),
    # 迷宫纪前传
    dict(at='maze', n='头一回下井的人', d='公会刚立起来那几年，跟着老手下井', start='头一回下井', soul='native', race='human', age='18', path='摧锋',
         char='倔，肯吃苦', bg='井口刚开没几年，跟着一位老手头一回下到第三层。'),
    dict(at='maze', n='黄金年代的新团员', d='迷宫纪最热闹的那几百年，刚进一支冒险团', start='头一回实习', soul='native', race='elf', age='20', path='惊弦',
         char='好胜，爱热闹', bg='公会正热闹的年头，刚进一支有名的冒险团，第一回跟着下井实习。'),
    dict(at='maze', n='黑潮里守井口的兵', d='黑潮那一百二十年，守在井口的墙上', start='头一张撤离单', soul='native', race='dwarf', age='40', path='渊垒',
         char='沉稳，说话短', bg='黑潮起来的那一年在井口的墙上举盾，身后是还没撤完的人。'),
    # 山铜纪
    dict(at='bronze', n='雨城门洞长大的孤儿', d='在灰雨城南门的门洞底下长大', start='雨城清查', soul='native', race='human', age='18', path='无形',
         char='话少，记仇，也记恩', bg='在灰雨城南门的门洞底下长大，篮子里抱回来的孩子，不知道父母是谁。'),
    dict(at='bronze', n='黑耀军里的新兵', d='苍焰角城的炎角，刚进了黑耀的军册', start='苍焰角城', soul='native', race='demon', age='18', path='沸血',
         char='直，急，讲义气', bg='苍焰角城玻璃街长大的炎角，刚进了黑耀的军册，头一回跟营里出城。'),
    dict(at='bronze', n='跑商路的车夫的孩子', d='跟着家里的车走过好几座段城', start='九年之路', soul='native', race='human', age='18', path='行猎',
         char='嘴甜，眼尖', bg='跟着家里的车跑了十几年商路，认得每一座段城门口的规矩。'),
    # 纷争纪
    dict(at='strife', n='长垒段城的新兵', d='头一回上墙守夜', start='第七座营垒', soul='native', race='human', age='18', path='渊垒',
         char='怕，但不肯退', bg='段城里长大，满了年纪就上了墙，今夜头一回守夜。'),
    dict(at='strife', n='墙后巨城的学徒', d='在墙后巨城的塔里学术式', start='三枚日轮', soul='native', race='tiefling', age='19', path='真理',
         char='聪明，傲，嘴上不饶人', bg='在墙后的巨城里学术式，导师说再过几年就送上墙。'),
    dict(at='strife', n='圣堂的见习', d='跟着白烛给伤兵换药', start='北归道', soul='native', race='human', age='18', path='悲悯',
         char='温和，固执', bg='圣堂的见习，跟着白烛的人在伤兵棚里换药、守夜。'),
    # 月银纪
    dict(at='moon', n='火边的猎户孩子', d='祭火年间，守着部落的那一堆火', start='第一堆火', soul='native', race='human', age='18', weapon='木柄骨矛',
         char='耐得住冷，眼睛尖', bg='部落的那一堆火旁边长大，跟着猎户追过雪原上的兽。'),
    dict(at='moon', n='王都的侍从', d='诸国期一座王都里，给一位骑士背剑', start='王道', soul='native', race='human', age='18', weapon='',
         char='守规矩，心里想得多', bg='诸国期一座王都里长大，给一位骑士背剑、牵马。'),
    dict(at='moon', n='下城的手艺人', d='萨尔维斯下城，辉塔底下打铜器', start='辉塔初升', soul='native', race='dwarf', age='30', weapon='',
         char='手稳，脾气倔', bg='萨尔维斯的下城里打铜器，抬头就看得见辉塔。'),
]



# ---- 按纪换皮的美术（11-30，用户：“车票可以多一些纹样花纹之类的，或者一些地标的花纹绘画作为装饰……其他年代的也注意补上一些各自的美术装饰”）----
# 地标：照此刻那一本地图上的原画（小样_此刻书/assets/mp，本地有的才用；阿卡迪亚两处的原画是外链，不下载，配星纱列车东陆总枢纽）。
# 页面上照那一纪的墨色压成单色版画（shell.css 的 .qk-vig）。
MP = G + '小样_此刻书/assets/mp/'
SITE_LAND = {
    '阿卡迪亚·井环': ('rJKruMk', '星纱列车东陆总枢纽'), '阿卡迪亚·外环棚区': ('rJKruMk', '星纱列车东陆总枢纽'),
    '金鸢城·王道中轴': ('G7I9A35', '王道中轴·骑士学院与铸币局'), '烬灭之都·法务院外': ('xF76wr5', '王印区·黑曜方尖塔与红莲契约厅'),
    '星冠圣城·朝圣者下城': ('ofF28rc', '七神大阶与圣歌广场'), '银帆海港·外港': ('5ogu7Fv', '外港·酒馆与缆绳作坊'),
    '高岚城·风铃空港': ('vDftV3S', '风铃空港与云阶商街'), '碧穹王庭·外环林市': ('xn8LbHb', '迎宾枝环、林市与藤桥居所'),
    '熔铁炉心·麦酒穹厅': ('3drpNdE', '符文议厅与麦酒穹厅'), '白碑长垒·中央断门内侧': ('6wPVf03', '白碑断门'), '河灯镇·河边': ('mxRPYta', '河灯镇'),
}
# 四纪各一幅（★主会话挑的）：前传白碑断门（断门长桌），山铜纪无名碑林，纷争纪白碑长垒，月银纪龙眠天脊
ERA_LAND = {'maze': ('6wPVf03', '白碑断门'), 'bronze': ('JNTxXLv', '无名碑林'), 'strife': ('bRjRJFt', '草原上的白石长垒'), 'moon': ('R8ttJbq', '太古龙脊')}
QK = G + '小样_外壳/assets/qk/'


def land_img(key):
    from PIL import Image
    src, dst = MP + key + '.webp', QK + 'land_' + key + '.webp'
    if not os.path.exists(dst):
        im = Image.open(src).convert('RGB')
        w = 760
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(dst, 'WEBP', quality=78, method=6)
    return 'assets/qk/land_' + key + '.webp'


def ornaments():
    """钞票纹样：团花（guilloche rosette）、波纹带（横着能接）、角花。描边是黑的，页面上拿 mask 当形状、照那一纪的墨色上色。"""
    import math
    def path(pts):
        return 'M' + ' L'.join('%.1f %.1f' % p for p in pts)
    # 团花、波纹带画成透明位图（画成矢量四百多 KB）：四倍大画、缩下来去锯齿
    from PIL import Image, ImageDraw
    S = 4
    def draw(w, h, curves, lw, name):
        im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for pts in curves:
            d.line([(x * S, y * S) for x, y in pts], fill=(0, 0, 0, 255), width=max(1, round(lw * S)), joint='curve')
        im.resize((w, h), Image.LANCZOS).save(QK + name, 'WEBP', lossless=True, method=6)
    cs = []
    for k in range(36):
        ph = k * 2 * math.pi / 36
        cs.append([(200 + (150 + 34 * math.sin(9 * a + ph) + 14 * math.sin(23 * a - ph * 2)) * math.cos(a), 200 + (150 + 34 * math.sin(9 * a + ph) + 14 * math.sin(23 * a - ph * 2)) * math.sin(a)) for a in [i * 2 * math.pi / 720 for i in range(721)]])
    for k in range(18):
        ph = k * 2 * math.pi / 18
        cs.append([(200 + (70 + 18 * math.sin(12 * a + ph)) * math.cos(a), 200 + (70 + 18 * math.sin(12 * a + ph)) * math.sin(a)) for a in [i * 2 * math.pi / 720 for i in range(721)]])
    draw(400, 400, cs, .7, 'orn_rosette.webp')
    cs = []
    for k in range(12):
        ph = k * math.pi / 6
        cs.append([(x / 2, 18 + 11 * math.sin(2 * math.pi * x / 2 / 100 + ph) * math.cos(2 * math.pi * x / 2 / 400)) for x in range(0, 801)])
    draw(400, 36, cs, .7, 'orn_band.webp')
    for old in ('orn_rosette.svg', 'orn_band.svg'):
        if os.path.exists(QK + old):
            os.remove(QK + old)
    # 角花：两道直角边线，一个卷涡，三片叶子
    spiral = [(30 + (40 - 30 * i / 300) * math.cos(i / 300 * 4.2 * math.pi), 30 + (40 - 30 * i / 300) * math.sin(i / 300 * 4.2 * math.pi)) for i in range(301)]
    leaf = lambda cx, cy, rot: '<ellipse cx="%d" cy="%d" rx="20" ry="7" transform="rotate(%d %d %d)"/>' % (cx, cy, rot, cx, cy)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160"><g fill="none" stroke="#000" stroke-width="1.6" stroke-linecap="round">'
           '<path d="M6 154 V6 H154"/><path d="M14 154 V14 H154" stroke-width=".8"/>'
           '<path d="%s"/>' % path([(x + 28, y + 28) for x, y in spiral]) +
           '<path d="M70 58 C96 40 120 44 146 26"/><path d="M58 70 C40 96 44 120 26 146"/>' +
           leaf(98, 44, -28) + leaf(122, 36, -14) + leaf(44, 98, -62) + leaf(36, 122, -76) +
           '<circle cx="58" cy="58" r="4" fill="#000"/></g></svg>')
    open(QK + 'orn_corner.svg', 'w', encoding='utf-8', newline=NL).write(svg)


def heads():
    """四纪票面：出图脚本 gen_qk_heads.py 出的原图，裁成跟车票一样的 960×538。"""
    from PIL import Image
    src = '底稿/状态栏/comfy/out/快速建档票面/'
    for e in ('maze', 'bronze', 'strife', 'moon'):
        f = src + e + '.png'
        if not os.path.exists(f):
            print('票面还没有', e)
            continue
        im = Image.open(f).convert('RGB')
        W, H = 960, 538
        r = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        im.crop((x, y, x + W, y + H)).save(QK + 'head_' + e + '.webp', 'WEBP', quality=82, method=6)
        print('票面', e)

def main():
    build = json.load(open(G + '小样_外壳/data/build.json', encoding='utf-8'))
    paths = {p['name'] for p in build['paths']}
    out = {'about': '快速建档（11-30）的起点和模版。第二轮/建档/tools/build_quick.py 生成，别直接改。', 'books': {}, 'templates': []}
    now = json.load(open(G + '小样_此刻书/data/now.json', encoding='utf-8'))
    sites = EXTRA_SITES + [s for s in now['sites'] if s['n'] not in {x['n'] for x in EXTRA_SITES}]
    os.makedirs(QK, exist_ok=True)
    ornaments()
    out['books']['now'] = {'name': '迷宫纪 · 此刻', 'note': '迷宫纪1001年', 'book': 'maze',
                           'sites': [dict({'n': s['n'], 't': s.get('t', '')}, **({'land': land_img(SITE_LAND[s['n']][0]), 'cap': SITE_LAND[s['n']][1]} if s['n'] in SITE_LAND else {})) for s in sites]}
    lines_of = {}
    for b, era, f in BOOKS:
        d = json.load(open(G + f, encoding='utf-8'))
        eras = []
        for e in d['eras']:
            ls = [{'line': l['name'], 'year': str(l.get('year') or e.get('years') or ''), 'ti': l.get('ti', '')} for l in e.get('lines', [])]
            if ls:
                eras.append({'at': e['id'], 'title': e['title'], 'lines': ls})
            for l in ls:
                lines_of.setdefault(b, {})[l['line'].split('·')[-1]] = (e['id'], e['title'], l)
        E = build['eras'][b]
        out['books'][b] = {'name': era + ('·前传' if b == 'maze' else ''), 'book': b, 'eras': eras, 'free': E.get('free'), 'land': land_img(ERA_LAND[b][0]), 'cap': ERA_LAND[b][1]}
    bad = []
    for t in TPL:
        b = 'maze' if t['at'] == 'now' else t['at']
        E = build['eras'][b]
        if t['race'] not in E['races']:
            bad.append((t['n'], '种族', t['race']))
        if t.get('path') and t['path'] not in paths:
            bad.append((t['n'], '命路', t['path']))
        if t.get('weapon') and not any(w['n'] == t['weapon'] for w in E.get('weapons', [])):
            bad.append((t['n'], '兵器', t['weapon']))
        x = dict(t)
        if t['at'] == 'now':
            if t['start'] not in {s['n'] for s in sites}:
                bad.append((t['n'], '起点', t['start']))
            x['start'] = {'site': t['start']}
        else:
            hit = lines_of.get(b, {}).get(t['start'])
            if not hit:
                bad.append((t['n'], '主线', t['start']))
            else:
                x['start'] = {'at': hit[0], 'title': hit[1], 'line': hit[2]['line'], 'year': hit[2]['year'], 'ti': hit[2]['ti']}
        out['templates'].append(x)
    if bad:
        for r in bad:
            print('对不上：', *r)
        sys.exit(1)
    p = G + '小样_外壳/data/quick.json'
    open(p, 'w', encoding='utf-8', newline=NL).write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    n = sum(len(e['lines']) for k, v in out['books'].items() if k != 'now' for e in v['eras'])
    print('写了', p, os.path.getsize(p), '字节｜主线', n, '条，此刻起点', len(sites), '处，模版', len(TPL), '张')


if __name__ == '__main__':
    if '--heads' in sys.argv:
        heads()
    else:
        main()
