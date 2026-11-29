# 11-28 夜 固定栏高。用户原话：“关于卡内美化，我在想的是可以给每个栏位设计一个固定的高度。这样子几百几千轮后也不会导致格式崩坏，
# 而是在这个栏位里面滚轮滑动。”看了样张以后回“固定栏高”进卡。备注和样张在 固定栏高/，截图在 截图/固定栏高_11-28/。
#
# 做法：每一页（面板、伟业、背包、家业、同行、见闻、扩展、地图、记忆、战斗）的身子 .sz-pane-body 封顶一屏高，超出来的在页里滚；
# 题头和“返回手札”那一行在 .sz-pane-head 里，不跟着滚。是封顶不是定死，东西少的页照旧矮。
# 高度照屏幕算：100dvh 减输入栏（--fm-dk0 是手机上收起来的输入栏，没有就用 --fm-dock），再减页上头下头那些东西（顶栏、楣饰、题头、页签、回复底下那排钮），
# 电脑 346px、手机 250px，是在复刻台 1920×1080 和 390×844 上量出来的：页签正好露在这一页底下。屏幕太矮的时候至少留 260px。
# 没有锁 overscroll：页里滚到头，接着滚外面的对话，鼠标和手指不会困在页里。
# 底下淡出一小截，看得出下面还有东西；身子底下多留 18px，滚到底的时候淡掉的是空白。
# 原来贴着屏幕顶 116px 的三样（背包和伟业右边的详情卡、同行页的立绘），页成了滚动框以后改成贴着这一页自己的顶。
# 接法：make_css_frame.py 末尾 out += pane_cap.CSS_ADD（在换 @R@ 那一串前头）。

CAP = 'max(260px, calc(100dvh - var(--fm-dk0, var(--fm-dock, 134px)) - 346px))'
CAP_M = 'max(240px, calc(100dvh - var(--fm-dk0, var(--fm-dock, 68px)) - 250px))'
FADE = 'linear-gradient(180deg, #000 0, #000 calc(100% - 18px), transparent 100%)'

CSS_ADD = '\n'.join([
    '/* ---------- 固定栏高（11-28）：每一页的身子封顶一屏，超出来的在页里滚 ---------- */',
    '@R@ .sz-page.sz-pane>.sz-pane-body{max-height:' + CAP + ';overflow-y:auto;overflow-x:hidden;scrollbar-width:thin;'
    'scrollbar-color:color-mix(in srgb, var(--fm-edge2) 75%, transparent) transparent;margin-right:-8px;padding-right:8px;padding-bottom:18px;'
    '-webkit-mask-image:' + FADE + ';mask-image:' + FADE + '}',
    '@R@ .sz-page.sz-pane>.sz-pane-body::-webkit-scrollbar{width:6px}',
    '@R@ .sz-page.sz-pane>.sz-pane-body::-webkit-scrollbar-thumb{border-radius:3px;background:color-mix(in srgb, var(--fm-edge2) 75%, transparent)}',
    '@R@ .sz-page.sz-pane>.sz-pane-body::-webkit-scrollbar-track{background:transparent}',
    '@R@ .sz-pane-body .sz-gridit .sz-tip,@R@ .sz-pane-body .sz-abs .sz-tip,@R@ .sz-pane-body .sz-npc-b>.sz-por{top:4px}',
    '@media (max-width:639px){@R@ .sz-page.sz-pane>.sz-pane-body{max-height:' + CAP_M + ';margin-right:-4px;padding-right:4px}}',
])
