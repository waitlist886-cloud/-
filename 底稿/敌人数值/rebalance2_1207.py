"""矛与盾对表·第二版起用这一支，现在是第三版（12-07）。
第二版：用户“不太想要有所谓的封顶”“真实性、逻辑性、自由度”。第三版：用户“不想一次性强制消费强者百分比体力”，
消耗改成“满威力的消耗＝印的数 × 位阶档数，控制魔法收、魔力极限超限”，添了持久力和位阶碾压两节；别的参数跟第二版一样。
（第二版那张全表 矛与盾_试算表_第二版_12-07.md 是提交 a765ad33 时的脚本出的，留档。）
矛这一边不封顶、不削（池子照加、进阶照旧的复利、时机照乘，印的数不改），改的是盾：条乘位阶容器和职业的底子，守做成跟加伤一样能叠的，
甲线看出手方的位阶；再照卡里已有的承载律把兵器和甲的品阶折到持有者的位阶上，位阶差那一格拿掉。架势、处决照原文（上限乘容器、砸架势的数除对方的守，
传奇位阶的架势 ×2 照留）。只算不改卡。
方向稿：根目录 数值全面调整_矛与盾_方向稿_第三版.md。十三节：一 条和甲、二 矛的出手数、三 同阶同档、四 不同档、五 架势处决、
六 越阶和传奇四样死法、七 治疗消耗首领、八 标准面板、九 路数、十 没取的四种做法、十一 传奇那一格的四种取法、十二 持久力、十三 位阶的碾压。

  python -I -X utf8 底稿/敌人数值/rebalance2_1207.py              全部的表（markdown）
  python -I -X utf8 底稿/敌人数值/rebalance2_1207.py --md 路径     另写进文件
  python -I -X utf8 底稿/敌人数值/rebalance2_1207.py --only 3,4    只印第几节

现行（CUR）照 #140、#143、#147、#148、#149、#554、#116；第三版的参数全在 V2 里，改了重跑。
标准面板的拍法（本阶值走到哪、哪一档配什么兵器、Art、职业）照 npc_bench.py。Art 自带的主动也算上（#149 ④）。
"""
import io
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import npc_bench as B   # noqa: E402

LV = B.levels()
PICK = [0, 2, 4, 7, 10, 13, 14, 15, 16, 17, 18]
ACT_T = [1.3, 1.5, 2.0, 3.0, 4.0]       # Active 没写倍率的按稀有度（#149 ④）
B.ROLES.setdefault('祷者', dict(main=('FTH', 'MIND'), sec=('VGR',), atk='FTH', wtype=1.0, armor=0.7, dodge=0.7, magic=True))

# 承载率（#583 九，卡里现成的表）：持有者位阶 启源、共鸣、灵格、极境、英雄、传奇；凡极另算 100%
CARRY = {2: [0.04, 0.10, 0.24, 0.50, 1.0, 1.0], 3: [0.025, 0.06, 0.15, 0.30, 0.60, 1.0], 4: [0.02, 0.05, 0.12, 0.25, 0.50, 0.80]}

# 路数：职业被动里落在出手上的占几成，余下的落在守上（第三版的拍法；现行是“四分之三出手、减伤只取最高”）
ROLE_FO = {'重甲近战': 0.5, '轻甲游斗': 0.6, '射手': 0.7, '法师': 0.75, '祷者': 0.5}

# 资源（第三版，用户：“不想一次性强制消费强者百分比体力”“单次消耗随突破提升，是这个位阶完全威力的消耗”“控制魔法收、魔力极限超限”）
# 满威力的消耗＝印的消耗 × 位阶档数；收到几成力就花几成；超限 x 倍花 x² 份。
RANK_G = [1, 2, 3, 4, 5, 6]                 # 位阶档数：启源、共鸣、灵格、极境、英雄、传奇
COST_SP = [8, 15, 25, 35, 45]               # 职业谱上带倍率的主动印的 SP 中位数：Normal、Rare、Epic、Legend；Unique 谱上没有，拍 45
COST_MP = [10, 18, 30, 50, 65]              # MP 同上；Unique 拍 65

CUR = dict(name='现行', C=[1, 1, 1, 1, 1, (1, 1, 1, 1)], K=lambda N: 100, carry=False, guard=False, rd=True,
           poise_act=True, poise_leg=2.0, jobc=False)
C_V2 = [1, 1, 1.2, 1.3, 1.5, (3, 4, 5, 6)]          # 第二版的位阶容器（留着对照）
V2 = dict(name='第三版',
          C=[1, 1, 1.5, 2, 3, (6, 7, 8, 9)],         # 位阶容器：HP、架势上限整条乘它（位阶是生命的容器，#114）。第三版加厚了：
                                                 # 有了超限以后一条资源放得出二三十下，条得跟着持久力一起涨，不然全压进一下就秒同档
          jobc=True,                             # 职业的底子：再乘职业各层里最高的那个主动倍率（照进阶、传奇化涨），没就职是 1
          K=lambda N: max(100, 50 * N),          # 甲线：受到的伤害 × K ÷（K＋PV），K 看出手方的位阶
          carry=True,                            # 兵器、甲的品阶修正照承载律折到持有者的位阶上
          guard=True,                            # 守的被动进守池相加，受到的伤害 ÷（1＋合计），HP 和架势都除
          rd=False,                              # 位阶差那一格拿掉（连同它的上下限），压制落在条、甲线、命中、承载上
          poise_act=True,                        # 架势伤害照原文（整下的数 × 冲击系数；架住的整次伤害）。第二版是“认分量”，条加厚以后不用改了
          poise_leg=2.0)                         # #140“楼层主与传奇位阶：PoiseMax ×2”照原文留着，不并进容器
