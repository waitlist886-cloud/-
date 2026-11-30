#!/usr/bin/env python3
# 11-30 地图页认地点的第二张表：地图上那 141 处地标以外，卡里有名字的小地方（城区、迷宫的层带、镇边的小迷宫、前传和 1001 年的地点条、
# 聚落支线里的别名）各配一个坐标，从它所属的那处地标取，同一处底下的几处绕着散开一点；再加几片大地方（东陆、西陆、公国岭……）当兜底。
# 用户 11-30：“迷宫纪的卡内地图我觉得可以改成就是根据玩家当前在地图上的实际坐标对照显示？”
# 用法（仓库根上）：python -I -X utf8 底稿/状态栏/大框/make_loc_table.py <全本卡.json> [--show]
# 写 loc_table.json，modules_css.py 读它出样式（[data-loc*="X"] 定 --hx --hy）。卡里添了城区、地点条，拿新卡重跑一回。
import json
import math
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = json.load(open(os.path.join(HERE, 'map_data.json'), encoding='utf-8'))
LANDS = {l['n']: l for l in MAP['lands']}
card = json.load(open(sys.argv[1], encoding='utf-8'))
SHOW = '--show' in sys.argv

# 地标认名字用的键（全名、拆开的段、手写的别名），长的先认
KEY2L = {}
for l in MAP['lands']:
    for k in l['keys'] + l['high']:
        KEY2L.setdefault(k, l['n'])
for l in MAP['lands']:
    for k in l['low']:
        KEY2L.setdefault(k, l['n'])
KEYS = sorted(KEY2L, key=len, reverse=True)
# 正文里提到了不算数的泛词
WEAK = {'大迷宫', '浅层', '安全层', '楼层主', '圣堂', '星冠', '长垒', '阿卡迪亚', '迷宫入口', '王道平原', '红莲', '炉城'}


def land_of(text, skip=()):
    """text 里最先出现的那一处地标（长名先认，同一位置取长的）。"""
    best = None
    for k in KEYS:
        if k in WEAK or KEY2L[k] in skip:
            continue
        i = text.find(k)
        if i >= 0 and (best is None or i < best[0] or (i == best[0] and len(k) > len(best[1]))):
            best = (i, k)
    return KEY2L[best[1]] if best else None


# 城区名里太泛、好几座城都有的，不单认（模型写了城名照旧认城）
GENERIC = {'外环', '内城', '外城', '上城区', '下城', '上层', '中层', '下层', '最深', '主港', '内港', '外港', '鱼市', '内庭', '城门一带', '河岸', '南岸', '北岸', '环湖',
           '湖上', '湖底', '林中', '城北高台', '台地外围', '外围', '海堤', '地下', '上阶', '中环', '内环', '外环棚区', '迷宫外围', '下街', '最外', '城外', '东门外',
           '钟楼以南', '大阶两侧', '大阶中段', '最上', '最高风台', '学术内庭', '堡体深处', '王印区', '旅舍带', '法务村', '家属坊', '伤兵院', '学生宿舍', '档案馆',
           '马厩区', '贵族宿舍', '外来骑士旅舍', '账房区', '水手宿舍', '实验材料街', '军械街', '铠甲工坊', '剧场', '渔民街', '学者旅舍', '使馆区'}
NOT_PLACE = re.compile(r'一天与一年|玩家实用|挂钩|裁定锁|派系|派阀|规矩|关系|怎么演|三方|势力|分法|城外|四支矮人|硬数|补｜')

subs = []   # (名字, 所属地标, 来处)


def add(name, parent, src):
    name = name.strip(' ：:，,。')
    if not name or not parent or len(name) < 2 or name in GENERIC or name in LANDS or name in KEY2L:
        return
    subs.append((name, parent, src))


def split_names(s):
    s = re.sub(r'（[^）]*）|\([^)]*\)', '', s)
    out = []
    for part in re.split(r'[·、，,]|与|和|及', s):
        part = part.strip()
        if part:
            out.append(part)
    return out


