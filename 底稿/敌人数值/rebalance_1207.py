"""矛与盾对表（12-07 数值全面调整的试算）。旧规矩、新规矩放在一支脚本里对着算，方向稿里的表都从这里出。
只算不改卡。旧规矩照现行条文（#140、#143、#147、#148、#149、#554、#116）；新规矩的参数全在 NEW 里，改参数重跑就行。

  python -I -X utf8 底稿/敌人数值/rebalance_1207.py              全部的表（markdown）
  python -I -X utf8 底稿/敌人数值/rebalance_1207.py --md 路径     另写进文件
  python -I -X utf8 底稿/敌人数值/rebalance_1207.py --only 3,4    只印第几节
  python -I -X utf8 底稿/敌人数值/rebalance_1207.py --full       第三节印全十九个小能级

标准面板的拍法（本阶值走到哪、哪一档配什么兵器、Art、职业）照 npc_bench.py，那一支里叫 ASSUME。
跟 npc_bench、burst_1207 不一样的一处：这里把 Art 自带的主动也算上了（#149 ④：没写倍率的按稀有度），所以好手在启源就有 ×1.5 的一招。
"""
import io
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import npc_bench as B   # noqa: E402

LV = B.levels()
PICK = [0, 2, 4, 7, 10, 13, 14, 15, 16, 17, 18]
ACT_T = [1.3, 1.5, 2.0, 3.0, 4.0]       # Active 没写倍率的按稀有度（#149 ④），N 是职业的 ×1.3
TIER_GRADE = [0, 1, 1, 2, 2, 3]         # 各位阶对着的品阶（#583：N 启源、R 共鸣灵格、E 极境英雄、L 传奇）
B.ROLES.setdefault('祷者', dict(main=('FTH', 'MIND'), sec=('VGR',), atk='FTH', wtype=1.0, armor=0.7, dodge=0.7, magic=True))

OLD = dict(name='现行', C=[1, 1, 1, 1, 1, 1], K=lambda N: 100, stage_a=None, stage_p=1.5, leg_a=None, leg_p=2.0,
           pas='sum', self_dr=None, outer_cap=None, timing_cap=None, wcap=False, poise_leg=2.0,
           guard_form='none', rd=True, wtype=None, cost_n=False)
NEW = dict(name='新规矩',
           C=[1, 1.5, 2.5, 4, 6, (15, 22, 30, 40)],   # 容器：HP、架势上限整条乘它；传奇四个小能级各一个
           K=lambda N: max(100, 50 * N),          # 甲线：受到的伤害 × K ÷（K＋PV）。启源、共鸣 100，往上 50×出手方的位阶乘区
           stage_a=1.2, stage_p=1.2,              # 转职进一阶：主动倍率、被动的数各 ×1.2（整个数乘，不是只乘超出的那一截）
           leg_a=1.5, leg_p=1.5,                  # 传奇化：各 ×1.5
           pas='max',                             # 加出手伤害的职业被动，全链只取最高的一条
           self_dr=(1.0, 0.5, 2.0),               # 自身池：100% 以内照算，超出的折半，封顶 +200%
           outer_cap=0.5,                         # 外力池封顶 +50%
           timing_cap=2.0,                        # 时机格（暴击、弱点、背后、蓄力）取最高一样，每多一样 +0.25，封顶 ×2
           wcap=True,                             # 兵器、甲的品阶修正承载：至多用到自己位阶对着的品阶再高一档
           poise_leg=1.0, guard_form='div',       # 传奇位阶架势 ×2 拿掉（容器已经够厚）；守的被动写成 受到的伤害 ÷（1＋n%）
           rd=False,                              # 位阶差那一格（每个小能级 ×1.2／×0.8）拿掉，位阶压制落在条、甲线和命中上
           wtype=None,                            # 兵器类型的系数不动；可选项见 NEW_W
           cost_n=True)                           # 能力上印的消耗照使用者的位阶乘区放大
NEW_W = dict(NEW, name='新规矩＋兵器类型收窄', wtype={0.5: 0.6, 0.8: 0.9, 1.0: 1.0, 1.4: 1.2, 2.0: 1.4})


def cval(R, ri, si):
    c = R['C'][ri]
    return c[si] if isinstance(c, tuple) else c