# 处决两版都照 #148 的原文：×3、无视 PV 和 DV。第三版里守照算（守不是甲）。


def cval(R, ri, si):
    c = R['C'][ri]
    return c[si] if isinstance(c, tuple) else c


def chain_vals(jobs, legend):
    """现行的进阶：超出 ×1 的那一截每阶 ×1.5，传奇化那一截再 ×2；被动每阶 ×1.5、传奇化 ×2。两版都照这个。"""
    out = []
    for j, (r, stage) in enumerate(jobs):
        a = 1 + (B.JOB_ACTIVE[r] - 1) * 1.5 ** (stage - 1)
        p = B.JOB_PASSIVE[r] * 1.5 ** (stage - 1)
        if legend:
            a = 1 + (a - 1) * 2
            p *= 2
        npas = B.JOB_NPASSIVE_FIRST[r] if j == 0 else B.JOB_NPASSIVE_LATER[r]
        out.append((a, p, npas))
    return out


def carry_of(g, ri, si):
    if g < 2:
        return 1.0
    if ri == 5 and si == 3:
        return 1.0
    return CARRY[g][ri]


def wmod(g, ri, si, R):
    m = B.WEAPON_T[g]
    if not R['carry'] or g < 2:
        return m
    return max(1.2, 1 + (m - 1) * carry_of(g, ri, si))     # 折下来不低于 Rare 的 ×1.2：它至少是一把好兵器


def abase(g, ri, si, R):
    a = B.ARMOR_BASE[g]
    if not R['carry'] or g < 2:
        return a
    return max(12, a * carry_of(g, ri, si))


# 玩家和大对手的配法。stat：主修占本阶上限几成；wg、ag：兵器、Art 比同阶好手高几档（'cap'＝顶到头）；job：每一层的稀有度；
# star：命星加在出手上的；pvp：命星加在 PV 上的；outer：外力池；fo：职业被动几成落在出手上（余下的落在守上）
BUILDS = {
    '普通玩家': dict(stat=0.80, wg=0, ag=0, job=2, star=0.15, pvp=0.20, outer=0.20, fo=0.7),
    '强玩家·全攻': dict(stat=0.90, wg=1, ag=1, job=3, star=0.40, pvp=0.30, outer=0.50, fo=1.0),
    '强玩家·均衡': dict(stat=0.90, wg=1, ag=1, job=3, star=0.40, pvp=0.30, outer=0.50, fo=0.5),
    '强玩家·全守': dict(stat=0.90, wg=1, ag=1, job=3, star=0.40, pvp=0.30, outer=0.50, fo=0.0),
    '拉满·全攻': dict(stat=1.00, wg='cap', ag='cap', job=4, star=2.00, pvp=1.00, outer=1.10, fo=1.0),
    '拉满·均衡': dict(stat=1.00, wg='cap', ag='cap', job=4, star=1.00, pvp=1.00, outer=0.50, fo=0.5),
    '首领': dict(stat=1.00, wg=1, ag=1, job=3, star=0.40, pvp=0.30, outer=0.0, fo=0.5),
    '首领·低一档': dict(stat=1.00, wg=1, ag=1, job=2, star=0.40, pvp=0.30, outer=0.0, fo=0.5),
    '绝世': dict(stat=1.00, wg='cap', ag='cap', job=4, star=1.00, pvp=1.00, outer=0.0, fo=0.5),
}
PHASES = [2, 2, 3, 3, 3, 4]


def make(k, who, R, role='重甲近战', fo=None):
    k_, ri, si, rn, sn, rep = LV[k]
    N, base, H = B.RANKS[ri][1], B.RANKS[ri][2], B.RANKS[ri][3]
    legend = ri == 5
    Rr = B.ROLES[role]
    if who in ('寻常', '好手', '精英'):
        p = B.panel(k, role, who)
        st, gear, jobs, star = dict(p['st']), p['gear'], p['jobs'], p['star']
        at, ast = p['art_t'], p['art_s']
        star_dmg, star_pv, outer = B.SPECIAL_PCT[star], B.PASSIVE_PCT[star], 0.0
        L = p['lvl']
        f = ROLE_FO[role] if fo is None else fo
        npc = True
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
        f = b['fo'] if fo is None else fo
        npc = False
    art = (B.ART_T[at] + 0.1 * (ast - 1)) if at else 1.0
    cv = chain_vals(jobs, legend)
    job_act = max([a for a, _, _ in cv], default=1.0)
    art_act = ACT_T[at] if at else 1.0
    if who.startswith('拉满') and ri == 0:
        art_act = 4.0         # Special 的主动
    act = max(job_act, art_act)
    psum = sum(pp * nn for _, pp, nn in cv)
    if R['guard']:
        off, dfn = star_dmg + psum * f, psum * (1 - f)
    else:                     # 现行：NPC 的被动一半用得上；玩家照最坏的算，全落在出手上；减伤那一条进阶会过 100%，对照里不算
        off, dfn = star_dmg + (psum / 2 if npc else psum * f), 0.0
    C = cval(R, ri, si) * (job_act if R['jobc'] else 1.0)
    boss = who.startswith('首领')
    hp = math.floor((20 + st['VGR'] * 5 + st['STR'] * 2 + st['DEX'] * 0.5 + L * H) * C)
    # #140：楼层主与传奇位阶 PoiseMax ×2。是同一个 ×2，楼层主又是传奇的不叠
    pmul = max(R['poise_leg'] if legend else 1, 2 if boss else 1)
    poise = math.floor((10 + st['VGR'] * 2 + st['STR'] + L * H / 4) * C * pmul)
    sp = math.floor(10 + st['VGR'] * 3 + st['STR'] * 1.5 + st['DEX'] * 0.5 + L * H / 2)
    mp = math.floor(10 + st['MIND'] * 5 + L * H / 2)
    ab = abase(gear, ri, si, R)
    pv = round((base + ab + st['VGR'] * Rr['armor']) * (1 + star_pv))
    mdef = round(base + st['MIND'] + ab)
    dv = round(base + st['DEX'] * Rr['dodge'])
    magic = Rr.get('magic', False)
    hit = base + (st['MIND'] if magic else st['DEX'])
    w = wmod(gear, ri, si, R) * Rr['wtype']
    # 最强的那一招主动是哪一档的（照它印的消耗算资源）
    if cv and job_act >= art_act:
        top_r = jobs[max(range(len(cv)), key=lambda i: cv[i][0])][0]
    elif at:
        top_r = at
    else:
        top_r = None
    pool = mp if magic else sp
    c0 = ((COST_MP if magic else COST_SP)[top_r]) if top_r is not None else 0
    return dict(k=k, ri=ri, si=si, rank=rn, sl=sn, lvl=L, N=N, C=C, st=st, who=who, role=role, magic=magic,
                top_r=top_r, c0=c0, full=c0 * RANK_G[ri], pool=pool,
                atk=st[Rr['atk']], w=w, gear=gear, art=art, at=at, ast=ast, act=act, off=off, dfn=dfn, outer=outer,
                hp=hp, poise=poise, sp=sp, mp=mp, pv=pv, mdef=mdef, dv=dv, hit=hit, jobs=jobs, cv=cv, psum=psum, R=R,
                impact=1.0 if Rr['wtype'] >= 1.4 else 0.5)


