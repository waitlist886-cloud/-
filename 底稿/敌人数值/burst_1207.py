"""12-07 群里那一问的试算：玩家“理论 39 万”打“对面只有八千”是哪几层乘出来的，位阶乘区进没进资源条，几种改法各自几下打倒。
只算不改卡。条文照现行的：#140 资源上限、#143 位阶乘区、#147 装备换算（比例 PV）、#149 伤害公式、#554 职业能力、#116 传奇化；
标准面板（好手、精英）借 npc_bench.py，另配两种玩家：
  传说链｜主修到本阶上限九成，兵器和 Art 比同阶好手高一档，职业每一层 Legend，命星 Special Legend（+40%）、Passive Legend（PV +30%），外力（料理、药、圣歌）+50%。
  独一链｜拉满：主修顶到上限，Unique 重兵器，Art Unique 五阶，职业每一层 Unique，两颗 Unique 命星（各 +100%），外力 +110%，暴击打弱点 ×2.25。

  python -I -X utf8 底稿/敌人数值/burst_1207.py            全部的表（markdown）
  python -I -X utf8 底稿/敌人数值/burst_1207.py --md 路径   另写进文件

改法的开关都在 cfg 里（CUR 是现行）：
  hp    'cur' 现行｜'H3N' 成长骰＝3×位阶乘区｜'H5N' 成长骰＝5×位阶乘区｜'L40' 属性项×（1＋LVL÷40）
  pas   'sum' 职业被动全链相加｜'max' 加出手伤害的被动全链只取最高的一条
  guard 精英带一条守的被动：受到的伤害 ÷（1＋最高那一档的数）
  P、LG 转职复利、传奇化的数；act 'mult' 现行｜'add' 主动每进一阶 +0.5
  floor 位阶差的下限（0＝不设）
"""
import io
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import npc_bench as B   # noqa: E402

LV = B.levels()
PICK = [0, 2, 4, 7, 10, 13, 14, 15, 16, 18]   # 每个大位阶挑一两个小能级
CUR = dict(hp='cur', pas='sum', P=1.5, LG=2.0, act='mult', guard=False, floor=0.3)
NFIRST = [2, 4, 5, 7, 9]    # #554：就职那一层一共几条（专长＋被动＋主动，Unique 另算独有机制）
NLATER = [2, 3, 3, 4, 5]    # 往后每转一回新添几条


def chain(jobs, legend, cfg):
    """jobs: [(稀有度, 阶)]。返回 最强主动、被动合计、最高的一条被动、一共几条能力。"""
    P, LG = cfg['P'], cfg['LG']
    act, pas, top, cnt = 1.0, 0.0, 0.0, 0
    for j, (r, stage) in enumerate(jobs):
        if cfg['act'] == 'mult':
            a = 1 + (B.JOB_ACTIVE[r] - 1) * P ** (stage - 1)
            if legend:
                a = 1 + (a - 1) * LG
        else:
            a = B.JOB_ACTIVE[r] + 0.5 * (stage - 1) + ((B.JOB_ACTIVE[r] - 1) * 0.5 if legend else 0)
        p = B.JOB_PASSIVE[r] * P ** (stage - 1) * (LG if legend else 1)
        npas = B.JOB_NPASSIVE_FIRST[r] if j == 0 else B.JOB_NPASSIVE_LATER[r]
        act, pas, top = max(act, a), pas + p * npas, max(top, p)
        cnt += NFIRST[r] if j == 0 else NLATER[r]
    return act, pas, top, cnt


def resources(st, L, ri, cfg):
    N, H = B.RANKS[ri][1], B.RANKS[ri][3]
    a_hp = 20 + st['VGR'] * 5 + st['STR'] * 2 + st['DEX'] * 0.5
    a_po = 10 + st['VGR'] * 2 + st['STR']
    m = cfg['hp']
    if m == 'cur':
        hp, po = a_hp + L * H, a_po + L * H / 4
    elif m in ('H3N', 'H5N'):
        h = (3 if m == 'H3N' else 5) * N
        hp, po = a_hp + L * h, a_po + L * h / 4
    else:   # 'L40'
        hp, po = a_hp * (1 + L / 40), a_po * (1 + L / 40)
    if ri == 5:
        po *= 2     # #148：传奇位阶架势 ×2
    return math.floor(hp), math.floor(po)