for e in card['prompt']['lorebook']:
    t = e.get('content') or ''
    head = t.split('\n', 1)[0]
    body = t[len(head):]
    # 一，城区分层：各圈的标题
    m = re.match(r'#+ 城区分层｜([^（(]+)', head)
    if m:
        city = land_of(m.group(1))
        for line in body.split('\n'):
            h = re.match(r'#{2,3} [一二三四五六七八九十]+[、·][^\n]*', line)
            if not h:
                continue
            txt = re.sub(r'^#{2,3} [一二三四五六七八九十]+[、·]', '', line)
            txt = re.sub(r'（[^）]*）', '', txt)
            if NOT_PLACE.search(txt):
                continue
            txt = txt.split('：', 1)[-1]
            for n in split_names(txt):
                add(n, city, '城区')
        continue
    # 二，迷宫城的层带、镇边的小迷宫：「X·Y（」「X·Y《」
    m = re.match(r'# (?:超大型迷宫城探索｜|中型迷宫探索｜|中小型迷宫探索｜)?([^·｜\s]+)·([^（《\s｜]+)', head)
    if m and m.group(1) in LANDS and not re.search('探索|总览|楼层主|索引|总纲', m.group(2)):
        add(m.group(2).split('·')[-1], m.group(1), '层带')
        continue
    # 三，前传、1001 年的地点和城邦条：标题里的地方，挂到正文头一处提到的地标上
    m = re.match(r'#+ (?:迷宫纪·(?:地点|城邦)｜|地点｜)([^（，\n]+)', head)
    if m:
        names = split_names(m.group(1))
        parent = land_of(m.group(1)) or land_of(body)
        if not parent:
            continue
        for n in names:
            if re.search(r'^(?:的|几样|两边|东边|西边|光复|诸国|西海|黑耀的|海与|极北|极南|东西|内海航道)', n) or len(n) > 8:
                continue
            add(n, land_of(n) or parent, '地点条')
        continue
    # 四，聚落支线的别名（支线标题里有几处用的是旧叫法）
    m = re.match(r'# 地方聚落支线｜([^：:]+)[：:]', head)
    if m and '总则' not in m.group(1):
        n = m.group(1).strip()
        if n not in KEY2L:
            # 跟哪个地标共用的字最多，就是它（同分取名字短的）
            cand = sorted(((len(set(n) & set(k)), -len(k), KEY2L[k]) for k in KEY2L if len(k) <= 7), reverse=True)
            if cand and cand[0][0] >= 2:
                add(n, cand[0][2], '支线别名')

# 认错了、太泛的，拿掉（这几样多是条目标题里的说明字，或者好几座城都有）
DROP = {'西境的旧地', '黑耀南部的山', '曙辉平原的镇', '车站', '海路', '内海', '深处', '低层', '最高层', '塔间', '高年级', '专业设施', '事故层', '正门区', '墙外', '旧战场',
        '风啸', '渊月电网', '列车的总枢纽', '风鸣两片高原', '中央旧战原', '黑耀东境', '雷暴荒地北缘', '门洞底下那一扇门', '原初之森南缘', '巡逻区', '宴会区', '教员区',
        '温室带', '地表街区', '四院区', '墙体内部', '学生生活区', '队伍公告墙', '七重白门之后', '魔神将的军府', '红铜栅栏之后', '倒影里的城心', '电报总站一带'}
subs = [r for r in subs if r[0] not in DROP]
# 正文里没写清挂哪处、或者挂错了的，手定（照各条「在哪里」那一句）
PARENT_FIX = {'金穗公国岭': '苍麦公国岭', '墙下村': '迷宫都市·阿卡迪亚', '归林箭塔': '白碑长垒', '断门': '白碑断门', '雷暴荒地的头一座塔': '雷狱铁城',
              '契约民街区': '烬灭之都', '船医街': '银帆海港'}
subs = [r for r in subs if r[0] not in PARENT_FIX] + [(n, p, '手定') for n, p in PARENT_FIX.items()]
# 地图上没有、离哪一处地标都远的，直接给坐标（百分比，照各条「在哪里」估的）
FIXED = {'白榆城': (77.0, 31.5, '风铃王都·高岚城'), '晶井城旧址': (66.0, 19.0, '冰脊前哨')}

# 同一个名字挂到两处的，不认
by = {}
for n, p, s in subs:
    by.setdefault(n, {}).setdefault(p, s)
