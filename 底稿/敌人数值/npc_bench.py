"""同位阶标准面板（第一版，12-06）。
照卡里现成的公式（#140 资源上限、#147 装备换算、#149 伤害公式、#554 职业能力表、#116 传奇化、#115 位阶乘区）
给每一个小能级算一套“这个位阶一个像样的人身上该有什么”，再拿它跑几组对打算例。

  python -I -X utf8 底稿/敌人数值/npc_bench.py            印表和算例（markdown）
  python -I -X utf8 底稿/敌人数值/npc_bench.py --md 路径   写进文件

数都照卡里写死的规矩算，凡是卡里没有、这里拍的（本阶值走到哪、哪一档配什么装备）都写在 ASSUME 里。
"""
import math
import sys

sys.stdout.reconfigure(encoding='utf-8')

# ---- 卡里现成的 ----
# (位阶, 位阶乘区 N, PV/DV 位阶底, 成长骰 H, [(小能级, LVL 起, LVL 止)])
RANKS = [
    ('启源', 1, 3, 3, [('初识', 1, 7), ('凝华', 8, 14), ('临界', 15, 20)]),
    ('共鸣', 2, 6, 5, [('寻音', 21, 27), ('织理', 28, 34), ('破障', 35, 40)]),
    ('灵格', 5, 12, 8, [('塑形', 41, 54), ('极诣', 55, 67), ('辉耀', 68, 80)]),
    ('极境', 10, 20, 12, [('绝地', 81, 94), ('峙岳', 95, 107), ('凡巅', 108, 120)]),
    ('英雄', 20, 35, 18, [('破格', 121, 146), ('铸史', 147, 173), ('冠名', 174, 200)]),
    ('传奇', 33, 60, 25, [('撼世', 201, 225), ('天灾', 226, 250), ('圣座', 251, 299), ('凡极', 300, 300)]),
]
TIER = ['Normal', 'Rare', 'Epic', 'Legend', 'Unique']
T1 = ['N', 'R', 'E', 'L', 'U']
WEAPON_T = [1.0, 1.2, 1.5, 2.0, 3.0]          # #147 品阶
ARMOR_BASE = [5, 12, 30, 60, 110]             # #147 甲基数
ART_T = [1.0, 1.2, 1.4, 1.7, 2.0]             # #149 ③，每高一阶 +0.1
JOB_PASSIVE = [0.10, 0.20, 0.35, 0.60, 1.00]  # #554 被动加成
JOB_ACTIVE = [1.3, 1.5, 2.0, 3.0, 4.0]        # #554 主动倍率
JOB_NPASSIVE_FIRST = [1, 1, 2, 2, 3]          # 头一层被动几个
JOB_NPASSIVE_LATER = [1, 1, 1, 1, 2]          # 转职新一层给表里的一半
SPECIAL_PCT = [0, 0.10, 0.15, 0.40, 1.00]     # 命星 Special（Unique 写“巨额”，这里按 +100% 算）
PASSIVE_PCT = [0, 0.10, 0.20, 0.30, 1.00]


def promote(x, stage):
    """转职一回，超出 ×1 的那一截 ×1.5（#554）。stage 从 1 起。"""
    return 1 + (x - 1) * 1.5 ** (stage - 1)


