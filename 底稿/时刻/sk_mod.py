#!/usr/bin/env python3
# 12-07 模组「时刻」（群里羽毛提灯怕在月银纪随手做点事把后世弄没；用户的点子：“历史上绝对的时间点，几乎不可违逆的【时刻】”，方向稿 根目录 时刻DLC_方向稿.md，用户回“时刻的ok”）。
# 世界书在 sk_lore.py（核心规矩常亮一条、五张小单子、各纪时刻条）。这里是显示：模型有事的那一轮在 §记忆 前头写
#   §MOD｜时刻｜兆｜刻名｜兆头一句
#   §MOD｜时刻｜临｜刻名｜纪年｜落下来的是什么，一句｜主角 在场
#   §MOD｜时刻｜过｜刻名｜如常／补位／改写｜一句
#   §MOD｜时刻｜世界线｜大势 一句｜改写 一句
# 12-08f 添了“近了”的演出（用户试了一局没拦下登神术那一夜：“可以在正文里面通过dlc加入一些演出，让玩家知道时刻或者大势要来了”）：
#   §MOD｜时刻｜近｜刻名｜还有多久｜兆头一句              一个月以内，针比兆又近半格，带倒数
#   §MOD｜时刻｜将临｜刻名｜纪年｜就要落下来的是什么，一句  下一轮就落，正文停在那一口气上；画成一道带子，挪到分支上头
#   §MOD｜时刻｜分歧｜题｜这一下掰得动什么，一句           大势的岔口；同样一道带子挪到分支上头
#   分支末尾带〔刻〕〔势〕的，记号拿掉（送进输入框的字里也拿掉），换成刻盘、浪纹的小标
# 本体展开成 <div class="sz-nw sz-card" data-k="MOD" data-m="时刻"><b class="sz-nwt"><span class="sz-modn">时刻 · </span>兆</b><span class="sz-arct">格 · 格</span></div>，
# 几行包在 <div class="sz-nw sz-mods" data-k="时刻"> 里。这里拼成四种牌，整块挪到正文页的地名牌前头（跟「演出」同一个位置，两卷同装各排各的）。
# 徽记是样式画的一只二十二格的刻盘（桌上那二十二刻），不用图。
#   python -I -X utf8 底稿/时刻/sk_mod.py [--push] [--ver 12-07] [--local]
#   本地看：--local 出 _本地测.json，底稿/结算/merge_local.py 把它的正则接在本体卡后头给 tools/dryrun/render.mjs
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', '外链样式'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', '大框'))
sys.path.insert(0, HERE)

OUT = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
CSSOUT = os.path.join(ROOT, '底稿', '状态栏', '外链样式', 'out')
MAN = os.path.join(HERE, 'sk_manifest.json')
SP = r'<span class="sz-modn">时刻 · <\/span>'
EOL = r'<\/span><\/div>'
END = r'<div class="sz-nw sz-mods"|<div class="jd-book"|<\/ol><\/details>'      # 这一块的后头：别的模组的那一块，或者这一页的结尾
# 12-07 这一块到哪为止：原来只往后找“后头跟着 END 的 </div>”，这几行后头跟着别的东西（一段话、魔宠卡、写错地方的分支和装备）时一路找过头，
#   找到后面哪一页的结尾去，把当中的几页一起拖进正文，分支落进了「记忆」页。现在本体（12-07d 起）在每一块模组记录的末尾垫一枚记号，照它认；
#   老的本体没有记号，照旧找后头的接头，可不许越过这一页、不许越过下一块（找不到就不挪，整块留在扩展页，页签还在）
ME = r'<i class="sz-me"><\/i>'
IN = r'(?:(?!<section|<div class="sz-nw sz-mods"|<div class="jd-book")[\s\S])*?'


def row(kind):
    return r'<div class="sz-nw sz-card" data-k="MOD" data-m="时刻"><b class="sz-nwt">' + SP + kind + r'<\/b><span class="sz-arct">'


def rx(regex, rep):
    return {'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': regex, 'replaceString': rep}


DIAL = '<i class="sk-dial"></i>'
OMEN = '<div class="sk-omen">' + DIAL + '<small class="sk-k"></small><b class="sk-n">%s</b><span class="sk-d">%s</span></div>'
FALL = ('<div class="sk-fall" data-p="%s"><i class="sk-beam"></i>' + DIAL + '<span class="sk-x"><small class="sk-k"></small><b class="sk-n">%s</b><em class="sk-y">%s</em>'
        '<span class="sk-d">%s</span><i class="sk-p"></i></span></div>')
PAST = '<div class="sk-past" data-r="%s">' + DIAL + '<small class="sk-k"></small><b class="sk-n">%s</b><i class="sk-r"></i><span class="sk-d">%s</span></div>'
LINE = '<div class="sk-line"><small class="sk-k"></small><span class="sk-l1">%s</span><span class="sk-l2">%s</span></div>'
# 12-08f 近了的演出：近（牌，跟兆同排在地名牌前头）；将临、分歧（带子，挪到分支上头，sk-ee 是带子的收尾记号）
NEAR = '<div class="sk-omen sk-near">' + DIAL + '<small class="sk-k"></small><b class="sk-n">%s</b><em class="sk-cd">%s</em><span class="sk-d">%s</span></div>'
EVE = ('<div class="sk-eve" data-k="刻"><i class="sk-halo"></i>' + DIAL + '<span class="sk-x"><small class="sk-k"></small><b class="sk-n">%s</b><em class="sk-y">%s</em>'
       '<span class="sk-d">%s</span><i class="sk-last"></i></span><i class="sk-ee"></i></div>')
FORK = ('<div class="sk-eve sk-fork" data-k="势"><i class="sk-halo"></i><i class="sk-wv"></i><span class="sk-x"><small class="sk-k"></small><b class="sk-n">%s</b>'
        '<span class="sk-d">%s</span><i class="sk-last"></i></span><i class="sk-ee"></i></div>')
# 分支末尾的记号：〔刻〕直冲一处时刻，〔势〕掰得动眼下的大势（括号写成【】[]（）的、写成改刻、大势的也认）
OPEN, CLOSE = '[〔【\\[（(]', '[〕】\\]）)]'
MARK = {'刻': '(?:改刻|时刻|刻)', '势': '(?:大势|分歧|势)'}

# 12-07b 世界线的册子（玩家羽毛提灯：【世界线】那一轮是纯字、没有专门的栏可以看；用户：让它在记忆栏里追加记录玩家造成的涟漪、浪潮、时刻变动）。
# 记忆区多一类 §记忆｜世界线｜改写|补位|大势|涟漪｜题｜纪年，地点｜一句，本体照「记忆各行」展开成
#   <div class="sz-mm" data-k="世界线"><span class="m-t">改写 · 题 · 纪年，地点 · 一句</span></div>（竖线叫本体换成了“ · ”）
# 这里画成一行一张的小牌，记忆页头上那一排筛选钮里添一枚「世界线」、添一道分组题头（都只在有这一类的行时才添）。
# 【世界线】那一轮是功能命令轮，本体只给一道小题、底下原样照 Markdown 排，所以那一轮的行不走 § 记录，写成〔刻盘〕〔改写〕〔大势〕这种行首带记号的行，这里直接认。
MROW = r'<div class="sz-mm" data-k="世界线"><span class="m-t">'
MEND = r'<\/span><\/div>'
SEP = '(?: · |｜)'          # 本体把记忆行里的竖线换成了“ · ”，两种都认
KIND = '(改写|补位|大势|涟漪)'
ROW = ('<div class="%s" data-t="%s"><i class="sk-dial sk-wi"></i><span class="sk-wh"><em class="sk-wt"></em><b class="sk-wn">%s</b><time class="sk-ww">%s</time></span>'
       '<span class="sk-wd">%s</span></div>')