def chain_vals(jobs, legend, R):
    """jobs: [(稀有度, 阶)] → 每一层 (主动倍率, 被动的数, 这一层几条被动)。"""
    out = []
    for j, (r, stage) in enumerate(jobs):
        if R['stage_a'] is None:      # 现行：超出 ×1 的那一截每阶 ×1.5，传奇化那一截再 ×2
            a = 1 + (B.JOB_ACTIVE[r] - 1) * 1.5 ** (stage - 1)
            if legend:
                a = 1 + (a - 1) * 2
        else:
            a = B.JOB_ACTIVE[r] * R['stage_a'] ** (stage - 1) * (R['leg_a'] if legend else 1)
        p = B.JOB_PASSIVE[r] * R['stage_p'] ** (stage - 1) * (R['leg_p'] if legend else 1)
        npas = B.JOB_NPASSIVE_FIRST[r] if j == 0 else B.JOB_NPASSIVE_LATER[r]
        out.append((a, p, npas))
    return out


def dr(x, spec):
    if spec is None:
        return x
    knee, rate, cap = spec
    y = x if x <= knee else knee + (x - knee) * rate
    return min(y, cap)


def wgrade(g, ri, R):
    return min(g, TIER_GRADE[ri] + 1) if R['wcap'] else g


# 玩家和首领的几种配法。stat：主修占本阶上限几成；wg、ag：兵器、Art 比同阶好手高几档（'cap'＝顶到头）；job：每一层的稀有度；
# star：命星加在出手上的合计；pvp：命星加在 PV 上的；outer：外力池；guard：有没有一条职业被动拿去守
BUILDS = {
    '寻常玩家': dict(stat=0.80, wg=0, ag=0, job=2, star=0.15, pvp=0.20, outer=0.20, guard=False),
    '传说链': dict(stat=0.90, wg=1, ag=1, job=3, star=0.40, pvp=0.30, outer=0.50, guard=False),
    '独一链': dict(stat=1.00, wg='cap', ag='cap', job=4, star=2.00, pvp=1.00, outer=1.10, guard=False),
    '首领': dict(stat=1.00, wg=1, ag=1, job=3, star=0.40, pvp=0.30, outer=0.0, guard=True),
}
PHASES = [2, 2, 3, 3, 3, 4]     # 首领分几个阶段（新规矩的拍法：启源、共鸣两个，灵格到英雄三个，传奇四个）


