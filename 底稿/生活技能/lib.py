#!/usr/bin/env python3
# 大图书馆添一廊：炉火廊（12-01，生活技能 DLC 方向稿第十八节第 10 条：大图书馆添一厅或一架，菜谱、育种手记、名产志）。
# 照龙之廊那一套（底稿/龙之廊/lib.py）改的：材料从生活技能的成稿（底稿/生活技能/成稿/）和全本卡里抽，交 Gemini 照大图书馆的体例写，主会话核。
#   python -I -X utf8 底稿/生活技能/lib.py cut [份…]       写 书包/<份>.md
#   python -I -X utf8 底稿/生活技能/lib.py run [-j 5] [份…] 交 agy，成稿 书稿/<书稿文件名>.md
#   python -I -X utf8 底稿/生活技能/lib.py recv          机器核：厅、头部几栏、篇幅、卡面、鱼味
#   python -I -X utf8 底稿/生活技能/lib.py apply         核过的拷进 底稿/门面/第二轮/大图书馆/书稿/
import concurrent.futures as cf
import glob
import json
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
NL = chr(10)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
LIB = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆')
PACK = os.path.join(HERE, '书包')
OUT = os.path.join(HERE, '书稿')
ENT = os.path.join(HERE, '成稿')
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')
FX = os.path.join(ROOT, '底稿', '真龙', '方向稿.md')
GUDAO = os.path.join(LIB, '书稿', '星冠圣堂厅_古龙祷告.md')
R1001 = os.path.join(ROOT, '底稿', '状态栏', '大框', '主提示词', '常驻_迷宫纪1001年.md')

# 材料：('c', 标题正则) 卡里标题对得上的条目；('t', 正文正则) 正文对得上的条目（至多六条）；('f', 路径, 起标题, 止标题) 文件的一段
SEC_ZHENMING = ('f', FX, '## 五、龙之真名', '## 六、真龙祷告')
SEC_DAI = ('f', FX, '## 一、来历和代', '## 二、全谱系表')
SEC_DUI = ('f', FX, '## 三、写得出故事的几对', '## 四、没有灭族')
SEC_LUAN = ('f', FX, '## 四、没有灭族', '## 五、龙之真名')
SEC_DAO = ('f', FX, '## 六、真龙祷告', '## 七、进卡怎么排')
PU_A = ('f', FX, '### 赤火一支', '### 青风一支')
PU_B = ('f', FX, '### 青风一支', '## 三、写得出故事的几对')

FEILONG = ('c', r'^## 总口径（十支共用）')