WROW = lambda t, n, w, d: ROW % ('sz-mm sk-wl" data-k="世界线', t, n, w, d)        # 记忆页里的一行（留着 sz-mm 和 data-k，本体的筛选和计数照认）
FROW = lambda t, n, w, d: ROW % ('sk-wl sk-fl', t, n, w, d)                        # 【世界线】那一轮里的一行
WL_TAB = '<label class="sz-mt" data-k="世界线"><input type="radio" name="sz-mf"><i class="sk-dial"></i><em></em><b>世界线</b><span class="sk-tb"><i></i><i></i><i></i></span></label>'
WL_HEAD = '<div class="sz-mh" data-k="世界线"><i class="sk-dial"></i><b>世界线</b><small></small><em></em></div>'
PLATE = ('<div class="sk-plate" style="--n:%s;--p:%s"><i class="sk-big"><i class="sk-bd"></i><i class="sk-bl"></i><i class="sk-bf"></i><b class="sk-bn">%s<small>%s</small></b></i>'
         '<span class="sk-px"><small class="sk-k"></small><b class="sk-pn">%s</b><span class="sk-ps"><i class="sk-s1"><b>%s</b></i><i class="sk-s2"><b>%s</b></i><i class="sk-s3" data-c="%s"><b>%s</b></i></span></span></div>')
PLATE0 = '<div class="sk-plate sk-plate0"><i class="sk-dial"></i><span class="sk-px"><small class="sk-k"></small><b class="sk-pn">%s</b></span></div>'


def ledger():
    """世界线的册子：记忆页里的那一类，和【世界线】那一轮。排在载样式那一条前头"""
    N = r'[^｜\n0-9]*([0-9]{1,3})[^｜\n]*'
    return [
        # —— 记忆页 ——
        # 本体把格子里的箭头换成了一个小元素，换回字（一行至多三处）
        *[rx('/(' + MROW + r'[^<]*)<i class="sz-ar"><\/i>/g', '$1 → ')] * 3,
        # 类名写歪的理顺：前头多写一格“时刻”、改刻、浪潮
        rx('/(' + MROW + r')时刻(?: · |[·・｜ ]|)(?=改|补)/g', '$1'),
        rx('/(' + MROW + r')改刻(?= · |｜)/g', '$1改写'),
        rx('/(' + MROW + r')(?:浪潮|大勢)(?= · |｜)/g', '$1大势'),
        # 并起来的那一行：早先的涟漪
        rx('/' + MROW + '涟漪' + SEP + r'早先[^｜<·]{0,6}' + SEP + r'(?:[^｜<]*?' + SEP + r'|)([^<]*)' + MEND + '/g', WROW('早先', '', '', '$1')),
        # 四格、三格、两格
        rx('/' + MROW + KIND + SEP + r'([^｜<]*?)' + SEP + r'([^｜<]*?)' + SEP + r'([^<]*)' + MEND + '/g', WROW('$1', '$2', '$3', '$4')),
        rx('/' + MROW + KIND + SEP + r'([^｜<]*?)' + SEP + r'([^<]*)' + MEND + '/g', WROW('$1', '$2', '', '$3')),
        rx('/' + MROW + KIND + SEP + r'([^<]*)' + MEND + '/g', WROW('$1', '', '', '$2')),
        # 有这一类的行，页头那一排添一枚筛选钮、一道分组题头（记忆统计排在各行后头）
        rx(r'/(class="sz-mm sk-wl"[\s\S]*?<\/label>)(<\/div><div class="sz-mh" data-k="核心">)/', '$1' + WL_TAB + '</div>' + WL_HEAD + '<div class="sz-mh" data-k="核心">'),
        # —— 【世界线】那一轮 ——
        rx(r'/^〔(?:时刻[·・ ]?|)(?:改刻|改写)〕/gm', '〔改写〕'),
        rx(r'/^〔(?:时刻[·・ ]?|)补位〕/gm', '〔补位〕'),
        rx(r'/^〔(?:浪潮|大勢)〕/gm', '〔大势〕'),
        rx(r'/^〔刻盘〕([^｜\n]*)｜' + N + '｜' + N + '｜' + N + '$/gm', PLATE % ('$2', '$3', '$3', '$2', '$1', '$2', '$3', '$4', '$4')),
        rx(r'/^〔刻盘〕([^｜\n]*)[^\n]*$/gm', PLATE0 % '$1'),
        rx(r'/^〔涟漪〕早先[^｜\n]{0,6}｜(?:[^｜\n]*｜|)([^\n]*)$/gm', FROW('早先', '', '', '$1')),
        rx('/^〔' + KIND + r'〕([^｜\n]*)｜([^｜\n]*)｜([^\n]*)$/gm', FROW('$1', '$2', '$3', '$4')),
        rx('/^〔' + KIND + r'〕([^｜\n]*)｜([^\n]*)$/gm', FROW('$1', '$2', '', '$3')),
        rx('/^〔' + KIND + r'〕([^\n]*)$/gm', FROW('$1', '', '', '$2')),
        rx(r'/^〔如常〕([^\n]*)$/gm', '<div class="sk-none"><i class="sk-dial"></i><span>$1</span></div>'),
    ]


def options():
    """12-08f 分支的记号：末尾（或开头）带〔刻〕〔势〕的那一条换上刻盘、浪纹的小标。送进输入框的 data-value 和看得见的字里都拿掉记号"""
    out = []
    for k, w in MARK.items():
        m = OPEN + w + CLOSE
        out += [
            rx(r'/<li data-action="append-textinput" data-value="([^"]*?) ?' + m + r'">/g', '<li class="sk-opt" data-sk="%s" data-action="append-textinput" data-value="$1">' % k),
            rx(r'/<li data-action="append-textinput" data-value="' + m + r' ?([^"]*)">/g', '<li class="sk-opt" data-sk="%s" data-action="append-textinput" data-value="$1">' % k),
            # 字里带引号、尖括号的那一种本体画成点不了的一条
            rx(r'/<li><span>((?:(?!<\/li>)[\s\S])*?) ?' + m + r'<\/span><\/li>/g', '<li class="sk-opt" data-sk="%s"><span>$1</span></li>' % k),
        ]
    allm = OPEN + '(?:改刻|时刻|刻|大势|分歧|势)' + CLOSE
    out += [
        rx(r'/(<li class="sk-opt"[^>]*><span>)' + allm + r' ?/g', '$1'),
        rx(r'/(<li class="sk-opt"[^>]*><span>(?:(?!<\/li>)[\s\S])*?) ?' + allm + r'(<\/span><\/li>)/g', '$1$2'),
    ]
    return out


