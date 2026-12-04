# 12-05 用户：潜力不封顶（学 Elin、Elona），超过 100% 的那一截随时间自然落回 100%。
# 试几种衰减：每睡一觉，超过 100 的那一截掉 d。料理一顿回的潜力照段（同档家常 +10，宗匠调和高两档传说档 +100）。
TIERS=[('启源',1,19,2.5,15),('共鸣',2,20,3,15),('灵格',5,40,3.5,12),('极境',10,40,4,15)]
Q={'高':1000,'中':200}
def sim(N,B0,days_tier,food,d,frac=0.1):
    B=B0; xp=0; pot=1.0; day=0; peak=1.0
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
            if food=='家常': grow(min(Q['中']*N*0.5,thr()*frac)); pot+=0.10
            elif food=='离谱': grow(min(Q['中']*N*12,thr()*frac)); pot+=1.00
        peak=max(peak,pot)
        if pot>1: pot=1+(pot-1)*(1-d)
        elif pot<1: pot=min(1.0,pot+0.1)
    return (day if B>=30 else None), round(peak*100)
for d in (0.2,0.3,0.5):
    print('每睡一觉，超过 100 的那一截掉',int(d*100),'%')
    for t,N,lv,epl,B0 in TIERS:
        days=round(lv*epl/3)
        a=sim(N,B0,days,'家常',d); b=sim(N,B0,days,'离谱',d)
        print(f'  {t} 走完一阶 {days} 天｜同档家常 满于第 {a[0]} 天、潜力最高 {a[1]}%｜顿顿调和高两档 满于第 {b[0]} 天、潜力最高 {b[1]}%')