def weight(a):
    """这一下的分量：面板攻击 × Art × 增幅，不带主动倍率和时机。"""
    return a['atk'] * a['w'] * a['art'] * (1 + a['off']) * (1 + a['outer'])


def raw(a, active=True, timing=1.0):
    return weight(a) * (a['act'] if active else 1.0) * timing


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
    return raw(a, **kw) * rank_diff(a, d) * passthru(a, d, pvmul) / (1 + d['dfn'])


def ttk(a, d, **kw):
    return d['hp'] / land(a, d, **kw)


def poise_dmg(a, d, active=False, mul=None, x=1.0):
    """砸掉对方多少架势。原文：过了 DV、没减 PV 的整下 × 冲击系数（架住的是整次伤害，盾 ×1、兵器硬架 ×1.5）。
    poise_act=False 是“认分量”那种做法（不乘主动倍率）。有守池的再 ÷ 对方的守。x 是出力（几成或几倍）。"""
    R = a['R']
    base = raw(a, active=active) if R['poise_act'] else weight(a)
    v = base * x * (a['impact'] if mul is None else mul)
    return v / (1 + d['dfn']) if R['guard'] else v


def poise_hits(a, d, active=False):
    """重武器（或这一路惯用的兵器）几下打空对方的架势：active=False 是普攻，True 是最强主动。"""
    return d['poise'] / poise_dmg(a, d, active=active)


def exec_pct(a, d, x=1.0):
    """处决：×3，无视 PV（照原文）。守照算。x 是这一下的出力。"""
    return land(a, d, pvmul=0.0, timing=3.0) * x / d['hp']


def block_pct(a, d, mul=1.0, active=True):
    """架住的那一下掉架势几成：盾 ×1、兵器硬架 ×1.5。"""
    return poise_dmg(a, d, active=active, mul=mul) / d['poise']


def casts(m):
    """一条资源照满威力放得出几下最强主动（第三版的消耗）。"""
    return m['pool'] / m['full'] if m['full'] else float('inf')


def f(x):
    if x == float('inf'):
        return '不限'
    return '%.0f' % x if x >= 10 else '%.1f' % x if x >= 1 else '%.2f' % x


def n(x):
    return '%.1f万' % (x / 10000) if x >= 10000 else '%d' % round(x)


def pct(x):
    return '%d%%' % round(100 * x)


def nm(x):
    return '%s·%s' % (x['rank'], x['sl'])


# ---------- 各节 ----------
def s1_bars(out):
    out('## 一、条和甲：现行 → 第三版（好手，重甲近战）\n')
    out('| 小能级 | LVL | 容器 | HP | 架势 | 兵器修正（品阶×类型） | PV | 同阶来打甲挡几成 | 守（受到的伤害 ÷） | 轻甲挡几成（新） | 布袍挡几成（新） |')
    out('|---|---|---|---|---|---|---|---|---|---|---|')
    for k in PICK:
        o, x = make(k, '好手', CUR), make(k, '好手', V2)
        xl, xm = make(k, '好手', V2, '轻甲游斗'), make(k, '好手', V2, '法师')
        Kn = V2['K'](x['N'])
        out('| %s | %d | ×%.3g | %s → %s | %s → %s | ×%.2f → ×%.2f | %d → %d | %s → %s | 无 → ÷%.2f | %s | %s |' % (
            nm(x), x['lvl'], x['C'], n(o['hp']), n(x['hp']), n(o['poise']), n(x['poise']), o['w'], x['w'], o['pv'], x['pv'],
            pct(o['pv'] / (100 + o['pv'])), pct(x['pv'] / (Kn + x['pv'])), 1 + x['dfn'],
            pct(xl['pv'] / (Kn + xl['pv'])), pct(xm['pv'] / (Kn + xm['pv']))))
    out('')


