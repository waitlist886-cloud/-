#!/usr/bin/env python3
# 命星第二版（12-14）：照 星.md、摘要.md 换进 条目/，用户嫌第一版低和弱。跑过了就别再跑（旧句对不上会停）。
#   python -I -X utf8 底稿/异界来客/命星_第二版/apply.py
import os, re
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '..', '条目')
def load(f):
    p = re.split(r'^=== (.+)\n', open(os.path.join(H, f), encoding='utf-8').read(), flags=re.M)
    return {p[i]: p[i + 1].rstrip('\n') for i in range(1, len(p), 2)}
ST, SU = load('星.md'), load('摘要.md')
W = {'甲': ['佐藤和真', '阿库娅', '菜月昴'], '乙': ['桐人', '空', '白'], '丙': ['白厄', '贝尔'], '丁': ['温迪', '鲁迪']}
E = [
 ('甲', '开局无印，命星不超过 Epic。', '开局无印。'),
 ('甲', '- 她爱酒，可酒端在她手里撑不了几口就淡成白水。她练出一套先猛喝一大口的本事，和真说难看。', '- 她爱酒。别人的酒一沾她的手就成白水，她自己想喝的那一杯从来没事。和真说这比净化本身还气人。'),
 ('甲', '- 信众每多一大批，水之神术往上走一阶。祝福、支援、解咒、神圣驱魔、召唤大水一样一样回来，召唤大水回来的头一回，多半先淹了分部。\n- 净化往后不改脾气，酒照样净成白水。', '- 信众每多一大批，水之神术往上走一阶。共鸣记起【解咒】和【结界】，结界里亡灵一步也进不来。灵格记起【神圣召水】(Active | Legend)，凭空一场大洪水，不分敌我，头一回多半先淹了分部。极境记起【神之拳】(Active | Legend)，神力全攒在一只拳头上，亡灵和恶魔挨着就没，打在别的东西上不太疼。英雄那一阶，满城信众替她喊出声，拳头上响起【镇魂曲】(Active | Unique)，一拳送走一整片不肯散的亡灵。\n- 净化往后不改脾气，别人的酒照样净成白水。'),
 ('甲', '她本来就是神，命星照来客的规矩压在 Epic 以下，不写成这边的天认了她。', '她本来就是神，命星照实给，这边的天不认她这一条照旧，她没有神殿，没有神位，信众要一户一户去找。'),
 ('甲', '照「奇迹与复活」，她只算“有神明介入”那一项。', '照「奇迹与复活」，她本人在场，“有神明介入”那一项算满，不必再去求哪座神殿。'),
 ('甲', '回归传不给别人，谁也求不动。代价不减，次数不限。为什么偏偏是他，永不给出。Unique 只有回归这一颗，别的照来客开局不超过 Epic。原作里魔女因子给的权能不进奥尔德兰，', '回归传不给别人，谁也求不动。代价不减，次数不限。为什么偏偏是他，永不给出。奥尔德兰没有魔女因子，雄狮之心和看不见的手是他自己长出来的，灵格、极境才有，'),
]
for f, names in W.items():
    p = os.path.join(D, f + '.md'); s = open(p, encoding='utf-8').read()
    for n in names:
        a = s.index('\n## 命星：' + n + '\n'); z = re.compile(r'^(===|## )', re.M).search(s, a + 5).start(); b = s[a:z]; new = ST[n]
        st = re.compile(r'^三颗星都是|^(?:### )?Special【', re.M).search(b).start()
        if n == '菜月昴': st = re.compile(r'^### Passive【', re.M).search(b).start()
        if n == '阿库娅': en = b.index('### 复活')
        elif n == '温迪': en = b.index('### 神域的手')
        elif n == '菜月昴': en = b.index('裁定锁：没有时间倒流')
        else: en = len(b.rstrip('\n'))
        s = s[:a] + b[:st] + new + ('\n\n' if en < len(b.rstrip('\n')) else '') + b[en:] + s[z:]
        a = s.index('\n## 旅途同行：' + n + '\n'); z = re.compile(r'^(===|## )', re.M).search(s, a + 5).start(); b = s[a:z]
        rx = r'(?:^- (?:Passive|Art)【[^\n]+\n)+' if n == '菜月昴' else r'(?:^- (?:Special|Passive|Art)【[^\n]+\n)+'
        m = re.findall(rx, b, re.M); assert len(m) == 1, (n, len(m))
        s = s[:a] + b.replace(m[0], SU[n] + '\n') + s[z:]
    for g, o, w in E:
        if g == f:
            assert s.count(o) in (1, 2), (o[:40], s.count(o)); s = s.replace(o, w)
    open(p, 'w', encoding='utf-8', newline='\n').write(s); print(f, len(s))