def make(k, who, cfg=CUR):
    """who：好手、精英（照 npc_bench 的标准面板，重甲近战）、传说链、独一链（玩家）。"""
    k_, ri, si, rn, sn, rep = LV[k]
    N, base = B.RANKS[ri][1], B.RANKS[ri][2]
    legend = ri == 5
    p = B.panel(k, '重甲近战', who if who in ('好手', '精英') else '好手')
    if who in ('好手', '精英'):
        st, gear, art, jobs, star = p['st'], p['gear'], p['art'], p['jobs'], p['star']
        act, pas, top, cnt = chain(jobs, legend, cfg)
        # 标准面板：被动相加的时候只算一半用得上（带条件），取最高的时候那一条算全
        pool = 1 + B.SPECIAL_PCT[star] + (pas / 2 if cfg['pas'] == 'sum' else top)
        outer, crit, pvmul = 1.0, 1.0, 1 + B.PASSIVE_PCT[star]
        guard = (1 + top) if (cfg['guard'] and who == '精英') else 1.0
    else:
        if who == '传说链':
            main = round(27 * N)
            gear = min(4, p['gear'] + 1)
            at = min(4, (p['art_t'] or 1) + 1)
            art = B.ART_T[at] + 0.1 * (max(1, p['art_s']) - 1)
            rar, stars, outer, crit, pvmul = 3, 0.40, 1.5, 1.0, 1.30
        else:
            main, gear, art = 30 * N, 4, 2.4
            rar, stars, outer, crit, pvmul = 4, 2.00, 2.1, 2.25, 2.00
        n = max(0, min(4, ri))
        jobs = [(rar, n - j) for j in range(n)]
        act, pas, top, cnt = chain(jobs, legend, cfg)
        if ri == 0:   # 启源没有职业：传说链手里一招 Epic 的 Active，独一链是 Special 的主动
            act = (2.0 if si else 1.0) if who == '传说链' else 4.0
        pool = 1 + stars + (pas if cfg['pas'] == 'sum' else top)
        st = dict(p['st'], STR=main, VGR=round(main * 0.85), DEX=round(main * 0.6))
        guard = 1.0
    hp, poise = resources(st, p['lvl'], ri, cfg)
    pv = round((base + B.ARMOR_BASE[gear] + st['VGR'] * 0.9) * pvmul)
    return dict(k=k, rank=rn, sl=sn, lvl=p['lvl'], N=N, st=st, atk=st['STR'], w=B.WEAPON_T[gear] * 1.4, art=art, act=act,
                pool=pool, pas=pas, cnt=cnt, outer=outer, crit=crit, hp=hp, poise=poise, pv=pv, guard=guard, who=who)


def raw(a, active=True):
    """出手那一侧乘完的数（没算对方的甲、没算位阶差）。"""
    return a['atk'] * a['w'] * a['art'] * (a['act'] if active else 1.0) * a['pool'] * a['outer'] * a['crit']


def land(a, d, active=True, rd=1.0):
    return raw(a, active) * rd * 100 / (100 + d['pv']) / d['guard']


def ttk(a, d, active=True, rd=1.0):
    return d['hp'] / land(a, d, active, rd)


def f(x):
    return '%.0f' % x if x >= 10 else '%.1f' % x if x >= 1 else '%.2f' % x


def n(x):
    return '%.1f万' % (x / 10000) if x >= 10000 else '%d' % round(x)


