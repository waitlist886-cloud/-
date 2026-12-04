# statsim3 的续：料理主要推潜力（潜力就是做事的倍率，封顶两倍），直接给的属性经验一顿一维至多这一维阈值的 frac。
TIERS=[('启源',1,19,2.5,15),('共鸣',2,20,3,15),('灵格',5,40,3.5,12),('极境',10,40,4,15),('英雄',20,80,5,15),('传奇',33.3,100,6,18)]
Q={'低':50,'中':200,'高':1000}
def sim(N,B0,days_tier,food,frac):
    B=B0; xp=0; pot=1.0; day=0
    def thr(): return B*N*100*(2 if B>=24 else 1)
    def grow(amt):
        nonlocal B,xp,pot
        xp+=amt
        while B<30 and xp>=thr():
            xp-=thr(); B+=1; pot=max(0.1,pot-0.1)
    while B<30 and day<days_tier*4:
        day+=1
        for q in ('高','高','中'): grow(Q[q]*pot)
        for m in range(2):
            if food=='同档家常':
                grow(min(Q['中']*N*0.5, thr()*frac)); pot=min(pot+0.1,1.0) if pot<1 else pot
            elif food=='调和的高两档':
                grow(min(Q['中']*N*12, thr()*frac)); pot=min(2.0,pot+0.3)
        if pot<1: pot=min(1.0,pot+0.1)
    return day if B>=30 else None
for frac in (0.2,0.1):
    print('一顿一维至多阈值的',frac)
    for t,N,lv,epl,B0 in TIERS:
        days=round(lv*epl/3)
        print(f'  {t} 走完一阶约 {days} 天｜只做事 {sim(N,B0,days,"无",frac)}｜同档家常 {sim(N,B0,days,"同档家常",frac)}｜顿顿调和高两档 {sim(N,B0,days,"调和的高两档",frac)}')
