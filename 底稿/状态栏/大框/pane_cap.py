# 11-28 夜 固定栏高。用户原话：“关于卡内美化，我在想的是可以给每个栏位设计一个固定的高度。这样子几百几千轮后也不会导致格式崩坏，
# 而是在这个栏位里面滚轮滑动。”看了样张以后回“固定栏高”进卡。备注和样张在 固定栏高/，截图在 截图/固定栏高_11-28/。
#
# 做法：每一页（面板、伟业、背包、家业、同行、见闻、扩展、地图、记忆、战斗）的身子 .sz-pane-body 封顶一屏高，超出来的在页里滚；
# 题头和“返回手札”那一行在 .sz-pane-head 里，不跟着滚。是封顶不是定死，东西少的页照旧矮。
# 高度照屏幕算：100dvh 减输入栏（--fm-dk0 是手机上收起来的输入栏，没有就用 --fm-dock），再减页上头下头那些东西（顶栏、楣饰、题头、页签、回复底下那排钮），
# 电脑 346px、手机 250px，是在复刻台 1920×1080 和 390×844 上量出来的：页签正好露在这一页底下。
# 没有锁 overscroll：页里滚到头，接着滚外面的对话，鼠标和手指不会困在页里。
# 底下淡出一小截，看得出下面还有东西；身子底下多留 18px，滚到底的时候淡掉的是空白。
# 原来贴着屏幕顶 116px 的三样（背包和伟业右边的详情卡、同行页的立绘），页成了滚动框以后改成贴着这一页自己的顶。
# 接法：make_css_frame.py 末尾 out += pane_cap.CSS_ADD（在换 @R@ 那一串前头）。
#
# 11-29 玩家（Jan7456）：“角色面板在屏幕右侧的装备介绍会被屏幕和对话框遮住一多半，如果改成居中的话会不会更好一点？”
# 复刻台上量（tools/dryrun/tip_probe.mjs，装备格都穿上东西的样本）：
#   - 页的身子成了滚动框，面板装备格的小卡是绝对定位伸出去的，伸出页外的那一截被裁。1920×1080 页高 586px 还看得见九成，
#     笔记本那种矮屏（视口高 650 到 730）页只剩下限 260px，小卡只看得见 5% 到 71%。11-28i 那一回样本的装备格是空的，没量出来。
#   - 手机上右排的主手没在“小卡靠右”的名单里，小卡掉出屏幕右边，只看得见 22%（这一条 11-28i 以前就有）。
# 改了三样：
#   1. 封顶的下限从 260px 抬到“屏幕高减 200，至多 440，至少 260”：矮屏上页不再只有一小条，带原画的详情卡（381px）放得下。
#   2. 面板的装备小卡不再跟着格子那一排往下挂：电脑上一律开在右边那一栏顶上（人形右边，盖着名字和几条，不盖别的装备格），
#      手机上一律开在头一排底下、靠着格子所在的那一边（照 --x 算，不再列名单）。小卡自己至多跟页一样高，再长在卡里滚。
#      电脑上点住的小卡右上角也出叉（原来只有手机有），点一下收起。
#   3. 面板一列的版面（1099px 以下）下限另算（小卡开在头一排底下，要多 62px）。
#   背包右边粘住的详情卡同样至多跟页一样高。

INNER = 'calc(100dvh - var(--fm-dk0, var(--fm-dock, 134px)) - 346px)'
INNER_M = 'calc(100dvh - var(--fm-dk0, var(--fm-dock, 68px)) - 250px)'
FLOOR = 'clamp(260px, calc(100dvh - 200px), 440px)'
CAP = 'max(%s, %s)' % (FLOOR, INNER)
CAP_M = 'max(240px, %s)' % INNER_M
# 面板一列的版面：小卡开在头一排底下（62px），带原画的小卡 397px，再留淡出那 18px
FLOOR_P1 = 'clamp(300px, calc(100dvh - 200px), 480px)'
CAP_P1 = 'max(%s, %s)' % (FLOOR_P1, INNER)
CAP_P1M = 'max(%s, %s)' % (FLOOR_P1, INNER_M)
FADE = 'linear-gradient(180deg, #000 0, #000 calc(100% - 18px), transparent 100%)'
TIP = '@R@ .p-panel .sz-pane-body .sz-sl .sz-tip'
PIN_X = '@R@ .p-panel .sz-pane-body .sz-sl:has(>.sz-face input:checked) .sz-tip-x'

