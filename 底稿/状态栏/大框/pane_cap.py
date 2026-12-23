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
#
# 11-29 手机真机上的四处（玩家截图在 截图/手机适配_11-29/，备注.md 第八节），都在末尾 MOBILE_1129 那一段：
#   1. 页头：标题的行高吃的是平台正文那 20px，21px 的字一折行两行就叠在一起；月银纪、纷争纪、山铜纪的标题十来个字，手机上一定折。
#      modules_css 里“手机上这几纪的页头字收到 17px”那一条没带 !important，叫 21px!important 压着，从来没生效。返回钮也跟着折成两三行。
#   2. 右排的装备格比骨架格偏右 4px（640 到 1099 宽偏 8px），格名印成两层：装备格是挂在页的身子上的，11-28i 给身子右边留了一道滚动条的空，
#      “100% 减 58px”就多算了这一道。同一条负边距还把一列版面里本该居中的身子挤到了右边（488 到 1099 宽）。
#   3. 手机上开着一页的时候，垫在底下的手札（淡到一成四）整个隐掉：页封了顶比手札矮，顶上透出一条字，还有钉在屏幕顶上的队友浮栏。
#   4. 状态小签的说明卡：手机上往下开，开在那一排签底下、跟那一排一样宽；卡改挂在那一排签上，靠右的签的卡不再伸出页外被裁（电脑上也裁，一并治了）。
#   电脑上顺带：装备小卡的 top 从 -8px 改 0px（顶上 8px 被页的身子裁掉）。
# 苹果那两张（主手的小卡右半截被裁、饰品的小卡左边裁掉半个字）量下来是 11-28i 的样式在 320 宽的屏上（放大显示的 iPhone）：页的身子 240px 高、
#   小卡挂在自己那一格底下、272 宽比身子的 252 还宽。11-29c 改过以后在 320 宽上是整张看得见的，这一回没再动它的位置。

INNER = 'calc(100dvh - var(--fm-dk0, var(--fm-dock, 134px)) - var(--fm-hd, 64px) - 282px)'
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
    '  ' + TIP + '{left:calc(318px - var(--x, 0) * 242px);top:calc(0px - var(--y, 0) * 84px)}',   # 11-29 原来是 -8px，顶上 8px 伸在页的身子外头，圆角被裁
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

# ---- 11-29 手机真机上的四处 ----
PBODY = '@R@ .sz-page.sz-pane.p-panel>.sz-pane-body'
ERA3 = ','.join(p + ' .sz-pane-head>b' for p in ('@RM@', '@RS@', '@RB@'))
OPEN = '@R@:has(.sz-tab:not(.t-prose) input:checked)'

MOBILE_1129 = '\n'.join([
    '/* ---------- 11-29 手机真机上的四处（固定栏高/备注.md 第八节） ---------- */',
    '/* 状态小签的说明卡：不再挂在那一颗签上（靠右的签，卡伸出页外被裁），改挂在那一排签上，至多跟那一排一样宽；亮着的那一颗描一圈。电脑照旧往上开 */',
    '@R@ .sz-buffs{position:relative}',
    '@R@ .sz-buffs>.sz-buff{position:static}',
    '@R@ .sz-buffs>.sz-buff:is(:hover,:focus){box-shadow:inset 0 0 0 1.5px var(--bc), 0 0 12px color-mix(in srgb, var(--bc) 55%, transparent)}',
    '@R@ .sz-buffs .sz-btip{max-width:min(260px, 100%)}',
    '@R@ .sz-buffs .sz-btip::after{content:none}',
    '@media (max-width:1099px){',
    '  /* 面板一列的版面：身子照旧居中（封顶那一条的负边距把它挤到了右边）；右排的装备格是挂在身子上的，身子右边那一道留给滚动条的空（--pg）要减掉，不然比骨架格偏右，格名印成两层 */',
    '  ' + PBODY + '{--pg:8px;max-width:428px;margin-left:auto;margin-right:max(-8px, calc((100% - 436px) / 2))}',
    '  @R@ .p-panel .sz-pane-body>.sz-sl{left:calc(var(--x, 0) * (100% - 58px - var(--pg, 0px)))}',
    '  /* 状态小签的说明卡往下开，开在那一排签底下、跟那一排一样宽，不压 HP、MP 那几条和别的签 */',
    '  @R@ .sz-buffs .sz-btip{right:0;top:calc(100% + 8px);bottom:auto;width:auto;max-width:none}',
    '}',
    '@media (max-width:359px){',
    '  /* 320 宽的屏（放大显示的 iPhone、老的小屏机）：迷宫纪那几个五个字的标题也收一号，不折行。排在下面 639 那一段前头，三纪的 17px 照旧盖它 */',
    '  @R@ .sz-pane-head>b{font-size:18px!important;letter-spacing:.08em}',
    '}',
    '@media (max-width:639px){',
    '  ' + PBODY + '{--pg:4px;max-width:424px;margin-right:max(-4px, calc((100% - 428px) / 2))}',
    '  /* 页头：标题折行的时候行距照字号算（原来吃的是平台正文的 20px，两行叠在一起）；返回钮不折行、靠右；三纪的长标题收到 17px（原来那一条没带 !important，没生效）；标题后头那道线和徽记让出地方 */',
    '  @R@ .sz-pane-head{gap:9px}',
    '  @R@ .sz-pane-head::after{display:none}',
    '  @R@ .sz-pane-head>i{width:32px;height:32px}',
    '  @R@ .sz-pane-head>i::before{inset:7px}',
    '  @R@ .sz-pane-head>b{min-width:0;line-height:1.3;text-wrap:balance}',
    '  ' + ERA3 + '{font-size:17px!important;letter-spacing:.05em}',
    '  @R@ .sz-pane-head>.sz-x{flex:none;margin-left:auto;white-space:nowrap}',
    '  /* 开着一页的时候，垫在底下的手札整个隐掉（电脑上是淡到一成四垫着；手机上那一页封了顶，比手札矮，顶上会透出一条字和钉在屏幕顶上的队友浮栏） */',
    '  ' + OPEN + ' .sz-page.sz-prose{opacity:0}',
    '}',
])

CSS_ADD += '\n' + MOBILE_1129
