# 一次性：正文不当账本（12-12e）在“打完收东西”的那一轮上的样子。
#   接着 战斗写法_12-12/水渠_改后 那一仗往下：系统提示换成工作区里现在的源稿，世界书留打仗和收东西用得上的条目（千风原那三条不带，省字），
#   历史是上一轮（第 5 轮，新规矩下 Opus 写的那一份，千风原那几行拿掉），玩家这一轮说打完、剥素材、凿矿。
#   python -I -X utf8 mk_loot.py <仓库根> <输出目录>
import io, json, os, re, sys

ROOT, OUT = sys.argv[1], sys.argv[2]
SRC = ROOT + '/底稿/状态栏/大框/主提示词'
PREV = ROOT + '/tools/dryrun/runs/战斗写法_12-12/水渠_改后'
CARD = ROOT + '/out/发布卡_四纪大框/奥尔德兰_四纪大框_原介绍页_全本.json'
BAR = '━' * 20


def rd(p):
    return io.open(p, encoding='utf8').read().replace('\r\n', '\n').lstrip('﻿')


def parts(d):
    return ''.join(rd(d + '/' + n) for n in sorted(os.listdir(d)) if re.match(r'^\d\d_.+\.md$', n))


KEEP = ['迷宫纪·常驻｜这一局在迷宫纪1001年', '数值机制·06｜伤害公式', '数值机制·08｜一场仗打完', '战斗栏｜普通战斗的敌情卡',
        '生活｜手艺的阶', '生活｜三路二十二门', '生活｜采矿、伐木与挖掘', '生活｜素材·瓶腹蛙', '生活｜素材·苔背蜥',
        '旅途同行：艾莉娅·罗森塔尔', '双子协战｜战法', '双子协战｜路西艾拉与莉安娜', 'Special Unique｜残梦之蝶', 'Special Unique｜圣剑',
        '影刃传承', 'Legend Art｜猎魔剑术', '先觉之眼', '无声之刃', '怪盗本能', '影巷盗行术', '元素精通', '高阶施法框架理论']
TONES = ['热血', '冒险']
USER = ('我趁那只蛙还在灌水，蹚过去照它喉囊底下补一剑，把它结果掉。米娅守住矿坡上那只苔背蜥，路西艾拉和莉安娜去收拾掉下来的那团井壁黏团，别让它挨着艾莉娅。'
        '打完以后把东西收一收：蛙的肚囊和腿肉、两只蜥的尾肉和背上的苔皮都剥下来，米娅下渠测满三息水流，我拿鹤嘴镐把闸口那一片苔铁矿凿下来装篓。收拾好就原路回井口。')

card = json.load(io.open(CARD, encoding='utf8'))
lb = card['prompt']['lorebook']
title = lambda e: ((e.get('content') or '').split('\n')[0] or '').lstrip('#').strip()[:60]
picked = []
for k in KEEP:
    hit = [e for e in lb if e.get('content') and k in title(e)]
    assert hit, ('没找到', k)
    picked.append(hit[0])
picked.sort(key=lambda e: e.get('priority', 0))

full = rd(PREV + '/轮5_全文.txt')
dice = [l for l in full.split('\n') if re.match(r'^本轮第[一二三四五六]颗命运骰：', l)]
i6 = full.split('\n').index(dice[5])
if full.split('\n')[i6 + 1].startswith('这六颗'):
    dice.append(full.split('\n')[i6 + 1])
seeds = [l for l in full.split('\n') if l.startswith('备用的')]
assert len(dice) >= 6 and seeds
# 换一组点数（上一轮用过的那六颗不再用）：照原来的印字表取
import importlib.util as _iu
_sp = _iu.spec_from_file_location('rr_x', ROOT + '/底稿/状态栏/大框/robust_rules.py')
_rr = _iu.module_from_spec(_sp)
_sp.loader.exec_module(_rr)
SEAL = _rr.SEAL
assert len(SEAL) == 20, SEAL
NEW = [12, 5, 16, 9, 3, 14]
for k in range(6):
    m = re.match(r'^(本轮第[一二三四五六]颗命运骰：)(\d{1,2})(.)(.*)$', dice[k])
    assert m, dice[k]
    old_seal = m.group(3)
    dice[k] = m.group(1) + '%d%s' % (NEW[k], SEAL[NEW[k] - 1]) + m.group(4)

last = rd(PREV + '/轮5_回复.txt').strip()
last = '\n'.join(l for l in last.split('\n') if not l.startswith('§MOD｜千风原｜'))
prev_user = rd(PREV + '/轮5_玩家.txt').strip()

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
ents = [e['content'].strip() for e in picked] + [fights['启源与共鸣'].strip()] + [tones[n].strip() for n in TONES] + dice + seeds
doc = [BAR + ' 系统（主提示词，后面接这一轮醒着的世界书条目） ' + BAR, '', sp.rstrip('\n'), '']
for c in ents:
    doc += [c, '']
doc += [BAR + ' 历史·玩家·上一轮 ' + BAR, '', prev_user, '', BAR + ' 历史·回复·上一轮 ' + BAR, '', last, '',
        BAR + ' 玩家这一轮（前置词＋玩家的话＋后置词） ' + BAR, '', head + USER, '', rear, '']
os.makedirs(OUT, exist_ok=True)
p = OUT + '/轮6_全文.txt'
io.open(p, 'w', encoding='utf8', newline='\n').write('\n'.join(doc))
io.open(OUT + '/轮6_玩家.txt', 'w', encoding='utf8', newline='\n').write(USER + '\n')
print('主提示词', len(sp), '后置词', len(rear), '条目', len(ents), '条', sum(len(c) for c in ents), '字，上一轮回复', len(last),
      '字，合计', len('\n'.join(doc)), '字，', os.path.getsize(p), '字节，', '\n'.join(doc).count('\n') + 1, '行')
print('骰：', ' ｜ '.join(d[10:16] for d in dice[:6]))
