# 各档：主属性在这一阶什么时候碰上限，对比 LVL 什么时候走到这一阶顶上。
TIERS=[('启源',15,30,19,2.5),('共鸣',30,60,20,3),('灵格',60,150,40,3.5),('极境',150,300,40,4),('英雄',300,600,80,5),('传奇',600,999,100,6)]
def run(rel, mode, food='normal', softcap=True, start=None, cap=None, levels=None, epl=None):
    a=start; xp=0; pot=1.0; ev=0; days=0
    total_ev=levels*epl
    lvl_day=total_ev/3
    def thr():
        b=a*100
        if softcap and a>=cap*0.8: b*=2
        return b
    capday=None
    while days<lvl_day*3 and a<cap:
        days+=1
        for e in range(3):
            if mode=='abs': amt=1000 if e<2 else 200
            else: amt=(rel['高'] if e<2 else rel['中'])*a*100
            xp+=amt*pot
            while a<cap and xp>=thr(): xp-=thr(); a+=1; pot=max(0.1,pot-0.1)
        # 饭：寻常 +10% 潜力一回；离谱：潜力 +50%（封顶 200%）
        if food=='normal': pot=min(max(pot,pot+0.1),1.0) if pot<1 else pot
        else: pot=min(2.0,pot+0.5)
        if pot<1: pot=min(1.0,pot+0.1)   # 睡一觉
        if a>=cap and capday is None: capday=days
    return capday, round(lvl_day), a
REL={'中':0.15,'高':0.4}
for t,s,c,lv,epl in TIERS:
    r1=run(None,'abs',start=s,cap=c,levels=lv,epl=epl)
    r2=run(REL,'rel',start=s,cap=c,levels=lv,epl=epl)
    r3=run(REL,'rel',food='crazy',start=s,cap=c,levels=lv,epl=epl)
    print(t,'这一阶走完约',r1[1],'天｜死数：碰上限第',r1[0],'天 到',r1[2],'｜照比例：',r2[0],r2[2],'｜照比例＋天天潜力拉满：',r3[0],r3[2])
