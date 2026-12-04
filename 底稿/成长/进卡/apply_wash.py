# 12-05 LVL 与升级进卡（方向稿 根目录 升级与经验_方向稿.md）：改底卡洗稿层几条数值条目。可重跑（改过的跳过）。
#   python -I -X utf8 底稿/成长/进卡/apply_wash.py [--write]
import io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
F0 = os.path.join(ROOT, '底卡洗稿', '批次_00核心运行_01玩家建档_一.md')
F4 = os.path.join(ROOT, '底卡洗稿', '批次_04神祇_06命路_四.md')
NL = '\n'


def block(s, num):
    """第 num 条洗稿块的正文（四个反引号之间），返回 (起, 止)"""
    m = re.search(r'^## #%d [^\n]*\n' % num, s, re.M)
    assert m, num
    a = s.index('````\n', m.end()) + 5
    b = s.index('\n````', a)
    return a, b


def swap_block(s, num, new):
    a, b = block(s, num)
    if s[a:b].strip() == new.strip():
        return s, 0
    return s[:a] + new.rstrip(NL) + s[b:], 1


def rep(s, num, old, new):
    a, b = block(s, num)
    body = s[a:b]
    if new in body:
        return s, 0
    assert body.count(old) == 1, (num, old[:40], body.count(old))
    return s[:a] + body.replace(old, new) + s[b:], 1


def add_end(s, num, text):
    a, b = block(s, num)
    if text.strip().splitlines()[0] in s[a:b]:
        return s, 0
    return s[:b] + NL + NL + text.strip(NL) + s[b:], 1


s0 = io.open(F0, encoding='utf-8').read()
s4 = io.open(F4, encoding='utf-8').read()
n = 0
s0, k = swap_block(s0, 142, io.open(os.path.join(HERE, 'n142.md'), encoding='utf-8').read()); n += k
s0, k = swap_block(s0, 143, io.open(os.path.join(HERE, 'n143.md'), encoding='utf-8').read()); n += k
# #140 资源上限带 LVL
s0, k = rep(s0, 140, '- HPmax = floor(20 + VGR×5 + STR×2 + DEX×0.5)\n- SPmax = floor(10 + VGR×3 + STR×1.5 + DEX×0.5)\n- MPmax = floor(10 + MIND×5)\n- PoiseMax（架势）= floor(10 + VGR×2 + STR×1)。',
            '- HPmax = floor(20 + VGR×5 + STR×2 + DEX×0.5 + LVL×H)\n- SPmax = floor(10 + VGR×3 + STR×1.5 + DEX×0.5 + LVL×H÷2)\n- MPmax = floor(10 + MIND×5 + LVL×H÷2)\n- PoiseMax（架势）= floor(10 + VGR×2 + STR×1 + LVL×H÷4)。'); n += k
s0, k = rep(s0, 140, '（见【数值机制·05｜敌方面板】）\n',
            '（见【数值机制·05｜敌方面板】）\n- 成长骰 H｜照这个人眼下的大位阶取，启源 3、共鸣 5、灵格 8、极境 12、英雄 18、传奇 25。跨进新位阶的那一级，LVL 那一项整个照新的 H 重算，所以突破那一下上限跳一截。\n- 算例｜启源 LVL 10，VGR 10、STR 8、DEX 8，HP 是 20+50+16+4+30＝120，SP 是 10+30+12+4+15＝71。同一个人跨进共鸣到 LVL 21，HP 里 LVL 那一项从 30 变成 105。\n- 这四条对所有人一样，敌人、同行、NPC 都加 LVL 那一项。\n'); n += k
s0, k = rep(s0, 140, '- 升级、长期训练或体质突破提高上限｜可以按新增上限的30%-100%补入当前值，并需要给出来源。',
            '- 升级提高上限｜新增的那一截当场补满，另回 HP、SP、MP 各自上限的两成。位阶突破那一下 HP、SP、MP、架势全满。\n- 长期训练或体质突破提高上限｜可以按新增上限的30%-100%补入当前值，并需要给出来源。'); n += k