def t_decomp(out):
    out('## 一、出手那一侧拆开看（一下最强主动，没算对方的甲）\n')
    for who, name in (('好手', '好手（标准面板）'), ('精英', '精英（标准面板）'), ('传说链', '玩家·传说链'), ('独一链', '玩家·独一链（拉满）')):
        out('**%s**\n' % name)
        out('| 小能级 | 属性 | 兵器 | Art | 主动 | 自身池 | 外力·暴击 | 属性以外合计 | 一下出手 | 自己的 HP | 出手÷HP |')
        out('|---|---|---|---|---|---|---|---|---|---|---|')
        for k in PICK:
            p = make(k, who)
            oc = p['outer'] * p['crit']
            out('| %s·%s | %d | ×%.1f | ×%.1f | ×%.2f | ×%.2f | ×%.2f | ×%.0f | %s | %s | %.1f |' % (
                p['rank'], p['sl'], p['atk'], p['w'], p['art'], p['act'], p['pool'], oc,
                p['w'] * p['art'] * p['act'] * p['pool'] * oc, n(raw(p)), n(p['hp']), raw(p) / p['hp']))
        out('')


def t_def(out):
    out('## 二、挨打那一侧（好手，重甲）：位阶乘区进没进资源条\n')
    out('| 小能级 | LVL | 位阶乘区 N | 成长骰 H | HP | 其中属性项 | 其中 LVL×H | PV | 挡掉 | 等效血量（物理） | 同阶好手普攻几下 |')
    out('|---|---|---|---|---|---|---|---|---|---|---|')
    for k in PICK:
        p = make(k, '好手')
        ri = LV[k][1]
        H = B.RANKS[ri][3]
        attr = p['st']['VGR'] * 5 + p['st']['STR'] * 2 + p['st']['DEX'] * 0.5
        out('| %s·%s | %d | %d | %d | %s | %d | %d | %d | %d%% | %s | %s |' % (
            p['rank'], p['sl'], p['lvl'], p['N'], H, n(p['hp']), attr, p['lvl'] * H, p['pv'],
            round(100 * p['pv'] / (100 + p['pv'])), n(p['hp'] * (100 + p['pv']) / 100), f(ttk(p, p, active=False))))
    out('')
    out('### 资源条几种写法下的 HP（好手，重甲）\n')
    out('| 小能级 | 现行 | 成长骰＝3×N | 成长骰＝5×N | 属性项×（1＋LVL÷40） |')
    out('|---|---|---|---|---|')
    for k in PICK:
        vals = [make(k, '好手', dict(CUR, hp=m))['hp'] for m in ('cur', 'H3N', 'H5N', 'L40')]
        p = make(k, '好手')
        out('| %s·%s | %s |' % (p['rank'], p['sl'], ' | '.join(n(v) for v in vals)))
    out('')


def t_poise(out):
    out('## 三、架势和处决在比例 PV 下的样子（好手，重武器，同阶）\n')
    out('| 小能级 | 架势上限 | 普攻一下没过甲的数 | 现行：几下破防 | 架势改吃过甲后的数：几下破防 | 现行处决（×3、无视 PV）占对方 HP | 处决照破防减半的 PV 算 占对方 HP |')
    out('|---|---|---|---|---|---|---|')
    for k in PICK:
        g = make(k, '好手')
        r = raw(g, active=False)
        ld = r * 100 / (100 + g['pv'])
        ex_now = raw(g) * 3
        ex_fix = raw(g) * 3 * 100 / (100 + g['pv'] / 2)
        out('| %s·%s | %s | %s | %s | %s | %d%% | %d%% |' % (g['rank'], g['sl'], n(g['poise']), n(r), f(g['poise'] / r), f(g['poise'] / ld),
                                                    round(100 * ex_now / g['hp']), round(100 * ex_fix / g['hp'])))
    out('')


