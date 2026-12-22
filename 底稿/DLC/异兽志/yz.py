#!/usr/bin/env python3
# 《异兽志》两卷的内容（12-22 起）。名单、规则、口气是主会话定的，条目 Gemini 写，主会话收。
#   python -I -X utf8 底稿/DLC/异兽志/yz.py cut [份…]            照 名单_*.md 写 包/<份>.md
#   python -I -X utf8 底稿/DLC/异兽志/yz.py run [-j 3] [份…]     交 agy，成稿 成稿/<份>.md（写过的跳过）
#   python -I -X utf8 底稿/DLC/异兽志/yz.py recv [份…] [-v]      机器核：条数、栏目、标点、禁词、字数、触发、名单里的词在不在
#   python -I -X utf8 底稿/DLC/异兽志/yz.py show <份> [名]       看一份或其中一条
#   python -I -X utf8 底稿/DLC/异兽志/yz.py place [--write]      核过的连同 规则层.md 写进 底卡新条目_四纪大框/异兽*.md（文件夹 70 本地卷、71 来客卷）
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
NL = chr(10)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
PACK, OUT, LOG = (os.path.join(HERE, x) for x in ('包', '成稿', '_日志'))
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')
DEST = os.path.join(ROOT, '底卡新条目_四纪大框')
VOL = {'本地卷': ('70·迷宫纪｜异兽志', '异兽志'), '来客卷': ('71·迷宫纪｜异兽来客', '异兽来客')}
FIELDS = ['在哪', '样子', '怪规矩', '跟人', '考察', '养不养得', '打起来', '吃得了吗', '一桩事']
# 各份要带的现成条目（标题正则），给写手看世界的样子
MAT = {
    '亚龙甲': r'^## 图鉴｜龙属|^## 飞龙九大类|^## 迷宫纪·图鉴｜魔宠与坐骑·联邦|大型自然区探索｜(?:风啸高原|神陨沙海|赤熔断岭)',
    '亚龙乙': r'^## 图鉴｜龙属|大型自然区探索｜(?:雾镜湿地|双月内海|圣印湖|金鸢河)|^## 蔷薇王都·露玫城',
    '巨人': r'^## 图鉴｜巨类|大型自然区探索｜(?:霜眠群峰|静霜北岭|星落群岛|灰契河)|^## 银帆海港|^## 鹭影泊',
    '林子与草木': r'大型自然区探索｜(?:原初之森|翠冠林海|曜冠山脉)|^## 原初之森·碧穹王庭|^## 图鉴｜草木与菌',
    '水边与海': r'大型自然区探索｜(?:星镜大湖|双月内海|月潮内海|赤盐内海|雾镜湿地|星落群岛|化圣雪原)|^## 图鉴｜水族与海兽',
    '天上与路上': r'大型自然区探索｜(?:风啸高原|风铃天池|神陨沙海|灰烬高原|星冠丘陵)|^## 图鉴｜(?:翼兽与飞禽|妖精与精怪)|^## 星冠圣城',
    '难惹的': r'大型自然区探索｜(?:赤熔断岭|灰烬高原|霜眠群峰|曜冠山脉|雾镜湿地)|^## 图鉴｜(?:走兽|王种与遗种)|^## 骸钟墓城',
    '北欧线': r'大型自然区探索｜(?:静霜北岭|化圣雪原|霜眠群峰|原初之森|霜羽河)|^## 雪歌城',
    '生态': r'大型自然区探索｜(?:原初之森|翠冠林海|风啸高原|静霜北岭|雾镜湿地|双月内海|神陨沙海|赤熔断岭)|怪物生态总则|冒险者生态·迷宫纪1001年',
    '考察委托': r'^## 蔷薇王都·露玫城|^## 银帆海港|^## 星冠圣城|大型自然区探索｜(?:星镜大湖|圣印湖|神陨沙海|原初之森)|^# 委托·等级与报酬速查',
}
# 来客卷各份要带的查证（调研/<字母>.md），给写手看原作里到底怎样
REP = {'会魔法的那一家': 'F', '守着年头的那一家': 'G', '七色的那一家': 'H', '雪山的那一家': 'I', '串门甲': 'J', '串门乙': 'J', '老家的兽': 'K'}
SCENE = {'生态', '考察委托', '来客活事件'}   # 栏目不照 FIELDS 的几份


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def han(s):
    return len(re.findall(r'[一-鿿]', s))


