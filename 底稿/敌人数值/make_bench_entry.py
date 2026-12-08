"""出「敌我同一套与同位阶面板」那一条进卡的表（12-08，数值方向稿第三版进卡）。
借 rebalance2_1207.py 的第三版参数算：条乘位阶容器和职业底子，守照路数分，兵器和甲照承载律折，消耗照位阶档数。

  python -I -X utf8 底稿/敌人数值/make_bench_entry.py            印三张表和凯斯珀那一行
  python -I -X utf8 底稿/敌人数值/make_bench_entry.py --write    照同目录 敌我同一套_模板.md 重写 通用条目/敌我同一套.md

跟试算表不一样的一处：正式的表把传奇以下精英的技艺压在 Legend（Unique 同一时刻只在一个人身上），
传奇的精英照 U·2 阶到 U·5 阶排。试算表（方向稿里的数）没改，差在百分之五以内。
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import rebalance2_1207 as R   # noqa: E402

B = R.B
V = R.V2
NL = chr(10)
STAGE = 'Ⅰ Ⅱ Ⅲ Ⅳ'.split()
_panel = B.panel


# 精英、首领的技艺（稀有度序号, 阶），照位阶和小能级排成只升不降的；传奇以下不给 Unique
ART_ELITE = [None, [(2, 2), (2, 3), (2, 4)], [(3, 1), (3, 2), (3, 3)], [(3, 4), (3, 5), (3, 5)],
             [(3, 5), (3, 5), (3, 5)], [(4, 2), (4, 3), (4, 4), (4, 5)]]
ART_BOSS = [None, [(2, 3), (2, 4), (2, 5)], [(3, 1), (3, 2), (3, 3)], [(3, 3), (3, 4), (3, 5)],
            [(3, 5), (3, 5), (3, 5)], [(4, 2), (4, 3), (4, 4), (4, 5)]]


def panel(k, role='重甲近战', grade='好手', lvl=None):
    p = _panel(k, role, grade, lvl)
    if grade == '精英':
        _, ri, si, _, _, _ = B.levels()[k]
        if ART_ELITE[ri]:
            at, ast = ART_ELITE[ri][si]
            p['art_t'], p['art_s'] = at, ast
            p['art'] = B.ART_T[at] + 0.1 * (ast - 1)
    return p


B.panel = panel


def boss(k):
    m = R.make(k, '首领', V)
    at, ast = ART_BOSS[m['ri']][m['si']]
    m['at'], m['ast'] = at, ast
    m['art'] = B.ART_T[at] + 0.1 * (ast - 1)
    return m


def row(m, boss=False):
    Kn = V['K'](m['N'])
    art = '无' if not m['at'] else '%s·%d阶' % (B.T1[m['at']], m['ast'])
    jobs = '、'.join('%s·%s' % (B.T1[r], STAGE[s - 1]) for r, s in m['jobs']) or '未就职'
    res = '%d' % m['pool']
    cost = '%d' % m['full'] if m['full'] else '无'
    cells = [R.nm(m), '%d' % m['lvl']]
    cells += ['%d／%d／%d' % (m['st']['STR'], m['st']['DEX'], m['st']['MIND']), B.T1[m['gear']], art, jobs,
              '%d' % m['hp'], '%d' % m['poise'], '%d（%s）' % (m['pv'], R.pct(m['pv'] / (Kn + m['pv']))),
              '÷%.2f' % (1 + m['dfn']), '%d' % m['dv'], '%d' % m['hit'],
              '%d／%d' % (round(R.raw(m, active=False)), round(R.raw(m))), res, cost]
    return '| ' + ' | '.join(cells) + ' |'


HEAD = '| 小能级 | LVL | 主修／次修／弱项 | 兵器·甲 | Art | 职业各层 | HP | 架势 | PV（同阶挡几成） | 守 | DV | 命中 | 普攻／最强主动 | 体力 | 用足一招 |'
HEAD_B = '| 小能级 | LVL | 主修／次修／弱项 | 兵器·甲 | Art | 职业各层 | 每阶段 HP | 架势 | PV（同阶挡几成） | 守 | DV | 命中 | 普攻／最强主动 | 体力 | 用足一招 |'


def table(who):
    isboss = who == '首领'
    head = HEAD_B if isboss else HEAD
    lines = [head, '|' + '---|' * (head.count('|') - 1)]
    for k in range(3 if isboss else 0, 19):
        lines.append(row(boss(k) if isboss else R.make(k, who, V), isboss))
    return NL.join(lines)


def kesper():
    """凯斯珀 1001 年开春（英雄·冠名 LVL 199，射手，精英档，条目里写的职业和兵器）照第三版重算。"""
    p = B.kesper()
    ri, si = 4, 2
    st = p['st']
    best = 1.0
    psum = 0.0
    for j, (r, stage) in enumerate(p['jobs']):
        a = 1 + (B.JOB_ACTIVE[r] - 1) * 1.5 ** (stage - 1)
        best = max(best, a)
        npas = B.JOB_NPASSIVE_FIRST[r] if j == 0 else B.JOB_NPASSIVE_LATER[r]
        psum += B.JOB_PASSIVE[r] * 1.5 ** (stage - 1) * npas
    C = R.cval(V, ri, si) * best
    guard = psum * (1 - R.ROLE_FO['射手'])
    base = B.RANKS[ri][2]
    ab = R.abase(p['gear'], ri, si, V)
    w = R.wmod(p['gear'], ri, si, V)
    hp, poise = int(p['hp'] * C), int(p['poise'] * C)
    pv = round(base + ab + st['VGR'] * 0.5)
    mdef = round(base + st['MIND'] + ab)
    return ('STR %d DEX %d MANA %d MIND %d VGR %d FTH %d｜HP %d SP %d MP %d 架势 %d｜PV %d 术防 %d DV %d 命中 %d｜守 ÷%.1f｜'
            'ATK %d（镜湖弩 Legend·标准，在英雄手里 ×%.1f）｜容器 ×%g（英雄 3 × 职业底子 %g）' % (
                st['STR'], st['DEX'], st['MANA'], st['MIND'], st['VGR'], st['FTH'], hp, p['sp'], p['mp'], poise,
                pv, mdef, p['dv'], p['hit'], 1 + guard, round(st['DEX'] * w), w, C, best))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t = {'@好手表@': table('好手'), '@精英表@': table('精英'), '@首领表@': table('首领')}
    if '--write' in sys.argv:
        src = io.open(os.path.join(HERE, '敌我同一套_模板.md'), encoding='utf-8').read()
        for k, v in t.items():
            assert src.count(k) == 1, k
            src = src.replace(k, v)
        dst = os.path.join(ROOT, '通用条目', '敌我同一套.md')
        io.open(dst, 'w', encoding='utf-8', newline=NL).write(src)
        print('写了', dst, len(src), '字')
        return
    for k, v in t.items():
        print(k)
        print(v)
        print()
    print('凯斯珀｜' + kesper())


if __name__ == '__main__':
    main()