S = lambda rx: ('s', rx)
BOOKS = [
    # (份, 书稿文件名, 书名, 说明, 材料, 字数下限, 上限, 凡世拿不到)
    ('锅边', '炉火廊_派派的锅边话.md', '派派的锅边话',
     '派派·锅莓，半身人，凡世至强里的厨神，迷宫纪约 1000 年，徒弟们记下她在各地锅边说的话，她自己看过一遍，在页边批了几句。照布里亚-萨瓦兰《味觉生理学》的体例：开头一串格言（二十来条，一条一句），再是一节一节的“沉思”，一节讲一样事（饿着吃、刚出锅、一锅喂几个人、倒着搅的锅、拿灾厄下锅、吃魔物的规矩、把最后一口让给谁、七日的锅那一回），每节里夹一件她亲眼见的事。她的口气照材料：嘴上抱怨、手上不停、先尝的永远是她自己',
     [S(r'派派·锅莓|老脾气|造物·鼎镬|七日怪汤|锅莓灾年|派派的'), ('c', r'派派·锅莓'), ('c', r'^# 生活技能总则|^# 生活技能·料理')], 3500, 8000, False),
    ('魔物', '炉火廊_吃魔物的人.md', '吃魔物的人',
     '一位阿卡迪亚井环的老猎人兼厨子（★，名字照迷宫纪的起法，查过不撞卡里的名字），迷宫纪 1001 年前后写的。照沃尔顿《钓客清话》的体例：一个老猎人和一个刚拿到旅印的年轻人，三天里边走边说，打一样东西就讲一样东西：哪一块肉最好、怎么剥、哪里剥破了整头作废、怎么烤、哪样不能吃。照材料里的魔物素材条写，挑十来种，大迷宫和野外各占一半，雷鬃狼、雾鱼必写。每一天末尾一道菜',
     [S(r'^素材·'), S(r'^层带·阿卡迪亚'), ('c', r'^## 图鉴｜走兽')], 4000, 9000, False),
    ('育种', '炉火廊_星穗米九代.md', '星穗米九代',
     '哈弗森，龙眠温泉边上看田的老农（材料里有他），一辈子育星穗米，这是他的田间手记，从头一代写到第九代。照塔瑟《五百条持家好要诀》的体例：一个月一节，节首几行顺口的农谚（自己编，照这个世界的月份名），再写这个月田里的事、这一代育到了几段、天气、虫、偷种的邻居、来看地的德鲁伊，末尾一行这一季收了什么。写到第九代母种成了的那一年',
     [S(r'^作物·|祝福之田|星穗米'), S(r'^名产·.*米'), ('c', r'^# 迷宫纪·风土｜历与年号|月份')], 3500, 8000, False),
    ('名产', '炉火廊_名产志.md', '名产志',
     '公会天平一路的老鉴定官（★），迷宫纪 1001 年编给商队和冒险者看的名产与名店指南，一年一版，这是今年这一版。照米其林指南的体例：开头一页说怎么评（星、钥匙、什么叫值得专门绕路），再按东陆、西陆、阿卡迪亚分地，一家一条：名字、在哪、几颗星、招牌、母种母曲在谁手里、价钱、一句评语，有的条带一句“去年降了一星，因为……”。照材料里的名产、特产、厨子写，每样都要对得上',
     [S(r'^名产·|^特产·'), S(r'^厨子·|^匠人·')], 4000, 9000, False),
    ('病号', '炉火廊_白烛的病号饭.md', '白烛的病号饭',
     '茱斯缇·温勺，白烛那一路司膳的修女（材料里有她），在圣堂大厨房煮了四十年病号饭，写给新来的修女。照希尔德加德《自然之书》的体例：一样东西一节（一样谷、一样菜、一样药草、一样肉、一样汤），写它是什么性子、给什么样的病人吃、怎么煮、不能给谁吃，夹着她照料过的病人的事（不写名字，写“北廊第三床那个下井回来的”）。祷词照材料里的写法，悲悯的那一路',
     [S(r'温勺|^药·|白烛|圣烛|^作物·(?:安眠草|圣烛花)|^造物·悲悯'), ('c', r'^## 魔药规则|^## 医疗体系总则')], 3500, 8000, False),
    ('器物', '炉火廊_锤下的器物.md', '锤下的器物',
     '葛伦德，熔铁炉心的老锻匠（材料里有他，龙鳞锅是他打的），写给学徒。照西奥菲勒斯《诸艺论》的体例：一卷一门（锅和厨刀、兵器和甲、家具、衣裳和鞍），一章一样东西，写选料、主料定材质、副料只取最高的一条、怎么下锤、哪里会坏、修和熔了重铸，序言里有他自己的脾气。照材料里的器物、家具、锅火条写',
     [S(r'^器物·|^家具·|^锅火·|^衣裳·|^造物·千锤|葛伦德')], 3500, 8000, False),
    ('火边', '炉火廊_火边的饭.md', '火边的饭',
     '月银纪的书：前半是祭火那一千年守火人口口相传的饭（后来有人记下来），后半是诸国期宫廷长桌和萨尔维斯王仓的菜谱。照阿皮基乌斯《论烹饪》的体例：分卷，一卷一类（火边的、兽宴的、宫廷的、王仓的），一条一道菜，写料、做法、谁爱吃，偶尔夹一句编的人的话。作者是萨尔维斯编年院的一位抄写员（★），他把旧口诀和宫廷菜谱抄在一起。只写月银纪材料里有的',
     [S(r'^月银纪·生活｜')], 3500, 8000, False),
    ('伙房', '炉火廊_长垒伙房簿.md', '长垒伙房簿',
     '纷争纪长垒上一位伙夫长的簿子（★，名字照纷争纪的起法），一段墙的伙房，一口锅喂六个族。照军需官日志的体例：一天一条，有的天只有一行（今天几口人、吃什么、缺什么），中间夹着他记下的六个族的吃法、伤兵的饭、魔物肉能不能下锅、一次断粮。写到一个有名的日子停笔。只写纷争纪材料里有的',
     [S(r'^纷争纪·生活｜')], 3500, 8000, False),
    ('犁炉', '炉火廊_犁与炉.md', '犁与炉',
     '山铜纪一位双王年代的庄头（★），写给他儿子的农书。照加图《农业志》的体例：一条一条吩咐，买地看什么、怎么用机兵化的犁、熔了的兵器打什么农具、炉城的腌肉怎么换粮、跟墙那边来的枯荣者换种，口气是一个精明又心软的老头。只写山铜纪材料里有的',
     [S(r'^山铜纪·生活｜')], 3500, 8000, False),
    ('第五天', '炉火廊_第五天吃什么.md', '第五天吃什么',
     '迷宫纪前传公会野外课的讲义，半身人教官主讲、一位长生系魔族助教补注（★，两位都起名），垂暮的年月里编成。照极地探险队的口粮日志加教程的体例：前半是一支深潜队下去七天的口粮日志（第一天到第七天，一天吃什么、剩多少、第五天出了什么事），后半是由此讲出来的规矩：旅粮怎么配、渊染的料怎么吃、谁先吃。只写前传材料里有的',
     [S(r'^迷宫纪·生活｜(?!.*1001)'), ('c', r'^# 迷宫纪·主线｜深井的年月·七日的锅$')], 3500, 8000, False),
]


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def han(s):
    return len(re.findall(r'[一-鿿]', s))