def make(k, who, R, role='重甲近战', guard=None):
    k_, ri, si, rn, sn, rep = LV[k]
    N, base, H = B.RANKS[ri][1], B.RANKS[ri][2], B.RANKS[ri][3]
    legend = ri == 5
    Rr = B.ROLES[role]
    if who in ('寻常', '好手', '精英'):
        p = B.panel(k, role, who)
        st, gear, jobs, star = dict(p['st']), p['gear'], p['jobs'], p['star']
        at, ast = p['art_t'], p['art_s']
        star_dmg, star_pv, outer = B.SPECIAL_PCT[star], B.PASSIVE_PCT[star], 0.0
        gfrac = {'寻常': 0.0, '好手': 0.5 if len(jobs) >= 2 else 0.0, '精英': 1.0 if jobs else 0.0}[who]
        half = True          # 标准面板：被动相加的时候只算一半用得上
        L = p['lvl']
    else:
        b = BUILDS[who]
        p = B.panel(k, role, '好手')
        L = p['lvl']
        mainv = round(30 * b['stat']) * N
        st = {s: (mainv if s in Rr['main'] else round(mainv * 0.75) if s in Rr['sec'] else round(mainv * 0.4)) for s in B.SIX}
        if role == '重甲近战':
            st['VGR'] = round(mainv * 0.85)
        gear = 4 if b['wg'] == 'cap' else min(4, p['gear'] + b['wg'])
        if b['ag'] == 'cap':
            at, ast = 4, 5
        else:
            at, ast = min(4, (p['art_t'] or 1) + b['ag']), max(1, p['art_s'])
        nlay = max(0, min(4, ri))
        jobs = [(b['job'], nlay - j) for j in range(nlay)]
        star_dmg, star_pv, outer = b['star'], b['pvp'], b['outer']
        gfrac = 1.0 if (b['guard'] if guard is None else guard) else 0.0
        half = False
    wg = wgrade(gear, ri, R)
    art = (B.ART_T[at] + 0.1 * (ast - 1)) if at else 1.0
    cv = chain_vals(jobs, legend, R)
    job_act = max([a for a, _, _ in cv], default=1.0)
    art_act = ACT_T[at] if at else 1.0
    if who == '独一链' and ri == 0:
        art_act = 4.0         # Special 的主动
    act = max(job_act, art_act)
    top = max([pp for _, pp, _ in cv], default=0.0)
    psum = sum(pp * nn for _, pp, nn in cv)
    if R['pas'] == 'sum':
        job_pct = psum / 2 if half else psum
    else:
        job_pct = top
    self_pct = dr(star_dmg + job_pct, R['self_dr'])
    out_pct = outer if R['outer_cap'] is None else min(outer, R['outer_cap'])
    # 守的那一条。现行条文写成 −n%，照转职进阶会过 100%，对照表里现行按没有守算
    guard_mul = (1 + top * gfrac) if R['guard_form'] == 'div' else 1.0
    C = cval(R, ri, si)
    hp = math.floor((20 + st['VGR'] * 5 + st['STR'] * 2 + st['DEX'] * 0.5 + L * H) * C)
    poise = math.floor((10 + st['VGR'] * 2 + st['STR'] + L * H / 4) * C * (R['poise_leg'] if legend else 1))
    sp = math.floor(10 + st['VGR'] * 3 + st['STR'] * 1.5 + st['DEX'] * 0.5 + L * H / 2)
    mp = math.floor(10 + st['MIND'] * 5 + L * H / 2)
    ab = B.ARMOR_BASE[wg]
    pv = round((base + ab + st['VGR'] * Rr['armor']) * (1 + star_pv))
    mdef = round(base + st['MIND'] + ab)
    dv = round(base + st['DEX'] * Rr['dodge'])
    magic = Rr.get('magic', False)
    hit = base + (st['MIND'] if magic else st['DEX'])
    wt = Rr['wtype'] if not R.get('wtype') else R['wtype'][Rr['wtype']]
    return dict(k=k, ri=ri, si=si, rank=rn, sl=sn, lvl=L, N=N, C=C, st=st, who=who, role=role, magic=magic,
                atk=st[Rr['atk']], w=B.WEAPON_T[wg] * wt, wg=wg, art=art, at=at, ast=ast, act=act, job_act=job_act,
                self_pct=self_pct, out_pct=out_pct, hp=hp, poise=poise, sp=sp, mp=mp, pv=pv, mdef=mdef, dv=dv, hit=hit,
                guard=guard_mul, jobs=jobs, cv=cv, top=top, psum=psum, R=R)


def raw(a, active=True, timing=1.0, outer=True):
    """出手那一侧乘完的数。timing：时机那一格（现行没有上限，新规矩封顶）。"""
    R = a['R']
    t = timing if R['timing_cap'] is None else min(timing, max(R['timing_cap'], 3.0 if timing == 3.0 else 0))
    return (a['atk'] * a['w'] * a['art'] * (a['act'] if active else 1.0) * (1 + a['self_pct'])
            * ((1 + a['out_pct']) if outer else 1.0) * t)


def rank_diff(a, d):
    if not a['R']['rd']:
        return 1.0
    x = a['k'] - d['k']
    m = 1.2 ** x if x >= 0 else 0.8 ** (-x)
    return max(0.3, min(3.0, m))


def passthru(a, d, pvmul=1.0):
    K = a['R']['K'](a['N'])
    df = (d['mdef'] if a['magic'] else d['pv']) * pvmul
    return K / (K + df)


def land(a, d, pvmul=1.0, **kw):
    return raw(a, **kw) * rank_diff(a, d) * passthru(a, d, pvmul) / d['guard']


def ttk(a, d, **kw):
    return d['hp'] / land(a, d, **kw)


def f(x):
    return '%.0f' % x if x >= 10 else '%.1f' % x if x >= 1 else '%.2f' % x


def n(x):
    return '%.1f万' % (x / 10000) if x >= 10000 else '%d' % round(x)


def pct(x):
    return '%d%%' % round(100 * x)


