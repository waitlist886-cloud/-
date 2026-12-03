#!/usr/bin/env python3
# 12-03 迷宫纪 1001 年那一段的本事换成卡里的正式 Skill 名（用户：现在的本事有点谜语人，照现有的或者 Elin 那种一目了然的短名来）。
# 名单：底卡 #564 阿卡迪亚通用Skill名册 二十四门（挖掘、伐木、耕作并进生活技能那一头的叫法），加武器熟练度，加 #584 生活技能里名册没有的十五门，一共四十门。
# 说明照这两条的原话收的。g 是分组（第九步分组排），带 g 的名册起步至多挑六样（shell.js 的 skLim）。
# 同一回改 life.json 此刻那一段各张牌的 sk（换成一字不差的 Skill 名），牌上原来那一句 gain 拿掉（改成 shell.js 照 st、sk 现排的小签；离家那一章的留着）。
#   python -I -X utf8 底稿/门面/第二轮/建档/tools/skills_1001.py [--dry]
# 写三处：小样_外壳/data/build.json（eras.maze.periods 里 id 是 1001 的那一段）、小样_外壳/data/life.json（eras.now）、第二轮/建档/本事_第二稿.json 的 "1001"。
# merge_now.py --apply 会把成稿里的 gain 和旧 sk 写回 life.json，跑过它以后要再跑这一支。
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.normpath(os.path.join(HERE, '..', '..', '..', '小样_外壳', 'data'))
BUILD = os.path.join(D, 'build.json')
LIFE = os.path.join(D, 'life.json')
SRC = os.path.normpath(os.path.join(HERE, '..', '本事_第二稿.json'))
DRY = '--dry' in sys.argv
NL = chr(10)

SK = [
    ('兵器', '武器熟练度', '剑、枪、弓、盾这些兵器用得顺不顺手，练哪一样长哪一样。'),
    ('力量', '举重', '背得多，穿着重甲撑得更久，背着同伴或者战利品走路也稳。'),
    ('力量', '挖掘', '掘井、开渠、清迷宫的塌方，练到高处挖得出埋着的好东西。'),
    ('体魄', '再生', '脱战以后伤自己好得更快，深的伤口也收得快。'),
    ('体魄', '游泳', '在暗河和深水里行动自如，扛得住水压，不容易失温。'),
    ('敏捷', '隐匿', '叫人注意不到，躲得开低阶死灵和残响的搜寻。'),
    ('敏捷', '开锁', '开迷宫的宝箱、牢门和遗迹的封印匣。'),
    ('敏捷', '解除陷阱', '拆魔导地雷、毒雾机关和古代机关。'),
    ('敏捷', '扒窃', '从别人身上摸走凭证、钥印和带着情报的小东西。'),
    ('精神', '识字', '读得了高阶魔法书、加密的论文、古书残卷和图纸。'),
    ('精神', '鉴定', '认得出遗物、古代魔导器、没见过的道具和诅咒。'),
    ('精神', '解剖学', '看得懂怪物的身体结构，剥下来的素材多。'),
    ('精神', '记忆', '脑子里存得下更多的法术模型。'),
    ('精神', '冥想', '魔力回得快，也扛得住迷宫深层的低语。'),
    ('感应', '发现隐藏', '察觉得到潜行的人、暗门、幻术和陷阱。'),
    ('感应', '信仰', '神恩的上限更高，祷告和奇迹的效果更好。'),
    ('感应', '交涉', '讲得动价钱和委托的报酬，托人办事也好开口。'),
    ('感应', '骑术', '安抚得了坐骑和魔兽，也骑得上去。'),
    ('感应', '音乐', '能卖艺赚钱，安抚残响，引得动圣歌的残篇。'),
    ('感应', '旅行', '赶路、认路、扎营，走大道和荒野都省力。'),
    ('魔力', '施法', '构筑型的魔法更容易成，乱流的反噬少。'),
    ('魔力', '控制魔法', '把法术控得细，少伤着自己人。'),
    ('魔力', '魔法装置', '魔杖、卷轴、药剂和迷宫遗物用起来更有劲。'),
    ('魔力', '魔力极限', '扛得住更重的魔力过载，硬施法的时候反噬少些。'),
    ('制作', '料理', '做饭、保存、摆宴席。吃得好在这个世界是有用的。'),
    ('制作', '酿造', '酿酒、做醋和发酵的东西。'),
    ('制作', '锻造', '打武具和工具，也管修理。'),
    ('制作', '炼药', '配药剂，解毒，抗污染。'),
    ('制作', '木工', '做家具、弓杆、桥板，营造据点。'),
    ('制作', '裁缝', '做衣物、皮革、行囊和旗帆。'),
    ('制作', '石工', '处理石料，砌墙立碑，雕像。'),
    ('制作', '宝石细工', '切宝石，做首饰、镶嵌和玻璃。'),
    ('制作', '细工', '做工具、钓具、灯、锁、乐器和机巧小件。'),
    ('劳作', '采集', '采草药和菌类，从猎物身上剥取素材。'),
    ('劳作', '采矿', '采矿石、石料和魔晶。'),
    ('劳作', '伐木', '砍木料，迷宫里硬得像石头的植物也砍得动。'),
    ('劳作', '种植', '耕作、育种、园圃和果树，污染了的土里也种得出干净的作物。'),
    ('劳作', '畜牧', '放牧、饲养、接生，驯育幼崽。'),
    ('劳作', '钓鱼', '河里、海里、湖里都钓，深水和迷宫里的水域也下得了竿。'),
    ('营生', '投资', '往别人的生意里投钱，等着分红。'),
]
NAMES = [s for _, s, _ in SK]
assert len(NAMES) == len(set(NAMES))

