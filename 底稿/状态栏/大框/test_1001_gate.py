#!/usr/bin/env python3
# 1001 年的门（general_entries.ERA_1001、prompt_stage1.FREE）试一遍：建档页各纪的凭证、各纪回复的底座、几种自由开局的头一句。
# 11-29b：自由开局那一支头一回写的是裸的“迷宫纪1001”，别纪凭证命星说明里的“迷宫纪1001年叫另一个名字”把它叫醒了，
#   前传、山铜纪的头一轮漏进来三条 1001 年的条目。往后给这两支添说法，先跑这一支，末行要是“都对”。
#   python -I -X utf8 底稿/状态栏/大框/test_1001_gate.py
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import gate_1125 as G25          # noqa: E402
import general_entries as GE     # noqa: E402
import prompt_stage1 as PS1      # noqa: E402

era = re.compile(GE.ERA_1001[1:-1])
free = re.compile(PS1.FREE[1:-1])
for name, rx in (('general_entries.ERA_1001', GE.ERA_1001), ('prompt_stage1.FREE', PS1.FREE)):
    s = re.sub(r'\\.', 'x', rx[1:-1])
    s = re.sub(r'\[[^\]]*\]', 'C', s).replace('(?', '(')
    print(name, '量词', len(re.findall(r'\{\d*,?\d*\}|[*+?]', s)), '个（平台一条正则至多 25 个）')
    print('  ', rx)

bad = []
n = {}
for e, name, cred, reply in G25.creds(ROOT):
    is1001 = e not in G25.ERAS
    n[e] = n.get(e, 0) + 1
    if bool(era.search(cred)) != is1001:
        bad.append(('ERA_1001', e, name, '凭证'))
    if not is1001 and free.search(cred):       # FREE 只管自由输入，1001 年的凭证走 ERA_1001 的老凭证那一支和常驻的 CRED
        bad.append(('FREE', e, name, '凭证'))
    if reply:
        if bool(era.search(reply)) != is1001:
            bad.append(('ERA_1001', e, name, '回复'))
        if free.search(reply):
            bad.append(('FREE', e, name, '回复'))
print('凭证', n, '｜对不上的', len(bad), bad[:6])

T = [
    ('迷宫纪快速开局，在黑耀自然科学与工程研究院做委托，顺便面对玛丽贝尔的毒舌吐槽', True),
    ('迷宫纪此刻，我在阿卡迪亚外环棚区醒过来', True),
    ('我想玩迷宫纪1001年，开局在金鸢城的公会大厅', True),
    ('迷宫纪开局，随便给我一个身份', True),
    ('迷宫纪直接开局', True),
    ('纪元：迷宫纪1001年｜开局时段：阿卡迪亚·外环棚区', True),
    ('纪元：迷宫纪1001年｜开局时段：阿卡迪亚·井环', True),
    ('迷宫纪前传快速开局，去探井', False),
    ('迷宫纪前传开局', False),
    ('月银纪快速开局', False),
    ('纪元：迷宫纪2年｜开局时段：寻人', False),
    ('纪元：山铜纪622年｜开局时段：白鸦\n\n命途已确认，请记录我的《奥尔德兰》角色建档：\n某一颗星。　迷宫纪1001年叫另一个名字', False),
    ('§底座｜纪元：迷宫纪318年 · 黄昏 · 某地 · 繁荣的年月·第七次大迷宫潮·一幕 · 防抢话 开 · 档位 长\n她说起迷宫纪1001年的事。', False),
    ('§功能｜入局\n命途已确认。殿里那一位翻开你的前半生。', False),
    ('§底座｜纪元：迷宫纪1001年 · 清晨 · 阿卡迪亚 · 防抢话 开\n正文。', True),
    ('<div class="hud-meta">迷宫纪1001年 霜降月</div>', True),
    ('命途已确认，请记录我的《奥尔德兰》角色建档：\n\n【一·灵魂形态】\n本地之魂', True),
    ('我跟玛丽贝尔说：你在迷宫纪1001年以前是不是当过院长', True),      # 1001 年的局里玩家自己写了年份，当句就醒
    ('走到研究院门口，敲门。' + '她在里头。' * 20 + '迷宫纪1001年的冬天很冷', False),   # 六十个字以后的不认
]
ok = True
for s, want in T:
    got = bool(era.search(s))
    ok &= got == want
    print('  对' if got == want else '  ✗不对', '醒' if got else '不醒', '｜', s[:44].replace('\n', '⏎'))
print('都对' if ok and not bad else '有不对的')
sys.exit(0 if ok and not bad else 1)
