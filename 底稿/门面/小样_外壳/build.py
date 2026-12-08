#!/usr/bin/env python3
# 外壳（11-15 拼装那一轮）：牌桌那一页加上装书的那一格、建档、请离那一眼、确认页，就是整个门面的头一页。
#   python -I -X utf8 build.py        从 ../小样_牌桌/index.html 出 index.html，牌桌的图拷进 assets/
# 牌桌那一页（定在第十九版）不动，这里照原文对上了才改几处；外壳自己的东西在 shell.css、shell.js。
# 本地看：.claude/launch.json 的 front-shell（8772，根是 底稿/门面/），开 http://localhost:8772/小样_外壳/local.html
import io
import os
import shutil
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.normpath(os.path.join(HERE, '..', '小样_牌桌'))


def main():
    s = open(os.path.join(TABLE, 'index.html'), encoding='utf-8').read()

    def rep(old, new, n=1):
        nonlocal s
        k = s.count(old)
        if k != n:
            raise SystemExit('对不上（%d 处）：%s' % (k, old[:80]))
        s = s.replace(old, new)

    # 1. 共用的世界之书、大图书馆（11-24）、外壳自己的样式和脚本。A() 是图和数据的地址怎么换：这一页装进卡里的时候整页有 <base> 指到图床，原样就行
    rep("<script>\n(() => {\n  const $ = s => document.querySelector(s);",
        "<link rel=\"stylesheet\" href=\"common/codex.css\">\n<link rel=\"stylesheet\" href=\"common/library.css\">\n<link rel=\"stylesheet\" href=\"common/quickref.css\">\n<link rel=\"stylesheet\" href=\"common/rulebook.css\">\n<link rel=\"stylesheet\" href=\"common/changelog.css\">\n<link rel=\"stylesheet\" href=\"shell.css\">\n"
        "<script>window.A = window.A || ((p) => p);</script>\n<script src=\"common/codex.js\"></script>\n<script src=\"common/library.js\"></script>\n<script src=\"common/quickref.js\"></script>\n<script src=\"common/rulebook.js\"></script>\n<script src=\"common/changelog.js\"></script>\n"
        "<script>\n(() => {\n  const $ = s => document.querySelector(s);")
    rep("  intro();\n})();\n</script>", "  intro();\n})();\n</script>\n<script src=\"shell.js\"></script>")
    # 2. 选定一纪以后多一个“翻开这一本”，外壳接手
    rep('<div id="acts" hidden><button id="again" type="button">再选一纪</button>', '<div id="acts" hidden><button id="openBook" type="button">翻开这一本</button><button id="again" type="button">再选一纪</button>')
    rep("    say('', '往下是这一纪的书。小样到这里');\n    acts.hidden = false; stage = 'done'; phase('ok');",
        "    say('', '');\n    acts.hidden = false; stage = 'done'; phase('ok'); if (window.Shell) Shell.onEra(picked);")
    rep("  window.__tb = {   /* 本地验的时候用 */\n", "  window.__tb = {   /* 本地验的时候用；外壳也靠它问牌桌走到哪了 */\n    get picked() { return picked; }, again: () => enterChoose(true),\n")
    # 3. 书开着的时候牌桌不画（省显存和电）
    rep("  function frame(now) {\n", "  function frame(now) {\n    if (window.__tbPause) { last = now; raf(frame); return; }\n")
    # 4. 手的图要进画布和 WebGL：装进卡里是从图床载，得带跨域标记
    rep('<img id="hOpen" src="assets/hand9_open.webp" alt="">', '<img id="hOpen" crossorigin="anonymous" src="assets/hand9_open.webp" alt="">')
    rep('<img id="hHold" src="assets/hand9_take.webp" alt="">', '<img id="hHold" crossorigin="anonymous" src="assets/hand9_take.webp" alt="">')
    # 5. 日里的介绍页没有 localStorage，“换轻量画法”记不住：改记在 window.name 里（11-12 探针量过，重载以后还在），外壳左下角一枚小钮能手动换
    rep("if (q.has('lite')) LITE = true;", "if (q.has('lite') || /tb:lite/.test(window.name || '')) LITE = true;")
    rep("store.set('tb_step', 'ok'); location.reload(); });", "store.set('tb_step', 'ok'); try { window.name = ''; } catch (e) {} location.reload(); });")
    # 6. 这一格还没有大小（日里先按 0×0 建出来），或者书开着、牌桌整个收起来的时候，不照 0 去排版
    rep("    const W = view.clientWidth, H = view.clientHeight;\n    S = H / 1536;", "    const W = view.clientWidth, H = view.clientHeight;\n    if (!W || !H) return;\n    S = H / 1536;")
    # 7. 牌桌有一条“谁滚了就按回原位”的监听（捕获阶段，挂在 window 上），本意是不让整页和舞台被带着滚走。
    #    外壳添的那几层（建档、确认页、世界之书）也在这一页里，同样被它按回 0，建档页就滚不动、够不着底下那枚钮（11-16 用户在日里上碰到的）。
    #    改成只管整页和 #view 里头，外壳那几层在 #view 外头，各滚各的。
    rep("    if (t && (t.scrollTop || t.scrollLeft)) { t.scrollTop = 0; t.scrollLeft = 0; }",
        "    if (t && t !== document.scrollingElement && t !== document.body && !view.contains(t)) return;      /* 外壳添的几层自己要滚 */\n"
        "    if (t && (t.scrollTop || t.scrollLeft)) { t.scrollTop = 0; t.scrollLeft = 0; }")
    # 8. 第五张牌（11-24，此刻）：四条画带铺开以后，外壳在正中落一张正面朝上的牌（shell.js 的 nowCard），底下那一句跟着改
    rep("    say('四张牌，四个纪元。', '点一个纪元');", "    say('四张是她给你看的过去。正中那一张，是你本来要去的地方。', '点一个纪元，或者翻开亮着的那一张');")
    # 9. 11-29 介绍页洗稿第一层：四纪各添白话（plain 横屏用、brief 竖屏用），点开哪一条画带，底下那行字出这一纪的。她开场那一句是题签，不动
    rep("  /* 四纪。牌下面那一句是占位的；", "  /* 四纪。牌下面那一句是占位的，plain、brief 是这一纪的白话（11-29，点开这一条的时候写在底下那行字里，横屏 plain、竖屏 brief）；")
    rep("line: '天亮以前，人只有火。', fx:", "line: '天亮以前，人只有火。', plain: '魔兽横行的一万年。人从火堆边走到王国，再走到浮空的帝国。', brief: '魔兽横行一万年，人从火堆走到帝国。', fx:")
    rep("line: '神和魔神倒在墙的两边，墙还站着。', fx:", "line: '神和魔神倒在墙的两边，墙还站着。', plain: '神和魔神开战的一万年。人在横贯大陆的长墙上守到最后。', brief: '神和魔神开战一万年，人守在长墙上。', fx:")
    rep("line: '机器睡了，剑醒了。两个王背对背走远。', fx:", "line: '机器睡了，剑醒了。两个王背对背走远。', plain: '大战停了的九百年。两个女孩各自长成了东边和西边的王。', brief: '大战停了九百年，两个女孩长成了王。', fx:")
    rep("line: '地开了。人一层一层往下走。', fx:", "line: '地开了。人一层一层往下走。', plain: '大地裂开一口深井。冒险者结成公会，一层一层往下探了一千年。', brief: '大地裂开深井，冒险者探了一千年。', fx:")
    rep("    say('', `${ERAS[k].name} · ${hover ? '点一下' : '再点一下'}，选定这一纪`);",
        "    say(WIDE ? ERAS[k].plain : ERAS[k].brief, `${ERAS[k].name} · ${hover ? '点一下' : '再点一下'}，选定这一纪`);          /* 11-29 这一纪的白话：诗底下放不下，点开哪一条，底下那行字出哪一条的。横屏出 plain，竖屏出短的 brief（一行放得下，不往上顶到底下那条画带的字） */")
    # 10. 11-29 深夜：牌桌的字换成用户定的五句短诗（电脑整句 line、手机“四字，后半句” short），进门那一行是此刻那一句，提示说白话；竖屏她的话垫一层底
    rep("line: '天亮以前，人只有火。', plain:", "line: '长夜将尽，英雄于火前起誓：斩兽，立国，铸名，携灯火登临高天。', short: '长夜将尽，携灯火登临高天。', plain:")
    rep("line: '神和魔神倒在墙的两边，墙还站着。', plain:", "line: '拂晓未抵，神与魔神征战万年：凡人以鲜血染红白墙，为摇篮守望黎明。', short: '拂晓未抵，为摇篮守望黎明。', plain:")
    rep("line: '机器睡了，剑醒了。两个王背对背走远。', plain:", "line: '神战止于一场灰雨，无关乎对错：两个女孩自余烬拾起犁与剑，各自成王。', short: '灰雨息祭，自余烬拾起犁与剑。', plain:")
    rep("line: '地开了。人一层一层往下走。', plain:", "line: '大地裂开深井，万千旅人以旅印叩问其底：如繁星燃尽自身，只为照亮井下的长夜。', short: '满天繁星，燃尽自身照亮深井。', plain:")
    rep('<span class="b">${era.line}</span></span><span class="bshade">', '<span class="b"><span class="bl">${era.line.replace(\'：\', \'：<br>\')}</span><span class="bs">${era.short}</span></span></span><span class="bshade">')
    rep("lock.querySelector('.b').textContent = era.line;", "lock.querySelector('.b').textContent = WIDE ? era.line : era.short;")
    rep("    say('四张是她给你看的过去。正中那一张，是你本来要去的地方。', '点一个纪元，或者翻开亮着的那一张');", "    say(WIDE ? '门扉将启，终局已近：踏上旅途吧，这一回执印的人是你。' : '门扉之启，迎长风踏上旅途。', WIDE ? '四张是过去的纪元，中间亮着的那一张是现在 · 点一张牌看它讲什么，再点一下进去' : '四张是过去，亮着的是现在 · 点一张牌');          /* 11-29 深夜用户定的五句短诗：电脑整句、手机“四字，后半句” */")
    rep('#cap{min-height:4.2em;text-align:center;', '.btxt .b .bl{display:none}#world.wide .btxt .b .bl{display:inline}#world.wide .btxt .b .bs{display:none}\n#world:not(.wide) #cap{margin-inline:-18px;padding:26px 18px 16px;background:linear-gradient(180deg,rgba(6,8,18,0),rgba(6,8,18,.9) 34%)}\n#cap{min-height:4.2em;text-align:center;')
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8', newline='\n').write(s)
    # 牌桌用的图（index_v*.html 那些旧图不拷）
    need = ['table.webp', 'hand9_open.webp', 'hand9_take.webp'] + ['%s_%d.webp' % (p, i) for p in ('era', 'back', 'bb') for i in range(4)]
    os.makedirs(os.path.join(HERE, 'assets'), exist_ok=True)
    for f in need:
        shutil.copy2(os.path.join(TABLE, 'assets', f), os.path.join(HERE, 'assets', f))
    print('index.html', len(s), '字，图', len(need), '张')


if __name__ == '__main__':
    main()