# ---------- 各节 ----------
def s1_bars(out):
    out('## 一、资源条和甲：新旧对照（好手）\n')
    out('| 小能级 | LVL | 容器 | HP 重甲（旧→新） | HP 法师（旧→新） | 架势 重甲（旧→新） | PV 重甲 | 重甲同阶来打挡几成（旧→新） | 轻甲（新） | 术防挡几成 重甲／法师（新） |')
    out('|---|---|---|---|---|---|---|---|---|---|')
    for k in PICK:
        o, x = make(k, '好手', OLD), make(k, '好手', NEW)
        om, xm = make(k, '好手', OLD, '法师'), make(k, '好手', NEW, '法师')
        xl = make(k, '好手', NEW, '轻甲游斗')
        Kn = NEW['K'](x['N'])
        out('| %s·%s | %d | ×%g | %s → %s | %s → %s | %s → %s | %d | %s → %s | %s | %s／%s |' % (
            x['rank'], x['sl'], x['lvl'], x['C'], n(o['hp']), n(x['hp']), n(om['hp']), n(xm['hp']), n(o['poise']), n(x['poise']),
            x['pv'], pct(o['pv'] / (100 + o['pv'])), pct(x['pv'] / (Kn + x['pv'])), pct(xl['pv'] / (Kn + xl['pv'])),
            pct(x['mdef'] / (Kn + x['mdef'])), pct(xm['mdef'] / (Kn + xm['mdef']))))
    out('')


def s2_offense(out):
    out('## 二、出手那一侧：四格（新旧对照，一下最强主动，不带时机）\n')
    for who in ('好手', '精英', '寻常玩家', '传说链', '独一链'):
        out('**%s**\n' % who)
        out('| 小能级 | 面板攻击（旧→新） | 招式＝Art×主动（旧→新） | 增幅＝自身×外力（旧→新） | 一下出手（旧→新） | 出手÷自己的 HP（旧→新） |')
        out('|---|---|---|---|---|---|')
        for k in PICK:
            o, x = make(k, who, OLD), make(k, who, NEW)
            out('| %s·%s | %s → %s | ×%.1f → ×%.1f | ×%.2f → ×%.2f | %s → %s | %.1f → %.2f |' % (
                x['rank'], x['sl'], n(o['atk'] * o['w']), n(x['atk'] * x['w']), o['art'] * o['act'], x['art'] * x['act'],
                (1 + o['self_pct']) * (1 + o['out_pct']), (1 + x['self_pct']) * (1 + x['out_pct']),
                n(raw(o)), n(raw(x)), raw(o) / o['hp'], raw(x) / x['hp']))
        out('')


def matrix(out, R, title, rows=PICK):
    out('### %s\n' % title)
    out('| 小能级 | 好手↔好手 普攻／主动 | 精英↔精英 普攻／主动 | 寻常玩家→好手 | 传说链→好手 | 传说链→精英 | 精英→传说链 | 独一链→精英 平打／拉满一发 | 精英→独一链 |')
    out('|---|---|---|---|---|---|---|---|---|')
    for k in rows:
        g, e, pn, pl, pu = (make(k, w, R) for w in ('好手', '精英', '寻常玩家', '传说链', '独一链'))
        nuke = 2.25 if R['timing_cap'] is None else R['timing_cap']
        out('| %s·%s | %s／%s | %s／%s | %s | %s | %s | %s | %s／%s | %s |' % (
            g['rank'], g['sl'], f(ttk(g, g, active=False)), f(ttk(g, g)), f(ttk(e, e, active=False)), f(ttk(e, e)),
            f(ttk(pn, g)), f(ttk(pl, g)), f(ttk(pl, e)), f(ttk(e, pl)), f(ttk(pu, e)), f(ttk(pu, e, timing=nuke)), f(ttk(e, pu))))
    out('')


def s3_ttk(out, full=False):
    out('## 三、几下打倒（同阶，重甲近战对重甲近战；小于 1 就是一下打穿）\n')
    rows = range(19) if full else PICK
    matrix(out, OLD, '现行', rows)
    matrix(out, NEW, '新规矩', rows)
    out('### 新规矩·不同路数（好手对好手，一下最强主动）\n')
    out('| 小能级 | 近战→重甲 | 近战→轻甲 | 近战→法师 | 法师→重甲 | 法师→法师 | 射手→重甲 | 射手→法师 | 同阶寻常：寻常玩家 主动／普攻 |')
    out('|---|---|---|---|---|---|---|---|---|')
    for k in PICK:
        m, lt, mg, ar = (make(k, '好手', NEW, r) for r in ('重甲近战', '轻甲游斗', '法师', '射手'))
        mob, pn = make(k, '寻常', NEW), make(k, '寻常玩家', NEW)
        out('| %s·%s | %s | %s | %s | %s | %s | %s | %s | %s／%s |' % (m['rank'], m['sl'], f(ttk(m, m)), f(ttk(m, lt)), f(ttk(m, mg)),
                                                              f(ttk(mg, m)), f(ttk(mg, mg)), f(ttk(ar, m)), f(ttk(ar, mg)),
                                                              f(ttk(pn, mob)), f(ttk(pn, mob, active=False))))
    out('')


