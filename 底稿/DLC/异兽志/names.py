#!/usr/bin/env python3
# 异兽志的人名：成稿里每条新起的人名，跟卡里撞的、几条共用的，从名字池里挑没人用过的换掉。
#   python -I -X utf8 底稿/DLC/异兽志/names.py pool            名字池里还剩哪些能用（卡里、成稿里都数过是 0）
#   python -I -X utf8 底稿/DLC/异兽志/names.py list [份…]      各条里的人名、卡里几回、几条共用
#   python -I -X utf8 底稿/DLC/异兽志/names.py fix [份…] [--write]   换名；换过的记进 换名.tsv
import collections, glob, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
POOL = ('阿尔沃 贝蒂娜 布丽塔 达格玛 芬妮 古斯塔夫 伊沃 约斯特 克努特 玛丽特 尼尔斯 奥黛尔 雷蒙德 西格丽 乌尔里克 伊冯 泽诺 安妮卡 巴斯蒂安 多米尼克 费利克斯 格蕾琴 霍斯特 伊尔玛 '
        '马格努斯 诺伯特 波莉 斯文 乌苏拉 温妮 约翰娜 齐格蒙 阿黛勒 伯恩特 德里克 吉塞拉 亨丽埃特 伊格纳茨 约瑟芬 利奥波德 梅尔文 内莉 奥斯瓦德 佩特拉 里卡德 提尔达 沃伦 安瑟尔 贝伦特 '
        '科尔妮 杜克 埃尔温 弗里达 戈特弗 汉克 英格丽 尤丽叶 卡斯滕 洛特 米尔德 诺伊曼 奥利弗 普鲁登 罗莎琳 塞巴斯 特鲁迪 维尔纳 赞恩 阿曼达 布鲁克 克莱曼 多萝特 埃斯特尔 弗洛拉 格雷戈 '
        '海因茨 艾米莉娅 约阿希姆 凯特琳 莱奥妮 莫里茨 娜塔丽 奥古斯特 帕特里克 罗斯玛丽 斯坦尼 汤姆森 薇薇安娜 威廉敏娜 伊娃琳 泽维尔 阿洛伊斯 芭芭拉 康拉丁 埃尔克 弗朗茨 赫尔加 伊达 '
        '尤尔根 库尔特 露易丝 马蒂亚斯 尼古拉 欧根 保拉 鲁道夫 西蒙娜 特奥多拉 沃尔夫冈 约恩 埃贡 戈登 希尔德 贾斯珀 劳拉 莫妮卡 奥尔加 佩佩 罗尔夫 桑德拉 蒂莫 乌多 维拉 '
        '阿尔维德 贝亚特 卡西米尔 德尔芬 埃洛伊丝 法比奥 吉尔伯塔 霍尔格 伊莲内 尤斯蒂娜 科斯坦 莉泽洛 马尔科姆 尼科莱 奥克塔维 佩内洛 昆汀 拉莫娜 斯蒂格 蒂博 '
        '乌尔苏 维奥莱特 温弗里德 伊薇特 扎卡里 阿涅斯卡 博迪尔 克莱门丝 德斯蒙德 埃德温娜 弗劳克 格特鲁德 赫米娅 伊西多尔 耶尔达 卡塔琳娜 利诺 马格达 纳撒尼尔 奥蒂莉 皮埃特 '
        '罗伯塔 西尔维奥 特伦斯 乌尔法 瓦伦丁娜 威尔玛 约尔根 阿德尔海德 布伦希 切斯特 迪特马尔 埃莉泽特 费尔南 格温多琳 亨里克 伊尔莎 约斯特芬 克莱因 洛伦佐 米拉贝莉 诺拉莎 '
        '奥特玛 佩特鲁 雷吉娜 希格丽德 塔玛拉 乌特 维多琳 沃尔特劳 亚罗斯 齐娜伊达 阿格尼丝 巴尔塔 科琳娜 迪亚娜 恩里克 弗雷亚娜 古德伦 汉塞尔 伊格蕾 胡戈尔 拉斯洛 梅希蒂 诺顿 奥古斯塔 '
        '阿克塞尔 本尼迪克 卡尔文 达米安 埃伯哈德 法比安 加斯帕 哈特穆特 伊沃里 约纳坦 卡西乌斯 莱因哈德 马尔滕 诺亚斯 奥拉夫 帕斯夸尔 昆廷 拉尔森 西格蒙德 提奥巴德 乌戈林 瓦茨拉夫 温岑特 亚历克 齐克弗 阿恩 博多 克劳斯 迪尔克 埃克哈特 弗里茨 戈茨 赫伯特 伊格尔 尤斯图斯 克里斯托 卢德格 米歇尔 尼克劳斯 奥特马 波托 莱纳德 塞巴尔德 特里斯坦 乌多夫 瓦尔特尔 维利巴 威廉姆 雅各宾 泽曼 巴兹尔 塞德里克 丹尼斯 埃利亚斯 弗格斯 吉尔斯 霍勒斯 艾萨克 贾维斯 基思 兰斯顿 莫蒂默 尼格尔 奥斯汀 珀西 雷金纳 西德尼 塞拉斯 特伦特 厄尔 维吉尔 沃利斯 约书亚').split()
