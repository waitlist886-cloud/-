import json,math
d=json.load(open('底稿/状态栏/大框/map_data.json',encoding='utf-8'))
P={l['n']:(l['x']*22,l['y']*14) for l in d['lands']}
def A(n): return [k for k in P if n in k][0]
def px(a,b):
    (x1,y1),(x2,y2)=P[A(a)],P[A(b)]; return math.hypot(x2-x1,y2-y1)
KM=19; WALK=0.82
def fmt(days):
    if days<1: return '半天' if days<=0.6 else '大半天到一天'
    if days<10: 
        r=round(days*2)/2
        return (f'{int(r)}天' if r==int(r) else f'{int(r)}天半')
    if days<45: return f'{round(days/10*2)/2:g}旬'.replace('.5旬','旬半')
    m=days/30
    if m<12: return f'{round(m*2)/2:g}个月'
    return f'{round(m/12*2)/2:g}年'
# east rail lines (proposal)
E={('阿卡迪亚','星坠'),('星坠','金鸢城'),('金鸢城','星纱列车东陆总枢纽'),('星纱列车东陆总枢纽','银帆海港'),
   ('阿卡迪亚','星冠圣城'),('星冠圣城','星环魔导'),('星冠圣城','高岚城'),('高岚城','银湖城'),
   ('星纱列车东陆总枢纽','露玫城'),('星纱列车东陆总枢纽','雾铃驿城'),('金鸢城','白鸢骑士城'),('金鸢城','金穗王仓城'),('白鸢骑士城','熔铁炉心'),('露玫城','蔷薇铁卫城'),('星环魔导','汤鳞城'),('雾铃驿城','高岚城'),('星纱列车东陆总枢纽','星冠圣城')}
import heapq
G={}
for a,b in E:
    G.setdefault(a,[]).append((b,px(a,b))); G.setdefault(b,[]).append((a,px(a,b)))
def rail(a,b):
    # dijkstra on px, count transfers approx = number of hub changes (nodes with deg>2 passed where line changes) -> approximate by hops-1 over 2
    dist={a:(0,[a])}; pq=[(0,a,[a])]; seen=set()
    while pq:
        dd,u,path=heapq.heappop(pq)
        if u in seen: continue
        seen.add(u)
        if u==b: return dd,path
        for v,w in G.get(u,[]):
            heapq.heappush(pq,(dd+w,v,path+[v]))
    return None
LINES=[['阿卡迪亚','星坠','金鸢城','星纱列车东陆总枢纽','银帆海港'],['阿卡迪亚','星冠圣城','星环魔导','汤鳞城'],['星冠圣城','高岚城','银湖城'],['星纱列车东陆总枢纽','露玫城','蔷薇铁卫城'],['星纱列车东陆总枢纽','雾铃驿城','高岚城'],['星纱列车东陆总枢纽','星冠圣城'],['金鸢城','白鸢骑士城','熔铁炉心'],['金鸢城','金穗王仓城']]
def transfers(path):
    t=0; cur=None
    for i in range(len(path)-1):
        seg={path[i],path[i+1]}
        ln=[k for k,L in enumerate(LINES) if any({L[j],L[j+1]}==seg for j in range(len(L)-1))][0]
        if cur is not None and ln!=cur: t+=1
        cur=ln
    return t
pairs=[('阿卡迪亚','金鸢城'),('阿卡迪亚','露玫城'),('金鸢城','露玫城'),('阿卡迪亚','星冠圣城'),('阿卡迪亚','星环魔导'),('阿卡迪亚','高岚城'),('阿卡迪亚','银湖城'),('阿卡迪亚','银帆海港'),('阿卡迪亚','汤鳞城'),('阿卡迪亚','星坠'),
('金鸢城','星冠圣城'),('金鸢城','星环魔导'),('金鸢城','高岚城'),('金鸢城','银湖城'),('金鸢城','银帆海港'),('金鸢城','雾铃驿城'),('金鸢城','白鸢骑士城'),('金鸢城','金穗王仓城'),('金鸢城','熔铁炉心'),
('露玫城','银帆海港'),('露玫城','银湖城'),('露玫城','高岚城'),('露玫城','熔铁炉心'),('高岚城','银湖城'),('高岚城','雾铃驿城'),('星冠圣城','星环魔导'),('银湖城','银帆海港')]
rows=[]
for a,b in pairs:
    p=px(a,b); walk=p*WALK
    r=rail(a,b); rp,path=r; tr=transfers(path)
    train=0.3+rp/210+0.5*tr
    rows.append((a,b,round(p),round(p*KM,-2),fmt(walk),round(train,1),tr,'→'.join(x.replace('星纱列车东陆总枢纽','总枢纽').replace('迷宫都市·','') for x in path),fmt(walk/65),fmt(walk/40),fmt(walk/4)))
west=[('烬灭之都','白碑断门'),('烬灭之都','掷月城'),('掷月城','曜沙湾'),('烬灭之都','镰月商港'),('烬灭之都','渊月列车总枢纽'),('魇镜幻都','血棘红园'),('烬灭之都','黑翼天塔')]
for a,b in west:
    p=px(a,b); walk=p*WALK; train=0.3+p/170
    rows.append((a,b,round(p),round(p*KM,-2),fmt(walk),round(train,1),0,'直线',fmt(walk/65),fmt(walk/40),fmt(walk/4)))
for r in rows: print('|'.join(map(str,r)))
# cross
a=px('烬灭之都','白碑断门'); b=px('白碑断门','迷宫都市·阿卡迪亚')
print('烬灭->阿卡迪亚 rail', 0.3+a/170, '+断门3天 +断门到阿卡迪亚', b)
print('烬灭->金鸢', 0.3+a/170+3+0.3+(px('阿卡迪亚','星坠')+px('星坠','金鸢城'))/210)
print('烬灭->露玫', 0.3+a/170+3+0.3+rail('阿卡迪亚','露玫城')[0]/210+0.5)
print('hub x vs 金鸢 x', P[A('总枢纽')], P[A('金鸢城')])
