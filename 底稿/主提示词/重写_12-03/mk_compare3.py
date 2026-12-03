#!/usr/bin/env python3
# 三份并排（12-03）：现行、只拿掉示范、Gemini 重写稿。验“示范是不是病根”。
#   python -I -X utf8 底稿/主提示词/重写_12-03/mk_compare3.py   写 对照_示范有无.md，把无示范的回复拷进 对照/
import io, os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
RUNS = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '对照_12-03')
NL = chr(10)
CASES = [('A_井环', 1, '快速开局，落在阿卡迪亚井环（头一轮）'), ('A_井环', 2, '同一局第二轮：主角找最近的人问路，说要请他喝一杯'),
         ('B_研究院', 1, '在研究院做委托，碰上玛丽贝尔')]
TAGS = [('改前', '现行'), ('无示范', '只拿掉示范'), ('改后', 'Gemini 重写稿')]


def cut(p):
    L = io.open(p, encoding='utf-8').read().split(NL)
    on = False; out = []; side = []; t3 = ''
    for l in L:
        if l.startswith('§推演｜3'): t3 = l
        if l.startswith('§正文'): on = True
        elif on and l.startswith('§') and not l.startswith('§话'): on = False
        if on: out.append(l)
        if l.startswith(('§角色话', '§角色念')): side.append(l)
    return out, side, t3


def stat(out):
    t = NL.join(out)
    say = re.findall(r'(?m)^§话｜([^｜]*)｜[^｜]*｜(.*)$', t)
    nar = re.sub(r'(?m)^§.*$', '', t)
    n = len(re.sub(r'\s', '', t)); sn = sum(len(x[1]) for x in say)
    return [n, len(say), '%d%%' % round(100 * sn / max(n, 1)), round(sn / max(len(say), 1)), sum(x[1].count('！') for x in say), nar.count('你')]


def says(out, k):
    return [l for l in out if l.startswith('§话')][:k]


O = ['# 示范有没有，差在哪（12-03）', '',
     '同一个开局、同一句玩家的话、同一个型号（gemini-4-neon-high），三张卡：现行；现行只拿掉主提示词里的示范（「正文怎么写」末尾两段样文一千字，三句调子示范台词），别处一个字不动；Gemini 重写稿。',
     '一边只跑了一回，有运气成分。回复原文在 对照/ 里。', '',
     '## 数', '', '| 开局 | 卡 | 正文字数 | 台词句数 | 台词占比 | 一句均长 | 台词里的感叹号 | 旁白里的“你” |', '|---|---|---|---|---|---|---|---|']
D = {}
for case, n, what in CASES:
    for tag, name in TAGS:
        p = os.path.join(RUNS, case, '轮%d_回复_%s.txt' % (n, tag))
        D[(case, n, tag)] = cut(p)
        if tag == '无示范':
            os.makedirs(os.path.join(HERE, '对照'), exist_ok=True)
            shutil.copyfile(p, os.path.join(HERE, '对照', '%s_轮%d_无示范.txt' % (case, n)))
        O.append('| %s | %s | %s |' % (what[:12], name, ' | '.join(str(x) for x in stat(D[(case, n, tag)][0]))))
O += ['', '## 逐个开局：人物那一行推演、头四句台词、人物栏的气泡', '']
for case, n, what in CASES:
    O += ['### ' + what, '']
    for tag, name in TAGS:
        out, side, t3 = D[(case, n, tag)]
        O += ['**%s**' % name, '', '> ' + t3[:420] + ('……' if len(t3) > 420 else ''), '']
        O += ['> ' + l for l in says(out, 4)]
        O += ['']
        O += ['> ' + l for l in side]
        O += ['']
io.open(os.path.join(HERE, '对照_示范有无.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(O))
print(len(NL.join(O)))
