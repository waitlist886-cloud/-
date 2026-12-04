# 12-05 用户的想法：位阶乘区 N（一点本阶属性的分量），面板写实际分量＝本阶值×N；本阶每 +1 要 实际分量×100 的属性经验（越往上越贵），
# 突破时实际分量不变、本阶值照新位阶折算，满溢储备照新阈值折算；料理照主料的位阶比吃的人高低给。
# 一天三件事（两件“高”一件“中”，做事的属性经验用死数），两顿饭，一夜觉。主属性，本阶上限 30，到 24 以后阈值翻倍。
TIERS=[('启源',1,19,2.5),('共鸣',2,20,3),('灵格',5,40,3.5),('极境',10,40,4),('英雄',20,80,5),('传奇',33.3,100,6)]
Q={'低':50,'中':200,'高':1000,'史诗':5000}
def sim(N, B0, days_tier, food):
    B=B0; xp=0; pot=1.0; day=0
    def thr(): return B*N*100*(2 if B>=24 else 1)
    def grow(amt, cap1=False):
        nonlocal B,xp,pot
        xp+=amt*pot; g=0
        while B<30 and xp>=thr() and not (cap1 and g>=1):
            xp-=thr(); B+=1; pot=max(0.1,pot-0.1); g+=1
    while B<30 and day<days_tier*4:
        day+=1
        for q in ('高','高','中'): grow(Q[q])
        for m in range(2):
            if food=='同档家常':      # 同档主料、家常档：照段给（同档算中），潜力回一成
                grow(Q['中']*N*0.5, cap1=True); pot=min(pot+0.1,1.0) if pot<1 else pot
            elif food=='调和的高两档':  # 宗匠调和、宫廷档：高两档的料 ×2，潜力回三成
                grow(Q['中']*N*4*2*1.5, cap1=True); pot=min(2.0,pot+0.3)
        if pot<1: pot=min(1.0,pot+0.1)
    return day if B>=30 else None, B
for t,N,lv,epl in TIERS:
    days=round(lv*epl/3)
    B0=15 if t=='启源' else {2:15,5:12,10:15,20:15,33.3:18}[N]
    a=sim(N,B0,days,'无'); b=sim(N,B0,days,'同档家常'); c=sim(N,B0,days,'调和的高两档')
    print(f'{t} N={N} 本阶起 {B0} 走完一阶约 {days} 天｜只做事 {a}｜加同档家常饭 {b}｜顿顿宗匠调和高两档 {c}')