_LB = None


def lb():
    global _LB
    if _LB is None:
        _LB = [e.get('content') or '' for e in json.load(open(CARD, encoding='utf-8'))['prompt']['lorebook']]
    return _LB


def section(path, a, b):
    t = read(path)
    i = t.find(a) if a else 0
    if i < 0:
        return '（没找到 %s）' % a
    j = t.find(b, i + len(a) + 1) if b else -1
    return t[i:j if j > 0 else len(t)].strip()


def material(spec):
    out = []
    for m in spec:
        if m[0] == 'c':
            for t in lb():
                if re.search(m[1], t.split(NL)[0]):
                    out.append(t.strip())
        elif m[0] == 's':
            for f in sorted(glob.glob(os.path.join(ENT, '*.md'))):
                fr = os.path.basename(f)
                for blk in read(f).split(NL + '## ')[1:]:
                    head = blk.split(NL)[0]
                    if head.startswith('设计备注'):
                        continue
                    short = re.sub(r'^(?:月银纪|纷争纪|山铜纪|迷宫纪)·生活｜', '', head)
                    era = '' if not fr.startswith(('月银纪', '纷争纪', '山铜纪', '前传')) else fr.split('_')[0]
                    if re.search(m[1], short) or re.search(m[1], head):
                        if m[1].startswith('^迷宫纪·生活｜') and not fr.startswith('前传'):
                            continue
                        out.append('## ' + blk.strip())
        elif m[0] == 't':
            got = [t for t in lb() if re.search(m[1], t)][:6]
            out += [t.strip() for t in got]
        else:
            out.append(section(m[1], m[2], m[3]))
    seen, uniq = set(), []
    for t in out:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    return uniq


