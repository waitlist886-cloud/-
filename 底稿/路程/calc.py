import json,math
d=json.load(open('底稿/状态栏/大框/map_data.json',encoding='utf-8'))
P={l['n']:(l['x']*22,l['y']*14) for l in d['lands']}
A=lambda n:[k for k in P if n in k][0]
def dist(a,b):
    (x1,y1),(x2,y2)=P[A(a)],P[A(b)]; return math.hypot(x2-x1,y2-y1)
# 8527 table: (from,to,train_days,walk_days)
T=[('迷宫都市·阿卡迪亚','星坠',1,135),('迷宫都市·阿卡迪亚','星冠圣城',2,330),('迷宫都市·阿卡迪亚','星环魔导',2,360),('迷宫都市·阿卡迪亚','金鸢城',2.2,360),
('迷宫都市·阿卡迪亚','高岚城',3,540),('迷宫都市·阿卡迪亚','汤鳞城',3,540),('迷宫都市·阿卡迪亚','露玫城',4,690),('迷宫都市·阿卡迪亚','银湖城',4,720),('迷宫都市·阿卡迪亚','银帆海港',5,900),
('烬灭之都','骸钟墓城',1.5,195),('烬灭之都','苍焰角城',1.75,210),('烬灭之都','血棘红园',1.75,210),('烬灭之都','掷月城',2,265),('烬灭之都','雷狱铁城',2.2,350),('烬灭之都','魇镜幻都',2.2,350),('烬灭之都','深潮蓝堡',2.2,350),('烬灭之都','黑翼天塔',3.3,400)]
print('route | px | walk/px | train px/day')
for a,b,t,w in T:
    p=dist(a,b); print(f'{a[-4:]}->{b} | {p:.0f} | {w/p:.2f} | {p/t:.0f}')
import statistics
print('walk/px median',statistics.median([w/dist(a,b) for a,b,t,w in T]))
print('east train px/day median',statistics.median([dist(a,b)/t for a,b,t,w in T[:9]]))
print('west train px/day median',statistics.median([dist(a,b)/t for a,b,t,w in T[9:]]))
for a,b in [('阿卡迪亚','金鸢城'),('金鸢城','露玫城'),('迷宫都市·阿卡迪亚','露玫城'),('金鸢城','星纱列车东陆总枢纽'),('星纱列车东陆总枢纽','露玫城'),('曜沙湾','掷月城'),('烬灭之都','晨曦帝都·金鸢城'),('烬灭之都','白碑断门'),('白碑断门','迷宫都市·阿卡迪亚'),('迷宫都市·阿卡迪亚','烬灭之都'),('晨曦帝都·金鸢城','银帆海港'),('魇镜幻都','血棘红园')]:
    print(a,b,round(dist(a,b)))