WHO_P = ['普通玩家', '强玩家·全攻', '强玩家·均衡', '拉满·全攻']


def s2_offense(out):
    out('## 二、矛：一下最强主动的出手数（现行 → 第三版；第三版只多了承载律那一处）\n')
    out('| 小能级 | 好手 | 精英 | 普通玩家 | 强玩家·全攻 | 强玩家·均衡 | 拉满·全攻（带暴击打弱点 ×2.25） |')
    out('|---|---|---|---|---|---|---|')
    for k in PICK:
        cells = []
        for who in ('好手', '精英', '普通玩家', '强玩家·全攻', '强玩家·均衡', '拉满·全攻'):
            t = 2.25 if who == '拉满·全攻' else 1.0
            fo = 1.0 if who == '强玩家·均衡' else None       # 现行没有守池，均衡这一栏的“现行”照全攻算
            o, x = make(k, who, CUR, fo=fo), make(k, who, V2)
            cells.append('%s → %s' % (n(raw(o, timing=t)), n(raw(x, timing=t))))
        out('| %s | %s |' % (nm(make(k, '好手', V2)), ' | '.join(cells)))
    out('')


def s3_same(out):
    out('## 三、同阶同档对打（第三版）：一下最强主动没架住，几下打倒；括号里是普攻几下\n')
    out('| 小能级 | 好手↔好手 | 精英↔精英 | 首领档↔首领档（职业每层 Legend，攻守各半） | 绝世↔绝世（每层 Unique，攻守各半） | 强玩家·全攻↔全攻 | 强玩家·全守↔全守 |')
    out('|---|---|---|---|---|---|---|')
    for k in PICK:
        cells = []
        for who in ('好手', '精英', '强玩家·均衡', '拉满·均衡', '强玩家·全攻', '强玩家·全守'):
            a = make(k, who, V2)
            cells.append('%s（%s）' % (f(ttk(a, a)), f(ttk(a, a, active=False))))
        out('| %s | %s |' % (nm(make(k, '好手', V2)), ' | '.join(cells)))
    out('')
    out('### 现行的同一张表（没有守池，玩家照全攻算）\n')
    out('| 小能级 | 好手↔好手 | 精英↔精英 | 强玩家↔强玩家 | 拉满↔拉满 |')
    out('|---|---|---|---|---|')
    for k in PICK:
        cells = []
        for who in ('好手', '精英', '强玩家·全攻', '拉满·全攻'):
            a = make(k, who, CUR)
            cells.append('%s（%s）' % (f(ttk(a, a)), f(ttk(a, a, active=False))))
        out('| %s | %s |' % (nm(make(k, '好手', CUR)), ' | '.join(cells)))
    out('')


def s4_cross(out):
    out('## 四、不同档对打（同阶，一下最强主动，几下打倒）\n')
    for R in (CUR, V2):
        out('### %s\n' % R['name'])
        out('| 小能级 | 普通玩家→好手 | 普通玩家→精英 | 精英→普通玩家 | 强玩家·全攻→精英 | 精英→强玩家·全攻 | 强玩家·均衡→精英 | 精英→强玩家·均衡 | 拉满·全攻一发→精英 | 精英→拉满·全攻 |')
        out('|---|---|---|---|---|---|---|---|---|---|')
        for k in PICK:
            g, e = make(k, '好手', R), make(k, '精英', R)
            pn, pa, pu = make(k, '普通玩家', R), make(k, '强玩家·全攻', R), make(k, '拉满·全攻', R)
            pb = make(k, '强玩家·均衡', R) if R['guard'] else None
            out('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                nm(g), f(ttk(pn, g)), f(ttk(pn, e)), f(ttk(e, pn)), f(ttk(pa, e)), f(ttk(e, pa)),
                f(ttk(pb, e)) if pb else '—', f(ttk(e, pb)) if pb else '—', f(ttk(pu, e, timing=2.25)), f(ttk(e, pu))))
        out('')


def s5_poise(out):
    out('## 五、架势、处决（同阶同档，重武器；架势伤害和处决两版都照原文，第三版只是上限乘了容器、再除对方的守）\n')
    out('### 好手对好手：现行 → 第三版\n')
    out('| 小能级 | 普攻几下破防 | 最强主动几下破防 | 处决占对方 HP | 持盾架住一下普攻掉架势几成 | 持盾架住一下最强主动掉架势几成 |')
    out('|---|---|---|---|---|---|')
    for k in PICK:
        o, x = make(k, '好手', CUR), make(k, '好手', V2)
        out('| %s | %s → %s | %s → %s | %s → %s | %s → %s | %s → %s |' % (
            nm(x), f(poise_hits(o, o)), f(poise_hits(x, x)), f(poise_hits(o, o, True)), f(poise_hits(x, x, True)),
            pct(exec_pct(o, o)), pct(exec_pct(x, x)),
            pct(block_pct(o, o, active=False)), pct(block_pct(x, x, active=False)), pct(block_pct(o, o)), pct(block_pct(x, x))))
    out('')
    out('### 精英、首领档（第三版）\n')
    out('| 小能级 | 精英：普攻／最强主动几下破防 | 精英：处决占 HP（满威力／两倍／三倍） | 精英：持盾架住一下普攻／最强主动 | 首领档：普攻／最强主动几下破防 | 首领档：处决占 HP（满威力／两倍／三倍） | 首领档：持盾架住一下普攻／最强主动 |')
    out('|---|---|---|---|---|---|---|')
    for k in PICK[2:]:
        cells = []
        for who in ('精英', '强玩家·均衡'):
            m = make(k, who, V2)
            cells += ['%s／%s' % (f(poise_hits(m, m)), f(poise_hits(m, m, True))),
                      '%s／%s／%s' % (pct(exec_pct(m, m)), pct(exec_pct(m, m, 2)), pct(exec_pct(m, m, 3))),
                      '%s／%s' % (pct(block_pct(m, m, active=False)), pct(block_pct(m, m)))]
        out('| %s | %s |' % (nm(make(k, '好手', V2)), ' | '.join(cells)))
    out('')


