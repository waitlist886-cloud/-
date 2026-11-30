#!/usr/bin/env python3
# 七十二域的合祷（11-30）：七十二域方向稿 5.7 第二档头一条，同一旬的两座坛合起来的那一场，一旬一样。
# 现成的八个大节占了八旬（新火日、结绳夜、丰盈祭、契约年审、停战纪念日和返家旬、白烛赠夜、七神大祭、岁末守夜），余下二十八旬交 Gemini 各起一样小的。
#   python -I -X utf8 底稿/补写_11-30/合祷/hd.py list             印二十八旬的单子（写 单子.md 用）
#   python -I -X utf8 底稿/补写_11-30/合祷/hd.py cut              写 包/合祷_<季>.md（四份，一季一份，六到八旬）
#   python -I -X utf8 底稿/补写_11-30/合祷/hd.py run [-j 4]       交 agy（gemini-4-carbon-high），成稿 成稿/<季>.md，已有的跳过
#   python -I -X utf8 底稿/补写_11-30/合祷/hd.py recv             机器核
#   python -I -X utf8 底稿/补写_11-30/合祷/hd.py apply [--write]  拼成 通用条目/神域_合祷.md
import concurrent.futures as cf
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
NL = chr(10)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '神域', '第二版'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '神域', 'tools'))
import dom2 as D          # noqa: E402
import tanlun as TL       # noqa: E402

PACK = os.path.join(HERE, '包')
OUT = os.path.join(HERE, '成稿')
DEST = os.path.join(ROOT, '通用条目', '神域_合祷.md')
# 现成的八个大节（七十二域方向稿 5.1 那一句），键是 (月, 第几旬)
BIG = {('萌芽', 0): '新火日', ('炎潮', 1): '结绳夜', ('金穗', 2): '丰盈祭', ('坠叶', 1): '契约年审',
       ('霜降', 2): '停战纪念日和返家旬', ('初雪', 2): '白烛赠夜', ('寒星', 1): '七神大祭', ('归寂', 2): '岁末守夜'}
SEASONS = [('春', ['萌芽', '花信', '清露']), ('夏', ['长曦', '炎潮', '蝉鸣']), ('秋', ['金穗', '坠叶', '霜降']), ('冬', ['初雪', '寒星', '归寂'])]


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def han(s):
    return len(re.findall(r'[一-鿿]', s))


def xuns():
    """二十八旬：[(月, 旬序, 旬名, 前一座的 d, 后一座的 d)]"""
    by = D.data()['by']
    out = []
    for m in TL.MONTHS:
        w = TL.WHEEL[m]
        for k in range(3):
            if (m, k) in BIG:
                continue
            out.append((m, k, TL.XUN[k], by[w[2 * k]], by[w[2 * k + 1]]))
    return out


def gods_cls():
    cls = {}
    for ln in read(D.NAMES).split(NL)[1:]:
        c = ln.split('\t')
        if len(c) >= 3:
            cls[c[2]] = c[1]
    return cls


def fate(d, cls):
    if cls.get(d['正']) == '柱':
        return '七柱之一，活过纷争纪，到迷宫纪1001年还在'
    m = re.search(r'(?m)^- (?:倒下|陨落)：([^' + NL + r']+)', d['正条'])
    if m:
        y = re.search(r'(约?\d+)年', m.group(1))
        return '纷争纪%s年倒下，往后几纪这一座坛的神已经不在了（详见下面祂的条目「倒下」「陨落以后」两栏）' % (y.group(1) if y else '某')
    return '祂的条目里没写倒下的年份，照祂的条目读（「陨落以后」「留下的」那几栏）'