# ---- 这里拍的（ASSUME），方向稿里列出来给用户看 ----
ASSUME = [
    '本阶值（每阶 0 到 30）：启源三个小能级 主修 10/16/22、次修 8/11/14、弱项 5/6/7；共鸣到英雄每阶三个小能级 主修 18/23/28、次修 13/16/19、弱项 8/9/10；传奇四个 主修 18/22/26/30。突破折算以后的起点照升级方向稿（共鸣 15、灵格 12、极境 15……），走到小能级末尾约八九成。',
    '档次：寻常（路人兵、杂兵）本阶 ×0.75、装备低一档、职业低一档；好手（有名有姓的人）照表；精英（各地的头面人物、楼层主的护卫、凡世至强）本阶 ×1.1、装备和职业高一档、命星 Legend；首领另照「敌方面板」那一条加阶段，每阶段 HP、架势全满。',
    '装备档（好手）：启源 N/N/R，共鸣 R，灵格 R/E/E，极境 E，英雄 E/L/L，传奇 L/L/U/U。甲同档。',
    'Art（好手）：启源 无/Rare一阶/Rare二阶，共鸣 Rare二到四阶，灵格 Epic一到三阶，极境 Epic四阶/五阶/Legend一阶，英雄 Legend二到四阶，传奇 Legend五阶、Unique三阶、五阶。',
    '职业（好手）：共鸣就职 Rare，灵格一转 Rare，极境二转 Epic，英雄升华 Epic，凡巅以后英雄升华 Legend；精英每一层高一档。层数和阶照「就职、转职与位阶节点」，传奇化照「传奇凝名与专长锻铸总则」（加成 ×2）。',
    '被动只算一半进伤害池：职业被动多是带条件的（对穿甲、站定、守城……），一场仗里常用得上的约一半。',
    '命星：好手 Special、Passive 各一颗 Epic，精英各一颗 Legend。',
]
STAGE_SL = [[10, 16, 22], [18, 23, 28], [18, 23, 28], [18, 23, 28], [18, 23, 28], [18, 22, 26, 30]]
STAGE_SEC = [[8, 11, 14], [13, 16, 19], [13, 16, 19], [13, 16, 19], [13, 16, 19], [13, 16, 19, 22]]
STAGE_WEAK = [[5, 6, 7], [8, 9, 10], [8, 9, 10], [8, 9, 10], [8, 9, 10], [8, 9, 10, 12]]
GEAR = [[0, 0, 1], [1, 1, 1], [1, 2, 2], [2, 2, 2], [2, 3, 3], [3, 3, 4, 4]]
ART = [[(0, 0), (1, 1), (1, 2)], [(1, 2), (1, 3), (1, 4)], [(2, 1), (2, 2), (2, 3)],
       [(2, 4), (2, 5), (3, 1)], [(3, 2), (3, 3), (3, 4)], [(3, 5), (3, 5), (4, 3), (4, 5)]]
# 每一层职业的稀有度（好手），照就职、一转、二转、英雄升华的先后
JOBS = [1, 1, 2, 2]
ROLES = {
    '重甲近战': dict(main=('STR', 'VGR'), sec=('DEX',), atk='STR', wtype=1.4, armor=0.9, dodge=0.5),
    '轻甲游斗': dict(main=('DEX',), sec=('STR', 'VGR'), atk='DEX', wtype=1.0, armor=0.5, dodge=0.9),
    '射手': dict(main=('DEX',), sec=('VGR', 'MIND'), atk='DEX', wtype=1.0, armor=0.5, dodge=0.9),
    '法师': dict(main=('MANA', 'MIND'), sec=('VGR',), atk='MANA', wtype=1.0, armor=0.3, dodge=1.0, magic=True),
}
SIX = ('STR', 'DEX', 'MANA', 'MIND', 'VGR', 'FTH')