def s6_rank(out):
    out('## 六、越阶（一下最强主动落到对方 HP 上占几成）\n')
    for R in (CUR, V2):
        out('### %s\n' % R['name'])
        out('| 出手的 | 挨打的 | 普通玩家 | 强玩家·全攻 | 拉满·全攻一发 | 反过来：对方一下主动占强玩家·全攻 HP |')
        out('|---|---|---|---|---|---|')
        for pk, ek, who in ((4, 7, '好手'), (4, 7, '精英'), (4, 10, '精英'), (7, 10, '好手'), (7, 10, '精英'), (7, 13, '精英'),
                            (10, 13, '好手'), (10, 13, '精英'), (10, 16, '精英'), (14, 15, '好手'), (14, 15, '精英'), (13, 16, '精英'),
                            (15, 16, '精英'), (16, 15, '精英'), (16, 17, '精英')):
            e = make(ek, who, R)
            cells = [pct(land(make(pk, w, R), e, timing=t) / e['hp']) for w, t in (('普通玩家', 1), ('强玩家·全攻', 1), ('拉满·全攻', 2.25))]
            pl = make(pk, '强玩家·全攻', R)
            out('| %s | %s %s | %s | %s |' % (nm(pl), nm(e), who, ' | '.join(cells), pct(land(e, pl) / pl['hp'])))
        out('')
    out('### 传奇的四样死法（第三版；首领档＝职业每层 Legend、攻守各半，这里照一条命算，不分阶段）\n')
    out('| 谁打谁 | 一下最强主动占对方 HP | 要几下落实 |')
    out('|---|---|---|')

    def lname(L, lw):
        return '%s%s' % (L['sl'], '（首领档）' if lw == '首领' else lw)
    rows = [(13, '好手', 15, '精英'), (13, '精英', 15, '精英'), (13, '好手', 15, '首领'), (13, '精英', 15, '首领'), (14, '精英', 15, '首领'),
            (14, '强玩家·全攻', 15, '精英'), (14, '强玩家·全攻', 15, '首领'),
            (10, '好手', 15, '精英'), (10, '精英', 15, '首领'), (10, '精英', 16, '首领'), (13, '精英', 16, '首领')]
    for hk, hw, lk, lw in rows:
        h, L = make(hk, hw, V2), make(lk, lw, V2)
        x = land(h, L) / L['hp']
        out('| %s的%s → %s | %s | %s |' % (nm(h), hw, lname(L, lw), ('%.2f%%' % (100 * x)) if x < 0.1 else pct(x), f(1 / x)))
    for lw in ('精英', '首领'):
        L = make(15, lw, V2)
        for hk, hw in ((13, '精英'), (14, '强玩家·全攻')):
            h = make(hk, hw, V2)
            x = land(L, h) / h['hp']
            out('| %s → %s的%s | %s | %s |' % (lname(L, lw), nm(h), hw, pct(x), f(1 / x)))
    for k in (15, 16, 17, 18):
        e, b = make(k, '精英', V2), make(k, '首领', V2)
        out('| %s：三位同档围一位（精英围精英／首领档围首领档） | — | %s 轮／%s 轮 |' % (nm(e), f(ttk(e, e) / 3), f(ttk(b, b) / 3)))
    for hi, lo in ((16, 15), (17, 16), (18, 17), (17, 15)):
        a, b = make(hi, '精英', V2), make(lo, '精英', V2)
        out('| %s的精英 → %s的精英｜反过来 | — | %s 下｜%s 下 |' % (nm(a), nm(b), f(ttk(a, b)), f(ttk(b, a))))
    out('')


