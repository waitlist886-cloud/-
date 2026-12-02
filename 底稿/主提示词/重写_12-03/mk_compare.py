#!/usr/bin/env python3
# 改前改后对照（12-03）：从 tools/dryrun/runs/对照_12-03/ 的回复里抽人物推演、收尾核对、正文、人物栏，拼成一份给作者看的 md。
#   python -I -X utf8 底稿/主提示词/重写_12-03/mk_compare.py     写 底稿/主提示词/重写_12-03/对照_改前改后.md，并把回复原文拷进 对照/
# 两边是同一个开局、同一句玩家的话、同一个型号（gemini-4-neon-high）；只差主提示词那六节。一边只跑了一回，有运气成分。
import io
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
RUNS = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '对照_12-03')
KEEP = os.path.join(HERE, '对照')
NL = chr(10)
CASES = [('A_井环', 1, '快速开局，落在阿卡迪亚井环（头一轮）'),
         ('A_井环', 2, '同一局第二轮：主角找最近的人问路，说要请他喝一杯'),
         ('B_研究院', 1, '在研究院做委托，碰上玛丽贝尔（有档案的人）')]


def cut(p):
    if not os.path.exists(p):
        return None
    L = io.open(p, encoding='utf-8').read().split(NL)
    d = {'推演三': '', '推演八': '', '正文': [], '人物栏': []}
    on = False
    for l in L:
        if l.startswith('§推演｜3'):
            d['推演三'] = l
        if l.startswith('§推演｜8'):
            d['推演八'] = l
        if l.startswith('§正文'):
            on = True
        elif on and l.startswith('§') and not l.startswith('§话'):
            on = False
        if on:
            d['正文'].append(l)
        if l.startswith(('§角色话', '§角色念', '§角色行｜关系因果')):
            d['人物栏'].append(l)
    d['正文'] = NL.join(d['正文']).strip()
    return d


def stat(t):
    say = re.findall(r'(?m)^§话｜[^｜]*｜[^｜]*｜(.*)$', t)
    n = len(re.sub(r'\s', '', t))
    sn = sum(len(x) for x in say)
    return '正文 %d 字，台词 %d 句、占 %d%%' % (n, len(say), round(100 * sn / max(n, 1)))


def main():
    os.makedirs(KEEP, exist_ok=True)
    out = ['# 改前改后对照（12-03）', '',
           '同一个开局、同一句玩家的话、同一个型号（gemini-4-neon-high，玩家用得第二多的那一档；用得最多的 argon 在命令行里单独调不到）。',
           '“改前”是现行的卡，“改后”只换了 Gemini 重写的那六节（见同目录 重写稿_Gemini_第一版.md）。一边只跑了一回，有运气成分，看个大概。',
           '回复原文在 对照/ 里。', '']
    for case, n, what in CASES:
        out += ['## %s' % what, '']
        pl = os.path.join(RUNS, case, '轮%d_玩家.txt' % n)
        out += ['玩家这一轮：' + io.open(pl, encoding='utf-8').read().strip(), '']
        for tag in ('改前', '改后'):
            src = os.path.join(RUNS, case, '轮%d_回复_%s.txt' % (n, tag))
            d = cut(src)
            out += ['### %s' % tag, '']
            if not d:
                out += ['（没跑出来）', '']
                continue
            shutil.copy(src, os.path.join(KEEP, '%s_轮%d_%s.txt' % (case, n, tag)))
            out += ['%s' % stat(d['正文']), '', '**动笔前怎么想这些人（推演第三行）**', '', '> ' + (d['推演三'] or '（没写）'), '',
                    '**收尾核对（推演第八行）**', '', '> ' + (d['推演八'] or '（没写）'), '', '**正文**', '']
            out += [d['正文'], '', '**人物栏**', '']
            out += ['> ' + l for l in d['人物栏']] or ['（这一轮没有入栏的人）']
            out += ['']
    p = os.path.join(HERE, '对照_改前改后.md')
    io.open(p, 'w', encoding='utf-8', newline=NL).write(NL.join(out))
    print(p, len(NL.join(out)))


if __name__ == '__main__':
    main()
