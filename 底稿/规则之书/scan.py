#!/usr/bin/env python3
# 12-03 规则之书·扫描做笔记：照清点把全本卡的世界书一块一块切包，交 Gemini 读原文写笔记，收稿核有没有漏条。
#   python -I -X utf8 底稿/规则之书/scan.py cut [--all]    切包（默认只切规矩、器物、真相三块），写 包/<包名>.md 和 包/_表.json
#   python -I -X utf8 底稿/规则之书/scan.py run [-j 4] [包名…]   交 agy（gemini-4-carbon-high），笔记写到 笔记/<包名>.md；写过的跳过
#   python -I -X utf8 底稿/规则之书/scan.py recv [包名…]   核：每条都有一节、档写得对；印每包漏了哪几条
#   python -I -X utf8 底稿/规则之书/scan.py stat           各块几包、写完几包
# 包是生成的（不进库），笔记进库。卡重打以后条目的序号会变，笔记里每节另带标题，照标题认。
import collections
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')
PACK = os.path.join(HERE, '包')
OUT = os.path.join(HERE, '笔记')
NL = chr(10)

# 块 → (包名前缀, 一包几字, 门类…)。门类是文件夹名去掉序号和纪名以后剩下的那一截（inventory.py 同一个算法）
BLOCKS = [
    ('规矩', 'A', 150000, ['规则', '规则补丁', '数值、位阶与成长', '命路与伟业', '种族、血脉与寿命', '职业、魔法与科技', '魔法', '货币、装备与制作', '队伍、关系与羁绊',
                           '公会、迷宫与探索', '旅行、城镇与医疗', '旅行与路程', '委托、奖励与结算', '同行、旅伴与队伍', '世界时钟与自转', '常驻与时钟', '公开历史与纪年',
                           '思想与技艺', '奥尔德兰｜生活技能', '命星与天赋｜机制', '大陆总览与场景', '风土', '玩家建档与主权']),
    ('器物', 'B', 200000, ['宝物志', '装备与名器']),
    ('势力', 'C', 200000, ['势力', '势力、政体与法度', '城邦', '帝国史', '律法与官', '谱系']),
    ('地方', 'D', 200000, ['地点', '城市、据点与设施', '自然地理与遗址', '禁区与迷宫', '大型自然区探索', '迷宫与案子', '遗迹与案子']),
    ('神龙魔物', 'E', 200000, ['神谱', '真龙志', '魔物与首领', '怪物生态与史诗战', '魔兽与灾祸', '史诗战对手']),
    ('神域', 'H', 150000, ['神祇、魔王与龙权']),   # 底卡 04：神域的规矩、七柱七十二域、今天的几位，世界观那一章要用
    ('史事风物', 'F', 200000, ['战役', '风物', '传唱', '碑', '生活技能']),
    ('真相', 'G', 200000, ['隐藏真相与终局']),
]
# 第三版方向稿收回了范围：只扫这三块。别的四块（势力、地方、神龙魔物、史事风物）书里只写“类”，名词表从标题抽，cut --all 才切
ACTIVE = ('规矩', '器物', '真相', '神域')
INDEX_ONLY = ['旅伴', '人物', '传奇', '凡世至强与传奇', '人物与旅途同行', '任务与本地人物', '羁绊', '人物羁绊剧情', '时段主线', '支线', '主城三幕主线', '高危区域探索主线',
              '地区五幕主线', '地方聚落支线', '委托', '命星', '命星与天赋｜Art', '命星与天赋｜Passive', '命星与天赋｜Special', '命星与天赋｜Ability']
ERAS = ['月银纪', '纷争纪', '山铜纪', '迷宫纪']