BRIEF = '''# 派活说明｜大图书馆添一廊：炉火廊（12-01）

这是日里角色卡《奥尔德兰》的介绍页门面里的大图书馆：久远与无垠的大图书馆，是若娜瓦的，一本书讲透一件事，作者是世界里有名有姓的人。这一回添一处廊，叫炉火廊，收吃、种、做东西的书：菜谱、育种手记、名产志、匠人的书、四纪各自的锅。卡里新添了生活技能一包（东西都带特性，做饭、种田、锻造是特性的组合，鼎镬、枯荣、千锤这几条命路的造物），这一廊是它在门面上的样子。书里的料、菜名、人名、地名、价钱要跟材料对得上，读的人能拿它对着卡查。

下面依次是：大图书馆头一批和第三批的派活说明（体例、格式、注脚、卡面、剧透写法，照它们守）；一本现成的书《论浮石》当样子；这一份要写的书；卡里对应的条目和设定原文（材料）。

要点：
- 每本书写成一个文件，照给的文件名。文件开头照《论浮石》的头部：# 书名，> 厅｜炉火廊，> 作者｜，> 成书｜，> 装帧｜，> 篇幅｜。再是扉页、正文各节、注脚、借阅记录、设计备注，照头一批说明第三节。
- 照现实里那一本书的体例写（单子里写了照什么），内容全照材料，不搬原书的句子，正文里不写现实的人名、书名、地名、民族名。设计备注写一句照的是哪一本、借了什么、自己新起了什么（新起的人名、事标★）。
- 名字、年份、头数、位阶照材料，一个字不改；材料里没有的，可以照着补，补的写进设计备注。材料里标“只给 AI”的事，凡世的书（作者是凡人的）不写破；单子里写了“凡世拿不到”的书可以写全。
- 特性的味道词照材料（【爆汁】、【龙息之辛】这一路），写进书里当成这个世界的人平常的说法，不用解释成数值。神用祂。
- 卡面：叙述里不用破折号（——、—）、分号、省略号（……、...），引号里的台词可以用感叹号和省略号；不用“一丝、一抹、威压、修为、登记、晋升、时辰、掌柜、庙、祠”这些词；不写月亮、月光、满月这类月相字。
- 写成好读的书：作者是一个有脾气的人，有他自己的口气，有几句只有他说得出的话。要有画面、有香味、有烫手的锅，读的人看饿了才算写对。
- 防八股、防鱼味（玩家眼下最烦这个）：不写“不是……而是……”“看似……实则”“本质上”“某种程度上”“值得一提的是”“总的来说”；不拿“这就够了”“那就够了”收尾；不写“像在说今天的天气”；人物开口不说“我记下了”“记住了”“这条我认”“我一直都在”“交给我”，回话要带一样东西（一个看法、一件事、一个追问），不拿一个字、一句表态当整句；不写喉结滚动、眨了眨眼、嘴角弯了、瞳孔一缩、心头一震；不用“沉声道、淡淡地说、冷冷道、缓缓开口”，用“说”或者不要；微微、淡淡、缓缓、轻轻一段至多一个；段末不拔高到命运和时代上，收在一件事、一样东西或一句话上；不拿算账、清点、账本打比方。
- 不许运行终端命令。只读这一个包，只写单子里那几个文件。'''


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    h1 = read(os.path.join(LIB, '派活说明_头一批.md'))
    h3 = read(os.path.join(LIB, '派活说明_第三批.md'))
    ex = read(os.path.join(LIB, '书稿', '奥法与工程厅_论浮石.md'))
    shelf = '、'.join(sorted(f[:-3] for f in os.listdir(os.path.join(LIB, '书稿')) if f.endswith('.md')))
    jobs = {}
    for b in BOOKS:
        jobs.setdefault(b[0], []).append(b)
    for k, books in jobs.items():
        if a and k not in a:
            continue
        L = [BRIEF, '', '=================== 这一份写这几本 ===================', '']
        for _, fn, name, note, _, lo, hi, hidden in books:
            L.append('- 文件 %s：《%s》。%s。篇幅 %d 到 %d 字。%s' % (fn, name, note, lo, hi, '这是凡世拿不到的书，真名、谱系照材料写全。' if hidden else '作者是凡人，只写他那个年代、那个身份知道的事。'))
        L += ['', '=================== 大图书馆头一批派活说明 ===================', '', h1, '',
              '=================== 大图书馆第三批派活说明 ===================', '', h3, '',
              '=================== 样书：论浮石 ===================', '', ex, '']
        n = 0
        for b in books:
            for t in material(b[4]):
                n += 1
                L += ['=================== 材料 %d（《%s》用） ===================' % (n, b[2]), '', t, '']
        L += ['=================== 书架上已经有的书（书稿文件名，引得上就引，别打架） ===================', '', shelf, '']
        s = NL.join(L)
        open(os.path.join(PACK, k + '.md'), 'w', encoding='utf-8', newline=NL).write(s)
        print(k, len(books), '本', n, '份材料', len(s), '字')


def jobs():
    j = {}
    for b in BOOKS:
        j.setdefault(b[0], []).append(b)
    return j


def done(k):
    return all(os.path.exists(os.path.join(OUT, b[1])) and os.path.getsize(os.path.join(OUT, b[1])) > 3000 for b in jobs()[k])