CSS_ADD = '\n'.join([
    '/* ---------- 固定栏高（11-28）：每一页的身子封顶一屏，超出来的在页里滚 ---------- */',
    '@R@ .sz-page.sz-pane>.sz-pane-body{max-height:' + CAP + ';overflow-y:auto;overflow-x:hidden;scrollbar-width:thin;'
    'scrollbar-color:color-mix(in srgb, var(--fm-edge2) 75%, transparent) transparent;margin-right:-8px;padding-right:8px;padding-bottom:18px;'
    '-webkit-mask-image:' + FADE + ';mask-image:' + FADE + '}',
    '@R@ .sz-page.sz-pane>.sz-pane-body::-webkit-scrollbar{width:6px}',
    '@R@ .sz-page.sz-pane>.sz-pane-body::-webkit-scrollbar-thumb{border-radius:3px;background:color-mix(in srgb, var(--fm-edge2) 75%, transparent)}',
    '@R@ .sz-page.sz-pane>.sz-pane-body::-webkit-scrollbar-track{background:transparent}',
    '@R@ .sz-pane-body .sz-gridit .sz-tip,@R@ .sz-pane-body .sz-abs .sz-tip,@R@ .sz-pane-body .sz-npc-b>.sz-por{top:4px}',
    '/* 11-29 面板的装备小卡：整张落在页里（电脑开在右栏顶上，手机开在头一排底下），卡自己至多跟页一样高 */',
    '@media (min-width:1100px){',
    '  ' + TIP + '{left:calc(318px - var(--x, 0) * 242px);top:calc(-8px - var(--y, 0) * 84px)}',
    '  ' + TIP + '-in,@R@ .sz-pane-body .sz-gridit .sz-tip-in{max-height:calc(' + CAP + ' - 44px);overflow-y:auto;scrollbar-width:thin}',
    '  ' + PIN_X + '{display:block;position:absolute;z-index:3;right:6px;top:6px;width:24px;height:24px;border-radius:50%;background:rgb(0 0 0 / .42);cursor:pointer}',
    '  ' + PIN_X + ' input{display:none!important}',
    '  ' + PIN_X + '::before,' + PIN_X + '::after{content:"";position:absolute;left:6px;right:6px;top:11px;height:2px;background:#fff;transform:rotate(45deg)}',
    '  ' + PIN_X + '::after{transform:rotate(-45deg)}',
    '}',
    '@media (max-width:1099px){',
    '  @R@ .sz-page.sz-pane.p-panel>.sz-pane-body{max-height:' + CAP_P1 + '}',
    '  ' + TIP + '{--tw:min(280px, calc(100vw - 76px));width:var(--tw);left:calc(var(--x, 0) * (58px - var(--tw)));right:auto;top:calc(62px - var(--y, 0) * 84px)}',
    '  ' + TIP + '-in{max-height:calc(' + CAP_P1 + ' - 82px);overflow-y:auto;scrollbar-width:thin}',
    '}',
    '@media (max-width:639px){',
    '  @R@ .sz-page.sz-pane>.sz-pane-body{max-height:' + CAP_M + ';margin-right:-4px;padding-right:4px}',
    '  @R@ .sz-page.sz-pane.p-panel>.sz-pane-body{max-height:' + CAP_P1M + '}',
    '  ' + TIP + '-in{max-height:calc(' + CAP_P1M + ' - 82px)}',
    '}',
])