def regexes(css_url):
    # 平台给显示正则过一道 safe-regex：一条至多 25 个量词，量词不套量词。可有可无的写 (?:X|)。出模组时自动核（safe_regex_py）
    syn = lambda words, to: rx('/(' + SP + ')(?:' + words + r')<\/b>/g', '$1' + to + '</b>')
    return [
        rx(r'/(data-[mk]="|<span class="sz-modn">|<i class="sz-ic"><\/i>)(?:历史|命运|世界|)时刻(?:面板|栏|记录|)(?=[" <])/g', '$1时刻'),
        rx('/(' + SP + ') +/g', '$1'),
        # 12-08f：临近、迫近原来并进“临”，现在各归近、将临；分歧原来并进“世界线”，现在自己是一种
        syn('兆头|预兆|征兆|前兆|远兆', '兆'), syn('近兆|临近|逼近|渐近|将近', '近'), syn('将至|迫近|临头|即临|将落|将要降临', '将临'),
        syn('降临|落下|来临|到来|至', '临'), syn('已过|过后|之后|过去', '过'), syn('岔口|分岔|岔路|分歧点|大势岔口', '分歧'),
        syn('世界线变动|世界线收束|世界线分歧|变动', '世界线'),
        # 兆
        rx('/' + row('兆') + r'([^<]*?) · ([^<]*)' + EOL + '/g', OMEN % ('$1', '$2')),
        rx('/' + row('兆') + r'([^<]*)' + EOL + '/g', OMEN % ('$1', '')),
        # 近：刻名、还有多久、兆头；只写两格的，第二格是“还有……”就当倒数
        rx('/' + row('近') + r'([^<]*?) · ([^<]*?) · ([^<]*)' + EOL + '/g', NEAR % ('$1', '$2', '$3')),
        rx('/' + row('近') + r'([^<]*?) · (还有[^<·]{1,14})' + EOL + '/g', NEAR % ('$1', '$2', '')),
        rx('/' + row('近') + r'([^<]*?)(?: · ([^<]*)|)' + EOL + '/g', NEAR % ('$1', '', '$2')),
        # 将临：刻名、纪年、就要落下来的是什么
        rx('/' + row('将临') + r'([^<]*?) · ([^<]*?) · ([^<]*)' + EOL + '/g', EVE % ('$1', '$2', '$3')),
        rx('/' + row('将临') + r'([^<]*?)(?: · ([^<]*)|)' + EOL + '/g', EVE % ('$1', '', '$2')),
        # 分歧：题、掰得动什么（多写的格子并进后一句）
        rx('/' + row('分歧') + r'([^<]*?)(?: · ([^<]*)|)' + EOL + '/g', FORK % ('$1', '$2')),
        # 临：刻名、纪年、一句、主角在不在场；少写的也认
        rx('/' + row('临') + r'([^<]*?) · ([^<]*?) · ([^<]*?) · (?:主角 ?|)(在场|不在场)[^<]*' + EOL + '/g', FALL % ('$4', '$1', '$2', '$3')),
        rx('/' + row('临') + r'([^<]*?) · ([^<]*?) · ([^<]*)' + EOL + '/g', FALL % ('', '$1', '$2', '$3')),
        rx('/' + row('临') + r'([^<]*?)(?: · ([^<]*)|)' + EOL + '/g', FALL % ('', '$1', '', '$2')),
        # 过：如常、补位、改写
        rx('/' + row('过') + r'([^<]*?) · (如常|补位|改写)[^<·]{0,6} · ([^<]*)' + EOL + '/g', PAST % ('$2', '$1', '$3')),
        rx('/' + row('过') + r'([^<]*?) · (如常|补位|改写)[^<]{0,6}' + EOL + '/g', PAST % ('$2', '$1', '')),
        rx('/' + row('过') + r'([^<]*?)(?: · ([^<]*)|)' + EOL + '/g', PAST % ('', '$1', '$2')),
        # 世界线：只写如常的不显示
        rx('/' + row('世界线') + r'(?:如常|无|没有变动|照正史)[^<]{0,12}' + EOL + '/g', ''),
        rx('/' + row('世界线') + r'(?:大势[：: ]?|)([^<]*?) · (?:改写[：: ]?|)([^<]*)' + EOL + '/g', LINE % ('$1', '$2')),
        rx('/' + row('世界线') + r'改写[：: ]?([^<]*)' + EOL + '/g', LINE % ('', '$1')),
        rx('/' + row('世界线') + r'(?:大势[：: ]?|)([^<]*)' + EOL + '/g', LINE % ('$1', '')),
        rx(r'/(<span class="sk-l[12]">)(?:无|没有|暂无|如常|—|-)(<\/span>)/g', '$1$2'),
        # 关
        rx('/' + row('关') + r'[^<]*' + EOL + '/g', ''),
        rx(r'/<div class="sz-f sz-row" data-k="MOD"><b>MOD<\/b><span>时刻 · 关[^<]*<\/span><\/div>/g', ''),
        # 认不出的行：朴素地留一行
        rx('/' + row('([^<]{1,8})') + r'([^<]*)' + EOL + '/g', '<div class="sk-raw"><b>$1</b>$2</div>'),
        # 外壳：本体那一层留着（别的模组认它当一块的边界），里头套一层 sk-box
        rx(r'/<div class="sz-nw sz-mods" data-k="时刻"><b class="sz-nwt"><i class="sz-ic"><\/i>时刻<\/b>/g', '<div class="sz-nw sz-mods" data-k="时刻"><div class="sk-box">'),
        rx(r'/(<div class="sz-nw sz-mods" data-k="时刻"><div class="sk-box">' + IN + r')(?:' + ME + r'<\/div>|<\/div>(?=' + END + '))/g', '$1<i class="sk-be"></i></div></div>'),
        # 整块从扩展页挪到正文页的地名牌前头（没有正文的回复留在扩展页）
        rx(r'/(<div class="sz-sec">[\s\S]*?)<div class="sz-nw sz-mods" data-k="时刻">(<div class="sk-box">' + IN + r'<i class="sk-be"><\/i><\/div>)<\/div>/', '$2$1'),
        # 12-08f 将临、分歧两道带子从这一块里拿出来，挪到分支上头（一轮至多两道；没有分支的回复留在原处）
        *[rx(r'/(<div class="sk-box">(?:(?!<i class="sk-be">)[\s\S])*?)(<div class="sk-eve[^>]*>[\s\S]*?<i class="sk-ee"><\/i><\/div>)([\s\S]*?)(<div class="sz-choices">)/',
             '$1$3$2$4')] * 2,
        *options(),
        *ledger(),
        # 载样式（【世界线】那一轮不带 sz-hud，照这一卷自己的牌认）
        rx(r'/^(?=[\s\S]*?class="(?:sz-hud|sk-plate|sk-wl|sk-none))/', '<link rel="stylesheet" data-aldran-sk href="%s">' % css_url),
    ]


Y = '.custom-styles .rili-markdown-renderer.rili-markdown-renderer.rili-markdown-renderer'      # 叠三层类名：压过本体 .rili-markdown-renderer:has(.sz-hud) .x 那一档