uniq = {n: list(ps.items())[0] for n, ps in by.items() if len(ps) == 1}
dup = {n: ps for n, ps in by.items() if len(ps) > 1}
# 一个名字是另一个名字的一截、又挂在别处的，长的那个照留，短的拿掉（免得「旧址」这种半截字到处中）
for n in list(uniq):
    if any(n != o and n in o and uniq[o][0] != uniq[n][0] for o in uniq):
        dup[n] = {uniq[n][0]: uniq[n][1]}
        del uniq[n]

# 绕着所属地标散开：一处地标底下第 i 个，半径 0.45% 起、每圈六个
rows = []
cnt = {}
for n in sorted(uniq, key=lambda n: (uniq[n][0], n)):
    p, src = uniq[n]
    i = cnt.get(p, 0)
    cnt[p] = i + 1
    ring = i // 6
    a = (i % 6) * math.pi / 3 + ring * math.pi / 6
    r = 0.45 + ring * 0.35
    x = round(LANDS[p]['x'] + r * math.cos(a), 2)
    y = round(LANDS[p]['y'] + r * math.sin(a) * 8000 / 5091, 2)
    rows.append({'k': n, 'x': x, 'y': y, 'p': p, 's': src})
for n, (x, y, p) in FIXED.items():
    rows.append({'k': n, 'x': x, 'y': y, 'p': p, 's': '手定'})

# 五，兜底的大片地方：照几处地标的中心算，标「大致在某某一带」
REGIONS = {
    '东陆': ['晨曦帝都·金鸢城', '风铃王都·高岚城', '蔷薇王都·露玫城', '月镜王都·银湖城', '曙辉平原'],
    '西陆': ['烬灭之都', '苍焰角城', '骸钟墓城', '魇镜幻都', '血棘红园'],
    '诸国联邦': ['风铃王都·高岚城', '蔷薇王都·露玫城', '月镜王都·银湖城', '雾铃驿城'],
    '联邦': ['风铃王都·高岚城', '蔷薇王都·露玫城', '月镜王都·银湖城', '雾铃驿城'],
    '公国岭': ['苍麦公国岭', '银鹿公国岭', '晨星公国岭', '蓝湾公国岭'],
    '中央旧战原': ['迷宫都市·阿卡迪亚', '白碑长垒', '灰雨城遗址'],
    '旧战原': ['迷宫都市·阿卡迪亚', '白碑长垒', '灰雨城遗址'],
    '东境': ['渊月长廊', '灰烬门关', '渡鸦监塞'],
    '黑耀东境': ['渊月长廊', '灰烬门关', '渡鸦监塞'],
    '西境': ['骸钟墓城', '深潮蓝堡', '无名碑林'],
    '西海': ['深潮蓝堡', '黯潮军港', '镰月商港'],
    '极北': ['极光冰冠', '亥珀波瑞亚遗址', '终北断谷'],
    '北境': ['化圣雪原', '霜灯堡', '冰脊前哨'],
    '极南': ['南冠寂塔', '琉火坠坛'],
    '南方沙海': ['神陨沙海', '圣骸井', '琉火坠坛'],
    '雷暴荒地': ['雷狱铁城', '赤熔断岭'],
    '王道': ['晨曦帝都·金鸢城', '曙辉平原'],
    '东海': ['银帆海港', '蓝湾公国岭'],
    '内海': ['双月内海'],
}
regs = []
for k, ls in REGIONS.items():
    xs = [LANDS[n]['x'] for n in ls]
    ys = [LANDS[n]['y'] for n in ls]
    regs.append({'k': k, 'x': round(sum(xs) / len(xs), 2), 'y': round(sum(ys) / len(ys), 2)})

json.dump({'subs': rows, 'regions': regs}, open(os.path.join(HERE, 'loc_table.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('小地方', len(rows), '处，挂在', len(cnt), '处地标底下；兜底的大片', len(regs), '处；同名挂两处没收的', len(dup))
by_src = {}
for r in rows:
    by_src[r['s']] = by_src.get(r['s'], 0) + 1
print(by_src)
if SHOW:
    for r in rows:
        print('%-10s %-6s → %s' % (r['k'], r['s'], r['p']))
    print('没收的：', {n: list(ps) for n, ps in dup.items()})