STOP = '新起 人名 名字 名单 材料 每条 一位 重名 地名 委托 触发 条目 未与 均为 设定 考察 触发词 陆行鸟 原初之森 斯芬克斯 拉塔托斯克 禁林 双潮灯塔 金属史莱姆 国王史莱姆 克洛格 逐风营车夫 男孩科林 采珠船长吉姆 草药师米娅 水手长贝尔托 驳船头子格伦 阿卡迪亚'.split()
EXTRA = '科林 米娅 格伦 贝尔托 吉姆 菲利普 卢卡 托马 米蕾'.split()   # 备注里带着身份、上面认不出的
# 女名；别的算男名。换名照原名的男女挑
FEM = set('贝蒂娜 布丽塔 达格玛 芬妮 玛丽特 奥黛尔 西格丽 伊冯 安妮卡 格蕾琴 伊尔玛 波莉 乌苏拉 温妮 约翰娜 阿黛勒 吉塞拉 亨丽埃特 约瑟芬 内莉 佩特拉 提尔达 科尔妮 弗里达 英格丽 尤丽叶 洛特 米尔德 罗莎琳 特鲁迪 '
          '阿曼达 多萝特 埃斯特尔 弗洛拉 艾米莉娅 凯特琳 莱奥妮 娜塔丽 罗斯玛丽 薇薇安娜 威廉敏娜 伊娃琳 芭芭拉 埃尔克 赫尔加 伊达 露易丝 保拉 西蒙娜 特奥多拉 希尔德 劳拉 莫妮卡 奥尔加 桑德拉 维拉 贝亚特 德尔芬 '
          '埃洛伊丝 吉尔伯塔 伊莲内 尤斯蒂娜 莉泽洛 佩内洛 拉莫娜 维奥莱特 伊薇特 阿涅斯卡 博迪尔 克莱门丝 埃德温娜 弗劳克 格特鲁德 赫米娅 耶尔达 卡塔琳娜 马格达 奥蒂莉 罗伯塔 乌尔法 瓦伦丁娜 威尔玛 阿德尔海德 布伦希 '
          '埃莉泽特 格温多琳 伊尔莎 约斯特芬 米拉贝莉 诺拉莎 雷吉娜 希格丽德 塔玛拉 乌特 维多琳 沃尔特劳 齐娜伊达 阿格尼丝 科琳娜 迪亚娜 弗雷亚娜 古德伦 伊格蕾 梅希蒂 奥古斯塔'.split())
OLDFEM = set('玛尔塔 艾琳 艾琳娜 米娅 诺拉 朵拉 塞西莉亚 柯蕾特 格蕾塔 米蕾 莉涅特 塔莉娅 玛塔'.split())
CARD = open(os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json'), encoding='utf-8').read()
T = {os.path.basename(f)[:-3]: open(f, encoding='utf-8').read().replace('\r\n', '\n') for f in sorted(glob.glob(os.path.join(HERE, '成稿', '*.md')))}
BODY = {k: t.split('\n## 设计备注')[0] for k, t in T.items()}
ALL = '\n'.join(BODY.values())


def free():
    return [n for n in dict.fromkeys(POOL) if n not in CARD and n not in ALL]


def names():
    out = set()
    for k, t in T.items():
        note = t[len(BODY[k]):]
        for w in re.split(r'[、，：。；（）()\s“”《》]', note):
            w = re.sub(r'^(?:新起|新添|另有|和|与|人名)', '', w.strip().strip('*-·'))
            if re.fullmatch(r'[一-鿿·]{2,6}', w) and w not in STOP:
                out.add(w)
    # 只认像外国人名的：在正文里出现，且至少有一个常见译名用字结尾或开头
    tail = '特尔斯德娜娅恩丝顿克姆夫伦林琳拉莉洛奥托比诺亚维兹格蒂塔玛森登丽夏安文萨妮基雷尼西曼罗金加珂菲洛妲'
    out |= set(EXTRA)
    return sorted((n for n in out if n in ALL and n[-1] in tail and len(n) <= 6), key=lambda x: -len(x))


def ents():
    """[(份, 条名, 正文)]"""
    r = []
    for k, b in BODY.items():
        for p in re.split(r'(?m)^(?=## )', b)[1:]:
            r.append((k, p.split('\n')[0].split('｜')[-1].strip(), p))
    return r


def where(only):
    N = names(); w = collections.defaultdict(list)
    for k, h, p in ents():
        q = p
        for n in N:
            if n in q:
                w[n].append((k, h)); q = q.replace(n, '＿' * len(n))   # 长名先占，短名不误中
    return w


c, a = (sys.argv + ['list'])[1], [x for x in sys.argv[2:] if x != '--write']
if c == 'pool':
    f = free(); print(len(f), '、'.join(f)); sys.exit()
W = where(a); keep = set()
if c == 'list':
    for n, l in sorted(W.items(), key=lambda x: (-len(x[1]), -CARD.count(x[0]))):
        print(n, '卡里', CARD.count(n), '｜', ' / '.join('%s·%s' % x for x in l))
    sys.exit()
F = free(); log = []
for n, l in sorted(W.items()):
    used = CARD.count(n)
    for i, (k, h) in enumerate(l):
        if (used <= 0 and i == 0) or (a and k not in a):
            continue
        if not F: sys.exit('名字池用完了')
        new = next(x for x in F if (x in FEM) == (n in OLDFEM)); F.remove(new); log.append((k, h, n, new))
print(len(log), '处')
for k, h, n, new in log:
    print(k, h, n, '→', new)
if '--write' in sys.argv:
    for k in {x[0] for x in log}:
        t = T[k]; parts = re.split(r'(?m)^(?=## )', t)
        for i, p in enumerate(parts):
            hh = p.split('\n')[0].split('｜')[-1].strip()
            mine = sorted((x for x in log if x[0] == k and x[1] == hh), key=lambda x: -len(x[2]))
            for _, _, n, new in mine:
                parts[i] = parts[i].replace(n, new)
        open(os.path.join(HERE, '成稿', k + '.md'), 'w', encoding='utf-8', newline='\n').write(''.join(parts))
    with open(os.path.join(HERE, '换名.tsv'), 'a', encoding='utf-8', newline='\n') as f:
        f.writelines('\t'.join(x) + '\n' for x in log)