CSS = r'''/* 时刻（模组）：兆、临、过、世界线四种牌。徽记是一只二十二格的刻盘，针指到正上方就是那一刻到了。
   动画只播一回、fill 用 backwards，播完就是元素自己的样子；没有一直转的。牌自己垫深色底，五纪的页上都看得清。 */
@keyframes sk-rise{from{opacity:0;transform:translateY(8px)}}
@keyframes sk-hand{from{transform:rotate(var(--h0,40deg))}}
@keyframes sk-open{from{clip-path:inset(0 50% 0 50%);opacity:0}}
@keyframes sk-ring{0%{transform:scale(.5);opacity:0}40%{opacity:.9}100%{transform:scale(2.3);opacity:0}}
@keyframes sk-ink{from{clip-path:inset(0 100% 0 0);opacity:.2;filter:blur(2px)}}
@keyframes sk-beam{0%{opacity:0;transform:scaleY(.2)}30%{opacity:1}100%{opacity:.55;transform:none}}
@keyframes sk-jolt{0%,100%{transform:none;filter:none}15%{transform:translateX(-4px);filter:hue-rotate(40deg)}30%{transform:translateX(3px)}45%{transform:translateX(-2px);filter:hue-rotate(-30deg)}60%{transform:translateX(1px)}}
@keyframes sk-breath{0%{opacity:0;transform:scale(.55)}45%{opacity:1}100%{opacity:.7;transform:none}}
@keyframes sk-tick{50%{transform:rotate(calc(var(--ha) + 4deg))}}
@Y@ .sk-box{display:block;margin:2px 0 6px;text-indent:0;text-align:left}
@Y@ .sk-box:not(:has(.sk-omen,.sk-fall,.sk-past,.sk-line,.sk-raw,.sk-eve)){display:none}
@Y@ .sk-box :is(i,em,b,small,span){font-style:normal;text-decoration:none}
@Y@ .sk-be{display:none}
@Y@ .sk-raw{margin:4px 0;font-size:13px;color:var(--fm-ink2,#b9b2a2)}
@Y@ .sk-raw b{margin-right:8px;color:var(--fm-acc2,#d6b26a)!important}
/* 刻盘：一圈二十二格，一根针。--ha 是针指的方向（180deg 朝正上），--h0 是它从哪里转过来 */
@Y@ .sk-dial{--ds:30px;--ha:180deg;position:relative;flex:none;display:block;width:var(--ds);height:var(--ds)}
@Y@ .sk-dial::before{content:"";position:absolute;inset:0;border-radius:50%;background:repeating-conic-gradient(from -1.2deg,var(--sc) 0 2.4deg,transparent 2.4deg 16.3636deg);
  -webkit-mask-image:radial-gradient(circle,transparent 47%,#000 49% 66%,transparent 68%);mask-image:radial-gradient(circle,transparent 47%,#000 49% 66%,transparent 68%)}
@Y@ .sk-dial::after{content:"";position:absolute;left:50%;top:50%;width:2px;height:47%;margin-left:-1px;border-radius:2px;transform-origin:50% 0;transform:rotate(var(--ha));
  background:linear-gradient(180deg,color-mix(in srgb,var(--sc) 30%,transparent),var(--sc));box-shadow:0 0 6px var(--sc);animation:sk-hand 1.3s cubic-bezier(.2,.8,.2,1) .2s backwards}
/* 四种牌共用的底 */
@Y@ :is(.sk-omen,.sk-past,.sk-line){--sc:#b9c6dc;position:relative;display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;margin:5px -2px;padding:7px 14px 7px 10px;border-radius:5px;color:#e6e2d8;
  background:linear-gradient(100deg,#151726 0,#0e0f1a 70%,#0b0b14 100%);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 34%,transparent),inset 3px 0 0 var(--sc),0 4px 14px rgb(0 0 0 / .28);animation:sk-rise .5s ease-out backwards}
@Y@ .sk-k{display:inline-flex;align-items:baseline;gap:7px;font:800 12.5px/1.5 var(--fm-serif,serif);letter-spacing:.2em;color:var(--sc)}
@Y@ .sk-k::after{font:700 8.5px/1.5 ui-sans-serif,system-ui,sans-serif;letter-spacing:.34em;opacity:.7}
@Y@ :is(.sk-omen,.sk-past) b.sk-n{font-family:var(--fm-serif,serif);font-size:15.5px!important;font-weight:800!important;letter-spacing:.12em;color:#fff!important}
@Y@ :is(.sk-omen,.sk-past) .sk-d{flex:1 1 220px;min-width:0;font-family:var(--fm-serif,serif);font-size:13.5px;line-height:1.6;letter-spacing:.03em;color:#d9d4c8}
@Y@ .sk-d:empty,@Y@ .sk-y:empty{display:none}
/* 兆：针差一格 */
@Y@ .sk-omen{--sc:#9fb6d8}
@Y@ .sk-omen .sk-dial{--ha:163.6deg;--h0:40deg}
@Y@ .sk-omen .sk-k::before{content:"兆"}
@Y@ .sk-omen .sk-k::after{content:"OMEN"}
/* 临：这一刻落下来。一张居中的牌，刻盘大一号，针指到正上，外圈荡一下 */
@Y@ .sk-fall{--sc:#f2e3b4;position:relative;isolation:isolate;display:grid;justify-items:center;margin:8px -4px 14px;padding:20px 18px 18px;overflow:hidden;border-radius:6px;text-align:center;color:#efe9da;
  background:radial-gradient(ellipse 70% 90% at 50% 0,#2a2540 0,#12111f 55%,#0a0a13 100%);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 55%,transparent),inset 0 0 50px rgb(242 227 180 / .1),0 10px 28px rgb(0 0 0 / .42);
  animation:sk-open .6s cubic-bezier(.2,.9,.2,1) backwards}
@Y@ .sk-fall::before,@Y@ .sk-fall::after{content:"";position:absolute;left:8%;right:8%;height:1px;background:linear-gradient(90deg,transparent,var(--sc) 30%,var(--sc) 70%,transparent);opacity:.8}
@Y@ .sk-fall::before{top:7px}
@Y@ .sk-fall::after{bottom:7px}
@Y@ .sk-beam{position:absolute;left:50%;top:0;bottom:0;z-index:-1;width:180px;margin-left:-90px;transform-origin:50% 0;background:linear-gradient(180deg,rgb(242 227 180 / .22),rgb(242 227 180 / .05) 60%,transparent);
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 40%,#000 60%,transparent);mask-image:linear-gradient(90deg,transparent,#000 40%,#000 60%,transparent);opacity:.55;animation:sk-beam 1.1s ease-out .2s backwards}
@Y@ .sk-fall .sk-dial{--ds:58px;--ha:180deg;--h0:20deg;margin-bottom:6px;filter:drop-shadow(0 0 8px rgb(242 227 180 / .6))}
@Y@ .sk-fall .sk-dial::after{width:2.5px;animation-duration:1.5s}
@Y@ .sk-fall .sk-x{display:grid;justify-items:center;row-gap:3px;min-width:0}
@Y@ .sk-fall .sk-x::before{content:"";position:absolute;left:50%;top:20px;width:58px;height:58px;margin-left:-29px;border-radius:50%;border:1.5px solid var(--sc);opacity:0;pointer-events:none;animation:sk-ring 1.2s ease-out 1.5s backwards}
@Y@ .sk-fall .sk-k{font-size:12px;letter-spacing:.5em;padding-left:.5em}
@Y@ .sk-fall .sk-k::before{content:"时刻"}
@Y@ .sk-fall .sk-k::after{content:"THE HOUR"}
@Y@ .sk-fall b.sk-n{font-family:var(--fm-serif,serif);font-size:27px!important;font-weight:800!important;line-height:1.35;letter-spacing:.24em;padding-left:.24em;color:#fff!important;
  text-shadow:0 0 18px rgb(242 227 180 / .6),0 2px 4px rgb(0 0 0 / .6);animation:sk-ink .9s cubic-bezier(.2,.7,.2,1) 1s backwards}
@Y@ .sk-fall .sk-y{font:600 12px/1.6 ui-sans-serif,system-ui,sans-serif;letter-spacing:.22em;color:color-mix(in srgb,var(--sc) 80%,#fff)}
@Y@ .sk-fall .sk-d{max-width:34em;margin-top:5px;font-family:var(--fm-serif,serif);font-size:14.5px;line-height:1.7;letter-spacing:.05em;color:#ece5d4;animation:sk-rise .6s ease-out 1.5s backwards}
@Y@ .sk-fall .sk-p{margin-top:8px;padding:1px 12px 2px;border-radius:99px;font-size:11.5px;letter-spacing:.14em;color:#12111f;background:var(--sc);animation:sk-rise .5s ease-out 1.8s backwards}
@Y@ .sk-fall .sk-p::before{content:"你在场"}
@Y@ .sk-fall[data-p="不在场"] .sk-p{color:var(--sc);background:none;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 60%,transparent)}
@Y@ .sk-fall[data-p="不在场"] .sk-p::before{content:"远方传来的消息"}
@Y@ .sk-fall[data-p=""] .sk-p{display:none}
/* 过：针走过去了。如常是灰的，补位青的，改写紫红、抖一下 */
@Y@ .sk-past{--sc:#8f98aa}
@Y@ .sk-past .sk-dial{--ha:196.4deg;--h0:180deg}
@Y@ .sk-past .sk-k::before{content:"过"}
@Y@ .sk-past .sk-k::after{content:"PASSED"}
@Y@ .sk-r{padding:0 9px 1px;border-radius:4px;font-size:11.5px;font-weight:700;letter-spacing:.12em;color:#10111c;background:var(--sc)}
@Y@ .sk-past .sk-r::before{content:"如常"}
@Y@ .sk-past[data-r=""] .sk-r{display:none}
@Y@ .sk-past[data-r="补位"]{--sc:#7fd6c8}
@Y@ .sk-past[data-r="补位"] .sk-r::before{content:"补位 · 世界换了一条路"}
@Y@ .sk-past[data-r="改写"]{--sc:#e58cff;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 55%,transparent),inset 3px 0 0 var(--sc),0 0 18px rgb(229 140 255 / .22),0 4px 14px rgb(0 0 0 / .28);animation:sk-rise .5s ease-out backwards,sk-jolt .6s linear .6s backwards}
@Y@ .sk-past[data-r="改写"] .sk-r::before{content:"改写 · 这一刻换了样子"}
/* 世界线：这一局跟正史岔开的地方 */
@Y@ .sk-line{--sc:#8fd0ff;align-items:baseline}
@Y@ .sk-line .sk-k::before{content:"世界线"}
@Y@ .sk-line .sk-k::after{content:"WORLD LINE"}
@Y@ .sk-line :is(.sk-l1,.sk-l2){flex:1 1 100%;min-width:0;padding-left:2px;font-family:var(--fm-serif,serif);font-size:13.5px;line-height:1.6;letter-spacing:.03em;color:#dfe6ee}
@Y@ .sk-line :is(.sk-l1,.sk-l2)::before{margin-right:9px;padding:0 7px 1px;border-radius:3px;font:700 11px/1.5 ui-sans-serif,system-ui,sans-serif;letter-spacing:.14em;color:#0e1220;background:var(--sc)}
@Y@ .sk-line .sk-l1::before{content:"大势"}
@Y@ .sk-line .sk-l2::before{content:"改写";background:#e58cff}
@Y@ .sk-line :is(.sk-l1,.sk-l2):empty{display:none}
@Y@ .sk-line:has(.sk-l2:not(:empty)){--sc:#c7a6ff;animation:sk-rise .5s ease-out backwards,sk-jolt .6s linear .5s backwards}
/* ---------- 12-08f 近了的演出 ----------
   近：跟兆同一种牌，针又近半格，带一枚倒数。
   将临、分歧：一道带子，横在分支上头。将临是金的，针停在正上方前头一点、颤两下；分歧是蓝的，三道浪。
   上下两道细齿像刻度，后头一团光呼一口气就停。动画都只播一回。 */
@Y@ .sk-omen.sk-near{--sc:#d4dcf2}
@Y@ .sk-omen.sk-near .sk-dial{--ha:172deg;--h0:120deg}
@Y@ .sk-omen.sk-near .sk-k::before{content:"近"}
@Y@ .sk-omen.sk-near .sk-k::after{content:"DRAWING NEAR"}
@Y@ .sk-cd{padding:0 9px 1px;border-radius:99px;font:700 11.5px/1.6 ui-sans-serif,system-ui,sans-serif;letter-spacing:.1em;color:#10111c;background:var(--sc)}
@Y@ .sk-cd:empty{display:none}
@Y@ .sk-eve{--sc:#f2e3b4;position:relative;isolation:isolate;display:grid;grid-template-columns:auto minmax(0,1fr);align-items:center;column-gap:18px;margin:18px -4px 14px;padding:18px 20px 18px 18px;overflow:hidden;border-radius:6px;
  text-indent:0;text-align:left;color:#efe9da;background:linear-gradient(90deg,#1e1a30 0,#110f1c 60%,#0a0a13 100%);
  box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 55%,transparent),inset 0 0 60px rgb(242 227 180 / .08),0 10px 28px rgb(0 0 0 / .42);animation:sk-open .7s cubic-bezier(.2,.9,.2,1) backwards}
@Y@ .sk-eve :is(i,em,b,small,span){font-style:normal;text-decoration:none}
@Y@ .sk-eve::before,@Y@ .sk-eve::after{content:"";position:absolute;left:0;right:0;height:5px;background:repeating-linear-gradient(90deg,var(--sc) 0 1.5px,transparent 1.5px 9px);opacity:.3}
@Y@ .sk-eve::before{top:0}
@Y@ .sk-eve::after{bottom:0}
@Y@ .sk-halo{position:absolute;left:-4px;top:50%;z-index:-1;width:136px;height:136px;margin-top:-68px;border-radius:50%;background:radial-gradient(circle,rgb(242 227 180 / .24),transparent 66%);animation:sk-breath 2.4s ease-in-out backwards}
@Y@ .sk-eve>.sk-dial{--ds:58px;--ha:175deg;--h0:110deg;filter:drop-shadow(0 0 8px rgb(242 227 180 / .55))}
@Y@ .sk-eve>.sk-dial::after{width:2.5px;animation:sk-hand 1.6s cubic-bezier(.2,.8,.2,1) .2s backwards,sk-tick .45s ease-in-out 1.9s 2}
@Y@ .sk-eve .sk-x{display:grid;justify-items:start;row-gap:3px;min-width:0}
@Y@ .sk-eve .sk-k{font-size:12px;letter-spacing:.42em}
@Y@ .sk-eve .sk-k::before{content:"将临"}
@Y@ .sk-eve .sk-k::after{content:"THE HOUR APPROACHES"}
@Y@ .sk-eve b.sk-n{font-family:var(--fm-serif,serif);font-size:23px!important;font-weight:800!important;line-height:1.35;letter-spacing:.2em;color:#fff!important;
  text-shadow:0 0 16px rgb(242 227 180 / .55),0 2px 4px rgb(0 0 0 / .6);animation:sk-ink .9s cubic-bezier(.2,.7,.2,1) .5s backwards}
@Y@ .sk-eve .sk-y{font:600 12px/1.6 ui-sans-serif,system-ui,sans-serif;letter-spacing:.2em;color:color-mix(in srgb,var(--sc) 80%,#fff)}
@Y@ .sk-eve :is(.sk-y,.sk-d):empty{display:none}
@Y@ .sk-eve .sk-d{font-family:var(--fm-serif,serif);font-size:14.5px;line-height:1.7;letter-spacing:.04em;color:#ece5d4;animation:sk-rise .6s ease-out 1s backwards}
@Y@ .sk-last{margin-top:6px;padding:1px 12px 2px;border-radius:99px;font-size:11.5px;letter-spacing:.14em;color:#12111f;background:var(--sc);animation:sk-rise .5s ease-out 1.4s backwards}
@Y@ .sk-eve .sk-last::before{content:"要改它，就在这一刻"}
@Y@ .sk-eve.sk-fork{--sc:#8fc4ff;background:linear-gradient(90deg,#131b2e 0,#0e1220 60%,#0a0b14 100%);
  box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 50%,transparent),inset 0 0 60px rgb(143 196 255 / .08),0 10px 28px rgb(0 0 0 / .42)}
@Y@ .sk-fork .sk-halo{background:radial-gradient(circle,rgb(143 196 255 / .22),transparent 66%)}
@Y@ .sk-wv{display:block;width:52px;height:52px;background:var(--sc);-webkit-mask:@WAVE@ center/contain no-repeat;mask:@WAVE@ center/contain no-repeat;animation:sk-rise .6s ease-out .2s backwards}
@Y@ .sk-fork .sk-k::before{content:"分歧"}
@Y@ .sk-fork .sk-k::after{content:"DIVERGENCE"}
@Y@ .sk-fork b.sk-n{text-shadow:0 0 16px rgb(143 196 255 / .5),0 2px 4px rgb(0 0 0 / .6)}
@Y@ .sk-fork .sk-last::before{content:"这一步掰得动"}
/* 分支的记号：直冲时刻的金色刻盘，掰得动大势的蓝色浪纹，末尾一枚小签 */
@Y@ .sz-choices li.sk-opt[data-sk="刻"]{--oc:#f2c96b}
@Y@ .sz-choices li.sk-opt[data-sk="势"]{--oc:#8fc4ff}
@Y@ .sz-choices li.sk-opt{border-color:color-mix(in srgb,var(--oc) 70%,transparent);box-shadow:inset 3px 0 0 var(--oc),0 0 14px color-mix(in srgb,var(--oc) 22%,transparent)}
@Y@ .sz-choices li.sk-opt::before{width:16px;height:16px;background:var(--oc);-webkit-mask:@DIALI@ center/contain no-repeat;mask:@DIALI@ center/contain no-repeat}
@Y@ .sz-choices li.sk-opt[data-sk="势"]::before{-webkit-mask-image:@WAVE@;mask-image:@WAVE@}
@Y@ .sz-choices li.sk-opt::after{content:"改刻";flex:none;padding:0 8px 1px;border-radius:99px;font:700 11px/1.6 ui-sans-serif,system-ui,sans-serif;letter-spacing:.12em;color:#10111c;background:var(--oc)}
@Y@ .sz-choices li.sk-opt[data-sk="势"]::after{content:"大势"}
/* ---------- 世界线的册子：记忆页里的一类，和【世界线】那一轮 ----------
   一行一张小牌。底色是这一种的颜色淡淡地垫一层，字用这一页自己的墨色，深色浅色的页上都看得清。
   改写紫红、补位青（都是刻盘）、大势蓝（三道浪）、涟漪灰蓝（几圈水纹）。牌上的刻盘不转。 */
@Y@ :is(.sk-wl,.sk-plate,.sk-none) :is(i,em,b,small,span,time){font-style:normal;text-decoration:none}
@Y@ .sk-wl{--sc:#9fb6d8;position:relative;order:44;display:grid;grid-template-columns:28px minmax(0,1fr);column-gap:10px;align-items:start;margin:0 0 8px;padding:8px 14px 9px 11px;border-radius:4px 12px 12px 4px;
  font-size:13.5px;line-height:1.7;text-indent:0;text-align:left;color:var(--fm-ink,inherit);background:linear-gradient(100deg,color-mix(in srgb,var(--sc) 17%,transparent),color-mix(in srgb,var(--sc) 4%,transparent) 85%);
  box-shadow:inset 3px 0 0 var(--sc),inset 0 0 0 1px color-mix(in srgb,var(--sc) 30%,transparent);counter-increment:ma skw skz}
@Y@ .sk-wl[data-t="改写"]{--sc:#e58cff;order:41;counter-increment:ma skw skx}
@Y@ .sk-wl[data-t="补位"]{--sc:#7fd6c8;order:42;counter-increment:ma skw skx}
@Y@ .sk-wl[data-t="大势"]{--sc:#8fc4ff;order:43;counter-increment:ma skw sky}
@Y@ .sk-wl[data-t="早先"]{order:45;opacity:.82}
@Y@ .sk-wl>.sk-wi{--ds:26px;grid-row:1 / span 2;margin-top:2px}
@Y@ .sk-wl .sk-dial::after{animation:none}
@Y@ .sk-wl[data-t="改写"] .sk-wi{--ha:196.4deg}
@Y@ .sk-wl[data-t="补位"] .sk-wi{--ha:180deg}
/* 大势：三道浪 */
@Y@ .sk-wl[data-t="大势"] .sk-wi::before{border-radius:0;background:var(--sc);-webkit-mask:@WAVE@ center/contain no-repeat;mask:@WAVE@ center/contain no-repeat}
@Y@ .sk-wl[data-t="大势"] .sk-wi::after{display:none}
/* 涟漪：几圈水纹 */
@Y@ .sk-wl:is([data-t="涟漪"],[data-t="早先"]) .sk-wi::before{-webkit-mask-image:none;mask-image:none;
  background:radial-gradient(circle,var(--sc) 0 8%,transparent 9% 27%,var(--sc) 28% 33%,transparent 34% 52%,color-mix(in srgb,var(--sc) 70%,transparent) 53% 57%,transparent 58% 78%,color-mix(in srgb,var(--sc) 38%,transparent) 79% 82%,transparent 83%)}
@Y@ .sk-wl:is([data-t="涟漪"],[data-t="早先"]) .sk-wi::after{display:none}
@Y@ .sk-wh{grid-column:2;display:flex;flex-wrap:wrap;align-items:baseline;gap:1px 9px;min-width:0}
@Y@ .sk-wt{flex:none;padding:0 8px 1px;border-radius:4px;font:700 11px/1.65 ui-sans-serif,system-ui,sans-serif;letter-spacing:.14em;color:#10111c;background:var(--sc)}
@Y@ .sk-wl[data-t="改写"] .sk-wt::before{content:"时刻 · 改写"}
@Y@ .sk-wl[data-t="补位"] .sk-wt::before{content:"时刻 · 补位"}
@Y@ .sk-wl[data-t="大势"] .sk-wt::before{content:"大势"}
@Y@ .sk-wl[data-t="涟漪"] .sk-wt::before{content:"涟漪"}
@Y@ .sk-wl[data-t="早先"] .sk-wt::before{content:"早先的涟漪"}
@Y@ .sk-wl b.sk-wn{font-family:var(--fm-serif,serif);font-size:14.5px!important;font-weight:700!important;letter-spacing:.06em;color:var(--fm-head,inherit)!important}
@Y@ .sk-ww{margin-left:auto;font-size:11.5px;letter-spacing:.02em;font-variant-numeric:tabular-nums;color:var(--fm-ink2,inherit);opacity:.9}
@Y@ :is(.sk-wn,.sk-ww):empty{display:none}
@Y@ .sk-wd{grid-column:2;display:block;min-width:0;margin-top:1px}
@Y@ .sk-wl:is([data-t="涟漪"],[data-t="早先"]){padding-top:6px;padding-bottom:7px;margin-bottom:6px;font-size:13px}
@Y@ .sk-wl:is([data-t="涟漪"],[data-t="早先"]) b.sk-wn{font-size:13.5px!important}
/* 记忆页：筛选钮、分组题头、计数。没有这一类的行时钮和题头都不出（钮本来就只在有行时才添） */
@Y@ :is(.sz-mt,.sz-mh)[data-k="世界线"]{--mc:#c9b3ff}
/* 筛选钮：一整条，排在那一排底下。右边是时刻、大势、涟漪各几行 */
@Y@ .sz-mt[data-k="世界线"]{grid-column:1 / -1;display:flex;align-items:center;gap:9px;padding:6px 12px 6px 9px}
@Y@ .sz-mt[data-k="世界线"]>.sk-dial{--ds:26px;--sc:var(--mc);--ha:196.4deg;filter:drop-shadow(0 2px 4px rgb(0 0 0 / .4))}
@Y@ .sz-mt[data-k="世界线"]>em{font-size:20px}
@Y@ .sz-mt[data-k="世界线"]>b{font-size:12px!important;letter-spacing:.16em}
@Y@ .sk-tb{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:4px 6px;margin-left:auto;font-size:11.5px;line-height:1.6;color:var(--fm-ink,inherit)}
@Y@ .sk-tb>i{--c:#9fb6d8;font-style:normal;padding:0 9px 1px;border-radius:99px;white-space:nowrap;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--c) 55%,transparent)}
@Y@ .sk-tb>i:nth-child(1){--c:#e58cff}
@Y@ .sk-tb>i:nth-child(2){--c:#8fc4ff}
@Y@ .sk-tb>i:nth-child(1)::before{content:"时刻 " counter(skx)}
@Y@ .sk-tb>i:nth-child(2)::before{content:"大势 " counter(sky)}
@Y@ .sk-tb>i:nth-child(3)::before{content:"涟漪 " counter(skz)}
@Y@ .sz-mt[data-k="世界线"]>.sk-dial::after,@Y@ .sz-mh[data-k="世界线"]>.sk-dial::after{animation:none}
@Y@ .sz-mh[data-k="世界线"]{order:40}
@Y@ .sz-mh[data-k="世界线"]>.sk-dial{--ds:22px;--sc:var(--mc);--ha:196.4deg}
@Y@ .sz-mh[data-k="世界线"]>small{min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font-size:11.5px;letter-spacing:.06em;color:var(--fm-ink2,inherit)}
@Y@ .sz-mh[data-k="世界线"]>small::before{content:"这一局跟正史岔开的地方"}
@Y@ .sz-mt[data-k="世界线"]>em::before,@Y@ .sz-mh[data-k="世界线"]>em::before{content:counter(skw)}
@Y@ .sz-mm[data-k="世界线"]:not(.sk-wl){order:46}
.custom-styles .p-mem:not(:has(.sk-wl)) :is(.sz-mt,.sz-mh)[data-k="世界线"]{display:none!important}
.custom-styles .p-mem:has(.sz-mt[data-k="世界线"] input:checked) .sz-mm:not([data-k="世界线"]){position:absolute;visibility:hidden}
.custom-styles .p-mem:has(.sz-mt[data-k="世界线"] input:checked) .sz-mh:not([data-k="世界线"]){display:none!important}
/* 【世界线】那一轮：一张刻盘的大牌（这一纪几处时刻，亮着的是过了的），底下一行一张 */
@Y@ .sk-wl.sk-fl{order:0;counter-increment:none}
@Y@ .sk-plate{--sc:#f2e3b4;position:relative;display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px;margin:4px 0 14px;padding:16px 20px;border-radius:8px;text-indent:0;text-align:left;color:#efe9da;
  background:radial-gradient(ellipse 90% 140% at 0 0,#2b2642 0,#13121f 55%,#0a0a13 100%);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 50%,transparent),inset 0 0 50px rgb(242 227 180 / .08),0 10px 28px rgb(0 0 0 / .4);
  animation:sk-rise .5s ease-out backwards}
@Y@ .sk-big{position:relative;flex:none;display:grid;place-items:center;width:92px;height:92px;border-radius:50%;filter:drop-shadow(0 0 9px rgb(242 227 180 / .45))}
@Y@ .sk-big>:is(.sk-bd,.sk-bl){position:absolute;inset:0;border-radius:50%;background:repeating-conic-gradient(from -1.6deg,var(--sc) 0 3.2deg,transparent 3.2deg calc(360deg / var(--n,22)))}
@Y@ .sk-big>.sk-bd{opacity:.2}
@Y@ .sk-big>.sk-bl{-webkit-mask-image:conic-gradient(from -1.6deg,#000 0 calc(360deg * var(--p,0) / var(--n,22)),transparent 0);mask-image:conic-gradient(from -1.6deg,#000 0 calc(360deg * var(--p,0) / var(--n,22)),transparent 0)}
@Y@ .sk-big>.sk-bf{position:absolute;inset:15%;border-radius:50%;background:radial-gradient(circle at 50% 30%,#2a2640,#0c0c16 78%);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 45%,transparent)}
@Y@ .sk-big::after{content:"";position:absolute;left:50%;top:50%;width:2px;height:46%;margin-left:-1px;border-radius:2px;transform-origin:50% 0;transform:rotate(calc(180deg + 360deg * var(--p,0) / var(--n,22)));
  background:linear-gradient(180deg,transparent 0 62%,var(--sc) 62%);box-shadow:0 0 6px var(--sc)}
@Y@ .sk-big b.sk-bn{position:relative;font-family:var(--fm-serif,serif);font-size:26px!important;font-weight:800!important;line-height:1;color:#fff!important;text-shadow:0 0 12px rgb(242 227 180 / .5)}
@Y@ .sk-bn small{margin-left:2px;font-size:13px;font-weight:600;color:color-mix(in srgb,var(--sc) 80%,#fff)}
@Y@ .sk-bn small::before{content:"/"}
@Y@ .sk-px{flex:1 1 200px;display:grid;row-gap:4px;min-width:0}
@Y@ .sk-plate .sk-k::before{content:"世界线"}
@Y@ .sk-plate .sk-k::after{content:"WORLD LINE"}
@Y@ .sk-plate b.sk-pn{font-family:var(--fm-serif,serif);font-size:21px!important;font-weight:800!important;line-height:1.35;letter-spacing:.2em;color:#fff!important}
@Y@ .sk-ps{display:flex;flex-wrap:wrap;gap:5px 8px;margin-top:3px}
@Y@ .sk-ps>i{padding:1px 10px 2px;border-radius:99px;font-size:12px;letter-spacing:.08em;color:#e6e0d0;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc) 40%,transparent)}
@Y@ .sk-ps>i b{margin:0 3px;font-size:13.5px!important;font-weight:800!important;color:var(--sc)!important}
@Y@ .sk-s1::before{content:"这一纪"}
@Y@ .sk-s1::after{content:"处时刻"}
@Y@ .sk-s2::before{content:"过了"}
@Y@ .sk-s2::after{content:"处"}
@Y@ .sk-s3::before{content:"你改写了"}
@Y@ .sk-s3::after{content:"处"}
@Y@ .sk-s3:not([data-c="0"]){color:#10111c;background:#e58cff;box-shadow:none}
@Y@ .sk-s3:not([data-c="0"]) b{color:#10111c!important}
@Y@ .sk-plate0 .sk-dial{--ds:44px;--ha:180deg}
@Y@ .sk-none{--sc:#8f98aa;display:flex;align-items:center;gap:10px;margin:0 0 10px;padding:8px 14px 8px 11px;border-radius:4px 12px 12px 4px;font-size:13.5px;text-indent:0;color:var(--fm-ink2,inherit);
  box-shadow:inset 3px 0 0 var(--sc),inset 0 0 0 1px color-mix(in srgb,var(--sc) 30%,transparent)}
@Y@ .sk-none .sk-dial{--ds:24px;--ha:196.4deg}
@Y@ .sk-none .sk-dial::after{animation:none}
/* 扩展页被搬空了，页签藏起来；没有正文的回复，这一块留在扩展页，本体那一层不排格子 */
/* 12-07 原来只看扩展页里还有没有别的模组的块；模组的行后头跟着一段话、相遇日记留在扩展页时，页签藏了那些字就点不到了。改成扩展页里一样东西都不剩才藏 */
.custom-styles .rili-markdown-renderer:has(.sz-prose > .sk-box):not(:has(.p-mod .sz-pane-body > *)) .sz-tab.t-mod{display:none!important}
.custom-styles .p-mod .sz-mods[data-k="时刻"]{display:block}
@media (prefers-reduced-motion:reduce){@Y@ :is(.sk-box *,.sk-box *::before,.sk-box *::after,.sk-eve,.sk-eve *,.sk-eve *::before,.sk-eve *::after){animation:none!important}}
@media (max-width:639px){
@Y@ :is(.sk-omen,.sk-past,.sk-line){margin:5px 0;padding:6px 10px 6px 9px;gap:3px 8px}
@Y@ .sk-dial{--ds:26px}
@Y@ :is(.sk-omen,.sk-past) b.sk-n{font-size:14.5px!important}
@Y@ :is(.sk-omen,.sk-past) .sk-d{flex-basis:100%;font-size:13px}
@Y@ .sk-fall{margin:8px 0 12px;padding:18px 12px 16px}
@Y@ .sk-fall .sk-dial{--ds:50px}
@Y@ .sk-fall .sk-x::before{top:18px;width:50px;height:50px;margin-left:-25px}
@Y@ .sk-fall b.sk-n{font-size:22px!important;letter-spacing:.16em;padding-left:.16em}
@Y@ .sk-fall .sk-d{font-size:13.5px}
@Y@ .sk-beam{width:130px;margin-left:-65px}
@Y@ .sk-wl{grid-template-columns:22px minmax(0,1fr);column-gap:8px;padding:7px 10px 8px 9px}
@Y@ .sk-wl>.sk-wi{--ds:22px}
@Y@ .sk-ww{flex-basis:100%;margin-left:0}
@Y@ .sz-mh[data-k="世界线"]>small{display:none}
@Y@ .sk-plate{gap:10px 14px;padding:14px}
@Y@ .sk-big{width:76px;height:76px}
@Y@ .sk-big b.sk-bn{font-size:22px!important}
@Y@ .sk-plate b.sk-pn{font-size:18px!important;letter-spacing:.14em}
@Y@ .sk-eve{column-gap:12px;margin:14px 0 12px;padding:15px 12px 15px 11px}
@Y@ .sk-eve>.sk-dial{--ds:44px}
@Y@ .sk-wv{width:42px;height:42px}
@Y@ .sk-halo{width:104px;height:104px;margin-top:-52px;left:-8px}
@Y@ .sk-eve .sk-k{letter-spacing:.3em}
@Y@ .sk-eve .sk-k::after{display:none}
@Y@ .sk-eve b.sk-n{font-size:19px!important;letter-spacing:.14em}
@Y@ .sk-eve .sk-d{font-size:13.5px}
}
'''

