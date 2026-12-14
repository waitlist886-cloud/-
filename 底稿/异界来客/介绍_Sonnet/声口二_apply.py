#!/usr/bin/env python3
# 声口第二版（12-13 夜，对着萌百原页和本机语料重写）：声口_第二版.md → 定稿.json 的 tag、who、nature、say，和 条目/ 的声口几行、台词样例。可重跑。
#   先跑 收稿.py（出定稿的底子），再跑这一支，再跑 guests.py、yj_mod.py。
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '..', '条目')
P = re.split(r'^=== (.+)\n', open(os.path.join(H, '声口_第二版.md'), encoding='utf-8').read(), flags=re.M)
W = {'甲': ['佐藤和真', '阿库娅', '菜月昴'], '乙': ['桐人', '空', '白'], '丙': ['白厄', '贝尔'], '丁': ['温迪', '鲁迪']}
T = json.load(open(os.path.join(H, '定稿.json'), encoding='utf-8'))
V = {}
for i in range(1, len(P), 2):
    v = {'say': []}
    for l in P[i + 1].strip().split('\n'):
        k, t = l.split(': ', 1)
        v['say'].append(t) if k == '说' else v.__setitem__(k, t)
    V[P[i]] = v; T[P[i]].update({k: v[k] for k in ('tag', 'who', 'nature', 'say')})
json.dump(T, open(os.path.join(H, '定稿.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
for f, names in W.items():
    p = os.path.join(D, f + '.md'); s = open(p, encoding='utf-8').read()
    for n in names:
        a = s.index('\n## 旅途同行：' + n + '\n'); z = re.compile(r'^(===|## )', re.M).search(s, a + 5).start(); b = s[a:z]; v = V[n]
        b, c = re.subn(r'^- (?:句式：|句子)[^\n]*', lambda m: '- 句式：' + v['句式'], b, count=1, flags=re.M); assert c == 1, n
        for k in ('爱说', '破功'):
            b, c = re.subn(r'^- %s：[^\n]*' % k, lambda m: '- %s：%s' % (k, v[k]), b, count=1, flags=re.M); assert c == 1, (n, k)
        m = re.search(r'^(?:- )?台词样例：(.*)$', b, re.M); old = re.findall(r'“[^”]*”', m.group(1))
        keep = [q for q in old if q.strip('“”') not in v['say']][-1:]          # 留原来末一句，多半是要紧的那一句
        if '“' + v['say'][0] + '”' in old: keep = old[len(v['say']):]
        b = b.replace(m.group(0), m.group(0)[:m.start(1) - m.start(0)] + '／'.join(['“%s”' % q for q in v['say']] + keep))
        s = s[:a] + b + s[z:]
    open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('好')
