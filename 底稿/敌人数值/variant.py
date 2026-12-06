"""改法试算：HP、架势乘位阶护体系数 K；转职复利（超出 ×1 的那一截每阶 ×P）和传奇化的数值倍数 Lg 收一点。
  python -I -X utf8 底稿/敌人数值/variant.py"""
import math, sys
sys.path.insert(0, '底稿/敌人数值')
import npc_bench as B

def run(K, P, Lg, label):
    orig_promote = B.promote
    B.promote = lambda x, s: 1 + (x - 1) * P ** (s - 1)
    rows = []
    for k, ri, si, rn, sn, rep in B.levels():
        a = B.panel(k, '重甲近战', '好手'); g = B.panel(k, '法师', '好手'); d = B.panel(k, '重甲近战', '好手')
        if ri == 5:   # 传奇化：panel 里写死 ×2，这里换成 Lg
            for p in (a, g):
                p['act'] = 1 + (p['act'] - 1) / 2 * Lg
                p['pool'] = 1 + (p['pool'] - 1 - B.SPECIAL_PCT[p['star']]) / 2 * Lg + B.SPECIAL_PCT[p['star']]
        hp = d['hp'] * K[ri]
        out = []
        for att, act in ((a, False), (a, True), (g, True)):
            raw, dmg, why = B.hit_dmg(att, d, active=act)
            out.append(math.ceil(hp / dmg) if dmg > 0 else 0)
        rows.append('%s·%s HP %d：普攻 %s 下｜主动 %s 下｜法师主动 %s 下' % (rn, sn, hp, *out))
    B.promote = orig_promote
    print('==', label); print('\n'.join(rows)); print()

run([1, 1, 1, 1, 1, 1], 1.5, 2, '现行')
run([1, 1, 1.5, 2.5, 5, 10], 1.5, 2, '只加护体 K=1/1/1.5/2.5/5/10')
run([1, 1, 1.5, 2.5, 5, 10], 1.25, 1.5, '护体 K=1/1/1.5/2.5/5/10，转职复利 1.25，传奇化数值 ×1.5')
run([1, 1, 1.5, 2, 4, 8], 1.25, 1.5, '护体 K=1/1/1.5/2/4/8，转职复利 1.25，传奇化数值 ×1.5')

def examples_v(K, P, Lg):
    B.promote = lambda x, s: 1 + (x - 1) * P ** (s - 1)
    def legendize(p):
        if p['k'] >= 15:
            p['act'] = 1 + (p['act'] - 1) / 2 * Lg
            p['pool'] = 1 + (p['pool'] - 1 - B.SPECIAL_PCT[p['star']]) / 2 * Lg + B.SPECIAL_PCT[p['star']]
        return p
    def hpk(p):
        p['hp'] = p['hp'] * K[[x[1] for x in B.levels()][p['k']]]
        return p
    Kp = hpk(B.kesper())
    pas = B.JOB_PASSIVE[1] * P ** 3 + B.JOB_PASSIVE[2] * P ** 2 + B.JOB_PASSIVE[3] * P + B.JOB_PASSIVE[4]
    Kp['pool'] = 1 + 0.40 + pas / 2
    Lp = hpk(legendize(B.panel(15, '重甲近战', '精英', lvl=210))); Lp['outer'] = 1; Lp['crit'] = 1
    H = hpk(B.panel(13, '重甲近战', '精英', lvl=165)); H['outer'] = 1; H['crit'] = 1
    rows = []
    for a, d, lab, act in ((Kp, Lp, '凯斯珀（英雄 199）→ 撼世精英', True), (Lp, Kp, '撼世精英 → 凯斯珀', True),
                           (Kp, H, '凯斯珀 → 铸史精英（英雄 165）', True), (H, Kp, '铸史精英 → 凯斯珀', True)):
        raw, dmg, why = B.hit_dmg(a, d, active=act, outer=a.get('outer', 1), crit=a.get('crit', 1))
        rows.append('%s：%s，落到 HP %d，对方 HP %d，%s 下' % (lab, why, dmg, d['hp'], math.ceil(d['hp'] / dmg) if dmg else '打不动'))
    for b in ('中等', '拉满'):
        P30 = B.player(4, b)
        raw, dmg, why = B.hit_dmg(P30, Kp, outer=P30['outer'], crit=P30['crit'])
        rows.append('LVL30 玩家（%s）→ 凯斯珀：%s' % (b, why))
        raw, dmg, why = B.hit_dmg(P30, Kp, outer=P30['outer'], crit=P30['crit'], aoe=True)
        rows.append('LVL30 玩家（%s）的范围技 → 凯斯珀：%s，落到 HP %d，对方 HP %d' % (b, why, dmg, Kp['hp']))
    print('== 改后越阶'); print('\n'.join(rows))

examples_v([1, 1, 1.5, 2.5, 5, 10], 1.25, 1.5)
