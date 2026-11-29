# -*- coding: utf-8 -*-
# 核对：改动单里给 build.py 备的那几条 rep，套在改前的 index.html 上，出来的要跟这一回直接改的 index.html 一字不差；
# 再核牌桌源稿（小样_牌桌/index.html）里这几句各是一处（只读，不写任何文件、不跑 build.py）。
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = 'C:/Users/waitl/AppData/Local/Temp/claude/4cd88f6f1a5ad732/cae9867e-f866-44c9-a454-9bd300870204/scratchpad/xiwash'
s = io.open(HERE + '/before/index.html', encoding='utf-8').read()
src = io.open('E:/aldran_art/底稿/门面/小样_牌桌/index.html', encoding='utf-8').read()
now = io.open('E:/aldran_art/底稿/门面/小样_外壳/index.html', encoding='utf-8').read()
bad = 0


def rep(old, new, n=1):
    global s, bad
    k, k2 = s.count(old), src.count(old)
    if k != n or k2 != n:
        bad += 1
        print('对不上（外壳 %d 处，牌桌源稿 %d 处）：%s' % (k, k2, old[:60]))
    s = s.replace(old, new)


# ---- 下面这一段照抄进 build.py 的 main() 里（接在第 8 条后头、写文件以前）就行 ----
# 9. 11-29 介绍页洗稿第一层：四纪各添白话（plain 横屏用、brief 竖屏用），点开哪一条画带，底下那行字出这一纪的；她开场那一句换成平常话
rep("  /* 四纪。牌下面那一句是占位的；", "  /* 四纪。牌下面那一句是占位的，plain、brief 是这一纪的白话（11-29，点开这一条的时候写在底下那行字里，横屏 plain、竖屏 brief）；")
rep("line: '天亮以前，人只有火。', fx:", "line: '天亮以前，人只有火。', plain: '魔兽横行的一万年。人从火堆边走到王国，再走到浮空的帝国。', brief: '魔兽横行一万年，人从火堆走到帝国。', fx:")
rep("line: '神和魔神倒在墙的两边，墙还站着。', fx:", "line: '神和魔神倒在墙的两边，墙还站着。', plain: '神和魔神开战的一万年。人在横贯大陆的长墙上守到最后。', brief: '神和魔神开战一万年，人守在长墙上。', fx:")
rep("line: '机器睡了，剑醒了。两个王背对背走远。', fx:", "line: '机器睡了，剑醒了。两个王背对背走远。', plain: '大战停了的九百年。两个女孩各自长成了东边和西边的王。', brief: '大战停了九百年，两个女孩长成了王。', fx:")
rep("line: '地开了。人一层一层往下走。', fx:", "line: '地开了。人一层一层往下走。', plain: '大地裂开一口深井。冒险者结成公会，一层一层往下探了一千年。', brief: '大地裂开深井，冒险者探了一千年。', fx:")
rep("    say('', `${ERAS[k].name} · ${hover ? '点一下' : '再点一下'}，选定这一纪`);",
    "    say(WIDE ? ERAS[k].plain : ERAS[k].brief, `${ERAS[k].name} · ${hover ? '点一下' : '再点一下'}，选定这一纪`);          /* 11-29 这一纪的白话：诗底下放不下，点开哪一条，底下那行字出哪一条的。横屏出 plain，竖屏出短的 brief（一行放得下，不往上顶到底下那条画带的字） */")
rep("    await say('「生者自有去处，亡魂也有归程。」');", "    await say('「活着有去处，死了也有回去的路。」');")
# ---- 到这里 ----

print('rep 对不上', bad, '处；套完跟现在的 index.html', '一字不差' if s == now else '✗ 不一样')
if s != now:
    import difflib
    for l in list(difflib.unified_diff(s.split('\n'), now.split('\n'), lineterm='', n=0))[:12]:
        print(l[:200])