# #148 敌方面板的公式跟着带 LVL
s0, k = rep(s0, 148, 'HPmax = 20 + VGR×5 + STR×2 + DEX×0.5）', 'HPmax = 20 + VGR×5 + STR×2 + DEX×0.5 + LVL×成长骰 H）'); n += k
s0, k = rep(s0, 148, '（10 + MIND×5）', '（10 + MIND×5 + LVL×H÷2）'); n += k
s0, k = rep(s0, 148, 'PoiseMax = floor(10 + VGR×2 + STR×1)。', 'PoiseMax = floor(10 + VGR×2 + STR×1 + LVL×H÷4)。'); n += k
# #145 药
s0, k = add_end(s0, 145, '''### 5. 药
- 喝得下几瓶｜内服的药（药水、药剂）一场仗里能喝几瓶照位阶，启源两瓶，每高一个大位阶多一瓶，平时一个钟点里同样多。再喝就喝不下了，硬灌下去吐出一半，带“胀”，药效打对折。
- 同一种药会疲｜同一种药一天里连着喝，第二瓶七成，第三瓶四成，往后不见效，睡一觉回来。
- 见效有快慢｜内服的几拍之内见效，喝的那一拍站着，不能出手也不能格挡。外敷的（药膏、绷带）要停下来敷，打斗当中敷不了，止血当场见效，回血按钟点慢慢回，一刻钟回一成，敷满一个钟点到头。术和奇迹最快，可是耗 MP、要有人放，越阶施放不稳。
- 猛药有后劲｜Rare 以上的药药力猛，喝了以后虚一阵，SP 回得慢，手软，检定少一项有利。渊染、以太病、诅咒这一类靠治疗，不靠药。
- §底座 写着 难度 史诗 的局，喝药也算一回“歇一口气”的回复。'''); n += k
# #114、#115 一句
s0, k = add_end(s0, 114, '【LVL 在哪里起作用】资源上限带 LVL×成长骰（见【数值机制·01】），经验照敌我 LVL 之比给（见【数值机制·03】），检定里 LVL 之比到两倍以上多一项老练。每升一级给资源和历练点，跨小能级给心得，跨位阶给突破的那一套（见「命路位阶伟业总则」）。'); n += k
s0, k = add_end(s0, 115, '【位阶乘区】一点属性在不同位阶的人身上分量不一样，启源 1、共鸣 2、灵格 5、极境 10、英雄 20、传奇 33。面板上的六维是折好的实际分量，属性每涨一次涨 N 点，见【数值机制·04】。'); n += k
# #1396 格式刷新：旧档接上新的成长
s0, k = rep(s0, 1396, '\n\n## 正文\n',
            '\n6. 成长（12-05 新版）｜旧档的位阶那一行没有阅历、历练两格的，末尾补 `｜阅历 0｜历练 0`。HP、SP、MP、架势的上限照【数值机制·01】带 LVL 的公式重算，当前值按原来的比例换算。六维的数照抄，本阶值照这个人眼下的位阶自己折，不改数。心得、突破印记从这一回起往后记，以前的突破不补。正文的刷新说明里加一句上限从多少变成了多少。\n\n## 正文\n'); n += k
# #161 突破给什么
s4, k = add_end(s4, 161, '''【突破的那一刻给什么】数值和伟业都齐了、跨过门槛的那一轮，结算下面这几样。
- 容器换新｜HP、SP、MP、架势全满，低于 100% 的潜力回到 100%。
- 属性折算与跃升｜见【数值机制·04】第4节，本阶值照新的位阶乘区重算，满溢储备照新一阶结算，六维各 +新的 N。
- 蓄势爆发｜临界蓄势里攒着的 EXP 当场一次结算，够升几级升几级。
- 突破印记｜照完成的那一件门槛伟业，世界给一枚这一阶的被动，写一行 `§伟业｜突破印记｜名(稀有度)·位阶｜一句效果`，写法见【成长·突破印记】。
- 突破品质｜寻常、稳、漂亮、极品，跟「位阶突破与寿命提升规律」的加法区是同一个评定，定跃升的倍数和印记的稀有度。
- 原来就有的照旧｜就职、转职、职业能力进阶、单项上限换档、PV 与 DV 的位阶底、寿限。
- 英雄到传奇那一道就是凝名和专长锻铸，不另给突破印记。'''); n += k
print('改了 %d 处' % n)
if '--write' in sys.argv:
    io.open(F0, 'w', encoding='utf-8', newline='').write(s0)
    io.open(F4, 'w', encoding='utf-8', newline='').write(s4)
    print('写回了')