def cmd_list(a):
    cls = gods_cls()
    print('| # | 日子 | 前五日 | 后五日 | 正位两位 | 这一旬卡里现成的日子 |')
    print('|---|---|---|---|---|---|')
    for i, (m, k, x, d1, d2) in enumerate(xuns(), 1):
        print('| %d | %s月%s | 第%d坛 %s（%s） | 第%d坛 %s（%s） | %s、%s | %s |' % (
            i, m, x, d1['坛号'], d1['域'], d1['柱'], d2['坛号'], d2['域'], d2['柱'], d1['正'], d2['正'], TL.FEASTS.get((m, k), '无')))
    print()
    print('八个大节占的旬：' + '，'.join('%s月%s %s（%s、%s）' % (m, TL.XUN[k], v, TL.WHEEL[m][2 * k], TL.WHEEL[m][2 * k + 1]) for (m, k), v in BIG.items()))
    print('二十八旬里七柱本尊在场的：' + '，'.join('%s（%s）' % (d['正'], d['域']) for _, _, _, d1, d2 in xuns() for d in (d1, d2) if cls.get(d['正']) == '柱'))


def god_block(d, cls):
    f = os.path.join(D.OUT, D.fname(d))
    L = ['-- 第%d坛 %s之域（%s，%s一柱%s）' % (d['坛号'], d['域'], d['日子'], d['柱'], d['枝']),
         '【正位】' + d['正全名'] + '｜【称呼，原样用】' + d['称呼正'],
         '【神国和国律】%s，%s' % (d['神国'], d['正律']),
         '【逆位，管这五夜】%s，尊号 %s' % (d['逆全名'], d['逆尊号']),
         '【这一位哪几纪还在】' + fate(d, cls),
         '【七十二域成稿里这一域的几栏（象、印、坛日、祷词，都是现成的）】', read(f).strip(),
         '【祂在纷争纪的条目】', d['正条'].strip()]
    if d['正条月']:
        L += ['【祂在月银纪的条目】', d['正条月'].strip()]
    else:
        L += ['【祂在月银纪】没有条目（月银纪那时候坛上的神还没有坐齐，这一座坛那一纪也许空着，照坛轮那一条“没有神坐过的坛，小祭司扫完了坐在台阶上等”）']
    if d['殿']:
        L += ['【迷宫纪星冠圣城万神阶上祂那一座殿今天的样子】', d['殿'].strip()]
    return NL.join(L)