def lists():
    """{份: (卷, 说明, [(名, [触发], 在哪, 牌子, 档, 定死的)])}"""
    d = {}
    for v in VOL:
        p = os.path.join(HERE, '名单_%s.md' % v)
        if not os.path.exists(p):
            continue
        cur = None
        for ln in read(p).split(NL):
            m = re.match(r'^## 份：(\S+)', ln)
            if m:
                cur = m.group(1); d[cur] = (v, [], []); continue
            if cur is None:
                continue
            c = ln.split('｜')
            if len(c) == 6:
                d[cur][2].append((c[0].strip(), [x for x in c[1].split('、') if x], c[2], c[3], c[4], c[5]))
            elif ln.strip():
                d[cur][1].append(ln.strip())
    return d


_LB = None


def lb():
    global _LB
    if _LB is None:
        _LB = [(e.get('folder', ''), (e.get('content') or '').strip()) for e in json.load(open(CARD, encoding='utf-8'))['prompt']['lorebook']]
    return _LB


def material(pat, cap=2600):
    out = []
    for f, t in lb():
        if re.search('月银纪|纷争纪|山铜纪', f) or not re.search(pat, t.split(NL)[0]):
            continue
        out.append(t if len(t) <= cap else t[:cap] + NL + '（后面略）')
    return out


def rules_of(v):
    t = read(os.path.join(HERE, '规则层.md'))
    i = t.index(NL + '# ' + v + NL)
    j = t.find(NL + '# ', i + 5)
    return t[i:j if j > 0 else len(t)].strip()


def pick(a):
    L = lists()
    keys = [k for k in L if k in a]
    return L, keys or list(L)


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    L, keys = pick(a)
    for k in keys:
        v, note, rows = L[k]
        brief = read(os.path.join(HERE, '派活说明_Gemini%s.md' % ('_来客' if v == '来客卷' else '')))
        s = [brief, '', '=================== 这一份写什么 ===================', '',
             '份名：%s。写到文件 %s。一共 %d 条，一条不许少，次序照名单。' % (k, os.path.join(OUT, k + '.md').replace(os.sep, '/'), len(rows)), '']
        s += note + ['']
        for n, (nm, tr, wh, pz, dg, fix) in enumerate(rows, 1):
            s += ['%d. **%s**' % (n, nm), '   - 触发词：%s' % '、'.join(tr), '   - 在哪：%s' % wh]
            if pz.strip():
                s.append('   - 牌子：%s' % pz)
            if dg.strip():
                s.append('   - 档和位阶：%s' % dg)
            s += ['   - 定死的：%s' % fix, '']
        s += ['=================== 规则层（这一卷的法，写的时候别跟它打架） ===================', '', rules_of(v), '']
        for n, t in enumerate(material(MAT[k]) if k in MAT else [], 1):
            s += ['=================== 材料 %d（现成的条目，只看世界的样子和地名，不抄） ===================' % n, '', t, '']
        if k in REP:
            r = read(os.path.join(HERE, '调研', REP[k] + '.md'))
            r = re.sub(r'(?m)^\[[^\]]+\]: \S+$', '', r)   # 网址行不给
            s += ['=================== 原作查证（照这个写它的样子、习性、本事；梗化进日常，不抄原句，不写作品名和原作人名） ===================', '', r, '']
        t = NL.join(s)
        open(os.path.join(PACK, k + '.md'), 'w', encoding='utf-8', newline=NL).write(t)
        print(k, len(rows), '条', len(t), '字')


def done(k):
    p = os.path.join(OUT, k + '.md')
    return os.path.exists(p) and os.path.getsize(p) > 3000


