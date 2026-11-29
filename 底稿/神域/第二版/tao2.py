#!/usr/bin/env python3
# 讨词第二稿（11-29 夜）。用户读完七十二域说：“感觉讨词要不要调整一下？调整到更有诡谲，邪恶，神秘感，类似于像邪神献祭的那种感觉（薇瑟兰除外）”
# 只重写讨词那一段，别的栏不动。一柱一份活（Gemini 一回看得见这一柱十段，自己错开），薇瑟兰（战之域的逆位）不重写。
#   python -I -X utf8 底稿/神域/第二版/tao2.py cut            写 包/讨词二_<柱>.md
#   python -I -X utf8 底稿/神域/第二版/tao2.py run [-j 7]     交 agy（GEMINI_MODEL，默认 gemini-4-carbon-high），成稿 讨词二/<柱>.md，已有的跳过
#   python -I -X utf8 底稿/神域/第二版/tao2.py recv           机器核，一域一行
#   python -I -X utf8 底稿/神域/第二版/tao2.py show [柱|域…]   把新旧两段并排印出来
#   python -I -X utf8 底稿/神域/第二版/tao2.py merge [--apply] 核过的换进 交稿/<坛号>_<域>.md 的讨词那一段（主会话要改字，直接改 讨词二/<柱>.md 再 merge）
import concurrent.futures as cf
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dom2 as D

NL = chr(10)
R3 = '--r3' in sys.argv          # 第三稿：用户看了第二稿说“放开重写”（句子压得太紧像电报），在第二稿上放开字数
OUT2 = os.path.join(HERE, '讨词三' if R3 else '讨词二')
PRE = '讨词三_' if R3 else '讨词二_'
LIM = (7, 9, 32, 220) if R3 else (6, 8, 26, 150)      # 最少行、最多行、一行几个字、合计几个字
PACK = os.path.join(HERE, '包')
SKIP = {'战'}          # 薇瑟兰不重写
FORMS = [
    ('献牲', '一样一样摆到座前，每摆一样说一句它是从谁身上取下来的。摆完了才开口讨。'),
    ('饲喂', '祂饿着。先说祂饿了多久，再一口一口喂，喂一口，讨的东西近一步。'),
    ('守忌', '一边念一边守规矩（不回头、不应声、不数、不点灯，照这一尊的国律来），规矩就写在词里，守住了才讨得到。'),
    ('血契', '一条一条立约，像念一份只有祂撕得了的约。每一条先写我给什么，再写你给什么。'),
    ('交尽', '念的人把自己的东西一样样交出去，名字、来处、身后的人，交到手里空了，才开口讨。'),
    ('认座', '先说自己是怎么找到这座高座的、路上丢了什么，再说座前现在摆着什么，最后讨。'),
]
BRIEF = '''# 派活说明｜讨词第二稿：邪神献祭的念法（11-29 夜）

这张西幻卡里，七十二域每一域有一段「讨词」：有人背着人、夜里，到一尊魔神的高座前讨东西时念的全本。第一稿写得规矩，像在报账。
用户读完说：讨词要调到更诡谲、更邪恶、更有神秘感，像给邪神献祭的那种感觉。你来把这一柱的讨词各重写一段。

## 这一段要有什么

1. **是献祭，不是买卖。** 念的人到了座前，带着东西来：角、血、名字、年岁，有时是同族、是身后的一营人。东西是摆上去、割下来、喂进去的，写得出手上的动作。
2. **赞的是祂的害。** 不说祂仁慈，说祂怎么叫人烂、叫人迷、叫人饿、叫人回不了家，说得像在夸，像真心敬祂。魔族信祂是真心的，祂给的是真的，祂要吃他们也是真的。念的人不是小丑，也不是恶棍，是走到绝路、真信祂的人。
3. **诡。** 座前的东西不对劲，照材料里那一尊的高座、样子、国律写：泥里的鳄，自己亮的坟灯，往回绕的路，倒着的影子。挑一两样，写它在念的时候动了一下。祂应的时候不开口，是一样东西自己变了（石台湿了，灯自己矮了一截，身后的脚步声停了）。
4. **冷，低声，慢。** 不喊，不排比造势。句子可以短到半句。里头要有一句叫人后背发凉的话：念的人已经知道自己回不去了，照样往下念。
5. **有忌讳。** 这一尊面前不能做的事（照国律来：不能回头、不能应声、不能生火、不能说出名字）可以直接念在词里。
6. **讨的那一样和收的那一样不变。** 材料里每一域给了「许」和「收」，讨词里讨的还是那一样、祂收的还是那一样，换的是念法。里头要有一句明白的“我向你讨某一样”。
7. **末了有反噬。** 念错、反悔、回头会怎样，一句，写得出是什么下场，下场照这一尊害人的法子来。

## 样子

- 头一行：高座在哪里（材料里给了一句，可以收短），加上【头一行必须带上的尊号】原样两段（三段的三段），后头接一个短的收尾（“我到了。”“看我。”“开口吧。”“我带了东西来。”这一类，十段里别重样，也别再用“听我报数”“听我立约”“听我认账”）。
- 当中四到六行，照材料里给这一域派的【走法】来。每行不过二十四个字。
- 末一行：材料里给的【术名】，原样，一个字不改。
- 连头带尾六到八行，合起来一百四十个字以内。

## 不许的

- 不贴标签：不写“邪恶、黑暗、恐怖、诡异、不祥、亵渎、堕落”这类替读者下判断的词。诡和邪要从东西和动作里出来。
- 大词至多一处：深渊、混沌、永恒、终末、万劫。
- 不用现世的专名和恶魔学的词：地狱、撒旦、恶魔、魔鬼、召唤阵、五芒星、祭司长、献祭仪式。神一律写“祂”或者“你”，不写那位恶神，不写四位执政。
- 不用修仙武侠的词。不用“吾、汝、矣、焉、兮”。标点只用逗号、句号、顿号、问号，不用破折号、分号、省略号、感叹号。不写月亮和月相。
- 材料里没有的名字、地名、数不许添。别的神的神国、权柄不写进来。
- 一柱十段不要长成一个模子：开头的收尾、反噬的句式、祂应的那一下，十段各不一样。
- 血腥点到为止：割角、放血、烂、饿可以写，不写脏器和虐杀的细节。

## 交什么

只写一个文件。一域一块，块头一行是“## 域名”（两个井号，一个空格，域的名字，不带“之域”），底下就是讨词的各行，一行一句，末一行是术名。块和块之间空一行。不要别的话，不要解释。
'''