def s4_poise(out):
    out('## 四、架势和处决（好手对好手）\n')
    out('新规矩里架势伤害照不带主动倍率的那一下算，所以只列普攻。\n')
    out('| 小能级 | 现行：重武器普攻几下破防 | 现行：处决占对方 HP | 新：重武器普攻几下破防 | 新：标准兵器普攻几下 | 新：精英的架势要好手重武器几下 | 新：处决占对方 HP |')
    out('|---|---|---|---|---|---|---|')
    for k in PICK:
        o, x, e = make(k, '好手', OLD), make(k, '好手', NEW), make(k, '精英', NEW)
        ex_old = raw(o) * 3 / o['hp']                        # 现行：这一下 ×3，无视 PV
        ex_new = land(x, x, pvmul=0.5, timing=3.0) / x['hp']  # 新：这一下 ×3（占时机那一格），必中，甲照破防减半
        hb = raw(x, active=False)                             # 重武器：类型 1.4、冲击系数 1.0
        std = hb / 1.4 * 0.5                                  # 标准兵器：类型 1.0、冲击系数 0.5
        out('| %s·%s | %s | %s | %s | %s | %s | %s |' % (x['rank'], x['sl'], f(o['poise'] / raw(o, active=False)), pct(ex_old),
                                                    f(x['poise'] / hb), f(x['poise'] / std), f(e['poise'] / hb), pct(ex_new)))
    out('')


def s5_cross(out):
    out('## 五、越阶（一下最强主动落到对方 HP 上占几成）\n')
    for R in (OLD, NEW):
        out('### %s\n' % R['name'])
        out('| 出手的 | 挨打的 | 寻常玩家 | 传说链 | 独一链拉满一发 | 反过来：对方一下主动占传说链 HP |')
        out('|---|---|---|---|---|---|')
        nuke = 2.25 if R['timing_cap'] is None else R['timing_cap']
        for pk, ek, who in ((4, 7, '好手'), (4, 7, '精英'), (4, 10, '精英'), (7, 10, '好手'), (7, 10, '精英'), (7, 13, '精英'),
                            (10, 13, '好手'), (10, 13, '精英'), (10, 16, '精英'), (14, 15, '好手'), (14, 15, '精英'), (13, 16, '精英'),
                            (15, 16, '精英'), (16, 15, '精英'), (16, 17, '精英')):
            e = make(ek, who, R)
            cells = [pct(land(make(pk, w, R), e, timing=t) / e['hp']) for w, t in (('寻常玩家', 1), ('传说链', 1), ('独一链', nuke))]
            pl = make(pk, '传说链', R)
            back = pct(land(e, pl) / pl['hp'])
            out('| %s·%s | %s·%s %s | %s | %s |' % (pl['rank'], pl['sl'], e['rank'], e['sl'], who, ' | '.join(cells), back))
        out('')


