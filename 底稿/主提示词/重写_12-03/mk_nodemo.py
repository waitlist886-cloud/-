#!/usr/bin/env python3
# 试“示范是不是病根”（12-03，用户：“问题是不是就是在于示范上面”）：现行全本卡拿掉主提示词里的示范，别处一个字不动。
#   python -I -X utf8 底稿/主提示词/重写_12-03/mk_nodemo.py
#   拿掉：07「## 示范」整节（两段样文），06 各种调子后头的「示范：“……”」那几句台词。
#   写 tools/dryrun/runs/对照_12-03/试验卡_无示范.json（runs 不进库），再 bash tools/dryrun/ab_run.sh 无示范 <这张卡>
import io, json, os, re, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_原介绍页_全本.json')
OUT = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '对照_12-03', '试验卡_无示范.json')
NL = chr(10)
c = json.load(io.open(CARD, encoding='utf-8'))
P = c['prompt']
key = [k for k, v in P.items() if isinstance(v, str) and '## 示范' in v]
assert len(key) == 1, key
s = P[key[0]]
i = s.index('## 示范')
j = s.find(NL + '# ', i)
demo = s[i: j if j > 0 else len(s)]
s2 = s[:i].rstrip() + NL + (s[j:] if j > 0 else '')
n = len(re.findall('示范：(?:“[^”]*”)+', s2))
s2 = re.sub('示范：(?:“[^”]*”)+', '', s2)
s2 = s2.replace('（示范只展示语气，不沿用其中的场景。实际书写时，当面开口说话的人物按骨架写成 §话）', '（实际书写时，当面开口说话的人物按骨架写成 §话）')
P[key[0]] = s2
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(c, io.open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('字段', key[0], '｜示范一节', len(demo), '字｜调子示范', n, '句｜主提示词', len(s), '→', len(s2), '｜还剩“示范”', s2.count('示范'), '处')
print(OUT)