BRIEF3 = '''

## 这一回是第三稿：放开写

第二稿的方向用户认了（是献祭、赞祂的害、座前的东西自己动、末了有反噬），毛病是为了压字数把话挤成了电报：一句里塞三件事，缺主语，缺连词，要读两遍才懂（“敬你叫稳刀落空、箭偏自己人背，没开的门不推。”）。用户说放开重写。这一回在第二稿上放开：

- 每一行是一句完整的话，有主语，读一遍就懂。一行只说一件事，至多两件。第二稿里挤在一行的拆成两行。
- 第二稿的意象、动作、忌讳、反噬都留着，不换一套。写得不通、读不懂的地方照意思重写。
- 一行不过三十个字。连头带尾七到九行，合起来两百字以内。别为了凑长添新东西，也别把每一行都写满。
- 长短错开。最要紧的那一句（念的人知道自己回不去了）单独成一行，写短。
- 头一行照旧：高座、尊号原样、一个短的收尾。“我向你讨某一样”那一句照旧要有。末一行术名不改。
- 上头「样子」一节里的行数和字数以这一节为准。
'''


def doms():
    return [d for d in D.data()['doms'] if d['域'] not in SKIP]


def pack(pillar):
    L = [BRIEF + (BRIEF3 if R3 else ''), '', '=================== 材料：%s一柱 ===================' % pillar, '']
    for d in doms():
        if d['柱'] != pillar:
            continue
        g = D.parse(D.read(os.path.join(D.OUT, D.fname(d))))
        f = FORMS[d['坛号'] % len(FORMS)]
        seat = re.search(r'(?m)^- 高座：([^' + NL + r']+)', d['逆条'])
        L += ['---- %s（第%d坛）｜逆位 %s' % (d['域'], d['坛号'], d['逆全名']),
              '【头一行必须带上的尊号】' + d['逆尊号'],
              '【高座】' + (seat.group(1) if seat else ''),
              '【许】' + g['许'], '【收】' + g['收'],
              '【术名】' + g['讨词'][-1],
              '【走法】%s。%s' % f,
              ('【第二稿，在它上头放开】' if R3 else '【第一稿，只给你看讨的是什么，别照它的句子】') + '／'.join(g['讨词'][:-1]),
              '【这一域正位那一句】' + re.search(r'(?m)^- 正位：([^' + NL + r']+)', d['域条']).group(1),
              '【祂的条目】', d['逆条'].strip(), '']
    return NL.join(L)


PILLARS = ['离弦', '负山', '翻页', '返青', '立边', '静光', '不退']


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    for p in PILLARS:
        t = pack(p)
        open(os.path.join(PACK, PRE + '%s.md' % p), 'w', encoding='utf-8', newline=NL).write(t)
        print(p, len(t), '字')


def one(p):
    src, dst = os.path.join(PACK, PRE + '%s.md' % p), os.path.join(OUT2, p + '.md')
    if os.path.exists(dst) and os.path.getsize(dst) > 300:
        return p, '已有'
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    msg = ('读 %s 这一个文件，照里头的派活说明把活做完，成稿写到 %s。不许运行任何终端命令，只读这一个文件，只写这一个文件。'
           '写完只回一句“写好了”。') % (src.replace(os.sep, '/'), dst.replace(os.sep, '/'))
    subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '20m', '-p', msg], cwd=D.ROOT, shell=True, capture_output=True)
    return p, ('写了' if os.path.exists(dst) and os.path.getsize(dst) > 300 else '没写出来')