def s6_misc(out):
    out('## 六、治疗、消耗、首领\n')
    out('### 治疗一回占 HP 几成（祷者好手，一下最强主动的倍率拿来治）\n')
    out('| 小能级 | 现行：占自己 HP | 新：占自己 HP | 新：占重甲好手 HP |')
    out('|---|---|---|---|')
    for k in PICK:
        o, x, t = make(k, '好手', OLD, '祷者'), make(k, '好手', NEW, '祷者'), make(k, '好手', NEW)
        out('| %s·%s | %s | %s | %s |' % (x['rank'], x['sl'], pct(raw(o) / o['hp']), pct(raw(x) / x['hp']), pct(raw(x) / t['hp'])))
    out('')
    out('### 消耗：职业谱上印的 SP 占 SP 上限几成（好手重甲；Rare 主动印 SP 15，Epic 28，Legend 45）\n')
    out('| 小能级 | SP 上限 | 现行 Rare／Epic／Legend | 新（印的数 × 位阶乘区）Rare／Epic／Legend |')
    out('|---|---|---|---|')
    for k in PICK[2:]:
        x = make(k, '好手', NEW)
        out('| %s·%s | %s | %s／%s／%s | %s／%s／%s |' % (x['rank'], x['sl'], n(x['sp']), pct(15 / x['sp']), pct(28 / x['sp']), pct(45 / x['sp']),
                                                 pct(15 * x['N'] / x['sp']), pct(28 * x['N'] / x['sp']), pct(45 * x['N'] / x['sp'])))
    out('')
    out('### 首领（新规矩）：配到传说那一档、带一条守、分阶段，溢出的不带进下一阶段\n')
    out('| 小能级 | 几个阶段 | 一个阶段的 HP | 传说链打一个阶段 主动几下 | 四人小队（两个传说链、两个寻常玩家）各出一下主动打掉一个阶段几成 | 首领一下主动占传说链／寻常玩家 HP | 独一链拉满一发占一个阶段 |')
    out('|---|---|---|---|---|---|---|')
    for k in PICK[2:]:
        e, pl, pn, pu = make(k, '首领', NEW), make(k, '传说链', NEW), make(k, '寻常玩家', NEW), make(k, '独一链', NEW)
        team = (2 * land(pl, e) + 2 * land(pn, e)) / e['hp']
        out('| %s·%s | %d | %s | %s | %s | %s／%s | %s |' % (e['rank'], e['sl'], PHASES[e['ri']], n(e['hp']), f(ttk(pl, e)), pct(team),
                                                     pct(land(e, pl) / pl['hp']), pct(land(e, pn) / pn['hp']),
                                                     pct(land(pu, e, timing=2.0) / e['hp'])))
    out('')


def s7_jobs(out):
    out('## 七、职业的数：进阶和传奇化（每一层都评到同一档；最强主动｜最高的一条被动）\n')
    out('| 链 | 共鸣 Ⅰ | 灵格 Ⅱ | 极境 Ⅲ | 英雄 Ⅳ | 传奇化 |')
    out('|---|---|---|---|---|---|')
    for r in range(5):
        for R in (OLD, NEW):
            cells = []
            for ri in (1, 2, 3, 4, 5):
                nlay = min(4, ri)
                cv = chain_vals([(r, nlay - j) for j in range(nlay)], ri == 5, R)
                a, p = max(x[0] for x in cv), max(x[1] for x in cv)
                tot = sum(x[1] * x[2] for x in cv)
                cells.append('×%.2f｜+%d%%%s' % (a, round(p * 100), ('（合计 +%d%%）' % round(tot * 100)) if R is OLD else ''))
            out('| %s·%s | %s |' % (B.TIER[r], R['name'], ' | '.join(cells)))
    out('')


