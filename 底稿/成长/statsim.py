# 启源一档里六维多快碰上限（单项上限 30）。一天三件事、两顿饭、一夜觉。
import sys
CAP=30
def run(food, lilian_mode, softcap=False, food_cap=False, digest=False, days=40, ev_per_level=2.5):
    st=[18,15,15,12,15,12]  # 主属性 STR 18
    xp=[0]*6; pot=[1.0]*6
    lvl=1; prog=0.0; lil=0
    out={}
    def thr(i):
        b=st[i]*100
        if softcap and st[i]>=CAP*0.8: b*=2
        return b
    def add(i,amt):
        if st[i]>=CAP: return
        xp[i]+=amt*pot[i]
        while st[i]<CAP and xp[i]>=thr(i):
            xp[i]-=thr(i); st[i]+=1; pot[i]=max(0.1,pot[i]-0.1)
    for d in range(1,days+1):
        for e in range(3):
            add(0,1000); add(1,200); add(4,200)   # 危险的仗：主 STR 高，DEX、VGR 中
            prog+=1/ev_per_level
            while prog>=1 and lvl<20:
                prog-=1; lvl+=1; lil+= (2 if st[3]>=CAP/2 else 1)
                # 历练点
                if lilian_mode=='exp':   # 灌经验＝阈值六成，全灌主属性
                    while lil>0:
                        add(0,thr(0)*0.6/max(pot[0],0.1)); lil-=1
                elif lilian_mode=='pot':
                    while lil>0:
                        pot[0]=min(2.0,pot[0]+0.15); lil-=1
        daily=[0]*6
        for m in range(2):
            for i in range(6):
                if food=='normal':
                    if i in (0,4): add(i,50); pot[i]=min(2.0,pot[i]+0.1) if pot[i]<1 else pot[i]
                elif food=='crazy':  # 五段、传说档（×2）、十条特性六维全有
                    seg=5
                    if digest: seg=min(seg,3)   # 启源接得住三段
                    amt={3:50,4:200,5:200}[seg]*2
                    if food_cap: amt=min(amt, max(0, thr(i)*0.5-daily[i]))
                    daily[i]+=amt
                    add(i,amt)
                    gain={3:0.1,4:0.25,5:0.25}[seg]*2
                    pot[i]=min(2.0,pot[i]+gain) if pot[i]<2.0 else pot[i]
        for i in range(6):
            if pot[i]<1: pot[i]=min(1.0,pot[i]+0.1)
        if st[0]>=CAP and 'main' not in out: out['main']=d
        if all(s>=CAP for s in st) and 'all' not in out: out['all']=d
        if lvl>=20 and 'lv20' not in out: out['lv20']=d
    return out, st
for name,kw in [('寻常饭·历练灌经验',dict(food='normal',lilian_mode='exp')),
                ('寻常饭·历练只补潜力',dict(food='normal',lilian_mode='pot')),
                ('离谱料理·历练灌经验',dict(food='crazy',lilian_mode='exp')),
                ('离谱料理·历练只补潜力',dict(food='crazy',lilian_mode='pot')),
                ('离谱料理·补潜力·软上限',dict(food='crazy',lilian_mode='pot',softcap=True)),
                ('离谱料理·补潜力·软上限·接得住几段·一天一半',dict(food='crazy',lilian_mode='pot',softcap=True,digest=True,food_cap=True)),
                ('旧系统节奏·寻常饭（一级十件事，无历练）',dict(food='normal',lilian_mode='none',ev_per_level=10)),
                ('旧系统节奏·离谱料理',dict(food='crazy',lilian_mode='none',ev_per_level=10)),]:
    o,s=run(**kw); print(name, o, s)
