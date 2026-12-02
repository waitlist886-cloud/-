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
    dict(at='now', n='新登记的冒险者', d='在井口城区长大，满十八岁去公会领旅印', start='阿卡迪亚·井环', soul='native', race='human', age='18', path='摧锋',
         char='胆子大，嘴硬，饭量也大', bg='从小住在阿卡迪亚井环，天天看着冒险队顺着长阶下井，早把委托板上的层数和赏金背熟了。今天刚满十八岁，要去公会的旅印大厅把手按上铜盘，领自己的第一枚旅印。', wish='下到没人到过的那一层'),
    dict(at='now', n='研究院跑腿的学徒', d='在黑耀帝国的研究院替导师抄算式、搬样品', start='烬灭之都·法务院外', soul='native', race='halfling', age='19', path='真理',
         char='手巧，好奇，话多', bg='在黑耀帝国自然科学与工程研究院给一位导师跑腿，抄算式、搬样品，偷看过几张不该看的图纸。'),
    dict(at='now', n='外环棚区的孩子', d='在外环棚屋区替人跑腿、捡旧货换口饭吃', start='阿卡迪亚·外环棚区', soul='native', race='beastkin', age='18', path='绝影',
         char='机灵，警觉，护着自己人', bg='在阿卡迪亚外环的棚屋区讨生活，平日给下井回来的队伍跑腿带路，也去集市边捡别人挑剩的魔物碎料和旧铁件换钱，闭着眼都能摸清外环的每一条窄巷。', wish='在井口有一扇自己的门'),
    dict(at='now', n='异世界落下来的人', d='一睁眼，已经站在大迷宫的井口边', start='阿卡迪亚·井环', soul='isekai', race='human', age='22', path='',
         char='冷静，爱琢磨', bg='原本在现代都市里过着朝九晚五的日子，下班路上眼前一晃，再睁开眼时身上还穿着原来的衣服，人已经站在阿卡迪亚大迷宫的井口边，四周全是背着刀剑的陌生面孔。', world='高楼与车流不息的现代都市'),
    # 12-03 玩家：“全是下层人开局”“缺了教会开局”。Gemini 写的四个体面人家和教会出身的模版（沉浸人生/成稿_补_12-02.json）
    dict(at='now', n='圣堂的见习修士', d='在星冠圣城长大，帮医官照看病人、誊写圣典', start='星冠圣城·朝圣者下城', soul='native', race='human', age='19', path='悲悯', char='温和，耐得住累，心里有主意', bg='从小在星冠圣城的钟声里长大，跟着老修女认字背圣歌，后来披上素白麻袍在白烛治疗院帮医官洗创换药。见惯了从各地抬来的受污染伤员，不想只守在台阶上等病人上门，打算去公会领一枚旅印随队出行。', wish='看遍井外的整片大陆'),
    dict(at='now', n='骑士人家的孩子', d='出身受封的骑士家，带着旧佩剑出门挣前程', start='金鸢城·王道中轴', soul='native', race='human', age='20', path='渊垒', char='守规矩，好面子，遇事肯顶在前头', bg='生在晨曦帝国受封的骑士人家，门楣上有盾徽，家里却得为每年的修甲费和领地税精打细算。庄园往后由兄姐接管，学成剑盾与礼数后带上家传的旧佩剑来到金鸢城王道中轴，打算去公会凭自己的双手挣一份前程。', wish='成为被世界记住名字的传奇'),
    dict(at='now', n='商户人家的孩子', d='家里开着体面商号，打小认得货色与各城行情', start='银帆海港·外港', soul='native', race='human', age='21', path='行猎', char='眼尖，会算账，待人客气却不吃亏', bg='家里在银帆海港经营跨城商号，从小跟着老账房查验封蜡货单、辨认索恩成色，也随护船卫兵练熟了防身的弓刃。这一年外海与内陆的商路都不太平，揣着商会火漆介绍信出门历练，盘算着替家里趟出几条新商路。', wish='组一支名震大陆的冒险团'),
    dict(at='now', n='星坠学院的正式生', d='十一岁考入星坠学院，修完正课准备下井实习', start='阿卡迪亚·井环', soul='native', race='human', age='18', path='真理', char='认真，爱较真，遇事先翻笔记', bg='十一岁那年凭天赋考进星坠冒险者学院，打完迷宫底子后分入施法院，整整读完七年正课，把浅层图谱、撤离规矩和基础术式背得滚瓜烂熟。刚满十八岁进入为期两年的实战实习，背着行囊从学院岩台走下阿卡迪亚井环，准备真正下井历练。', wish='抵达大迷宫的最深处'),
    # 迷宫纪前传
    dict(at='maze', n='头一回下井的人', d='大迷宫刚裂开没几年，跟着老手去探浅层', start='头一回下井', soul='native', race='human', age='18', path='摧锋',
         char='倔，肯吃苦', bg='大迷宫裂开还没几年，井底连像样的地图都没有。刚找熟人作保领了一枚白石旅印，背着火把和干粮，准备跟着一位下过井的老手去探第三层。'),
    dict(at='maze', n='黄金年代的新团员', d='探索大迷宫的黄金年代，刚考进有名的冒险团', start='头一回实习', soul='native', race='elf', age='20', path='惊弦',
         char='好胜，爱热闹', bg='背着长弓走出森林闯荡，正好赶上大迷宫最热闹的年头。凭一手箭术考进了一支名声响亮的冒险团，今天是入团后第一次跟着前辈下井实习。'),
    dict(at='maze', n='黑潮里守井口的兵', d='魔物从大迷宫涌出那年，提盾守在井口防线上', start='头一张撤离单', soul='native', race='dwarf', age='40', path='渊垒',
         char='沉稳，话少，扛得住事', bg='在迷宫浅层营地干了十几年重盾护卫，盾面上全是魔物留下的牙印。今年井底爆发黑潮，第一批撤离单刚贴出来，没跟着人群往后退，留在了井口的墙上替伤员和居民断后。'),
    # 山铜纪
    dict(at='bronze', n='雨城门洞长大的孤儿', d='无父无母，在灰雨城暗巷里靠望风跑腿活下来', start='雨城清查', soul='native', race='human', age='18', path='无形',
         char='话少，记仇，也记恩', bg='襁褓时被人装在篮子里丢在灰雨城南门的门洞下，不知道父母是谁。吃百家剩饭活下来，为了混口饭学会了撬锁、望风和贴着墙根走夜路，南城大大小小的暗巷没有不熟的。'),
    dict(at='bronze', n='黑耀军里的新兵', d='苍焰角城出身的年轻魔族，刚入伍准备随营出城', start='苍焰角城', soul='native', race='demon', age='18', path='沸血',
         char='性子直，脾气急，讲义气', bg='家住苍焰角城的玻璃街，是魔族里的炎角一脉，一动怒血气就往上涌。刚满十八岁把名字写进黑耀的军册，领了新甲，今天第一次跟着营队出城。'),
    dict(at='bronze', n='商队车夫家的孩子', d='跟着家里的车走过好几座段城', start='九年之路', soul='native', race='human', age='18', path='行猎',
         char='嘴甜，眼尖', bg='坐在家里跑商的大车上颠簸着长大，跟着父辈走过好几座段城，熟悉荒野上的水源、兽道和各座城门的盘查规矩，也练出了一手护车防兽的弓箭功夫。'),
    # 纷争纪
    dict(at='strife', n='长垒段城的新兵', d='刚编入守军，今晚第一次登上长垒守夜', start='第七座营垒', soul='native', race='human', age='18', path='渊垒',
         char='心里发怵，但站住了就不退', bg='家在长垒后方的段城，门外就是日夜不停的运粮车道，从小听着换防号角长大。今年刚满十八岁，名字写进了军册，领到一面重盾，今晚第一次登上城头值夜。'),
    dict(at='strife', n='墙后巨城的学徒', d='在大后方的塔里学战地术式，快被派上前线了', start='三枚日轮', soul='native', race='tiefling', age='19', path='真理',
         char='聪明，心气高，嘴上不饶人', bg='生在长垒后方囤粮屯兵的巨城里，还没亲眼见过前线。因为头上有角，在塔里求学时没少受旁人冷眼，憋着一口气把战地术式练到了同辈拔尖，导师说再过一阵就要调上前线。'),
    dict(at='strife', n='圣堂的见习医官', d='跟着白烛医官在伤兵棚里替前线伤员换药', start='北归道', soul='native', race='human', age='18', path='悲悯',
         char='温和，固执', bg='在圣堂学了几年祷告与包扎，刚满十八岁就跟着白烛医官去了长垒后方的伤兵棚。每天替前线抬下来的重伤员洗创、换药、守夜，见惯了血，手底下却从不马虎。'),
    # 月银纪
    dict(at='moon', n='火边的猎户孩子', d='围着部落的篝火长大，提着骨矛随猎队进出雪原', start='第一堆火', soul='native', race='human', age='18', weapon='木柄骨矛',
         char='耐得住冷，眼睛尖', bg='世上还没有城邦和文字，族人只围着一团常年不灭的大火过冬。跟着族里的老猎手学会了辨认雪地里的爪印和风向，如今刚能握稳一杆木柄骨矛，常随猎队去雪原上追猎野兽。'),
    dict(at='moon', n='王都的侍从', d='在诸王并立的王都当侍从，替一位骑士背剑牵马', start='王道', soul='native', race='human', age='18', weapon='',
         char='守规矩，心里想得多', bg='出身王都的平民巷子，两年前被一位骑士收作随身侍从。平日替他擦甲、牵马、背备用长剑，闲下来就在院子角落偷学剑路，盼着哪天能攒够钱置办一身自己的甲胄。'),
    dict(at='moon', n='下城的手艺人', d='在萨尔维斯下城打铜器，抬头就是刚升起的辉塔', start='辉塔初升', soul='native', race='dwarf', age='30', weapon='',
         char='手稳，脾气倔', bg='在萨尔维斯下城的铁匠巷里守着炉子打了十几年铜器，从家用的锅釜到法阵上的铜环都做。今年城里的辉塔刚刚升起，日夜不熄的白光照进铺子，抬头就能看见塔身。'),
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