def s7_misc(out):
    out('## 七、治疗、消耗、首领（第三版）\n')
    out('### 治疗一回占 HP 几成（祷者好手，一下最强主动的倍率拿来治）\n')
    out('| 小能级 | 现行：占自己 HP | 第三版：占自己 HP | 第三版：占重甲好手 HP |')
    out('|---|---|---|---|')
    for k in PICK:
        o, x, t = make(k, '好手', CUR, '祷者'), make(k, '好手', V2, '祷者'), make(k, '好手', V2)
        out('| %s | %s | %s | %s |' % (nm(x), pct(raw(o) / o['hp']), pct(raw(x) / x['hp']), pct(raw(x) / t['hp'])))
    out('')
    out('### 消耗：满威力放一下占资源上限几成（Rare／Epic／Legend 的主动；印的数取职业谱的中位数，SP 15／25／35，MP 18／30／50）\n')
    out('| 小能级 | 位阶档数 | 好手重甲的 SP 上限 | 现行（印的死数） | 第二版（× 位阶乘区，作废） | 第三版（× 位阶档数） | 第三版：Legend 主动放得出几下 | 法师好手的 MP 上限 | 第三版 MP：Rare／Epic／Legend | 第三版：Legend 法术放得出几下 |')
    out('|---|---|---|---|---|---|---|---|---|---|')
    for k in PICK[1:]:
        x, xm = make(k, '好手', V2), make(k, '好手', V2, '法师')
        g = RANK_G[x['ri']]
        cs, cm = COST_SP[1:4], COST_MP[1:4]
        out('| %s | ×%d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            nm(x), g, n(x['sp']),
            '／'.join(pct(c / x['sp']) for c in cs),
            '／'.join(pct(c * x['N'] / x['sp']) for c in cs),
            '／'.join(('%.1f%%' % (100 * c * g / x['sp'])) for c in cs), f(x['sp'] / (cs[2] * g)),
            n(xm['mp']), '／'.join(('%.1f%%' % (100 * c * g / xm['mp'])) for c in cm), f(xm['mp'] / (cm[2] * g))))
    out('')
    out('### 首领·给强玩家的队伍（职业每层 Legend、攻守各半，分阶段，溢出不带进下一阶段）\n')
    out('| 小能级 | 阶段 | 一个阶段的 HP | 强玩家·均衡打一个阶段 | 强玩家·全攻打一个阶段 | 四个强玩家（两个均衡、两个全攻）各出一下主动打掉一个阶段几成 | 首领一下主动占 强玩家·均衡／强玩家·全攻 HP | 拉满·全攻一发（暴击打弱点）占一个阶段 | 几下重击打空首领的架势（强玩家·均衡） |')
    out('|---|---|---|---|---|---|---|---|---|')
    for k in PICK[2:]:
        e, pb, pa, pu = (make(k, w, V2) for w in ('首领', '强玩家·均衡', '强玩家·全攻', '拉满·全攻'))
        team = (2 * land(pb, e) + 2 * land(pa, e)) / e['hp']
        out('| %s | %d | %s | %s 下 | %s 下 | %s | %s／%s | %s | %s |' % (
            nm(e), PHASES[e['ri']], n(e['hp']), f(ttk(pb, e)), f(ttk(pa, e)), pct(team),
            pct(land(e, pb) / pb['hp']), pct(land(e, pa) / pa['hp']),
            pct(land(pu, e, timing=2.25) / e['hp']), f(poise_hits(pb, e))))
    out('')
    out('### 首领·给普通玩家的队伍（职业每层 Epic、攻守各半，分阶段）\n')
    out('| 小能级 | 阶段 | 一个阶段的 HP | 普通玩家打一个阶段 | 四个普通玩家各出一下主动打掉一个阶段几成 | 首领一下主动占普通玩家 HP | 强玩家·全攻打一个阶段 | 几下重击打空首领的架势（普通玩家） |')
    out('|---|---|---|---|---|---|---|---|')
    for k in PICK[2:]:
        e, pn, pa = (make(k, w, V2) for w in ('首领·低一档', '普通玩家', '强玩家·全攻'))
        out('| %s | %d | %s | %s 下 | %s | %s | %s 下 | %s |' % (
            nm(e), PHASES[e['ri']], n(e['hp']), f(ttk(pn, e)), pct(4 * land(pn, e) / e['hp']),
            pct(land(e, pn) / pn['hp']), f(ttk(pa, e)), f(poise_hits(pn, e))))
    out('')
    out('### 拉满对绝世（每层 Unique 的同档对手，攻守各半）\n')
    out('| 小能级 | 绝世 HP | 拉满·全攻一发平打 | 拉满·全攻一发带暴击打弱点 | 绝世一下主动占拉满·全攻 HP | 拉满·均衡↔绝世 几下 |')
    out('|---|---|---|---|---|---|')
    for k in PICK[2:]:
        e, pu, pb = make(k, '绝世', V2), make(k, '拉满·全攻', V2), make(k, '拉满·均衡', V2)
        out('| %s | %s | %s | %s | %s | %s |' % (nm(e), n(e['hp']), pct(land(pu, e) / e['hp']), pct(land(pu, e, timing=2.25) / e['hp']),
                                           pct(land(e, pu) / pu['hp']), f(ttk(pb, e))))
    out('')


