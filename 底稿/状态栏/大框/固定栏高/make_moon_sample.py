# 手机适配 11-29（备注.md 第八节）：月银纪的样本（面板页的标题十一个字，手机上要折行），装备格穿满，加状态小签四个（两排，末一颗靠右）。
# 出两份：月银_满.txt 八格全满；月银_玩家.txt 照玩家安卓那一张，头和饰品空着。
# 用法：python -I -X utf8 make_moon_sample.py <../样本_月银纪_焚原.txt> <出目录>
import sys, os

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
L0 = open(src, encoding='utf-8').read().split('\n')

FULL = [
    '§装备｜主手｜雷鬃狼骨大剑｜精良｜大剑·×1.3·ATK+26·带一点紫雷｜灰岭下来的老铁匠拿雷鬃狼的腿骨重打过，砍下去手心发麻，再往上得用领主的料',
    '§装备｜副手｜白蜡木短矛｜普通｜短矛·×1.0｜河滩上削的，矛头是磨过的兽骨，投得出去也捅得进去',
    '§装备｜头｜旧铁盔｜普通｜盔·PV+3｜门楼里捡的，护鼻歪了，内衬是后垫的羊毛',
    '§装备｜上衣｜熊皮混织软甲｜精良｜轻甲·PV+18·耐久74%｜硝过的熊皮里缝着铁片，挡得住狼牙，挡不住火',
    '§装备｜下装｜粗麻长裤｜普通｜长裤｜膝盖上缝过两回的本色粗麻',
    '§装备｜鞋｜裹腿皮靴｜普通｜靴·PV+1｜靴筒拿皮绳一圈一圈扎到膝下，踩过一个冬天的雪',
    '§装备｜饰品｜狼牙颈坠｜稀有｜饰品·STR+2｜头一头自己斩的兽身上拔的，夜里闻得出同类',
    '§装备｜配饰｜翻毛兽皮披肩｜普通｜披肩·御寒｜整张狼皮没有裁，前爪在胸口打一个结，下雪天顶半条毯子',
]
# 玩家安卓那一张：头空着、饰品空着
PLAYER = [l for l in FULL if not l.startswith(('§装备｜头', '§装备｜饰品'))]
STATUS = '§状态｜星夜微明·本幕·夜里看得清三十步以内的东西·银露的赐福｜河雾护身·三回合·火系伤害减一成·拉格娜叩出的泉｜后土微应·持续本幕北行·牧羊人轻点木杖无声接誓，雪原行军体力流失减缓·神恩眷顾共鸣｜左臂抓伤·未愈·左手持物的检定低一档·焰鬃狼'


def build(equip, name):
    L = list(L0)
    i0 = next(i for i, l in enumerate(L) if l.startswith('§装备｜'))
    i1 = max(i for i, l in enumerate(L) if l.startswith('§装备｜'))
    L[i0:i1 + 1] = equip
    ir = next(i for i, l in enumerate(L) if l.startswith('§面板｜资源｜'))
    L.insert(ir + 1, STATUS)
    ic = next(i for i, l in enumerate(L) if l.startswith('§面板｜着装｜'))
    L[ic] = '§面板｜着装｜此刻状态(大氅的毛叫火燎掉一片，左臂一道新抓痕)'
    open(os.path.join(dst, name), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print(name, len(L))


build(FULL, '月银_满.txt')
build(PLAYER, '月银_玩家.txt')
