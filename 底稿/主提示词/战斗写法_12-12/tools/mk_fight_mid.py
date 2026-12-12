# 一次性：打起来怎么写（12-12e）在灵格位阶上的样子。
#   底子是 12-08 数值那一轮的 B_同阶（迷宫纪 852 年，灵格·塑形 LVL 52 的诡刃对一位同阶的好手）。
#   那一局完整的一轮有 53 万字节，Opus 子任务装不下，这里拼一份精简的：系统提示完整（工作区里现在的源稿），
#   世界书只留这一轮打仗用得上的条目（从现行全本卡里照标题取），另加按位阶醒的中位阶那一条，历史只留上一轮，骰子和种子照原来那一轮。
#   python -I -X utf8 mk_fight_mid.py <仓库根> <输出目录>
import io, json, os, re, sys

ROOT, OUT = sys.argv[1], sys.argv[2]
SRC = ROOT + '/底稿/状态栏/大框/主提示词'
B = ROOT + '/tools/dryrun/runs/数值_12-08/B_同阶'
CARD = ROOT + '/out/发布卡_四纪大框/奥尔德兰_四纪大框_原介绍页_全本.json'
BAR = '━' * 20


def rd(p):
    return io.open(p, encoding='utf8').read().replace('\r\n', '\n').lstrip('﻿')


def parts(d):
    return ''.join(rd(d + '/' + n) for n in sorted(os.listdir(d)) if re.match(r'^\d\d_.+\.md$', n))


KEEP = ['迷宫纪·常驻｜这一局在迷宫纪前传', '迷宫纪·主线｜黑潮的年月·头一回斩首', '迷宫纪·主线｜黑潮的年月·头一回斩首·一幕',
        '位阶：灵格', '数值机制·01｜资源上限与状态延续', '装备换算｜面板攻防与一次出手', '数值机制·05｜敌方面板', '数值机制·06｜伤害公式',
        '规则｜敌我同一套与同位阶面板', '战斗栏｜普通战斗的敌情卡', '规则｜说话、咏唱与动作要多久',
        '游荡者暗影步法', '缝影线', '旅途同行：塔隆·黑燧（迷宫纪·头一回斩首）', '迷宫纪·示范']
TONES = ['热血', '冒险']

card = json.load(io.open(CARD, encoding='utf8'))
lb = card['prompt']['lorebook']
title = lambda e: ((e.get('content') or '').split('\n')[0] or '').lstrip('#').strip()[:70]
picked = []
for k in KEEP:
    hit = [e for e in lb if e.get('content') and title(e).startswith(k)] or [e for e in lb if e.get('content') and k in title(e)]
    assert hit, ('没找到', k)
    picked.append(hit[0])
picked.sort(key=lambda e: e.get('priority', 0))

full = rd(B + '/轮2_全文.txt')
dice = [l for l in full.split('\n') if re.match(r'^本轮第[一二三四五六]颗命运骰：', l)]
seeds = [l for l in full.split('\n') if l.startswith('备用的')]
assert len(dice) == 6 and len(seeds) >= 1, (len(dice), len(seeds))
# 第六颗后头那一句写 §骰 的话在原来的全文里是另起的一行，照样带上
i6 = full.split('\n').index(dice[5])
tail6 = full.split('\n')[i6 + 1]
if tail6.startswith('这六颗'):
    dice.append(tail6)

last = rd(B + '/轮1_回复.txt').strip()
prev_user = rd(B + '/轮1_玩家.txt').strip()
user = rd(B + '/轮2_玩家.txt').strip()
assert re.search(r'§面板｜位阶｜[^｜\n]{0,12}灵格', last), '上一轮的面板不是灵格'

tones = {}
for blk in re.split(r'(?m)^(?=# 调子·)', rd(SRC + '/调子条目.md')):
    m = re.match(r'# 调子·(\S+)\n', blk)
    if m:
        tones[m.group(1)] = blk
fights = {}
for blk in re.split(r'(?m)^(?=# 战斗的写法·)', rd(SRC + '/战斗条目.md')):
    m = re.match(r'# 战斗的写法·(\S+)\n', blk)
    if m:
        fights[m.group(1)] = blk

sp = parts(SRC)
rear = rd(SRC + '/后置词.md').rstrip('\n')
head = rd(SRC + '/前置词.md').rstrip('\n') + '\n\n'
ents = [e['content'].strip() for e in picked] + [fights['灵格与极境'].strip()] + [tones[n].strip() for n in TONES] + dice + seeds
doc = [BAR + ' 系统（主提示词，后面接这一轮醒着的世界书条目） ' + BAR, '', sp.rstrip('\n'), '']
for c in ents:
    doc += [c, '']
doc += [BAR + ' 历史·玩家·上一轮 ' + BAR, '', prev_user, '', BAR + ' 历史·回复·上一轮 ' + BAR, '', last, '',
        BAR + ' 玩家这一轮（前置词＋玩家的话＋后置词） ' + BAR, '', head + user, '', rear, '']
os.makedirs(OUT, exist_ok=True)
p = OUT + '/轮2_全文.txt'
io.open(p, 'w', encoding='utf8', newline='\n').write('\n'.join(doc))
io.open(OUT + '/轮2_玩家.txt', 'w', encoding='utf8', newline='\n').write(user + '\n')
for e in picked:
    print('  ', str(e['priority']).rjust(5), len(e['content']), title(e)[:40])
print('主提示词', len(sp), '后置词', len(rear), '条目', len(ents), '条', sum(len(c) for c in ents), '字，上一轮回复', len(last),
      '字，合计', len('\n'.join(doc)), '字，', os.path.getsize(p), '字节，', '\n'.join(doc).count('\n') + 1, '行')
print('骰：', ' ｜ '.join(d[:14] for d in dice[:6]))