BRIEF = '''# 派活说明：给《规则之书》扫描世界书、做笔记

你在帮一张日式西幻 JRPG 角色卡（奥尔德兰）做一本给玩家看的“规则之书”。这一步只做笔记，不写成稿。下面“原文”是卡里世界书的一批条目，是写给主持游戏的 AI 看的。请一条一条读，给每一条写一节笔记，供后面的人照笔记给玩家写说明。

## 笔记的样子（每条一节，格式一个字不要改）

```
## #序号｜标题
- 类：规矩／概念／器物／势力／国家／地方／神／龙／魔物／战役／风物／配方／历法／其他（挑一个）
- 纪：月银纪／纷争纪／山铜纪／迷宫纪前传／迷宫纪1001／通用（照原文管的年代；跨几纪的写通用）
- 档：明面／剧透／真相／不收（挑一个，规矩见下）
- 一句：它是什么。一句话，三十字以内。
- 要点：玩家用得上的东西，三到八条，条与条之间用｜隔开。规矩怎么用、数字、做得到什么、要付什么、在哪里碰得到。数字和专名照原文抄。
- 剧透点：这一条里属于剧透的那几句（见下），没有就写“无”。
- 别名：玩家可能拿来搜它的别的叫法，用｜隔开，没有写“无”。
- 相关：原文里点到的别的条目、人、地方、器物的名字，用｜隔开，至多八个。
```

“#序号｜标题”照原文每条开头那一行原样抄（序号是数字）。

## 档怎么定

- **明面**：世界里的人大多知道，或者玩家手册本来就该写的。规矩、数值、这样东西做得到什么、一家势力是谁、一处地方什么样、一位神管什么。
- **剧透**：整条主要在讲结局的才标剧透（某人怎么死的、某条主线怎么收场、某位神怎么陨落的、某件器物最后落在谁手里）。一条里只有几句是这样的，档照旧写明面，把那几句放进“剧透点”。
- **真相**：世界的底。原初与四位执政的真面目、太古史被藏起来的那一层、十兆背后是谁、那一位不能点名的恶神的事、迷宫和井到底是什么。整条讲这些的标真相；别的条里碰到一两句，放进“剧透点”并在句首写（真相）。
- **不收**：整条都是写给 AI 的运行规矩（怎么输出格式、怎么裁定、什么时候醒），对玩家没有内容。

## 不抄进笔记的

- 原文里写给 AI 的话：【调用】那一行、“裁定锁”“锁：”“使用规则”“只给 AI”“AI 不……”这些句子，“玩家不在场照正史……”这类主持口径。
- 那一位恶神的名字。原文要是点了名，笔记里一律写“那一位恶神”。

## 别的规矩

1. 一条原文一节，不漏、不并、不调次序。原文很短也要写一节。
2. 只写原文里有的。不解释、不补设定、不评价。拿不准的照抄原句。
3. 专有名词照原文，不换成白话（命星、金血、曜、渊染、旅印、凝名这些都原样）。
4. 用平常的现代白话写要点，句子短。不用破折号。
5. 不许运行任何终端命令。只读这一个文件，只写指定的那一个笔记文件。

## 原文

'''


def kind(folder):
    k = re.sub(r'^\d+·', '', folder)
    return re.sub(r'^(月银纪|纷争纪|山铜纪|迷宫纪)｜', '', k)


def era(folder):
    for k in ERAS:
        if k in folder:
            return k
    return '通用'


def title(e):
    for l in e['content'].split(NL):
        l = l.strip()
        if l:
            return re.sub(r'^#+\s*', '', l)[:60]
    return ''


def entries():
    lb = json.load(open(CARD, encoding='utf-8'))['prompt']['lorebook']
    out = []
    for i, e in enumerate(lb):
        if 'content' not in e:
            continue
        f = e.get('folder') or ''
        k, t = kind(f), title(e)
        if t.startswith('遗物'):   # 遗物的原主那几批放在传奇、人物的文件夹里（73 条上下），是器物，归器物那一块
            k = '装备与名器'
        out.append({'i': i, 'folder': f, 'kind': k, 'era': era(f), 'title': t, 'text': e['content']})
    return out