# 此刻那一段各张牌学会的本事（一张至多两门）。没列的牌不给本事。
CARD = {
    # 家
    'adventurer_kin': ['发现隐藏', '武器熟练度'],      # 退下来的冒险者家：认活路、旧圆盾
    'artificer_kin': ['魔法装置', '鉴定'],            # 修魔导器的人家
    'dock_labor': ['举重'],                           # 货栈扛包的工户
    'inn_family': ['料理'],                           # 开旅店的人家（带家传食谱）
    'healer_kin': ['炼药'],                           # 开药店看诊的人家
    'fallen_house': ['识字', '交涉'],                 # 家道中落的老门第：懂礼数与契约
    'church_kin': ['信仰', '音乐'],                   # 在圣堂做事的人家：圣歌
    'knight_house': ['骑术', '武器熟练度'],           # 有家徽的骑士家
    'merchant_house': ['鉴定', '交涉'],               # 经营商号的人家
    # 孩童（这一章的牌本来不给本事；柜台那一张只加一份属性，补一门识字）
    'guild_counter': ['识字'],
    # 少年
    'porter_dive': ['发现隐藏', '旅行'],              # 跟着小队下迷宫：举灯画岔道
    'academy_year': ['施法', '记忆'],                 # 去星坠学院旁听
    'back_alley': ['隐匿', '开锁'],                   # 钻暗巷替人跑街
    'outskirt_hunt': ['武器熟练度', '解剖学'],        # 守在村口林边驱兽
    'forge_bench': ['锻造'],                          # 跟矮人铁匠学打甲
    'pilgrim_road': ['旅行', '信仰'],                 # 随朝圣队走过一程
    'sanctuary_novice': ['炼药', '信仰'],             # 在圣堂做见习修士
    'knight_squire': ['武器熟练度', '骑术'],          # 给受封骑士当侍从
}
for k, v in CARD.items():
    assert all(x in NAMES for x in v), k

# ---- build.json
btxt = io.open(BUILD, encoding='utf-8').read()
build = json.loads(btxt)
per = [p for p in build['eras']['maze']['periods'] if p['id'] == '1001']
assert len(per) == 1
old = [x['s'] if isinstance(x, dict) else x for x in per[0].get('skills', [])]
per[0]['skills'] = [{'s': s, 'd': d, 'g': g} for g, s, d in SK]
print('build.json 1001：', len(old), '→', len(SK), '门')
if not DRY:
    io.open(BUILD, 'w', encoding='utf-8', newline=NL).write(json.dumps(build, ensure_ascii=False, indent=1) + NL)

# ---- 本事_第二稿.json（留着源头一致，免得回头跑 apply_skills.py 把这一段盖回去）
src = json.load(io.open(SRC, encoding='utf-8'))
src['1001'] = [{'s': s, 'd': d, 'g': g} for g, s, d in SK]
if not DRY:
    io.open(SRC, 'w', encoding='utf-8', newline=NL).write(json.dumps(src, ensure_ascii=False, indent=1) + NL)

# ---- life.json：一张牌一行，只动此刻那一段的 sk 和 gain
raw = io.open(LIFE, encoding='utf-8', newline='').read()
crlf = chr(13) + NL in raw
lines = raw.replace(chr(13), '').split(NL)
life = json.loads(raw)
now_ids = {o['id']: o for k in ('birth', 'home', 'child', 'youth', 'depart') for o in life['eras']['now'][0][k]}
seen = set()
for i, l in enumerate(lines):
    m = re.match(r'\s*\{ "id": "([a-z_]+)"', l)
    if not m or m.group(1) not in now_ids:
        continue
    cid = m.group(1)
    o = now_ids[cid]
    seen.add(cid)
    n = l
    if not o.get('tier'):                                      # 离家那一章的 gain 留着（位阶、岁数、旅印那一句）
        n = re.sub(r' "gain": "[^"]*",', '', n, count=1)
    n = re.sub(r' "sk": \[[^\]]*\],', '', n, count=1)
    if cid in CARD:
        sk = ' "sk": [' + ', '.join('"%s"' % x for x in CARD[cid]) + '],'
        k = n.find(' "st": {')
        assert k >= 0, cid
        e = n.index('},', k) + 2
        n = n[:e] + sk + n[e:]
    if n != l:
        lines[i] = n
assert seen == set(now_ids), set(now_ids) - seen
out = NL.join(lines)
chk = json.loads(out)
got = {o['id']: o.get('sk') for k in ('birth', 'home', 'child', 'youth') for o in chk['eras']['now'][0][k]}
for cid, sk in got.items():
    assert (sk or None) == CARD.get(cid), (cid, sk)
    print('  %-18s %s' % (cid, '、'.join(sk or []) or '（不给本事）'))
if not DRY:
    io.open(LIFE, 'w', encoding='utf-8', newline='').write(out.replace(NL, chr(13) + NL) if crlf else out)
print('（没写，--dry）' if DRY else '写了')