def one(k):
    if done(k):
        return k, '已有'
    os.makedirs(OUT, exist_ok=True)
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    files = '、'.join(os.path.join(OUT, b[1]).replace(os.sep, '/') for b in jobs()[k])
    msg = ('读 %s 这一个文件，照里头的派活说明把书写出来，一本一个文件，写到这几个路径：%s。不许运行任何终端命令，只读这一个文件，只写这几个文件。'
           '写完只回一句“写好了”。') % (os.path.join(PACK, k + '.md').replace(os.sep, '/'), files)
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(HERE, '_日志'), exist_ok=True)
    open(os.path.join(HERE, '_日志', k + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    return k, '写了' if done(k) else '没写全'


def cmd_run(a):
    j = int(a[a.index('-j') + 1]) if '-j' in a else 5
    keys = [k for k in a if k in jobs()] or list(jobs())
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, keys):
            print(k, r, flush=True)


BAD_P = ('——', '—', '；', '...', ';')
BAD_W = ['学宫', '客栈', '朝廷', '时辰', '掌柜', '百官', '宗门', '长老', '一丝', '一抹', '不禁', '威压', '修为', '登记', '晋升', '量子', '熵', '坐标',
         '频率', '能量', '系统', '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '庙', '祠', '磕头', '学塾', '核验', '厄洛伽',
         '北欧', '斯拉夫', '希腊', '萨瓦兰', '沃尔顿', '塔瑟', '米其林', '希尔德加德', '西奥菲勒斯', '阿皮基乌斯', '加图', '灶', '灵田', '酱坊', '馆子', '作坊']


FISH = [('不是而是', r'不是[^。，“”\n]{1,16}[，,]?而是'), ('看似实则', r'看似[^。]{1,20}实则'), ('议论腔', r'本质上|某种程度上|值得一提|总的来说|说到底|由此可见|不难看出'),
        ('收尾八股', r'这就够了|那就够了'), ('天气', r'像在说(?:今天的)?天气'), ('认错官腔', r'我?记下了|我?记住了|这条我认|交给我'), ('自我表功', r'我一直都在|我在呢|有我在'),
        ('身体套话', r'喉结|眨了眨眼|嘴角|瞳孔一缩|心头一[震凛]|深吸一口气|指节泛白'), ('对话标签', r'沉声道|淡淡地说|冷冷[道地]|缓缓开口|轻声道'),
        ('单字硬切', r'“(?:好|行|嗯|行吧|好吧|是|对|哦)[。！]?”'), ('账', r'算账|账本|记账|一笔账|算得出')]
SOFT = r'微微|淡淡|缓缓|轻轻|悄然|默默|隐隐|仿佛'


def fish(body):
    hits = []
    for name, pat in FISH:
        for m in re.finditer(pat, body):
            s = body.rfind(NL, 0, m.start()) + 1
            e = body.find(NL, m.end())
            line = body[s:e if e > 0 else len(body)]
            hits.append('%s｜%s' % (name, line.strip()[:70]))
    soft = len(re.findall(SOFT, body))
    return hits, soft


def cmd_recv(a):
    for b in BOOKS:
        fn, name, lo, hi = b[1], b[2], b[5], b[6]
        p = os.path.join(OUT, fn)
        if not os.path.exists(p):
            print('  还没有', fn)
            continue
        t = read(p)
        body = t.split('## 设计备注')[0]
        bad = []
        if not t.startswith('# ' + name):
            bad.append('书名行')
        if not re.search(r'(?m)^> 厅｜炉火廊', t):
            bad.append('厅')
        for col in ('作者', '成书', '装帧', '篇幅'):
            if not re.search(r'(?m)^> %s｜' % col, t):
                bad.append('缺' + col)
        quoted = re.sub(r'“[^”\n]*”', '', body)
        bad += ['标点 ' + x for x in BAD_P if x in quoted]
        bad += ['词 ' + w for w in BAD_W if w in body]
        h = han(body)
        if not lo * 0.8 <= h <= hi * 1.15:
            bad.append('%d 字' % h)
        print(('✗ ' if bad else '✓ ') + '%s｜%d 字｜%s' % (fn, h, '；'.join(bad) or '过'))
        hits, soft = fish(body)
        rate = soft * 1000 / max(h, 1)
        if hits or rate > 3:
            print('    鱼味 %d 处，弱副词每千字 %.1f' % (len(hits), rate))
            for x in hits[:12]:
                print('     ·', x)


def cmd_apply(a):
    for b in BOOKS:
        p = os.path.join(OUT, b[1])
        if os.path.exists(p):
            shutil.copy(p, os.path.join(LIB, '书稿', b[1]))
            print('拷了', b[1])


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'apply': cmd_apply}[cmd](sys.argv[2:])