def cmd_run(a):
    cmd_cut(a)
    os.makedirs(OUT2, exist_ok=True)
    j = int(a[a.index('-j') + 1]) if '-j' in a else 7
    with cf.ThreadPoolExecutor(j) as ex:
        for p, r in ex.map(one, PILLARS):
            print(p, r)


def load():
    """讨词二/<柱>.md → {域: [行]}"""
    got = {}
    for p in PILLARS:
        f = os.path.join(OUT2, p + '.md')
        if not os.path.exists(f):
            continue
        cur = None
        for ln in D.read(f).split(NL):
            s = ln.strip()
            m = re.match(r'^##\s*(.+?)(?:之域)?\s*$', s)
            if m:
                cur = m.group(1).strip()
                got[cur] = []
            elif cur and s and not s.startswith('```'):
                got[cur].append(s)
    return got


BAD_P = ('——', '—', '；', '…', '！', '...')
BAD_W = ('邪恶', '黑暗', '恐怖', '诡异', '不祥', '亵渎', '堕落', '地狱', '撒旦', '恶魔', '魔鬼', '召唤阵', '五芒星', '吾', '汝', '矣', '焉', '兮',
         '月亮', '月光', '新月', '满月', '残月', '听我报数', '听我立约', '听我认账')


def check(d, tr, old):
    bad = []
    if d['逆尊号'] not in tr[0]:
        bad.append('头一行没带尊号')
    if tr[-1] != old[-1]:
        bad.append('术名改了：' + tr[-1])
    if not LIM[0] <= len(tr) <= LIM[1]:
        bad.append('%d 行' % len(tr))
    for ln in tr[1:-1]:
        if D.han(ln) > LIM[2]:
            bad.append('一行 %d 字：%s' % (D.han(ln), ln[:12]))
    if D.han(''.join(tr)) > LIM[3]:
        bad.append('合计 %d 字' % D.han(''.join(tr)))
    body = NL.join(tr)
    bad += ['标点 ' + x for x in BAD_P if x in body]
    bad += ['词 ' + x for x in BAD_W if x in body.replace(d['逆尊号'], '')]      # 尊号里本来有的字不算（黑暗里的冷手）
    if '我向你讨' not in body and '向你讨' not in body:
        bad.append('没有“向你讨”那一句')
    return bad


def cmd_recv(a):
    got = load()
    ok = nb = miss = 0
    for d in doms():
        old = D.parse(D.read(os.path.join(D.OUT, D.fname(d))))['讨词']
        if d['域'] not in got:
            miss += 1
            continue
        bad = check(d, got[d['域']], old)
        if bad:
            nb += 1
            print('✗ %02d %s｜%s' % (d['坛号'], d['域'], '；'.join(bad)))
        else:
            ok += 1
    print('过了 %d，有毛病 %d，还没交 %d' % (ok, nb, miss))


def cmd_show(a):
    got = load()
    for d in doms():
        if a and d['域'] not in a and d['柱'] not in a:
            continue
        if d['域'] not in got:
            continue
        old = D.parse(D.read(os.path.join(D.OUT, D.fname(d))))['讨词']
        print('==== %02d %s（%s·%s）' % (d['坛号'], d['域'], d['柱'], FORMS[d['坛号'] % len(FORMS)][0]))
        print('  旧：' + '／'.join(old))
        print('  新：' + '／'.join(got[d['域']]))


def cmd_merge(a):
    write = '--apply' in a
    got = load()
    n = 0
    for d in doms():
        if d['域'] not in got:
            continue
        p = os.path.join(D.OUT, D.fname(d))
        t = D.read(p)
        g = D.parse(t)
        if g['讨词'] == got[d['域']]:
            continue
        bad = check(d, got[d['域']], g['讨词'])
        if bad:
            print('✗ 不换：', d['域'], bad)
            continue
        i = t.index(NL + '讨词：') + 1
        j = t.index(NL + '拿不准：', i) + 1 if (NL + '拿不准：') in t[i:] else len(t)
        new = t[:i] + '讨词：' + NL + NL.join(got[d['域']]) + NL + t[j:]
        n += 1
        if write:
            open(p, 'w', encoding='utf-8', newline=NL).write(new)
    print('换了 %d 段' % n, '（写盘了）' if write else '（没写盘，加 --apply）')


if __name__ == '__main__':
    os.chdir(D.ROOT)
    a = sys.argv[1:]
    a = [x for x in a if x != '--r3']
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'show': cmd_show, 'merge': cmd_merge}[a[0] if a else 'recv'](a[1:])