def s8_panel(out):
    out('## 八、新的同位阶标准面板（重甲近战；进卡时替下「敌我同一套」里那一张，AI 直接查表）\n')
    for who in ('好手', '精英'):
        out('**%s**\n' % who)
        out('| 小能级 | LVL | 主修／次修／弱项 | 兵器·甲 | Art | 职业各层 | HP | 架势 | PV（同阶挡几成） | 守 ÷ | DV | 命中 | 一下普攻／最强主动 |')
        out('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        for k in range(19):
            m = make(k, who, V2)
            Kn = V2['K'](m['N'])
            art = '无' if not m['at'] else '%s·%d阶' % (B.T1[m['at']], m['ast'])
            jobs = '、'.join('%s·%s' % (B.T1[r], 'Ⅰ Ⅱ Ⅲ Ⅳ'.split()[s - 1]) for r, s in m['jobs']) or '未就职'
            out('| %s | %d | %d／%d／%d | %s | %s | %s | %s | %s | %d（%s） | %.2f | %d | %d | %s／%s |' % (
                nm(m), m['lvl'], m['st']['STR'], m['st']['DEX'], m['st']['MANA'], B.T1[m['gear']], art, jobs,
                n(m['hp']), n(m['poise']), m['pv'], pct(m['pv'] / (Kn + m['pv'])), 1 + m['dfn'], m['dv'], m['hit'],
                n(raw(m, active=False)), n(raw(m))))
        out('')
    out('**别的路数（好手，第三版）：HP ／ 同阶挡几成 ／ 守 ÷ ／ 一下最强主动**\n')
    out('| 小能级 | 轻甲游斗 | 射手 | 法师 | 祷者 |')
    out('|---|---|---|---|---|')
    for k in PICK:
        cells = []
        for r in ('轻甲游斗', '射手', '法师', '祷者'):
            m = make(k, '好手', V2, r)
            Kn = V2['K'](m['N'])
            cells.append('%s／%s／%.2f／%s' % (n(m['hp']), pct(m['pv'] / (Kn + m['pv'])), 1 + m['dfn'], n(raw(m))))
        out('| %s | %s |' % (nm(make(k, '好手', V2)), ' | '.join(cells)))
    out('')


def s9_roles(out):
    out('## 九、不同路数（第三版，好手对好手，一下最强主动几下打倒）\n')
    out('| 小能级 | 近战→重甲 | 近战→轻甲 | 近战→法师 | 法师→重甲 | 法师→法师 | 射手→重甲 | 射手→法师 |')
    out('|---|---|---|---|---|---|---|---|')
    for k in PICK:
        m, lt, mg, ar = (make(k, '好手', V2, r) for r in ('重甲近战', '轻甲游斗', '法师', '射手'))
        out('| %s | %s | %s | %s | %s | %s | %s | %s |' % (nm(m), f(ttk(m, m)), f(ttk(m, lt)), f(ttk(m, mg)),
                                                    f(ttk(mg, m)), f(ttk(mg, mg)), f(ttk(ar, m)), f(ttk(ar, mg))))
    out('')


def s10_alt(out):
    out('## 十、没取的几种做法（别的都照第三版）\n')
    alts = [dict(V2, name='位阶容器照第二版的小数（1／1／1.2／1.3／1.5，传奇 3／4／5／6）', C=C_V2, poise_leg=1.0),
            dict(V2, name='兵器和甲不走承载律', carry=False),
            dict(V2, name='容器只跟位阶走、不要职业的底子（位阶容器 1／1.5／2.5／4／6，传奇 12／16／22／30）', jobc=False,
                 C=[1, 1.5, 2.5, 4, 6, (12, 16, 22, 30)]),
            dict(V2, name='砸架势认分量（不乘主动倍率，第二版的做法）', poise_act=False)]
    for A in alts:
        out('### %s\n' % A['name'])
        out('| 小能级 | 好手↔好手 | 精英↔精英 | 首领档↔首领档 | 绝世↔绝世 | 强玩家·全攻→精英 | 精英→强玩家·全攻 | 强玩家·全攻打首领一个阶段 | 首领一下占强玩家·全攻 HP | 首领档：全压进一下占同档 HP | 首领档：最强主动几下破防｜处决占 HP |')
        out('|---|---|---|---|---|---|---|---|---|---|---|')
        for k in PICK[2:]:
            g, e, b, u, pa, bo = (make(k, w, A) for w in ('好手', '精英', '强玩家·均衡', '拉满·均衡', '强玩家·全攻', '首领'))
            out('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s｜%s |' % (
                nm(g), f(ttk(g, g)), f(ttk(e, e)), f(ttk(b, b)), f(ttk(u, u)),
                f(ttk(pa, e)), f(ttk(e, pa)), f(ttk(pa, bo)), pct(land(bo, pa) / pa['hp']),
                pct(math.sqrt(casts(b)) / ttk(b, b)), f(poise_hits(b, b, True)), pct(exec_pct(b, b))))
        out('')


def s11_legend(out):
    out('## 十一、传奇那一格的三种取法（位阶容器 撼世／天灾／圣座／凡极，别的都照第三版；各格四个数是这四个小能级）\n')
    out('| 取法 | 精英↔精英 | 首领档↔首领档 | 首领档：全压进一下占同档 HP | 强玩家·全攻→精英 | 三位首领档围一位，几轮 | 天灾精英→撼世精英｜反过来 | 英雄·铸史的精英→撼世（首领档，一条命）要几下满威力｜几发全压 | 极境·峙岳的精英→撼世／天灾（首领档）要几下满威力 |')
    out('|---|---|---|---|---|---|---|---|---|')
    KS = (15, 16, 17, 18)
    for leg in ((6, 7, 8, 9), (6, 8, 10, 12), (4, 5, 6, 7), (3, 4, 5, 6)):
        A = dict(V2, C=V2['C'][:5] + [leg])

        def four(w1, w2=None, div=1):
            return '／'.join(f(ttk(make(k, w1, A), make(k, w2 or w1, A)) / div) for k in KS)
        t, s = make(16, '精英', A), make(15, '精英', A)
        he, ex = make(13, '精英', A), make(10, '精英', A)
        b15, b16 = make(15, '首领', A), make(16, '首领', A)
        burst = '／'.join(pct(math.sqrt(casts(make(k, '强玩家·均衡', A))) / ttk(make(k, '强玩家·均衡', A), make(k, '强玩家·均衡', A))) for k in KS)
        out('| %s | %s | %s | %s | %s | %s | %s｜%s | %s｜%s | %s／%s |' % (
            '／'.join('%g' % c for c in leg), four('精英'), four('强玩家·均衡'), burst, four('强玩家·全攻', '精英'),
            four('首领', div=3), f(ttk(t, s)), f(ttk(s, t)), f(ttk(he, b15)), f(ttk(he, b15) / math.sqrt(casts(he))),
            f(ttk(ex, b15)), f(ttk(ex, b16))))
    out('')


WHO_E = (('好手', '好手'), ('精英', '精英'), ('强玩家·均衡', '首领档'))
RES = {True: 'MP', False: 'SP'}


def s12_endure(out):
    out('## 十二、持久力：收和超限（第三版）\n')
    out('规矩：满威力的消耗＝印的消耗 × 位阶档数。只出几成力，效果和消耗同比例折。超限打 x 倍，花 x² 份满威力的消耗。\n')
    out('### 同档\n')
    out('| 小能级 | 谁 | 最强主动满威力的消耗 | 占资源上限 | 放得出几下 | 同档要几下打倒 | 一条资源照满威力打，打得掉同档几条命 | 两倍／三倍／四倍的一下各占资源 | 全压进一下是满威力的几倍 | 全压的一下占同档 HP |')
    out('|---|---|---|---|---|---|---|---|---|---|')
    for k in PICK[2:]:
        for who, label in WHO_E:
            m = make(k, who, V2)
            c, t = casts(m), ttk(m, m)
            fr = 1 / c
            out('| %s | %s | %s %s | %s | %s | %s | %s | %s／%s／%s | ×%.1f | %s |' % (
                nm(m), label, RES[m['magic']], n(m['full']), '%.1f%%' % (100 * fr), f(c), f(t), f(c / t),
                pct(4 * fr), pct(9 * fr), pct(16 * fr), math.sqrt(c), pct(math.sqrt(c) / t)))
    out('')
    out('### 法师（好手）：满威力一下占 MP、放得出几下、全压进一下是几倍\n')
    out('| 小能级 | 最强法术满威力的消耗 | 占 MP 上限 | 放得出几下 | 全压进一下是几倍 |')
    out('|---|---|---|---|---|')
    for k in PICK[2:]:
        m = make(k, '好手', V2, '法师')
        c = casts(m)
        out('| %s | MP %s | %.1f%% | %s | ×%.1f |' % (nm(m), n(m['full']), 100 / c, f(c), math.sqrt(c)))
    out('')


GAPS = ((4, 7), (7, 10), (10, 13), (14, 15), (4, 10), (7, 13), (10, 15))


def s13_gap(out):
    out('## 十三、位阶的碾压：同档，差一个、两个大位阶（第三版）\n')
    out('没算命中对闪避：低一个大位阶的人打高位阶的重甲多半只是擦中（×0.5），打轻甲的多半被闪开，实际比表里更悬殊。\n')
    out('| 低的 → 高的 | 档 | 杀伤：高的一下最强主动占低的 HP | 高的普攻一下占低的 HP | 耐受：低的一下最强主动占高的 HP | 低的要几下打倒高的 | 持久：高的打倒一个低的花资源几成 | 高的一条资源打得倒几个低的 | 低的一条资源全照满威力打出去，占高的 HP | 低的全压进一下，占高的 HP |')
    out('|---|---|---|---|---|---|---|---|---|---|')
    for lo, hi in GAPS:
        for who, label in WHO_E:
            a, b = make(lo, who, V2), make(hi, who, V2)
            dn = land(b, a) / a['hp']
            dn_n = land(b, a, active=False) / a['hp']
            up = land(a, b) / b['hp']
            per_kill = (1 / dn) / casts(b)          # 打倒一个花高的资源几成（几成力花几成，线性）
            out('| %s → %s | %s | %s | %s | %.1f%% | %s | %.1f%% | %s | %s | %s |' % (
                nm(a), nm(b), label, pct(dn), pct(dn_n), 100 * up, f(1 / up), 100 * per_kill, f(1 / per_kill),
                pct(up * casts(a)), pct(up * math.sqrt(casts(a)))))
    out('')
    out('### 天才对上高一阶的人（低的是全攻的强玩家，职业每层 Legend）\n')
    out('| 低的 → 高的 | 他一下占高一阶好手 HP｜好手一下占他 | 他一下占高一阶精英 HP｜精英一下占他 | 他一下占高一阶首领档 HP｜首领档一下占他 | 他的命中对高一阶好手的闪避：重甲／轻甲 |')
    out('|---|---|---|---|---|')

    def hitword(h, dv):
        return '打实' if h >= dv else ('擦中' if dv <= h * 1.3 else '闪开')
    for lo, hi in GAPS[:4]:
        p = make(lo, '强玩家·全攻', V2)
        cells = []
        for who in ('好手', '精英', '强玩家·均衡'):
            e = make(hi, who, V2)
            cells.append('%s｜%s' % (pct(land(p, e) / e['hp']), pct(land(e, p) / p['hp'])))
        eh, el = make(hi, '好手', V2), make(hi, '好手', V2, '轻甲游斗')
        out('| %s → %s | %s | %s／%s |' % (nm(p), nm(eh), ' | '.join(cells), hitword(p['hit'], eh['dv']), hitword(p['hit'], el['dv'])))
    out('')


SECTIONS = [s1_bars, s2_offense, s3_same, s4_cross, s5_poise, s6_rank, s7_misc, s8_panel, s9_roles, s10_alt, s11_legend,
            s12_endure, s13_gap]


def main():
    buf = io.StringIO()

    def out(s=''):
        buf.write(s + '\n')
    only = None
    if '--only' in sys.argv:
        only = {int(x) for x in sys.argv[sys.argv.index('--only') + 1].split(',')}
    for i, fn in enumerate(SECTIONS, 1):
        if only is None or i in only:
            fn(out)
    s = buf.getvalue()
    if '--md' in sys.argv:
        open(sys.argv[sys.argv.index('--md') + 1], 'w', encoding='utf-8').write(s)
    sys.stdout.reconfigure(encoding='utf-8')
    print(s)


if __name__ == '__main__':
    main()
