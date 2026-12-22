#!/usr/bin/env python3
# 大图书馆添一本考察手记（12-22，异兽志方向稿第二版定的）。照 底稿/生活技能/lib.py 那一套，材料是本地卷的兽条和规则。
#   python -I -X utf8 底稿/DLC/异兽志/book.py cut | run | recv
import os, re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8'); sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '生活技能')); sys.argv0 = None
import importlib.util
sp = importlib.util.spec_from_file_location('shjnlib', os.path.join(ROOT, '底稿', '生活技能', 'lib.py'))
_a = sys.argv; sys.argv = ['lib.py', 'none']; L = importlib.util.module_from_spec(sp)
try: sp.loader.exec_module(L)
except SystemExit: pass
sys.argv = _a
NL = chr(10); FN = '迷宫纪廊_它先看见我的.md'; NAME = '它先看见我的'
PACK = os.path.join(HERE, '包', '书_考察手记.md'); OUT = os.path.join(HERE, '书稿', FN)
USE = ['双足飞龙', '捞鱼翼', '驿龙', '守金蠕龙', '深潭蠕龙', '岩背巨人', '修港巨人', '双头守桥人', '独角兽', '曼德拉草', '树精', '蘑菇圈', '水马', '渡沼火', '船灵', '斯芬克斯', '偷鞋的小妖', '黑犬', '另一个你', '座狼群', '坐胸口的夜魇', '会学哭的泥沼', '传话的松鼠', '两只渡鸦', '冬至猫', '绑不住的狼崽']
BOOK = '''- 文件 %s：《%s》。作者阿涅斯卡·湿靴，半身人，二十六岁，阿卡迪亚公会考察柜的外勤抄写员，迷宫纪 1001 年秋冬写的，是她交不进考察柜的那一份：柜上只收踪迹、习性、相处三栏，她把三栏以外的事全写在这本里。她勤快、嘴快、心软、倒霉透顶，靴子没有一天是干的，每一章都是兽先看见她。她怕很多东西，可每一回都去了。照杰拉尔德·达雷尔写动物采集的那几本书的体例和口气：一章一两种兽，写怎么去的、怎么出的丑、它到底是个什么样的家伙、怎么算处上了，人和兽都写得有脾气，笑料全从事情里来，末了有一两处叫人心里一暖。
  - 结构：扉页，前言（她怎么干上这一行的：考察柜门口的意见箱里攒了一整箱没人答得上的条子，孩子写的、车夫写的、喝多了写的都有，双足飞龙到底讲不讲价、独角兽凭什么不理你、巨人都在忙些什么、能不能养、好不好吃，柜长把箱子往她怀里一塞说你去看看），十到十二章，跋（她把答案一条一条钉回公告板上），一张她自己画的“出门以前要带的东西”（每一样后头写是哪一回吃的亏），注脚，借阅记录，设计备注。
  - 扉页的题献写给那些往意见箱里塞条子的人。跋里把条子上的几问一问一答，答得老实又好笑。
  - 书页边上另有一个人的批注，考察柜的柜长，一位什么都见过的矮人老太太（名字你起，照半身人矮人的起法，查不着重名没关系，写进设计备注），话少，专拆她的台，批注写成单起的一行“〔柜长批〕……”，全书十来处。
  - 兽的规矩、地方、牌子、牌价照材料一个字不改；材料里“一桩事”那些当事人可以借来露一面。只写材料里有的兽，不写别的 DLC。篇幅 9000 到 15000 字。
  - 头部厅名写迷宫纪廊。''' % (FN, NAME)


def cut():
    h1 = L.read(os.path.join(L.LIB, '派活说明_头一批.md')); h3 = L.read(os.path.join(L.LIB, '派活说明_第三批.md'))
    ex = L.read(os.path.join(L.LIB, '书稿', '炉火廊_吃魔物的人.md'))
    b = L.BRIEF.split('要点：')[1].replace('> 厅｜炉火廊', '> 厅｜迷宫纪廊').replace('要有画面、有香味、有烫手的锅，读的人看饿了才算写对', '要有画面、有笑料、有泥水和风，读的人笑出来、又想亲眼去看一看那头兽才算写对').replace('《论浮石》', '《吃魔物的人》')
    b = re.sub(r'- 特性的味道词照材料.*?\n', '', b)
    s = ['# 派活说明｜大图书馆添一本考察手记（12-22）', '', '这是日里角色卡《奥尔德兰》的介绍页里的大图书馆，一本书讲透一件事，作者是世界里有名有姓的人。这一回随“异兽志”扩展包添一本。要点：', b,
         '=================== 要写的书 ===================', '', BOOK, '', '=================== 大图书馆头一批派活说明 ===================', '', h1, '',
         '=================== 大图书馆第三批派活说明 ===================', '', h3, '', '=================== 样书（只看格式，口气不学它） ===================', '', ex, '']
    s += ['=================== 材料：规则 ===================', '', L.read(os.path.join(HERE, '规则层.md')).split('# 来客卷')[0], '']
    got = []
    for f in sorted(os.listdir(os.path.join(HERE, '成稿'))):
        t = L.read(os.path.join(HERE, '成稿', f)).split(NL + '## 设计备注')[0]
        for x in re.split(r'(?m)^(?=## )', t)[1:]:
            h = x.split(NL)[0].split('｜')[-1].strip()
            if h in USE and h not in got: got.append(h); s += ['=================== 材料：%s ===================' % h, '', x.strip(), '']
    print('没找到', [u for u in USE if u not in got]); s = NL.join(s)
    open(PACK, 'w', encoding='utf-8', newline=NL).write(s); print(len(s), '字')


def run2():
    global PACK
    PACK = os.path.join(HERE, '包', '书_第二稿.md'); run()


def run():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    msg = '读 %s 这一个文件，照里头的派活说明把书写出来，写到 %s。不许运行任何终端命令，只读这一个文件，只写这一个文件。写完只回一句“写好了”。' % (PACK.replace(os.sep, '/'), OUT.replace(os.sep, '/'))
    subprocess.run(['agy', '--model', 'gemini-4-carbon-high', '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg], cwd=HERE, shell=True, capture_output=True)
    print('写了' if os.path.exists(OUT) else '没写出来')


def recv():
    t = L.read(OUT); body = t.split('## 设计备注')[0]
    print('汉字', L.han(t)); narr = re.sub(r'“[^”]*”', '', body)
    for p in L.BAD_P + ('…',):
        if p in narr: print('标点', p, narr.count(p))
    for w in L.BAD_W:
        for m in re.finditer(re.escape(w), body): print('词', w, body[max(0, m.start() - 15):m.end() + 15].replace(NL, ' '))
    h, soft = L.fish(body); print(NL.join(h)); print('软词', soft, '｜柜长批', t.count('〔柜长批〕'))
    print(NL.join(x for x in t.split(NL) if x.startswith('#')))


{'cut': cut, 'run': run, 'run2': run2, 'recv': recv}[sys.argv[1]]()