# 大势那一枚的三道浪（当遮罩用，颜色照这一行的 --sc）
WAVE_SVG = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round'>"
            "<path d='M2 7.2c2.5-2.6 5-2.6 7.5 0s5 2.6 7.5 0 3.3-1.9 5-1.9'/><path d='M2 12.7c2.5-2.6 5-2.6 7.5 0s5 2.6 7.5 0 3.3-1.9 5-1.9'/>"
            "<path d='M2 18.2c2.5-2.6 5-2.6 7.5 0s5 2.6 7.5 0 3.3-1.9 5-1.9'/></svg>")


# 12-08f 分支上那一枚小刻盘（当遮罩用，颜色照这一条的 --oc）：一圈刻度，一根针指着正上方
DIAL_SVG = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.8' stroke-linecap='round'>"
            "<circle cx='12' cy='12' r='9.6' stroke-dasharray='1.1 2.9'/><path d='M12 12V4.6'/><circle cx='12' cy='12' r='1.7' fill='black' stroke='none'/></svg>")


def build_css():
    from urllib.parse import quote
    wave = 'url("data:image/svg+xml,' + quote(WAVE_SVG, safe="/:=' ") + '")'
    dial = 'url("data:image/svg+xml,' + quote(DIAL_SVG, safe="/:=' ") + '")'
    return CSS.replace('@WAVE@', wave).replace('@DIALI@', dial).replace('@Y@', Y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-08f')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    a = ap.parse_args()
    css = build_css()
    sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
    fn = 'aldran_sk_%s.css' % sha
    open(os.path.join(CSSOUT, fn), 'w', encoding='utf-8', newline='').write(css)
    man = json.load(open(MAN, encoding='utf-8')) if os.path.exists(MAN) else {}
    if a.local:
        url = 'https://cdn.jsdelivr.net/gh/x/y@0/' + fn
    elif fn in man:
        url = man[fn]
    elif a.push:
        import css_cdn
        commit = css_cdn.push({fn: css.encode('utf-8')})
        url = 'https://cdn.jsdelivr.net/gh/%s@%s/%s' % (css_cdn.REPO, commit, fn)
        css_cdn.fetch_check(url, len(css.encode('utf-8')))
        man[fn] = url
        json.dump(man, open(MAN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    else:
        url = '@SK_CSS@'
    import sk_lore
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': sk_lore.entries()},
           'assistantRegexReplace': regexes(url), 'injectStyles': '', 'voices': []}
    import safe_regex_py      # 平台的 safe-regex 检查，过不了的整条不用，这里拦住
    safe_regex_py.check_card(mod)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, '奥尔德兰模组_时刻_%s%s.json' % (a.ver, '_本地测' if a.local else ''))
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('样式', fn, len(css.encode('utf-8')), '字节｜', url[:90])
    print('模组', out, os.path.getsize(out) // 1024, 'KB｜世界书', len(mod['prompt']['lorebook']), '条｜正则', len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