def rule_block():
    t = read(os.path.join(ROOT, '通用条目', '神域_规则.md'))
    m = re.search(r'## 奥尔德兰·规则｜坛轮[\s\S]*?(?=\n## )', t)
    return m.group(0).strip()


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    cls = gods_cls()
    brief = read(os.path.join(HERE, '派活说明.md'))
    kj = read(os.path.join(ROOT, '底稿', '咏唱', '口径.md'))
    kj = kj[kj.index('## 七、'):kj.index('## 九、')]
    allx = xuns()
    for s, months in SEASONS:
        mine = [x for x in allx if x[0] in months]
        others = [x for x in allx if x[0] not in months]
        L = [brief, '',
             '=================== 规矩：坛轮那一条（卡里现成的，照它） ===================', '', rule_block(), '',
             '=================== 规矩：祷词的写法（咏唱口径第七、八节） ===================', '', kj.strip(), '',
             '=================== 这一份写这几旬 ===================', '']
        L += ['- %s月%s：第%d坛%s之域、第%d坛%s之域。这一旬卡里现成的日子：%s' % (m, x, d1['坛号'], d1['域'], d2['坛号'], d2['域'], TL.FEASTS.get((m, k), '无'))
              for m, k, x, d1, d2 in mine]
        L += ['', '别的季另有人在写，那几旬是：' + '，'.join('%s月%s（%s与%s）' % (m, x, d1['域'], d2['域']) for m, k, x, d1, d2 in others),
              '八个大节已经占了的旬：' + '，'.join('%s月%s %s' % (m, TL.XUN[k], v) for (m, k), v in BIG.items()) + '。这八旬不写。', '']
        for m, k, x, d1, d2 in mine:
            L += ['=================== 材料：%s月%s，%s与%s ===================' % (m, x, d1['域'], d2['域']), '',
                  god_block(d1, cls), '', god_block(d2, cls), '']
        open(os.path.join(PACK, '合祷_%s.md' % s), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
        print(s, len(mine), '旬', len(NL.join(L)), '字')


def one(s):
    src, dst = os.path.join(PACK, '合祷_%s.md' % s), os.path.join(OUT, s + '.md')
    if os.path.exists(dst) and os.path.getsize(dst) > 2000:
        return s, '已有'
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    msg = ('读 %s 这一个文件，照里头的派活说明把活做完，成稿写到 %s。不许运行任何终端命令，只读这一个文件，只写这一个文件。'
           '写完只回一句“写好了”。') % (src.replace(os.sep, '/'), dst.replace(os.sep, '/'))
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '25m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(HERE, '_日志'), exist_ok=True)
    open(os.path.join(HERE, '_日志', s + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    return s, ('写了' if os.path.exists(dst) and os.path.getsize(dst) > 2000 else '没写出来')


def cmd_run(a):
    os.makedirs(OUT, exist_ok=True)
    j = int(a[a.index('-j') + 1]) if '-j' in a else 4
    keys = [k for k in a if k in ('春', '夏', '秋', '冬')] or ['春', '夏', '秋', '冬']
    with cf.ThreadPoolExecutor(j) as ex:
        for s, r in ex.map(one, keys):
            print(s, r)


KEYS = ['名字', '是什么', '怎么过', '念的', '各纪', '碰上', '触发话题']
BAD_P = ('——', '—', '；', '…', '！', '...', '!', ';')
BAD_W = ['学宫', '客栈', '朝廷', '时辰', '掌柜', '百官', '宗门', '长老', '一丝', '一抹', '不禁', '威压', '修为', '登记', '晋升', '能量', '系统',
         '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '厄洛伽', '吾', '汝', '矣', '焉', '兮', '庙', '祠', '磕头', '阿们', '上帝', '撒旦',
         '「', '」', '全大陆', '节日', '庆典', '狂欢', '节庆']


def load():
    """成稿/<季>.md → {(上域, 下域): {栏: 字}}"""
    got = {}
    for s, _ in SEASONS:
        f = os.path.join(OUT, s + '.md')
        if not os.path.exists(f):
            continue
        cur = None
        for ln in read(f).split(NL):
            st = ln.strip()
            m = re.match(r'^##\s*合祷｜(.+?)与(.+?)\s*$', st)
            if m:
                cur = {'_季': s}
                got[(m.group(1).replace('之域', ''), m.group(2).replace('之域', ''))] = cur
                continue
            m = re.match(r'^-?\s*(名字|是什么|怎么过|念的|各纪|碰上|触发话题|拿不准)：(.*)$', st)
            if cur is not None and m:
                cur[m.group(1)] = m.group(2).strip()
    return got


def check(x, g):
    m, k, xn, d1, d2 = x
    bad = []
    for kk in KEYS:
        if not g.get(kk):
            bad.append('缺 ' + kk)
    body = NL.join(g.get(kk, '') for kk in KEYS[:6])
    bad += ['标点 ' + p for p in BAD_P if p in body]
    bad += ['词 ' + w for w in BAD_W if w in body]
    h = han(NL.join(g.get(kk, '') for kk in KEYS[1:6]))
    if not 260 <= h <= 480:
        bad.append('%d 字' % h)
    nm = g.get('名字', '')
    if not 2 <= han(nm) <= 7:
        bad.append('名字 %s' % nm)
    # 祷词里叫神：称呼要是两段尊号原样，中心词是祂（这里只核尊号一字不差地出现了）
    pr = g.get('念的', '')
    if not any(d['正尊号'] in pr for d in (d1, d2)):
        bad.append('念的里没有一位的两段尊号原样')
    for ln in body.split(NL):
        if ln.count('：') > 0:
            bad.append('正文里有冒号')
            break
    if body.count('“') != body.count('”'):
        bad.append('引号不配对')
    return bad, h


def cmd_recv(a):
    got = load()
    names = {}
    for x in xuns():
        key = (x[3]['域'], x[4]['域'])
        g = got.get(key)
        if g is None:
            print('  %s月%s %s与%s｜还没有' % (x[0], x[2], *key))
            continue
        bad, h = check(x, g)
        names.setdefault(g.get('名字', ''), []).append(key)
        print(('✗ ' if bad else '✓ ') + '%s月%s %s与%s｜%s｜%d 字｜%s' % (x[0], x[2], key[0], key[1], g.get('名字', ''), h, '；'.join(bad) or '过'))
    for n, ks in names.items():
        if len(ks) > 1:
            print('名字撞了：', n, ks)


HEAD = '''# 通用条目｜七十二域的合祷（11-30）

> 这一节是说明，不进卡。七十二域方向稿 5.7 第二档头一条：坛轮上同一旬的两座坛合起来的那一场，一旬一样。现成的八个大节（新火日、结绳夜、丰盈祭、契约年审、停战纪念日和返家旬、白烛赠夜、七神大祭、岁末守夜）占了八旬，照节庆那几条，这里不写；余下二十八旬各一条。四纪和迷宫纪1001年都用，不挡纪元。起稿是 Gemini（gemini-4-carbon-high），由 `底稿/补写_11-30/合祷/hd.py apply --write` 从 `底稿/补写_11-30/合祷/成稿/` 拼成，要改改成稿再重跑。规则在 神域_规则.md「坛轮」那一条，两域各自的坛日在 神域_七十二域.md。'''

LOCK = '合祷是这一旬各地的老规矩，不是节，不盖过节，也不盖过潮汐兆，AI 不拿它另起全大陆的节。只在日期落在这一旬、写一段日子想带一笔的时候写，不报今天是哪一旬的合祷。这几天的夜照旧归两域的倒影，死了的神不因为合祷显灵、开口。玩家在场插手了，照玩家做的事走。'


# trig_freq.py 数过，在全卷里出现三回以上的触发词拿掉（11-30 头一回 apply 后数的）
TRIG_DROP = {'天亮了', '谁都会遇上谁', '药师先尝三分', '不说一定', '泼三滴', '认输就停', '退三步', '慢半拍', '我来借水', '接上去要能受力',
             '进门不踩门槛', '拿走的要留下一样', '撤退不丢人'}


def entry(x, g):
    m, k, xn, d1, d2 = x
    nm = g['名字']
    trig = [t.strip() for t in re.split(r'[、，,|]', g['触发话题']) if t.strip()]
    base = [nm, '%s和%s那一旬' % (d1['域'], d2['域']), '%s与%s的合祷' % (d1['域'], d2['域'])]
    trig = base + [t for t in trig if t not in base and t not in TRIG_DROP]
    call = ('【调用】说到%s、%s和%s那一旬两座坛合起来的那一场，或者日子落在%s月%s、写一段日子想带一笔这几天的老规矩的时候用。'
            '两域各自的坛日照奥尔德兰·神域｜%s之域、奥尔德兰·神域｜%s之域那两条，坛轮照奥尔德兰·规则｜坛轮那一条。') % (nm, d1['域'], d2['域'], m, xn, d1['域'], d2['域'])
    L = ['## 奥尔德兰·神域｜合祷·%s与%s' % (d1['域'], d2['域']), '', call, '',
         '- 叫法：%s，%s月%s，第%s坛%s之域和第%s坛%s之域同旬。' % (nm, m, xn, TL.cn(d1['坛号']), d1['域'], TL.cn(d2['坛号']), d2['域'])]
    for kk in ('是什么', '怎么过', '念的', '各纪', '碰上'):
        L.append('- %s：%s' % (kk, g[kk]))
    L += ['- 锁：' + LOCK, '',
          '> 条目设置：文件夹 04·神祇、魔王与龙权，触发 %s，黑名单 无，范围 用户与AI，深度 2。' % '、'.join(trig)]
    return NL.join(L)


def cmd_apply(a):
    got = load()
    out = [HEAD, '']
    for x in xuns():
        g = got.get((x[3]['域'], x[4]['域']))
        if g is None:
            print('缺', x[3]['域'], x[4]['域'])
            continue
        bad, h = check(x, g)
        if bad:
            print('✗ 不拼', x[3]['域'], x[4]['域'], '；'.join(bad))
            continue
        out += [entry(x, g), '']
    t = NL.join(out).rstrip() + NL
    if '--write' in a:
        open(DEST, 'w', encoding='utf-8', newline=NL).write(t)
        print('写了', DEST, han(t), '字')
    else:
        print(t[:1500])
        print('……共', han(t), '字（加 --write 才写）')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'recv'
    {'list': cmd_list, 'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'apply': cmd_apply}[cmd](sys.argv[2:])
