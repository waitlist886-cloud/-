# 苇棚区这一棵，Claude 和 Gemini 各写一份，摆在一起出对照（12-04 深夜，用户：“你俩分别写一份”）。
#   python -I -X utf8 树/合写/compare.py   出 树/合写/对照_苇棚区.md
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = json.load(io.open(os.path.join(HERE, '..', '成稿', 'jy_reed.json'), encoding='utf-8'))


def rd(n):
    s = io.open(os.path.join(HERE, n), encoding='utf-8').read().strip()
    return json.loads(re.sub(r'^```(?:json)?\s*|\s*```$', '', s))


A = rd('jy_reed_claude.json')
B = rd('jy_reed_gemini.json')
AGE = ['六到八岁', '八到十岁', '十到十二岁', '十二到十四岁', '十四到十六岁', '十六到十八岁']
TT = {n['id']: n['t'] for n in TREE['nodes']}
L = ['# 苇棚区一棵树：两份对照', '', '同一棵树、同一批事、同样的机制。**甲**是 Claude 写的，**乙**是 Gemini 写的。每一格只列牌名、牌面那一句、两面牌的选项和那一面，背着的事和旧识写在后头。', '',
     '## 出生地', '', '- 甲：' + A.get('_place_d', ''), '- 乙：' + B.get('_place_d', ''), '']
last = None
stat = {'甲': [], '乙': []}
for n in TREE['nodes']:
    s = n['slot']
    if s != last:
        L += ['## ' + AGE[s], '']
        last = s
    a, b = A.get(n['id'], {}), B.get(n['id'], {})
    frm = '、'.join(TT.get(f, '出生地' if f.startswith('p_') else '养大的人家：' + f[2:]) for f in n['from'])
    L.append('### 接在：%s' % frm)
    for tag, x in (('甲', a), ('乙', b)):
        L.append('- **%s**　【%s】%s' % (tag, x.get('t', ''), x.get('d', '')))
        stat[tag].append(len(x.get('d', '')))
        if x.get('b'):
            L.append('  　　两面：%s ／ %s → 【%s】%s' % (x.get('pick', ''), x['b'].get('pick', ''), x['b'].get('t', ''), x['b'].get('d', '')))
        extra = []
        if x.get('hook') or (x.get('b') or {}).get('hook'):
            extra.append('背着：' + (x.get('hook') or x['b'].get('hook')))
        if x.get('bond'):
            bd = x['bond']
            extra.append('旧识：%s｜我对她：%s｜她对我：%s｜信物：%s' % (bd.get('how', ''), bd.get('me', ''), bd.get('her', ''), bd.get('gift', '')))
        if extra:
            L.append('  　　' + '｜'.join(extra))
    L.append('')
L += ['## 数一数', '']
for tag, v in stat.items():
    v = [x for x in v if x]
    L.append('- %s：牌面那一句平均 %d 字，最长 %d 字' % (tag, sum(v) // max(1, len(v)), max(v or [0])))
io.open(os.path.join(HERE, '对照_苇棚区.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('写了 对照_苇棚区.md', {k: sum(v) // max(1, len(v)) for k, v in stat.items()})