def one(k):
    if done(k):
        return k, '已有'
    os.makedirs(OUT, exist_ok=True); os.makedirs(LOG, exist_ok=True)
    msg = ('读 %s 这一个文件，照里头的派活说明写条目，写到 %s 这一个文件。不许运行任何终端命令，只读这一个文件，只写这一个文件。写完只回一句“写好了”。'
           % (os.path.join(PACK, k + '.md').replace(os.sep, '/'), os.path.join(OUT, k + '.md').replace(os.sep, '/')))
    r = subprocess.run(['agy', '--model', os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high'), '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg],
                       cwd=HERE, shell=True, capture_output=True, text=True, encoding='utf-8', errors='replace')
    open(os.path.join(LOG, k + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    return k, '写了' if done(k) else '没写出来'


def cmd_run(a):
    j = int(a[a.index('-j') + 1]) if '-j' in a else 3
    _, keys = pick(a)
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, keys):
            print(k, r, flush=True)


REV = """# 改稿说明

下面依次是：审稿单（只列这一份的）、主会话的几句定法、现在的稿子、名单上定死的、规则层%s。照审稿单一条一条改现在的稿子。

- 审稿单上“建议怎么改”是方向，句子由你写，口气照稿子原来那样明亮好笑，别改平了。改掉的句子连着的上下文要通。
- **只动审稿单点到的句子和被它牵着走的句子，别的一个字不动。** 条目次序、标题、栏目名、触发行照旧（点名要改的除外）。
- 卡面标点照旧：叙述里不用破折号、分号、省略号、感叹号，冒号只在栏名后头和引语前。钱、名字照稿子现在的。
- 改完把**整份稿子**（从 `# 异兽志｜` 那一行到末尾，设计备注那一节不要了）写到指定的文件。不许运行终端命令，只读这一个文件，只写那一个文件。

"""
OUT2 = os.path.join(HERE, '成稿_改')


def cmd_rev(a):
    """rev [份…]：审稿/<卷>.md 里这一份的几行，加现在的稿子，交 Gemini 改，写到 成稿_改/<份>.md"""
    L, keys = pick(a); os.makedirs(OUT2, exist_ok=True)
    todo = []
    for k in keys:
        v, nt, rows = L[k]
        np_ = os.path.join(HERE, '审稿', '定法_%s.md' % v)
        note = read(np_) if os.path.exists(np_) else ''
        sh = [l for l in read(os.path.join(HERE, '审稿', v + '.md')).split(NL) if re.match(r'^(重|中|轻)｜%s·' % re.escape(k), l) and '设计备注' not in l and not re.search(r'考察栏.{0,8}[补标].{0,8}牌', l)]   # 补牌子的脚本补过了
        if not sh:
            print(k, '没有要改的'); continue
        ref = k in SCENE
        s = [REV % ('、同一卷别的条目（对得上用，不改它们）' if ref else ''), '=================== 审稿单 ===================', ''] + sh + ['', '=================== 主会话的定法 ===================', '', note, '',
             '=================== 现在的稿子 ===================', '', read(os.path.join(OUT, k + '.md')).split(NL + '## 设计备注')[0], '',
             '=================== 名单上定死的 ===================', ''] + ['- %s｜%s｜牌子 %s｜%s｜%s' % (r[0], r[2], r[3], r[4], r[5]) for r in rows] + ['', '=================== 规则层 ===================', '', rules_of(v)]
        if ref:
            for x in L:
                if L[x][0] == v and x not in SCENE:
                    s += ['', '=================== 同卷：%s ===================' % x, '', read(os.path.join(OUT, x + '.md')).split(NL + '## 设计备注')[0]]
        open(os.path.join(PACK, '改_' + k + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(s)); todo.append(k)
        print(k, len(sh), '条')

    def go(k):
        o = os.path.join(OUT2, k + '.md')
        if os.path.exists(o):
            return k, '已有'
        msg = '读 %s 这一个文件，照里头的改稿说明改，改好的整份写到 %s 这一个文件。不许运行任何终端命令。写完只回一句“写好了”。' % (os.path.join(PACK, '改_' + k + '.md').replace(os.sep, '/'), o.replace(os.sep, '/'))
        r = subprocess.run(['agy', '--model', os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high'), '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg], cwd=HERE, shell=True, capture_output=True, text=True, encoding='utf-8', errors='replace')
        open(os.path.join(LOG, '改_' + k + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + (r.stderr or ''))
        return k, '写了' if os.path.exists(o) else '没写出来'
    with cf.ThreadPoolExecutor(3) as ex:
        for k, r in ex.map(go, todo):
            print(k, r, flush=True)


def cmd_take(a):
    """take [份…] [--write]：改稿逐条跟原稿比，看动了几句；--write 收进 成稿/"""
    import difflib
    L, keys = pick(a)
    for k in keys:
        o = os.path.join(OUT2, k + '.md')
        if not os.path.exists(o):
            continue
        A, B = dict(entries(read(os.path.join(OUT, k + '.md')))), entries(read(o))
        same = sum(1 for h, b in B if A.get(h) == b)
        n = sum(1 for h, b in B if h in A for x in difflib.ndiff(re.split(r'(?<=[。\n])', A[h]), re.split(r'(?<=[。\n])', b)) if x[0] == '+')
        print('%s｜原 %d 条，改后 %d 条，一字没动 %d 条，换了 %d 句' % (k, len(A), len(B), same, n))
        if '--write' in a:
            old = read(os.path.join(OUT, k + '.md'))
            open(os.path.join(OUT, k + '.md'), 'w', encoding='utf-8', newline=NL).write(read(o).rstrip() + NL)
            os.replace(o, o + '.收了')


def entries(t):
    """[(标题, 正文)]，设计备注以后不算"""
    t = t.split(NL + '## 设计备注')[0]
    out = []
    for p in re.split(r'(?m)^(?=## )', t)[1:]:
        h, _, b = p.partition(NL)
        out.append((h[3:].strip(), b.strip()))
    return out


BAN = ('客栈 掌柜 伙计 丫头 时辰 里地 一丝 一抹 不禁 威压 修为 登记 晋升 月光 月亮 满月 新月 残月 能量 系统 频率 坐标 铜钱 银子 衙门 灶 军令 条例 '
       '仿佛在说 某种程度 本质上 看似 值得一提 总的来说').split()


def outside(s):
    return re.sub(r'“[^”]*”', '', s)


def check(k, v, rows):
    p = os.path.join(OUT, k + '.md')
    if not os.path.exists(p):
        return ['没写'], []
    es = entries(read(p)); bad, warn = [], []
    if len(es) != len(rows):
        bad.append('条数 %d，该 %d' % (len(es), len(rows)))
    for (h, b), row in zip(es, rows):
        nm = row[0]
        tag = nm + '｜'
        if nm not in h:
            bad.append(tag + '标题对不上：' + h)
        if not h.startswith('迷宫纪·异兽｜'):
            bad.append(tag + '标题开头不对')
        body, _, tail = b.rpartition('> 触发：')
        if not body:
            bad.append(tag + '没有触发行'); body = b; tail = ''
        tw = [x.strip() for x in tail.split('、') if x.strip()]
        for w in row[1]:
            if w not in tw:
                warn.append(tag + '触发少了 ' + w)
        for w in tw:
            if len(w) < 2:
                bad.append(tag + '触发太短 ' + w)
        if '【调用】' not in body:
            bad.append(tag + '没有【调用】')
        if k not in SCENE:
            need = FIELDS + (['同乡认出来'] if v == '来客卷' else [])
            for f in need:
                if not re.search(r'(?m)^(?:- )?%s[：:]' % f, body):
                    bad.append(tag + '缺栏 ' + f)
        o = outside(body)
        for ch, n in (('——', '破折号'), ('—', '破折号'), ('；', '分号'), ('……', '省略号'), ('…', '省略号'), ('！', '感叹号'), ('「', '直角引号')):
            if ch in o:
                bad.append(tag + n + '：' + o[max(0, o.index(ch) - 12):o.index(ch) + 8].replace(NL, ' '));
        for ln in o.split(NL):
            for m in re.finditer(r'：', ln):
                lab = ln[:m.start()].lstrip('- ').strip('*')
                if len(lab) > 8:
                    warn.append(tag + '冒号：' + ln[max(0, m.start() - 14):m.start() + 6]); break
        for w in BAN:
            if w in body:
                warn.append(tag + '禁词 ' + w + '：' + body[max(0, body.index(w) - 8):body.index(w) + 8].replace(NL, ' '))
        if re.search(r'不是[^。，“”]{1,16}[，,]?而是', o):
            warn.append(tag + '不是而是')
        n = han(body)
        lo, hi = (500, 1300) if k in SCENE else (380, 900)
        if not lo <= n <= hi:
            warn.append(tag + '%d 字' % n)
    return bad, warn


def cmd_recv(a):
    L, keys = pick(a)
    for k in keys:
        v, _, rows = L[k]
        bad, warn = check(k, v, rows)
        print('%s｜硬 %d｜提醒 %d' % (k, len(bad), len(warn)))
        if '-v' in a:
            for x in bad:
                print('   硬', x)
            for x in warn:
                print('   ·', x)


def cmd_show(a):
    for h, b in entries(read(os.path.join(OUT, a[0] + '.md'))):
        if len(a) < 2 or a[1] in h:
            print('## ' + h + NL + b + NL)


def trig(words):
    return '、'.join(words)


def cmd_place(a):
    L = lists()
    for v, (folder, stem) in VOL.items():
        keys = [k for k in L if L[k][0] == v]
        if not keys:
            continue
        out = {'规则': rules_of(v).split(NL, 1)[1].strip()}
        for k in keys:
            bad, _ = check(k, v, L[k][2])
            if bad:
                print('还有硬问题，没放：', k, len(bad)); continue
            es = []
            for h, b in entries(read(os.path.join(OUT, k + '.md'))):
                body, _, tail = b.rpartition('> 触发：')
                es.append('## %s%s%s%s> 条目设置：文件夹 %s，触发 %s，黑名单 无，范围 用户与AI，深度 2。'
                          % (h, NL * 2, body.strip(), NL * 2, folder, trig([x.strip() for x in tail.split('、') if x.strip()])))
            out[k] = (NL * 2).join(es)
        # 总规则（考察、来客）跟着这一卷任何一种兽醒：把兽条的触发词并一条接在它自己的触发后头
        ws = []
        for k in keys:
            if k in SCENE:
                continue
            for h, b in entries(read(os.path.join(OUT, k + '.md'))):
                ws.append(next(x.strip() for x in b.rpartition('> 触发：')[2].split('、') if x.strip()))   # 一种只取头一个，平台一个触发词不能过 1024 字
        ws = sorted(set(ws), key=lambda x: (-len(x), x))
        ws = [w for w in ws if not any(v2 != w and v2 in w for v2 in ws)]   # 史莱姆 盖得住 金属史莱姆
        assert sum(len(w) + 1 for w in ws) < 760, '总规则的触发太长'
        head = '规则·考察' if v == '本地卷' else '规则·来客'
        es = re.split(r'(?m)^(?=## )', out['规则'])
        for i, e in enumerate(es):
            if e.split(NL)[0].endswith(head):
                es[i], n = re.subn(r'(> 条目设置：文件夹 [^，]+，触发 `/[^`]*/`)', lambda m: m.group(1) + '、`/' + '|'.join('(?:%s)' % w[2:-2] if w.startswith('`/') else re.escape(w) for w in ws) + '/`', e, count=1)
                assert n == 1
        out['规则'] = ''.join(es)
        print(v, '总规则添了', len(ws), '个词')
        for k, t in out.items():
            p = os.path.join(DEST, '%s_%s.md' % (stem, k))
            t = '# %s｜%s%s> 这一份由 底稿/DLC/异兽志/yz.py place 写出，改内容改 成稿/ 或者 规则层.md 再重跑，别直接改这里。%s%s%s' % (stem, k, NL * 2, NL * 2, t, NL)
            print(os.path.relpath(p, ROOT), len(re.findall(r'(?m)^## ', t)), '条', han(t), '字')
            if '--write' in a:
                open(p, 'w', encoding='utf-8', newline=NL).write(t)


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    f = {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'show': cmd_show, 'rev': cmd_rev, 'take': cmd_take, 'place': cmd_place}.get(c)
    if not f:
        sys.exit('cut | run | recv | show | place')
    f(sys.argv[2:])