def levels():
    """[(总序号, 位阶序号, 位阶内序号, 位阶名, 小能级, LVL 代表值)]"""
    out = []
    k = 0
    for ri, (rn, N, base, H, sls) in enumerate(RANKS):
        for si, (sn, lo, hi) in enumerate(sls):
            out.append((k, ri, si, rn, sn, (lo + hi) // 2 if lo != hi else lo))
            k += 1
    return out


def panel(k, role='重甲近战', grade='好手', lvl=None):
    k, ri, si, rn, sn, rep = levels()[k]
    rn, N, base, H, sls = RANKS[ri]
    R = ROLES[role]
    gm = {'寻常': 0.75, '好手': 1.0, '精英': 1.1}[grade]
    up = {'寻常': -1, '好手': 0, '精英': 1}[grade]

    def stat(arr):
        return min(30, round(arr[ri][si] * gm)) * N
    st = {}
    for s in SIX:
        st[s] = stat(STAGE_SL) if s in R['main'] else stat(STAGE_SEC) if s in R['sec'] else stat(STAGE_WEAK)
    L = lvl or rep
    gear = max(0, min(4, GEAR[ri][si] + up))
    at, ast = ART[ri][si]
    at = max(0, min(4, at + (up if at else 0))) if at else 0
    art = (ART_T[at] + 0.1 * (ast - 1)) if at else 1.0
    # 职业：共鸣起每进一个大位阶多一层
    nlayer = max(0, min(4, ri))
    jobs = []
    for j in range(nlayer):
        r = JOBS[j]
        if j == 3 and (ri > 4 or (ri == 4 and si == 2)):
            r = 3
        r = max(0, min(4, r + up))
        stage = nlayer - j
        jobs.append((r, stage))
    legend = ri == 5
    best_act, pas = 1.0, 0.0
    for j, (r, stage) in enumerate(jobs):
        a = promote(JOB_ACTIVE[r], stage)
        p = JOB_PASSIVE[r] * 1.5 ** (stage - 1)
        if legend:
            a = 1 + (a - 1) * 2
            p *= 2
        best_act = max(best_act, a)
        npas = JOB_NPASSIVE_FIRST[r] if j == 0 else JOB_NPASSIVE_LATER[r]
        pas += p * npas
    star = 2 if grade != '精英' else 3
    if ri == 0 and si == 0:
        star = 1
    self_pool = 1 + SPECIAL_PCT[star] + pas / 2
    insight = k                    # 一个小能级一枚（初识那一档 0 枚）
    marks = ri if ri <= 4 else 4   # 共鸣、灵格、极境、英雄各一枚
    hp = math.floor(20 + st['VGR'] * 5 + st['STR'] * 2 + st['DEX'] * 0.5 + L * H)
    sp = math.floor(10 + st['VGR'] * 3 + st['STR'] * 1.5 + st['DEX'] * 0.5 + L * H / 2)
    mp = math.floor(10 + st['MIND'] * 5 + L * H / 2)
    poise = math.floor(10 + st['VGR'] * 2 + st['STR'] + L * H / 4)
    pv = round((base + ARMOR_BASE[gear] + st['VGR'] * R['armor']) * (1 + PASSIVE_PCT[star]))
    dv = round(base + st['DEX'] * R['dodge'])
    hit = base + (st['MIND'] if R.get('magic') else st['DEX'])   # 12-07 定了：施术的命中认 MIND（#149 ⑦），别的照旧认 DEX
    return dict(k=k, rank=rn, sl=sn, lvl=L, N=N, st=st, gear=gear, art=art, art_t=at, art_s=ast,
                jobs=jobs, act=best_act, pool=self_pool, star=star, insight=insight, marks=marks,
                hp=hp, sp=sp, mp=mp, poise=poise, pv=pv, dv=dv, hit=hit, base=base,
                atk=st[R['atk']], wtype=R['wtype'], magic=R.get('magic', False), role=role, grade=grade)


def rank_diff(a, d):
    x = a['k'] - d['k']
    m = 1.2 ** x if x >= 0 else 0.8 ** (-x)
    return max(0.3, min(3.0, m))


def hit_of(a, d, aoe=False):
    """#149 ⑦：命中 ≥ DV 打实；DV 高出三成以内擦中 ×0.5；高出三成以上闪开，范围攻击余波 ×0.3。法术的命中 12-07 定成位阶底＋MIND（make 里照路数算好了），躲的那一边照旧是 DV。"""
    if a['hit'] >= d['dv']:
        return 1.0, '打实'
    if d['dv'] <= a['hit'] * 1.3:
        return 0.5, '擦中'
    return (0.3, '闪开，余波') if aoe else (0.0, '闪开')


def hit_dmg(a, d, active=True, outer=1.0, crit=1.0, aoe=False):
    w = WEAPON_T[a['gear']] * a['wtype']
    raw = a['atk'] * w * a['art'] * (a['act'] if active else 1.0) * a['pool'] * outer * crit * rank_diff(a, d)
    h, why = hit_of(a, d, aoe)
    raw *= h
    dmg = raw if a['magic'] else max(0, raw - d['pv'])
    return round(raw), round(dmg), why


def fmt_jobs(p):
    return '、'.join('%s·%s' % (T1[r], 'Ⅰ Ⅱ Ⅲ Ⅳ'.split()[s - 1]) for r, s in p['jobs']) or '未就职'


def table(grade='好手'):
    rows = ['| 小能级 | LVL | 主修／次修／弱项 | 兵器·甲 | Art | 职业各层 | 最强主动 | 自身乘区 | 心得·印记 | HP（近战／射手／法师） | PV 重甲／轻甲 | DV 轻甲 | 命中 |',
            '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for k, ri, si, rn, sn, rep in levels():
        m = panel(k, '重甲近战', grade)
        a = panel(k, '射手', grade)
        g = panel(k, '法师', grade)
        st = m['st']
        main, sec, weak = st['STR'], st['DEX'], st['MANA']
        art = '无' if not m['art_t'] else '%s·%d阶 ×%.1f' % (T1[m['art_t']], m['art_s'], m['art'])
        rows.append('| %s·%s | %d | %d／%d／%d | %s | %s | %s | ×%.2f | ×%.2f | %d·%d | %d／%d／%d | %d／%d | %d | %d |' % (
            rn, sn, rep, main, sec, weak, T1[m['gear']], art, fmt_jobs(m), m['act'], m['pool'],
            m['insight'], m['marks'], m['hp'], a['hp'], g['hp'], m['pv'], a['pv'], a['dv'], a['hit']))
    return '\n'.join(rows)


# ---- 算例 ----
def player(k, build):
    """玩家：build=中等 / 拉满。拉满照卡里能凑到的最高：Unique 重兵器、Unique 五阶 Art、Special 主动 ×4、命星 Legend 加 Unique 职业被动、料理药圣歌外力 +110%、暴击打弱点。"""
    p = panel(k, '重甲近战', '好手')
    if build == '拉满':
        N = p['N']
        p['st'] = dict(p['st'], STR=30 * N, VGR=25 * N, DEX=18 * N)
        p['atk'] = 30 * N
        p['gear'] = 4
        p['art'] = 2.4
        p['act'] = 4.0
        p['pool'] = 1 + 0.40 + 0.30 + 1.00
        p['outer'] = 2.1
        p['crit'] = 1.5 * 1.5
        p['hit'] = p['base'] + p['st']['DEX']
    else:
        p['outer'] = 1.2
        p['crit'] = 1.0
    return p


def kesper():
    """凯斯珀 1001 年开春：英雄·冠名 LVL 199，射手，精英档，照他条目里写的：镜湖弩 Legend（品阶没写，照 Art 定 L），
    镜湖千星弩术 Legend 五阶 ×2.1，职业 Rare·Ⅳ ←Epic·Ⅲ ←Legend·Ⅱ ←Unique·Ⅰ，主动【琥珀长痕】×6，
    命星 Special Legend（出手 +40%）、Passive Epic（VGR +20%），专长和传奇专长这时都还没有。"""
    p = panel(14, '射手', '精英', lvl=199)
    p['gear'] = 3
    p['art'] = 2.1
    p['jobs'] = [(1, 4), (2, 3), (3, 2), (4, 1)]
    p['act'] = 6.0
    pas = JOB_PASSIVE[1] * 1.5 ** 3 + JOB_PASSIVE[2] * 1.5 ** 2 + JOB_PASSIVE[3] * 1.5 + JOB_PASSIVE[4] * 2
    p['pool'] = 1 + 0.40 + pas / 2
    p['outer'] = 1.0
    p['crit'] = 1.0
    return p


def guess_kesper():
    """模型临场拍的“看着像英雄”的凯斯珀（假设，没有原文）：HP 2000、PV 80、DV 150。"""
    p = dict(kesper())
    p.update(hp=2000, pv=80, dv=150)
    return p


def duel(a, d, label, active=True, aoe=False):
    raw, dmg, why = hit_dmg(a, d, active=active, outer=a.get('outer', 1.0), crit=a.get('crit', 1.0), aoe=aoe)
    n = math.ceil(d['hp'] / dmg) if dmg > 0 else None
    return '| %s | %s | %d | %d | %s | %s |' % (label, why, raw, dmg, d['hp'], ('%d 下' % n) if n else '打不动')


def examples():
    out = ['| 谁打谁 | 命中 | 出手 | 落到 HP | 对方 HP | 几下打倒 |', '|---|---|---|---|---|---|']
    K = kesper()
    G = guess_kesper()
    for b in ('中等', '拉满'):
        P = player(4, b)
        out.append(duel(P, K, 'LVL30 玩家（%s）→ 照表配满的凯斯珀' % b))
        out.append(duel(P, G, 'LVL30 玩家（%s）→ 模型拍的凯斯珀（假设）' % b))
    P = player(4, '中等')
    out.append(duel(K, P, '凯斯珀普攻 → LVL30 玩家', active=False))
    # 同阶
    for b in ('中等', '拉满'):
        P = player(4, b)
        for g in ('好手', '精英'):
            N = panel(4, '重甲近战', g)
            N['outer'] = 1.0
            N['crit'] = 1.0
            out.append(duel(P, N, 'LVL30 玩家（%s）→ 同阶%s（重甲）' % (b, g)))
    N = panel(4, '重甲近战', '好手')
    N['outer'] = 1.0
    N['crit'] = 1.0
    out.append(duel(N, player(4, '中等'), '同阶好手（重甲）→ LVL30 玩家（中等）'))
    # 越一个大位阶
    for b in ('中等', '拉满'):
        P = player(4, b)
        N = panel(6, '重甲近战', '好手')
        out.append(duel(P, N, 'LVL30 玩家（%s）→ 灵格·塑形好手（LVL47）' % b))
    # 英雄打传奇
    L = panel(15, '重甲近战', '精英', lvl=210)
    L['outer'] = 1.0
    L['crit'] = 1.0
    out.append(duel(K, L, '凯斯珀（英雄 199）→ 撼世精英（LVL210，重甲）'))
    out.append(duel(L, K, '撼世精英 → 凯斯珀', active=True))
    return '\n'.join(out)


def kesper_curve():
    """凯斯珀从共鸣到英雄的成长曲线（样子）：年份、LVL、小能级、职业，数照表的精英档、射手。"""
    nodes = [(955, 1, '觉醒，十六岁'), (957, 21, '头一回下井，就职解围者(Rare)'), (960, 41, '一转，连珠弓手(Epic)'),
             (963, 81, '二转，截羽者(Legend)'), (966, 121, '截住三十一支骨箭，英雄升华，守夜弩将(Unique)'),
             (969, 160, '蜂蜜井那一夜名字凝住'), (985, 199, '走到 199，停住'), (1001, 201, '兆一起潮那一夜踏进传奇，撼世')]
    rows = ['| 年 | LVL | 小能级 | 那一年的事 | DEX／VGR／MIND | HP | DV | 命中 |', '|---|---|---|---|---|---|---|---|']
    for y, L, ev in nodes:
        k = next(x[0] for x in levels() if any(lo <= L <= hi for (_, lo, hi) in [RANKS[x[1]][4][x[2]]]))
        p = panel(k, '射手', '精英', lvl=L)
        rows.append('| %d | %d | %s·%s | %s | %d／%d／%d | %d | %d | %d |' % (
            y, L, p['rank'], p['sl'], ev, p['st']['DEX'], p['st']['VGR'], p['st']['MIND'], p['hp'], p['dv'], p['hit']))
    return '\n'.join(rows)


def same_rank():
    """同阶好手对打：重甲打重甲、法师打重甲，普攻和最强主动各几下打倒。"""
    rows = ['| 小能级 | 重甲 HP | 重甲普攻 | 几下 | 重甲最强主动 | 几下 | 法师最强主动 | 几下 |', '|---|---|---|---|---|---|---|---|']
    for k, ri, si, rn, sn, rep in levels():
        a = panel(k, '重甲近战', '好手')
        g = panel(k, '法师', '好手')
        d = panel(k, '重甲近战', '好手')
        cells = []
        for att, act in ((a, False), (a, True), (g, True)):
            raw, dmg, why = hit_dmg(att, d, active=act)
            n = math.ceil(d['hp'] / dmg) if dmg > 0 else None
            cells += [str(dmg), str(n) if n else '—']
        rows.append('| %s·%s | %d | %s |' % (rn, sn, d['hp'], ' | '.join(cells)))
    return '\n'.join(rows)


def main():
    md = ['## 标准面板·好手（第一版，脚本算的）', '', table('好手'), '', '## 标准面板·精英', '', table('精英'), '',
          '## 凯斯珀的成长曲线（精英、射手）', '', kesper_curve(), '', '## 算例', '', examples(), '',
          '## 同阶好手对打，几下打倒', '', same_rank(), '',
          '## 这一版拍的数（ASSUME）', ''] + ['- ' + a for a in ASSUME]
    s = '\n'.join(md) + '\n'
    if '--md' in sys.argv:
        open(sys.argv[sys.argv.index('--md') + 1], 'w', encoding='utf-8').write(s)
    print(s)


if __name__ == '__main__':
    main()