def t_matrix(out, cfg, title):
    out('### %s\n' % title)
    out('| 小能级 | 精英 HP | 好手↔好手 | 精英↔精英 | 传说链→精英 | 精英→传说链 | 独一链→精英 | 精英→独一链 |')
    out('|---|---|---|---|---|---|---|---|')
    for k in PICK:
        g, e, pl, pu = (make(k, w, cfg) for w in ('好手', '精英', '传说链', '独一链'))
        cells = [ttk(g, g), ttk(e, e), ttk(pl, e), ttk(e, pl), ttk(pu, e), ttk(e, pu)]
        out('| %s·%s | %s | %s |' % (g['rank'], g['sl'], n(e['hp']), ' | '.join(f(c) for c in cells)))
    out('')


def t_cross(out, cfg, title):
    out('### %s\n' % title)
    out('| 玩家 | 对手（精英） | 位阶差 | 传说链一下占对方 HP | 独一链一下占对方 HP |')
    out('|---|---|---|---|---|')
    for pk, ek in ((4, 7), (4, 10), (7, 10), (7, 13), (10, 13), (10, 16), (13, 16)):
        e = make(ek, '精英', cfg)
        rd = 0.8 ** (ek - pk)
        if cfg['floor']:
            rd = max(cfg['floor'], rd)
        row = ['%.0f%%' % (100 * land(make(pk, w, cfg), e, rd=rd) / e['hp']) for w in ('传说链', '独一链')]
        p = make(pk, '传说链', cfg)
        out('| %s·%s | %s·%s | ×%.2f | %s | %s |' % (p['rank'], p['sl'], e['rank'], e['sl'], rd, row[0], row[1]))
    out('')


def t_count(out):
    out('## 六、职业能力一共几条、被动合计多少、最强主动（每一层都评到同一档）\n')
    out('| 位阶 | 好手 | 精英 | 传说链 | 独一链 |')
    out('|---|---|---|---|---|')
    for k, name in ((4, '共鸣'), (7, '灵格'), (10, '极境'), (13, '英雄'), (16, '传奇')):
        cells = []
        for who in ('好手', '精英', '传说链', '独一链'):
            p = make(k, who)
            cells.append('%d 条·+%d%%·×%.1f' % (p['cnt'], p['pas'] * 100, p['act']))
        out('| %s | %s |' % (name, ' | '.join(cells)))
    out('')


def main():
    buf = io.StringIO()

    def out(s=''):
        buf.write(s + '\n')
    t_decomp(out)
    t_def(out)
    t_poise(out)
    out('## 四、几下打倒（一下最强主动，过了比例 PV；小于 1 就是一下打穿）\n')
    t_matrix(out, CUR, '现行')
    t_matrix(out, dict(CUR, hp='H3N', guard=True), '只补守：成长骰＝3×N ＋ 精英一条守的被动（玩家的数不动）')
    t_matrix(out, dict(CUR, hp='H3N', pas='max', guard=True), '补守 ＋ 加出手伤害的职业被动全链只取最高的一条')
    t_matrix(out, dict(CUR, hp='H5N', pas='max', guard=True), '同上，成长骰＝5×N')
    t_matrix(out, dict(CUR, hp='L40', pas='max', guard=True), '同上，资源条写成 属性项×（1＋LVL÷40）')
    t_matrix(out, dict(CUR, hp='H3N', pas='max', guard=True, P=1.25, LG=1.5), '成长骰 3N ＋ 守 ＋ 取最高 ＋ 转职复利 1.25、传奇化 ×1.5')
    out('## 五、越阶：玩家打高一个、两个大位阶的精英\n')
    t_cross(out, CUR, '现行（下限 ×0.3）')
    t_cross(out, dict(CUR, floor=0), '去掉 ×0.3 的下限（差不了多少，两个大位阶本来就是 ×0.26）')
    t_cross(out, dict(CUR, hp='H3N', pas='max', guard=True), '成长骰 3N ＋ 守 ＋ 取最高（下限照旧）')
    t_count(out)
    s = buf.getvalue()
    if '--md' in sys.argv:
        open(sys.argv[sys.argv.index('--md') + 1], 'w', encoding='utf-8').write(s)
    sys.stdout.reconfigure(encoding='utf-8')
    print(s)


if __name__ == '__main__':
    main()