def s8_panel(out):
    out('## 八、新的同位阶标准面板（好手；进卡时替下「敌我同一套」里那一张，HP、架势、挡几成直接查表）\n')
    out('| 小能级 | LVL | 主修／次修／弱项 | 兵器·甲 | Art | 职业各层 | HP 重甲／轻甲／法师 | 架势 重甲 | PV 重甲／轻甲 | DV 轻甲 | 命中 | 一下普攻／最强主动（重甲近战） |')
    out('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for k in range(19):
        m, lt, mg = (make(k, '好手', NEW, r) for r in ('重甲近战', '轻甲游斗', '法师'))
        art = '无' if not m['at'] else '%s·%d阶' % (B.T1[m['at']], m['ast'])
        jobs = '、'.join('%s·%s' % (B.T1[r], 'Ⅰ Ⅱ Ⅲ Ⅳ'.split()[s - 1]) for r, s in m['jobs']) or '未就职'
        out('| %s·%s | %d | %d／%d／%d | %s | %s | %s | %s／%s／%s | %s | %d／%d | %d | %d | %s／%s |' % (
            m['rank'], m['sl'], m['lvl'], m['st']['STR'], m['st']['DEX'], m['st']['MANA'], B.T1[m['wg']], art, jobs,
            n(m['hp']), n(lt['hp']), n(mg['hp']), n(m['poise']), m['pv'], lt['pv'], lt['dv'], lt['hit'],
            n(raw(m, active=False)), n(raw(m))))
    out('')


def s9_wtype(out):
    out('## 九、可选：兵器类型的系数收窄（徒手 0.6、轻 0.9、标准 1.0、重 1.2、巨型 1.4）以后的路数对照\n')
    out('| 小能级 | 近战→重甲（现在的系数→收窄） | 法师→重甲 | 射手→重甲 | 近战→法师（现在→收窄） | 射手→法师 |')
    out('|---|---|---|---|---|---|')
    for k in PICK:
        a = {r: make(k, '好手', NEW, r) for r in ('重甲近战', '法师', '射手')}
        b = {r: make(k, '好手', NEW_W, r) for r in ('重甲近战', '法师', '射手')}
        out('| %s·%s | %s → %s | %s | %s | %s → %s | %s |' % (a['重甲近战']['rank'], a['重甲近战']['sl'], f(ttk(a['重甲近战'], a['重甲近战'])),
                                                      f(ttk(b['重甲近战'], b['重甲近战'])), f(ttk(a['法师'], a['重甲近战'])),
                                                      f(ttk(a['射手'], a['重甲近战'])), f(ttk(a['重甲近战'], a['法师'])),
                                                      f(ttk(b['重甲近战'], b['法师'])), f(ttk(a['射手'], a['法师']))))
    out('')


def s10_stage(out):
    out('## 十、转职进阶的倍率几种取法（别的都照新规矩）\n')
    vs = [NEW,
          dict(NEW, name='进阶 ×1.25、传奇化 ×1.5', stage_a=1.25, stage_p=1.25),
          dict(NEW, name='进阶 ×1.3、传奇化 ×1.5', stage_a=1.3, stage_p=1.3),
          dict(NEW, name='进阶全照现行（超出的那一截每阶 ×1.5，传奇化 ×2）', stage_a=None, leg_a=None, stage_p=1.5, leg_p=2.0)]
    out('| 取法 | Rare 链主动 Ⅰ／Ⅱ／Ⅲ／Ⅳ／传奇化 | Epic 链 | Legend 链 | Unique 链 |')
    out('|---|---|---|---|---|')
    for V in vs:
        cells = []
        for r in (1, 2, 3, 4):
            row = []
            for ri in (1, 2, 3, 4, 5):
                nlay = min(4, ri)
                cv = chain_vals([(r, nlay - j) for j in range(nlay)], ri == 5, V)
                row.append('%.2f' % max(x[0] for x in cv))
            cells.append('／'.join(row))
        out('| %s | %s |' % ('进阶 ×1.2、传奇化 ×1.5（这一版）' if V is NEW else V['name'], ' | '.join(cells)))
    out('')
    for V in vs:
        out('### %s\n' % ('进阶 ×1.2、传奇化 ×1.5（这一版）' if V is NEW else V['name']))
        out('| 小能级 | 好手↔好手 | 精英↔精英 | 寻常玩家→好手 | 传说链→精英 | 精英→传说链 | 独一链拉满一发→精英 | 传说链打首领一个阶段 | 首领一下占传说链／寻常玩家 HP |')
        out('|---|---|---|---|---|---|---|---|---|')
        for k in PICK[2:]:
            g, e, pn, pl, pu, b = (make(k, w, V) for w in ('好手', '精英', '寻常玩家', '传说链', '独一链', '首领'))
            out('| %s·%s | %s | %s | %s | %s | %s | %s | %s | %s／%s |' % (
                g['rank'], g['sl'], f(ttk(g, g)), f(ttk(e, e)), f(ttk(pn, g)), f(ttk(pl, e)), f(ttk(e, pl)),
                f(ttk(pu, e, timing=2.0)), f(ttk(pl, b)), pct(land(b, pl) / pl['hp']), pct(land(b, pn) / pn['hp'])))
        out('')


SECTIONS = [s1_bars, s2_offense, s3_ttk, s4_poise, s5_cross, s6_misc, s7_jobs, s8_panel, s9_wtype, s10_stage]


def main():
    buf = io.StringIO()

    def out(s=''):
        buf.write(s + '\n')
    only = None
    if '--only' in sys.argv:
        only = {int(x) for x in sys.argv[sys.argv.index('--only') + 1].split(',')}
    for i, fn in enumerate(SECTIONS, 1):
        if only is None or i in only:
            if fn is s3_ttk:
                fn(out, full='--full' in sys.argv)
            else:
                fn(out)
    s = buf.getvalue()
    if '--md' in sys.argv:
        open(sys.argv[sys.argv.index('--md') + 1], 'w', encoding='utf-8').write(s)
    sys.stdout.reconfigure(encoding='utf-8')
    print(s)


if __name__ == '__main__':
    main()
