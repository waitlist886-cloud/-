"""改法二：不加护体，PV 改成按比例挡（伤害 × K ÷ (K + PV)），法术那一段照 MIND 算术防（位阶底 + MIND×a + 甲基数×b），同样按比例挡。
  python -I -X utf8 底稿/敌人数值/variant_pv.py"""
import math, sys
sys.path.insert(0, '底稿/敌人数值')
import npc_bench as B

def mv(d, a, b):
    return d['base'] + d['st']['MIND'] * a + B.ARMOR_BASE[d['gear']] * b

def dmg(att, d, active, K, a, b):
    raw, _, why = B.hit_dmg(att, d, active=active)
    if why == '闪开':
        return 0
    if att['magic']:
        return raw * K / (K + mv(d, a, b))
    return raw * K / (K + d['pv'])

def run(K, a, b, P=1.5, Lg=2, label=''):
    B.promote = lambda x, s: 1 + (x - 1) * P ** (s - 1)
    print('==', label)
    for k, ri, si, rn, sn, rep in B.levels():
        A = B.panel(k, '重甲近战', '好手'); G = B.panel(k, '法师', '好手'); D = B.panel(k, '重甲近战', '好手'); DG = B.panel(k, '法师', '好手')
        if ri == 5 and Lg != 2:
            for p in (A, G):
                p['act'] = 1 + (p['act'] - 1) / 2 * Lg
        out = []
        for att, dd, act in ((A, D, False), (A, D, True), (G, D, True), (A, DG, True), (G, DG, True)):
            x = dmg(att, dd, act, K, a, b)
            out.append(str(math.ceil(dd['hp'] / x)) if x > 0 else '—')
        print('%s·%s｜近战打重甲 普攻 %s 主动 %s｜法师打重甲 %s｜近战打法师 %s｜法师打法师 %s' % (rn, sn, *out))
    print()

run(100, 0.5, 0.5, label='K=100，术防 = 位阶底 + MIND×0.5 + 甲基数×0.5')
run(100, 0.5, 0.5, P=1.25, Lg=1.5, label='同上，另把转职复利收到 1.25、传奇化数值 ×1.5')

def run2(K, a, b, P, Lg, label):
    """被动一半进出手（原来就是这样算的）、另一半算成守：受到的伤害 ÷ (1 + 那一半)。"""
    B.promote = lambda x, s: 1 + (x - 1) * P ** (s - 1)
    print('==', label)
    for k, ri, si, rn, sn, rep in B.levels():
        A = B.panel(k, '重甲近战', '好手'); G = B.panel(k, '法师', '好手'); D = B.panel(k, '重甲近战', '好手'); DG = B.panel(k, '法师', '好手')
        if ri == 5 and Lg != 2:
            for p in (A, G, D, DG):
                p['act'] = 1 + (p['act'] - 1) / 2 * Lg
                p['pool'] = 1 + (p['pool'] - 1 - B.SPECIAL_PCT[p['star']]) / 2 * Lg + B.SPECIAL_PCT[p['star']]
        out = []
        for att, dd, act in ((A, D, False), (A, D, True), (G, D, True), (A, DG, True), (G, DG, True)):
            x = dmg(att, dd, act, K, a, b)
            guard = dd['pool'] - B.SPECIAL_PCT[dd['star']]   # 守的那一半，跟出手那一半一样大
            x = x / guard
            out.append(str(math.ceil(dd['hp'] / x)) if x > 0 else '—')
        print('%s·%s｜近战打重甲 普攻 %s 主动 %s｜法师打重甲 %s｜近战打法师 %s｜法师打法师 %s' % (rn, sn, *out))
    print()

run2(100, 0.5, 0.5, 1.5, 2, '比例 PV、术防，加被动一半守（转职复利照旧 1.5、传奇化 ×2）')
run2(100, 0.5, 0.5, 1.25, 1.5, '比例 PV、术防，加被动一半守，转职复利 1.25、传奇化数值 ×1.5')

def run3(K, a, b, P, Lg, gfrac, label):
    B.promote = lambda x, s: 1 + (x - 1) * P ** (s - 1)
    print('==', label)
    for k, ri, si, rn, sn, rep in B.levels():
        A = B.panel(k, '重甲近战', '好手'); G = B.panel(k, '法师', '好手'); D = B.panel(k, '重甲近战', '好手'); DG = B.panel(k, '法师', '好手')
        if ri == 5 and Lg != 2:
            for p in (A, G, D, DG):
                p['act'] = 1 + (p['act'] - 1) / 2 * Lg
                p['pool'] = 1 + (p['pool'] - 1 - B.SPECIAL_PCT[p['star']]) / 2 * Lg + B.SPECIAL_PCT[p['star']]
        out = []
        for att, dd, act in ((A, D, False), (A, D, True), (G, D, True), (A, DG, True), (G, DG, True), (G, D, False)):
            x = dmg(att, dd, act, K, a, b)
            x = x / (1 + (dd['pool'] - 1 - B.SPECIAL_PCT[dd['star']]) * gfrac * 2)
            out.append(str(math.ceil(dd['hp'] / x)) if x > 0 else '—')
        print('%s·%s｜近战打重甲 普攻 %s 主动 %s｜法师打重甲 主动 %s 普攻 %s｜近战打法师 %s｜法师打法师 %s' % (rn, sn, out[0], out[1], out[2], out[5], out[3], out[4]))
    print()

run3(100, 1.0, 1.0, 1.25, 1.5, 0.25, '比例 PV；术防＝位阶底＋MIND＋甲基数；被动四分之一守；转职复利 1.25、传奇化数值 ×1.5')
run3(100, 1.0, 1.0, 1.25, 1.5, 0.0, '同上，被动不拿去守')