def cmd_cut(a):
    es = entries()
    os.makedirs(PACK, exist_ok=True)
    for fn in os.listdir(PACK):
        os.remove(os.path.join(PACK, fn))
    table = {}
    seen = set()
    for name, pre, limit, kinds in BLOCKS:
        if name not in ACTIVE and '--all' not in a:
            continue
        mine = [e for e in es if e['kind'] in kinds]
        seen.update(e['i'] for e in mine)
        # 同一门类、同一纪的挨着放
        mine.sort(key=lambda e: (kinds.index(e['kind']), e['era'], e['i']))
        packs, cur, n = [], [], 0
        for e in mine:
            if cur and (n + len(e['text']) > limit or len(cur) >= 50):   # 一包至多五十条：试跑三十条写了十三分钟、七万字节，再多怕写不完
                packs.append(cur)
                cur, n = [], 0
            cur.append(e)
            n += len(e['text'])
        if cur:
            packs.append(cur)
        for k, p in enumerate(packs):
            key = '%s%02d_%s' % (pre, k + 1, name)
            body = BRIEF + (NL + NL).join('======== #%d｜%s ========%s（文件夹：%s）%s%s' % (e['i'], e['title'], NL, e['folder'], NL, e['text']) for e in p) + NL
            open(os.path.join(PACK, key + '.md'), 'w', encoding='utf-8', newline=NL).write(body)
            table[key] = [[e['i'], e['title'], e['folder']] for e in p]
        print('%-6s %4d 条 %6.1f 万字 %2d 包' % (name, len(mine), sum(len(e['text']) for e in mine) / 10000, len(packs)))
    left = collections.Counter(e['kind'] for e in es if e['i'] not in seen and e['kind'] not in INDEX_ONLY)
    print('不扫的门类（给 AI 的运行条目）：', dict(left))
    json.dump(table, open(os.path.join(PACK, '_表.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('包', len(table))


def table():
    return json.load(open(os.path.join(PACK, '_表.json'), encoding='utf-8'))


HEAD = re.compile(r'^## #(\d+)｜', re.M)
LV = ('明面', '剧透', '真相', '不收')


def check(key, rows=None):
    """→ (写了几条, 漏的序号, 档写错的序号)"""
    rows = rows or table()[key]
    f = os.path.join(OUT, key + '.md')
    if not os.path.exists(f):
        return 0, [r[0] for r in rows], []
    s = open(f, encoding='utf-8').read()
    got = {}
    ms = list(HEAD.finditer(s))
    for k, m in enumerate(ms):
        got[int(m.group(1))] = s[m.end():ms[k + 1].start() if k + 1 < len(ms) else len(s)]
    miss = [r[0] for r in rows if r[0] not in got]
    bad = []
    for i, body in got.items():
        m = re.search(r'^- 档：\s*(\S+)', body, re.M)
        if not m or not m.group(1).startswith(LV) or '- 一句：' not in body or '- 要点：' not in body:
            bad.append(i)
    return len(got), miss, bad


def done(key):
    rows = table()[key]
    n, miss, _ = check(key, rows)
    return n and len(miss) <= max(1, len(rows) // 50)


def one(key):
    if done(key):
        return key, '已有'
    os.makedirs(OUT, exist_ok=True)
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    src = os.path.join(PACK, key + '.md').replace(os.sep, '/')
    dst = os.path.join(OUT, key + '.md').replace(os.sep, '/')
    msg = ('读 %s 这一个文件，照开头的派活说明给“原文”里每一条写一节笔记，全部写进 %s 这一个文件（一共 %d 条，一条不能漏）。'
           '不许运行任何终端命令，只读这一个文件，只写这一个文件。写完只回一句“写好了”。') % (src, dst, len(table()[key]))
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(HERE, '_日志'), exist_ok=True)
    open(os.path.join(HERE, '_日志', key + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    n, miss, bad = check(key)
    return key, '写了 %d 条，漏 %d，格式不对 %d' % (n, len(miss), len(bad))


def cmd_run(a):
    j = int(a[a.index('-j') + 1]) if '-j' in a else 4
    t = table()
    keys = [k for k in a if k in t] or sorted(t)
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, keys):
            print(k, r, flush=True)


def cmd_recv(a):
    t = table()
    keys = [k for k in a if k in t] or sorted(t)
    lv = collections.Counter()
    tot = [0, 0, 0, 0]
    for k in keys:
        n, miss, bad = check(k, t[k])
        tot[0] += len(t[k]); tot[1] += n; tot[2] += len(miss); tot[3] += len(bad)
        f = os.path.join(OUT, k + '.md')
        if os.path.exists(f):
            for m in re.finditer(r'^- 档：\s*(\S\S)', open(f, encoding='utf-8').read(), re.M):
                lv[m.group(1)] += 1
        if not n:
            print('%-14s 没写' % k)
        elif miss or bad:
            print('%-14s %d／%d 条，漏 %s，格式不对 %s' % (k, n, len(t[k]), miss[:12], bad[:12]))
        else:
            print('%-14s %d 条齐' % (k, n))
    print('合计 原文 %d 条，笔记 %d 节，漏 %d，格式不对 %d；档：%s' % (tot[0], tot[1], tot[2], tot[3], dict(lv)))


def cmd_stat(a):
    t = table()
    by = collections.OrderedDict()
    for k in sorted(t):
        d = by.setdefault(k[0], [0, 0, 0])
        d[0] += 1
        d[1] += bool(done(k))
        d[2] += len(t[k])
    name = {b[1]: b[0] for b in BLOCKS}
    for k, d in by.items():
        print('%s %-6s %2d 包，写完 %2d，%4d 条' % (k, name[k], d[0], d[1], d[2]))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'stat': cmd_stat}[sys.argv[1]](sys.argv[2:])
