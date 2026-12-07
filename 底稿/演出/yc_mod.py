#!/usr/bin/env python3
# 12-07 模组「演出」（用户看了玩家 qz888555 的整条评论：“我觉得可以参考，关于演出，我觉得不如借此dlc机会把演出全全面面的做到能做到的机制（当然，兼顾优化的情况下）”）。
# 做法跟结算、千风原一样：模组的正则排在本体后头，接手本体展开好的结构。方向稿 根目录 演出DLC_方向稿_第二版.md。
#
# 模型多写的只有两种行（世界书那一条教它，yc_lore.py），都写在 §记忆 前头：
#   §MOD｜演出｜题｜第 n 话｜场面题｜这一轮的小题
#   §MOD｜演出｜登场｜类｜全名｜名号｜位阶·能级 LVL n｜特性 甲、乙、丙｜一句        类：强敌、传奇、楼层主、首领、神性
# 本体展开成 <div class="sz-nw sz-card" data-k="MOD" data-m="演出"><b class="sz-nwt"><span class="sz-modn">演出 · </span>题</b><span class="sz-arct">格 · 格</span></div>，
# 几行包在 <div class="sz-nw sz-mods" data-k="演出"> 里。这里拼成题牌、登场牌，整块挪到正文页的地名牌前头。
#
# 别的都不用模型多写，从本体已有的结构里长：
#   招式横幅 .sz-waza：垫一层这一路的专属底图（.yc-bg，四十张，yc_paths.py）；Epic 以上添出手人的立绘（.yc-w，借本体的立绘表）；Legend、Unique 的主动招整页暗一下
#   检定面板 .sz-judge：大成功、暴击、大失手、落空各盖一枚印（.yc-st），后果里的伤害数蹦出来（.yc-dmg）
#   敌情 .sz-foe：伤势见底盖“击破”，架势见底盖“破势”，危险、致命的亮红边；遭遇那一行写了已胜、已败的盖印
#   浮栏 .sz-pfc：HP 掉到四分之一以下亮红圈，归零变灰
#   史诗战：正文页压一圈暗红的边，阶段名扫出来
#   页头：照天气和钟点铺一层很淡的雨、雪、雾、沙、雷、夜色（.yc-env）
#   对话：连着两个感叹号的那一句震一下，整句拖着省略号的收小一点
#
#   python -I -X utf8 底稿/演出/yc_mod.py [--push] [--ver 12-07] [--local] [--noart]
#   美术：底稿/演出/美术/gen_yc_art.py，图床 st11_yc（清单 底稿/状态栏/comfy/out/图床/gh_st11_yc.json）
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
import yc_paths as YP

OUT = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
CSSOUT = os.path.join(ROOT, '底稿', '状态栏', '外链样式', 'out')
MAN = os.path.join(HERE, 'yc_manifest.json')
SP = r'<span class="sz-modn">演出 · <\/span>'
EOL = r'<\/span><\/div>'
NAME = r'([^<· ]{1,14})(·[^< ]{1,24}|)'               # 名、姓（立绘照名认）；格子之间是带空格的“ · ”，名字里的“·”不带空格
KIND = r'(强敌|传奇|楼层主|首领|神性)'
END = r'<div class="sz-nw sz-mods"|<div class="jd-book"|<\/ol><\/details>'      # 这一块的后头：别的模组的那一块，或者这一页的结尾
# 12-07 这一块到哪为止：原来只往后找“后头跟着 END 的 </div>”，这几行后头跟着别的东西（一段话、魔宠卡、写错地方的分支和装备）时一路找过头，
#   找到后面哪一页的结尾去，把当中的几页一起拖进正文，分支落进了「记忆」页。现在本体（12-07d 起）在每一块模组记录的末尾垫一枚记号，照它认；
#   老的本体没有记号，照旧找后头的接头，可不许越过这一页、不许越过下一块（找不到就不挪，整块留在扩展页，页签还在）
ME = r'<i class="sz-me"><\/i>'
IN = r'(?:(?!<section|<div class="sz-nw sz-mods"|<div class="jd-book")[\s\S])*?'
WAZA = r'<div class="sz-waza" data-c="(?:Active|Special|Art|主动|命星|技艺%s)" data-r="%s" data-k="[^"]*" data-n="%s">'
HIGH = r'(?:Epic|Legend|Unique|史诗|传说|传奇|唯一|独有)'


def row(kind):
    return r'<div class="sz-nw sz-card" data-k="MOD" data-m="演出"><b class="sz-nwt">' + SP + kind + r'<\/b><span class="sz-arct">'


def rx(regex, rep):
    return {'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': regex, 'replaceString': rep}


TITLE = '<div class="yc-title"><small class="yc-tn">第 <b>$1</b> 话</small><b class="yc-tt">%s</b><span class="yc-ts">%s</span></div>'
WIN = '<i class="yc-w jg-w" data-portrait="%s" data-w="%s"><i class="yc-p"></i><i class="yc-l"></i><i class="yc-e"></i></i>'
ENTER = ('<div class="yc-enter" data-c="$1"><i class="yc-eb"></i><i class="yc-em"></i><span class="yc-ex"><small class="yc-ek"></small><b class="yc-en">$2$3</b>'
         '<span class="yc-e2"><em class="yc-et">%s</em><i class="yc-el">%s</i></span><span class="yc-tags">%s<i class="yc-te"></i></span><span class="yc-ed">%s</span></span>'
         + WIN % ('$2', '$2$3') + '</div>')


def regexes(css_url):
    # 平台给显示正则过一道 safe-regex：一条至多 25 个量词，量词不套量词，过不了整条静默丢掉。可有可无的写 (?:X|)。出模组时自动核（safe_regex_py）
    syn = lambda words, to: rx('/(' + SP + ')(?:' + words + r')<\/b>/g', '$1' + to + '</b>')
    kin = lambda words, to: rx('/(' + row('登场') + ')(?:' + words + ') · /g', '$1' + to + ' · ')
    out = [
        # ---- 模型写的两种行 ----
        rx(r'/(data-[mk]="|<span class="sz-modn">|<i class="sz-ic"><\/i>)(?:战斗|本轮|)演出(?:面板|特效|栏|)(?=[" <])/g', '$1演出'),
        rx('/(' + SP + ') +/g', '$1'),
        syn('题目|标题|章题|话题|篇章', '题'), syn('登场人物|出场|现身|亮相|强敌登场|警告', '登场'),
        kin('BOSS|Boss|boss|领主|灾兽|灾祸之兽|史诗战', '首领'), kin('威压|强者|大敌|劲敌|WARNING', '强敌'), kin('神|魔神|神明|神祇', '神性'), kin('传说|凡世至强', '传奇'),
        # 题：第 n 话、场面题、小题；没写小题、连话数都没写的也认
        rx('/' + row('题') + r'第 ?([0-9一二三四五六七八九十百千两〇零]{1,7}) ?(?:[话話幕回章集]|)(?: · |｜)([^<｜]*?)(?: · |｜)([^<]*)' + EOL + '/g', TITLE % ('$2', '$3')),
        rx('/' + row('题') + r'第 ?([0-9一二三四五六七八九十百千两〇零]{1,7}) ?(?:[话話幕回章集]|)(?: · |｜)([^<]*)' + EOL + '/g', TITLE % ('$2', '')),
        rx('/' + row('题') + r'([^<]*)' + EOL + '/g', '<div class="yc-title"><b class="yc-tt">$1</b></div>'),
        # 登场：类、全名、名号、位阶、特性、一句；少写特性、只写到名号的也认
        rx('/' + row('登场') + KIND + ' · ' + NAME + r' · ([^<]*?) · ([^<]*?) · (?:特性[：: ]?|)([^<]*?) · ([^<]*)' + EOL + '/g', ENTER % ('$4', '$5', '$6', '$7')),
        rx('/' + row('登场') + KIND + ' · ' + NAME + r' · ([^<]*?) · ([^<]*?) · ([^<]*)' + EOL + '/g', ENTER % ('$4', '$5', '', '$6')),
        rx('/' + row('登场') + KIND + ' · ' + NAME + r'(?: · ([^<]*)|)' + EOL + '/g', ENTER % ('', '', '', '$4')),
        rx(r'/(<em class="yc-et">)(?:无|没有|暂无|不明|—|-)(<\/em>)/g', '$1$2'),
        # 特性拆成一枚一枚的小签
        rx(r'/(<span class="yc-tags">)([^<>"、，,；]{1,12})/g', '$1<i class="yc-tg">$2</i>'),
        rx(r'/(?:、|，|,|；)([^<>"、，,；]{1,12})(?=[^<>]*<i class="yc-te">)/g', '<i class="yc-tg">$1</i>'),
        # 关：玩家关了演出，那一行不显示
        rx('/' + row('关') + r'[^<]*' + EOL + '/g', ''),
        rx(r'/<div class="sz-f sz-row" data-k="MOD"><b>MOD<\/b><span>演出 · 关[^<]*<\/span><\/div>/g', ''),
        # 认不出格数的行：朴素地留一行
        rx('/' + row('([^<]{1,8})') + r'([^<]*)' + EOL + '/g', '<div class="yc-raw"><b>$1</b>$2</div>'),
        # 外壳：本体那一层留着（别的模组认它当一块的边界），里头套一层 yc-box
        rx(r'/<div class="sz-nw sz-mods" data-k="演出"><b class="sz-nwt"><i class="sz-ic"><\/i>演出<\/b>/g', '<div class="sz-nw sz-mods" data-k="演出"><div class="yc-box">'),
        rx(r'/(<div class="sz-nw sz-mods" data-k="演出"><div class="yc-box">' + IN + r')(?:' + ME + r'<\/div>|<\/div>(?=' + END + '))/g', '$1<i class="yc-be"></i></div></div>'),
        # 整块从扩展页挪到正文页的地名牌前头（没有正文的回复留在扩展页）
        rx(r'/(<div class="sz-sec">[\s\S]*?)<div class="sz-nw sz-mods" data-k="演出">(<div class="yc-box">' + IN + r'<i class="yc-be"><\/i><\/div>)<\/div>/', '$2$1'),
        # ---- 招式横幅 ----
        # 垫一层这一路的底图（Skill 那种细条不垫）
        rx('/(' + WAZA % ('|', '[^"]*', '[^"]*') + ')/g', '$1<i class="yc-bg"></i>'),
        # Epic 以上：招名的大字、出手人的立绘（立绘表认 .jg-w 加 data-portrait；没有立绘的人这一格自己不占地方）
        rx('/(' + WAZA % ('', HIGH, '([^"]*)') + r'<i class="yc-bg"><\/i>)([\s\S]{0,400}?<span class="wz-who">)' + NAME + r'(<\/span>)/g',
           '$1<i class="yc-g" data-n="$2"></i>' + WIN % ('$4', '$4$5') + '$3$4$5$6'),
    ]
    # 主角的立绘照建档预设认（浮栏里主角那一格写着 data-pc），一轮至多两条横幅
    out += [rx(r'/(<label class="sz-pfc" data-pc="([^"]*)" data-portrait="([^"]+)"[\s\S]*?<i class="yc-w jg-w") (data-portrait="\3")/', '$1 data-pc="$2" $4')] * 2
    out += [
        # ---- 检定面板 ----
        rx(r'/(<div class="sz-judge" [^>]{0,160}data-o="(大成功|大成|暴击|大失手|砸了|落空|没成)">)/g', '$1<i class="yc-st" data-o="$2"></i>'),
        rx(r'/(<span class="jg-ou">[^<]{0,90}?(?:(?:HP|生命) ?[−\-–] ?(\d{1,6})|(\d{1,6}) ?点伤害)[^<]{0,200}<\/span>)/g', '$1<i class="yc-dmg" data-v="$2$3"></i>'),
        # ---- 对话的语气 ----
        rx(r'/(<div class="sz-say-b"><b class="sz-say-n">[^<]{0,40}<\/b>)<p>([^<]{0,400}?(?:[！!]{2,3}|[！!][？?]|[？?][！!])[”"」』]?)<\/p>/g', '$1<p class="yc-shout">$2</p>'),
        rx(r'/(<div class="sz-say-b"><b class="sz-say-n">[^<]{0,40}<\/b>)<p>(……[^<]{0,400}|[^<]{0,400}……)<\/p>/g', '$1<p class="yc-hush">$2</p>'),
        # ---- 遭遇那一行的结果 ----
        rx(r'/(<div class="sz-enc")(><small>[^<]{0,8}<\/small><b>[^<]*<\/b><span>)(已胜|已败|敌退|脱离|停手)/g', '$1 data-s="$3"$2$3'),
        # ---- 页头的环境层：钟点和天气抄到正文页头上一个空壳里 ----
        rx(r'/(<i class="sz-dial" style="--h:(\d{1,2});[^"]{0,20}">[\s\S]{0,4000}?<b>天气<\/b>([^<"，,。；、]{0,14})[^<]{0,200}<\/div>[\s\S]{0,60000}?<div class="sz-page sz-prose">)/',
           '$1<i class="yc-env" data-h="$2" data-w="$3"></i>'),
        rx(r'/(<div class="sz-page sz-prose">)(?!<i class="yc-env")/', '$1<i class="yc-env" data-h="" data-w=""></i>'),
        # 史诗战的轮次：记到那个空壳上
        rx(r'/(<i class="yc-env")(?=[\s\S]*?<div class="sz-boss" data-n="[^"]*" data-p="([IVX\d]{1,4})")/', '$1 data-boss="$2"'),
        # 载样式
        rx(r'/^(?=[\s\S]*?class="sz-hud")/', '<link rel="stylesheet" data-aldran-yc href="%s">' % css_url),
    ]
    return out


Y = '.custom-styles .rili-markdown-renderer.rili-markdown-renderer.rili-markdown-renderer'      # 叠三层类名：压过本体 .rili-markdown-renderer:has(.sz-hud) .x 那一档
KINDS = [('强敌', '#ff4d4f', 'WARNING', 'warn'), ('传奇', '#f1c453', 'LEGEND', 'legend'), ('楼层主', '#a98bff', 'FLOOR MASTER', 'floor'),
         ('首领', '#ff7a45', 'BOSS', 'boss'), ('神性', '#fff0c2', 'DIVINE', 'divine')]
LEG = ':is([data-r="Legend"],[data-r="Unique"],[data-r="传说"],[data-r="传奇"],[data-r="唯一"],[data-r="独有"])'
EPI = ':is([data-r="Epic"],[data-r="史诗"])'
ACT = ':is([data-c="Active"],[data-c="Special"],[data-c="主动"],[data-c="命星"])'
ART = ':is([data-c="Art"],[data-c="技艺"])'
WEATHER = [   # 天气那一格头十几个字里带这些字的，页头铺哪一层
    ('rain', ['雨'], ['无雨', '雨停', '雨后', '雨歇']),
    ('snow', ['雪', '霰'], ['无雪', '雪停', '雪后', '积雪']),
    ('fog', ['雾', '霭', '霾'], ['无雾', '雾散']),
    ('sand', ['沙', '尘'], []),
    ('storm', ['雷', '暴风雨', '暴雨'], ['无雷']),
]
HOURS = {'dawn': [5, 6, 7], 'dusk': [17, 18, 19], 'night': [20, 21, 22, 23, 0, 1, 2, 3, 4]}

CSS = r'''/* 演出（模组）：题牌、登场牌、招式横幅的底图和立绘、检定的印和伤害数、击破和濒危、史诗战的压迫、页头的环境层、对话的语气。
   动画一律只播一回、fill 用 backwards，播完就是元素自己的样子，不留合成层；没有一直转的。 */
@keyframes yc-rise{from{opacity:0;transform:translateY(8px)}}
@keyframes yc-ink{from{clip-path:inset(0 100% 0 0);opacity:.2;filter:blur(2px)}}
@keyframes yc-ul{from{transform:scaleX(0);opacity:0}}
@keyframes yc-open{from{clip-path:inset(50% 0 50% 0);opacity:0}}
@keyframes yc-stamp{0%{opacity:0;transform:var(--st-t,none) scale(2.6)}60%{opacity:1;transform:var(--st-t,none) scale(.92)}}
@keyframes yc-flash{0%,100%{opacity:0}12%{opacity:.6}30%{opacity:0}46%{opacity:.42}62%{opacity:0}}
@keyframes yc-win{from{opacity:0;transform:translateX(46%)}}
@keyframes yc-pin{from{opacity:0;transform:translateX(26%) scale(1.14)}}
@keyframes yc-line{0%{background-position:200px 0;opacity:1}100%{background-position:0 0;opacity:0}}
@keyframes yc-dim{0%,100%{opacity:0}16%{opacity:.6}62%{opacity:.5}}
@keyframes yc-pop{0%{opacity:0;transform:translateY(16px) scale(.5)}40%{opacity:1;transform:translateY(-8px) scale(1.28)}}
@keyframes yc-shake{0%,100%{transform:none}20%{transform:translateX(-3px) rotate(-.4deg)}40%{transform:translateX(3px)}60%{transform:translateX(-2px)}80%{transform:translateX(2px)}}
@keyframes yc-sweep{from{clip-path:inset(0 100% 0 0);letter-spacing:.5em}}
@keyframes yc-fall{from{background-position:0 -220px,0 -160px}}
@keyframes yc-bolt{0%,100%{opacity:0}6%{opacity:.75}12%{opacity:.1}18%{opacity:.6}40%{opacity:0}}
@keyframes yc-low{0%,100%{box-shadow:0 0 0 0 rgb(255 70 70 / 0)}30%,70%{box-shadow:0 0 0 3px rgb(255 70 70 / var(--yc-low,0)),0 0 16px 4px rgb(255 60 60 / var(--yc-low,0))}}
@keyframes yc-bgin{from{opacity:0;transform:scale(1.08)}}
@Y@ .yc-box{display:block;margin:2px 0 4px;text-indent:0;text-align:left}
@Y@ .yc-box:not(:has(.yc-title,.yc-enter,.yc-raw)){display:none}
@Y@ .yc-box :is(i,em,b,small,span,u){font-style:normal;text-decoration:none}
@Y@ .yc-be,@Y@ .yc-te{display:none}
@Y@ .yc-raw{margin:4px 0;font-size:13px;color:var(--fm-ink2,#b9b2a2)}
@Y@ .yc-raw b{margin-right:8px;color:var(--fm-acc2,#d6b26a)!important}
/* ---- 题牌：每一轮一张，像动画每一话开头的小标题 ---- */
@Y@ .yc-title{position:relative;display:grid;justify-items:center;margin:2px auto 8px;padding:6px 20px 12px;text-align:center}
@Y@ .yc-title::before{content:"";width:min(74%,440px);height:1px;margin-bottom:10px;background:linear-gradient(90deg,transparent,color-mix(in srgb,var(--fm-acc2,#d6b26a) 85%,transparent) 20%,color-mix(in srgb,var(--fm-acc2,#d6b26a) 85%,transparent) 80%,transparent)}
@Y@ .yc-tn{display:flex;align-items:baseline;gap:.8em;font:700 11.5px/1.5 ui-sans-serif,system-ui,sans-serif;letter-spacing:.34em;color:var(--fm-acc2,#d6b26a);animation:yc-rise .5s ease-out backwards}
@Y@ .yc-tn::before{content:"EPISODE";font-size:9.5px;letter-spacing:.5em;opacity:.72}
@Y@ .yc-tn b{margin:0 .1em;font-family:var(--fm-serif,serif);font-size:16px!important;font-weight:800!important;letter-spacing:.06em;color:var(--fm-acc2,#d6b26a)!important}
@Y@ .yc-tt{position:relative;margin-top:2px;padding-left:.2em;font-family:var(--fm-serif,serif);font-size:25px!important;font-weight:800!important;line-height:1.4;letter-spacing:.2em;color:var(--fm-head,#f6e7b8)!important;
  text-shadow:0 2px 10px rgb(0 0 0 / .32);animation:yc-ink .9s cubic-bezier(.2,.7,.2,1) .15s backwards}
@Y@ .yc-tt::after{content:"";position:absolute;left:6%;right:6%;bottom:-4px;height:5px;border-radius:50%;background:radial-gradient(ellipse at center,color-mix(in srgb,var(--fm-acc2,#d6b26a) 78%,transparent),transparent 72%);animation:yc-ul .7s ease-out .75s backwards}
@Y@ .yc-ts{margin-top:9px;font-family:var(--fm-serif,serif);font-size:14px;letter-spacing:.16em;color:var(--fm-ink2,#b9b2a2);animation:yc-rise .6s ease-out .8s backwards}
@Y@ .yc-ts::before{content:"— "}
@Y@ .yc-ts::after{content:" —"}
@Y@ .yc-ts:empty{display:none}
/* ---- 登场牌：强敌一条红的警示，传奇、楼层主、首领、神性各一种颜色和徽记 ---- */
@Y@ .yc-enter{--ec:#ff4d4f;--ek-en:"WARNING";--ek-zh:"强敌";position:relative;isolation:isolate;display:grid;grid-template-columns:auto minmax(0,1fr) auto;column-gap:16px;align-items:center;min-height:132px;margin:6px -4px 16px;padding:0 0 0 20px;
  overflow:hidden;border-radius:6px;color:#f3ece0;background:linear-gradient(100deg,color-mix(in srgb,var(--ec) 30%,#07060f) 0,color-mix(in srgb,var(--ec) 12%,#07060f) 55%,#07060f 100%);
  box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ec) 70%,transparent),inset 0 0 44px color-mix(in srgb,var(--ec) 22%,transparent),0 10px 28px rgb(0 0 0 / .4);animation:yc-open .5s cubic-bezier(.2,.9,.2,1) backwards}
@Y@ .yc-enter::after{content:"";position:absolute;right:-26px;top:50%;z-index:-1;width:200px;height:200px;transform:translateY(-50%);background:var(--yc-emi,none) center/contain no-repeat;opacity:.1;pointer-events:none}
@Y@ .yc-eb{position:absolute;inset:0;z-index:-1;pointer-events:none}
@Y@ .yc-eb::before,@Y@ .yc-eb::after{content:"";position:absolute;left:0;right:0;height:3px;background:linear-gradient(90deg,transparent,var(--ec) 18%,var(--ec) 82%,transparent);opacity:.9}
@Y@ .yc-eb::before{top:0}
@Y@ .yc-eb::after{bottom:0}
@Y@ .yc-em{grid-column:1;width:74px;height:74px;--st-t:none;background:var(--yc-emi,none) center/contain no-repeat;filter:drop-shadow(0 0 10px color-mix(in srgb,var(--ec) 70%,transparent));animation:yc-stamp .5s cubic-bezier(.2,1.4,.4,1) .3s backwards}
@Y@ .yc-ex{grid-column:2;display:grid;row-gap:3px;min-width:0;padding:24px 20px 22px 0}
@Y@ .yc-ek{display:flex;align-items:baseline;gap:12px;font:800 11px/1.5 ui-sans-serif,system-ui,sans-serif;letter-spacing:.42em;color:var(--ec)}
@Y@ .yc-ek::before{content:var(--ek-en)}
@Y@ .yc-ek::after{content:var(--ek-zh);font-size:11.5px;letter-spacing:.3em;color:#fff;opacity:.82}
@Y@ .yc-enter b.yc-en{min-width:0;font-family:var(--fm-serif,serif);font-size:27px!important;font-weight:800!important;line-height:1.3;letter-spacing:.1em;color:#fff!important;text-shadow:0 0 18px color-mix(in srgb,var(--ec) 80%,transparent),0 2px 4px rgb(0 0 0 / .6);
  animation:yc-ink .7s cubic-bezier(.2,.7,.2,1) .35s backwards}
@Y@ .yc-e2{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px}
@Y@ .yc-et{font-family:var(--fm-serif,serif);font-size:15px;font-weight:600;letter-spacing:.14em;color:color-mix(in srgb,var(--ec) 62%,#fff)}
@Y@ .yc-et:empty{display:none}
@Y@ .yc-el{padding:0 9px;border-radius:99px;font-size:11.5px;line-height:1.7;letter-spacing:.06em;color:#fff;background:rgb(0 0 0 / .35);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ec) 60%,transparent)}
@Y@ .yc-el:empty{display:none}
@Y@ .yc-tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:5px}
@Y@ .yc-tags:not(:has(.yc-tg)){display:none}
@Y@ .yc-tg{padding:1px 10px 2px;border-radius:4px;font-size:12px;font-weight:700;letter-spacing:.1em;color:color-mix(in srgb,var(--ec) 45%,#fff);background:color-mix(in srgb,var(--ec) 16%,transparent);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ec) 50%,transparent);
  animation:yc-rise .4s ease-out calc(.7s + var(--d,0) * .12s) backwards}
@Y@ .yc-tg:nth-child(2){--d:1}
@Y@ .yc-tg:nth-child(3){--d:2}
@Y@ .yc-tg:nth-child(n+4){--d:3}
@Y@ .yc-ed{margin-top:5px;font-family:var(--fm-serif,serif);font-size:14px;line-height:1.6;letter-spacing:.04em;color:#e9e1d2;text-shadow:0 1px 3px rgb(0 0 0 / .7)}
@Y@ .yc-ed:empty{display:none}
@Y@ .yc-enter[data-c="强敌"] .yc-eb::before,@Y@ .yc-enter[data-c="强敌"] .yc-eb::after{height:13px;background:repeating-linear-gradient(-45deg,var(--ec) 0 11px,rgb(0 0 0 / .55) 11px 22px);opacity:.92}
@Y@ .yc-enter[data-c="强敌"] .yc-eb{background:var(--ec);animation:yc-flash 1.1s linear .15s backwards;opacity:0}
@Y@ .yc-enter[data-c="强敌"] .yc-eb::before,@Y@ .yc-enter[data-c="强敌"] .yc-eb::after{opacity:1}
@Y@ .yc-enter[data-c="强敌"]{box-shadow:inset 0 0 0 1px var(--ec),inset 0 0 60px color-mix(in srgb,var(--ec) 30%,transparent),0 0 26px color-mix(in srgb,var(--ec) 30%,transparent),0 10px 28px rgb(0 0 0 / .45)}
@Y@ .yc-enter[data-c="强敌"] .yc-ek::before{content:"⚠ WARNING ⚠"}
@KIND_CSS@
/* 强敌那一张的条纹不跟着闪：单放一层 */
@Y@ .yc-enter[data-c="强敌"]::before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;
  background:repeating-linear-gradient(-45deg,var(--ec) 0 11px,rgb(0 0 0 / .55) 11px 22px) top/100% 13px no-repeat,repeating-linear-gradient(-45deg,var(--ec) 0 11px,rgb(0 0 0 / .55) 11px 22px) bottom/100% 13px no-repeat}
@Y@ .yc-enter[data-c="强敌"] .yc-eb::before,@Y@ .yc-enter[data-c="强敌"] .yc-eb::after{display:none}
/* ---- 立绘的窗：横幅和登场牌共用。借本体的立绘表（--por 那一套），有立绘才占地方 ---- */
@Y@ .yc-w.yc-w{grid-column:3;align-self:stretch;display:var(--ot,var(--pczd,none));position:relative;z-index:1;width:min(36vw,280px);min-height:0;margin:0;padding:0;overflow:hidden;border:0;border-radius:0;background:none;box-shadow:none;
  clip-path:polygon(24% 0,100% 0,100% 100%,0 100%);animation:yc-win .5s cubic-bezier(.2,.9,.2,1) .1s backwards}
@Y@ .yc-w .yc-p{position:absolute;left:50%;top:-12px;translate:-50% 0;height:340px;aspect-ratio:2/3;background:var(--por,none) calc(var(--p0,5%) + var(--yc-o,2) * var(--pk,30%)) 0/var(--pw,600%) 150% no-repeat;filter:saturate(1.08) contrast(1.04);
  -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%);mask-image:linear-gradient(90deg,transparent 0,#000 30%);animation:yc-pin .7s cubic-bezier(.16,.9,.2,1) .1s backwards}
@Y@ .yc-w .yc-l{position:absolute;inset:0;background:repeating-linear-gradient(100deg,transparent 0 22px,rgb(255 244 214 / .16) 22px 24px,transparent 24px 61px);mix-blend-mode:screen;opacity:0;animation:yc-line .9s ease-out .15s backwards}
@Y@ .yc-w .yc-e{position:absolute;left:11%;top:-10%;bottom:-10%;width:3px;transform:skewX(-13deg);background:linear-gradient(180deg,transparent,rgb(255 236 190 / .95) 30%,rgb(255 236 190 / .95) 70%,transparent);box-shadow:0 0 14px rgb(255 214 140 / .8)}
@Y@ .yc-enter[data-c="传奇"]{--yc-o:0}
@Y@ .yc-enter .yc-w .yc-e{background:linear-gradient(180deg,transparent,var(--ec) 30%,var(--ec) 70%,transparent);box-shadow:0 0 14px var(--ec)}
/* ---- 招式横幅：底图、立绘、大字 ---- */
@Y@ .sz-waza > .yc-bg{--yc-sc:color-mix(in srgb,var(--wc,#e9cf8a) 12%,#07060f);position:absolute;inset:0;z-index:0;pointer-events:none;background:var(--yc-bgi,none) 100% 50%/cover no-repeat;animation:yc-bgin .8s ease-out backwards}
@Y@ .sz-waza > .yc-bg::before{content:var(--yc-on,none);position:absolute;inset:0;
  background:linear-gradient(90deg,var(--yc-sc) 0,color-mix(in srgb,var(--yc-sc) 92%,transparent) 34%,color-mix(in srgb,var(--yc-sc) 68%,transparent) 58%,color-mix(in srgb,var(--yc-sc) 18%,transparent) 84%,transparent)}
@Y@ .sz-waza:has(> .yc-bg) .wz-q{background:rgb(4 3 12 / .5)}
@Y@ .sz-waza:has(> .yc-bg) .wz-d{text-shadow:0 1px 3px rgb(0 0 0 / .9),0 0 8px rgb(0 0 0 / .6)}
@BG_CSS@
@Y@ .sz-waza:has(> .yc-w){grid-template-columns:minmax(0,1fr) auto;column-gap:0;padding-right:0}
@Y@ .sz-waza:has(> .yc-w) :is(.wz-who,.wz-n,.wz-k,.wz-d){grid-column:1}
@Y@ .sz-waza:has(> .yc-w) .wz-k{justify-self:start;margin-top:3px;padding-bottom:2px;white-space:nowrap}
@Y@ .sz-waza:has(> .yc-w) .wz-d{padding-right:20px}
@Y@ .sz-waza > .yc-w.yc-w{grid-column:2;grid-row:1 / span 4;margin:-22px 0 -22px 6px}
@Y@ .sz-waza@EPI@ > .yc-w.yc-w,@Y@ .sz-waza@ART@ > .yc-w.yc-w{width:min(24vw,150px);animation:none}
@Y@ .sz-waza@EPI@ > .yc-w :is(.yc-l,.yc-e),@Y@ .sz-waza@ART@ > .yc-w :is(.yc-l,.yc-e){display:none}
@Y@ .sz-waza@EPI@ > .yc-w .yc-p,@Y@ .sz-waza@ART@ > .yc-w .yc-p{top:-8px;height:260px;animation:none;opacity:.92}
@Y@ .sz-waza@LEG@@ACT@{min-height:104px;align-content:center}
@Y@ .sz-waza > .yc-g{display:none;position:absolute;left:70px;right:0;top:50%;z-index:0;transform:translateY(-50%);overflow:hidden;font-family:var(--fm-serif,serif);font-size:74px;font-weight:900;line-height:1;letter-spacing:.12em;white-space:nowrap;
  color:var(--wc,#e9cf8a);opacity:.06;pointer-events:none}
@Y@ .sz-waza > .yc-g::before{content:attr(data-n)}
@Y@ .sz-waza@LEG@@ACT@ > .yc-g{display:block;animation:yc-sweep 1s cubic-bezier(.2,.7,.2,1) .2s backwards}
/* Legend、Unique 的主动招：整页暗一下，横幅自己亮着 */
@Y@ .yc-env{position:absolute;inset:0;z-index:0;display:block;overflow:hidden;pointer-events:none;border-radius:inherit;background:var(--yc-tod,none) top/100% 300px no-repeat}
@Y@ .yc-env::after{content:"";position:absolute;inset:0;background:#04030c;opacity:0}
@Y@ .yc-env:has(~ .sz-waza@LEG@@ACT@)::after{animation:yc-dim 1.5s ease-out .1s backwards}
/* ---- 检定：印和伤害数 ---- */
@Y@ .sz-judge > .yc-st{position:absolute;right:18px;top:-12px;z-index:5;--st-t:rotate(-9deg);--st-en:"GREAT SUCCESS";transform:var(--st-t);padding:2px 12px 3px 14px;border:2.5px solid currentColor;border-radius:6px;
  font-family:var(--fm-serif,serif);font-size:19px;font-weight:900;font-style:normal;line-height:1.3;letter-spacing:.22em;text-align:center;color:#ffd86b;background:rgb(10 8 20 / .5);text-shadow:0 0 12px currentColor;
  box-shadow:inset 0 0 0 1.5px rgb(0 0 0 / .4),0 0 18px color-mix(in srgb,currentColor 45%,transparent);pointer-events:none;animation:yc-stamp .45s cubic-bezier(.2,1.5,.4,1) 1s backwards}
@Y@ .sz-judge > .yc-st::before{content:attr(data-o)}
@Y@ .sz-judge > .yc-st::after{content:var(--st-en);display:block;margin-top:1px;font:800 8px/1.3 ui-sans-serif,system-ui,sans-serif;letter-spacing:.3em;opacity:.85;text-shadow:none}
@Y@ .sz-judge > .yc-st[data-o="暴击"]{--st-en:"CRITICAL";color:#ff9a4a}
@Y@ .sz-judge > .yc-st:is([data-o="大失手"],[data-o="砸了"]){--st-en:"FUMBLE";--st-t:rotate(7deg);color:#e0525a}
@Y@ .sz-judge > .yc-st:is([data-o="落空"],[data-o="没成"]){--st-en:"MISS";--st-t:rotate(-4deg);font-size:15px;border-width:2px;color:#a3acbf;text-shadow:none;box-shadow:none}
@Y@ .sz-judge[data-d="20"]{outline:1.5px solid rgb(255 216 107 / .85);outline-offset:3px;box-shadow:0 0 38px rgb(255 216 107 / .32)}
@Y@ .sz-judge[data-d="1"]{outline:1.5px solid rgb(176 58 68 / .85);outline-offset:3px;box-shadow:0 0 30px rgb(160 30 40 / .35);animation:yc-shake .5s linear 1.2s backwards}
@Y@ .sz-judge > .yc-dmg{position:absolute;right:34px;bottom:78px;z-index:6;font-family:var(--fm-serif,serif);font-size:32px;font-weight:900;font-style:italic;line-height:1;letter-spacing:.02em;color:#fff;-webkit-text-stroke:1px #a11419;
  text-shadow:0 2px 0 #7a0c0c,0 0 14px #ff5a4a;pointer-events:none;animation:yc-pop .8s cubic-bezier(.2,.9,.3,1) 1.4s backwards}
@Y@ .sz-judge > .yc-dmg::before{content:"−" attr(data-v)}
@Y@ .sz-judge > .yc-dmg[data-v=""]{display:none}
/* ---- 敌情：击破、破势、危险；遭遇的结果 ---- */
@Y@ .sz-foe:has(> .sz-bar.hp[style^="--v:0;"]) > *{filter:grayscale(.8) brightness(.8)}
@Y@ .sz-foe:has(> .sz-bar:is(.hp,.st)[style^="--v:0;"])::after{content:"击破";position:absolute;right:16px;top:8px;--st-t:rotate(-8deg);transform:var(--st-t);padding:1px 12px 2px 14px;border:2.5px solid currentColor;border-radius:6px;
  font-family:var(--fm-serif,serif);font-size:18px;font-weight:900;letter-spacing:.24em;color:#ff5a52;background:rgb(10 8 20 / .55);text-shadow:0 0 10px currentColor;animation:yc-stamp .45s cubic-bezier(.2,1.5,.4,1) .4s backwards}
@Y@ .sz-foe:has(> .sz-bar.st[style^="--v:0;"]):not(:has(> .sz-bar.hp[style^="--v:0;"]))::after{content:"破势";color:#ffb14a}
@Y@ .sz-foe:is([data-th="危险"],[data-th="致命"]){box-shadow:inset 0 0 0 1px rgb(255 77 79 / .7),0 0 16px rgb(255 60 60 / .28)}
@Y@ .sz-foe[data-th="致命"] .f-h em{color:#ff6b6b;text-shadow:0 0 10px #ff3b3b}
@Y@ .sz-enc[data-s]{position:relative}
@Y@ .sz-enc[data-s]::after{content:"VICTORY";margin-left:6px;padding:0 12px;border:2px solid currentColor;border-radius:5px;--st-t:rotate(-5deg);transform:var(--st-t);font:900 13px/1.6 ui-sans-serif,system-ui,sans-serif;letter-spacing:.3em;color:#ffd86b;
  text-shadow:0 0 10px currentColor;animation:yc-stamp .45s cubic-bezier(.2,1.5,.4,1) .3s backwards}
@Y@ .sz-enc[data-s="已败"]::after{content:"DEFEAT";color:#e0525a}
@Y@ .sz-enc[data-s="敌退"]::after{content:"REPELLED";color:#9fd0ff}
@Y@ .sz-enc:is([data-s="脱离"],[data-s="停手"])::after{content:"DISENGAGED";color:#b9c0cf}
/* ---- 浮栏：HP 掉到四分之一以下亮红圈，归零变灰（照格子上现成的 --hv、--hm 算）---- */
@Y@ .sz-pfc{--yc-low:clamp(0,calc((.25 - var(--hv,1) / var(--hm,1)) * 999),1);--yc-down:clamp(0,calc((.5 - var(--hv,1)) * 999),1)}
@Y@ .sz-pfc .sz-pfa{outline:2px solid rgb(255 70 70 / var(--yc-low,0));outline-offset:1px;filter:grayscale(var(--yc-down,0)) brightness(calc(1 - var(--yc-down,0) * .35));animation:yc-low 1.4s ease-in-out .3s 2 backwards}
/* ---- 史诗战：正文页压一圈暗红，阶段名扫出来 ---- */
@Y@ .yc-env[data-boss]{box-shadow:inset 0 0 90px 10px rgb(120 6 18 / .34),inset 0 0 0 1px rgb(190 30 40 / .35);animation:yc-rise .8s ease-out backwards}
@Y@ .sz-boss .b-pn{animation:yc-sweep 1s cubic-bezier(.2,.7,.2,1) .4s backwards}
@Y@ .sz-boss .b-n{animation:yc-ink .8s cubic-bezier(.2,.7,.2,1) .1s backwards}
/* ---- 页头的环境层：钟点的色调，天气的一层。只铺在页头两百来像素，很淡 ---- */
@Y@ .yc-env::before{content:"";position:absolute;left:0;right:0;top:0;height:300px;opacity:.75;background:var(--yc-wx,none);
  -webkit-mask-image:linear-gradient(180deg,#000 12%,transparent);mask-image:linear-gradient(180deg,#000 12%,transparent);animation:var(--yc-wxa,none)}
@ENV_CSS@
/* ---- 对话的语气 ---- */
@Y@ .sz-say-b > p.yc-shout{font-size:1.12em;font-weight:700;letter-spacing:.04em;animation:yc-shake .45s linear .25s backwards}
@Y@ .sz-say-b > p.yc-hush{font-size:.93em;letter-spacing:.08em;opacity:.78}
/* ---- 主线开幕的章题：一笔一笔洇出来 ---- */
@Y@ .sz-qc .qc-ml{animation:yc-ink 1.2s cubic-bezier(.2,.7,.2,1) .2s backwards}
@Y@ .sz-qc .qc-desc{animation:yc-rise .7s ease-out 1s backwards}
/* 扩展页被搬空了，页签藏起来；没有正文的回复，这一块留在扩展页，本体那一层不排格子 */
/* 12-07 原来只看扩展页里还有没有别的模组的块；模组的行后头跟着一段话、相遇日记留在扩展页时，页签藏了那些字就点不到了。改成扩展页里一样东西都不剩才藏 */
.custom-styles .rili-markdown-renderer:has(.sz-prose > .yc-box):not(:has(.p-mod .sz-pane-body > *)) .sz-tab.t-mod{display:none!important}
.custom-styles .p-mod .sz-mods[data-k="演出"]{display:block}
/* 前传那一纪横幅是羊皮纸底、深色字：底图压成一层淡褐的版画，登场牌和题牌照旧 */
@Y@ .sz-eram.era-pre ~ * .sz-waza > .yc-bg{opacity:.5;mix-blend-mode:multiply;filter:sepia(.95) saturate(.7) brightness(1.5) contrast(.85)}
@Y@ .sz-eram.era-pre ~ * .sz-waza:has(> .yc-bg) .wz-d{text-shadow:none}
@Y@ .sz-eram.era-pre ~ * .sz-waza > .yc-g{color:#5b3a1e;opacity:.05}
/* 前传的正文页是浅色羊皮纸：钟点的色调不铺，天气反成深色叠上去 */
@Y@ .sz-eram.era-pre ~ * .yc-env{background-image:none}
@Y@ .sz-eram.era-pre ~ * .yc-env::before{filter:invert(1);mix-blend-mode:multiply;opacity:.45}
/* 山铜纪横幅左边有一道白石：底图从白石右边起 */
@Y@ .sz-eram.era-bronze ~ * .sz-waza > .yc-bg{left:64px}
@media (prefers-reduced-motion:reduce){@Y@ :is(.yc-box,.yc-box *,.yc-w,.yc-w *,.yc-bg,.yc-g,.yc-st,.yc-dmg,.yc-env,.sz-pfa,.sz-judge,.sz-boss *,.sz-say-b > p,.sz-qc *),@Y@ :is(.yc-box *,.yc-env,.sz-foe,.sz-enc,.yc-enter)::before,@Y@ :is(.yc-box *,.yc-env,.sz-foe,.sz-enc,.yc-enter)::after{animation:none!important}}
/* 手机：牌收窄，立绘的窗窄一点，不出速度线；页头那一层不动 */
@media (max-width:639px){
@Y@ .yc-title{padding:4px 10px 10px}
@Y@ .yc-tt{font-size:21px!important;letter-spacing:.14em}
@Y@ .yc-ts{font-size:13px}
@Y@ .yc-enter{column-gap:8px;min-height:104px;margin:6px 0 14px;padding-left:10px}
@Y@ .yc-em{width:40px;height:40px}
@Y@ .yc-ex{padding:20px 6px 16px 0;row-gap:2px}
@Y@ .yc-enter b.yc-en{font-size:19px!important;letter-spacing:.04em}
@Y@ .yc-ek{letter-spacing:.3em}
@Y@ .yc-tags{gap:4px;margin-top:3px}
@Y@ .yc-tg{padding:0 6px 1px;font-size:11px;letter-spacing:.04em}
@Y@ .yc-enter .yc-w.yc-w{width:25vw}
@Y@ .yc-et{font-size:13.5px}
@Y@ .yc-ed{font-size:13px}
@Y@ .yc-w.yc-w{width:30vw}
@Y@ .yc-w .yc-p{top:-6px;height:300px}
@Y@ .yc-w :is(.yc-l,.yc-e){display:none}
@Y@ .sz-waza > .yc-bg::before{background:linear-gradient(90deg,var(--yc-sc) 0,color-mix(in srgb,var(--yc-sc) 90%,transparent) 45%,color-mix(in srgb,var(--yc-sc) 62%,transparent) 76%,color-mix(in srgb,var(--yc-sc) 34%,transparent))}
@Y@ .sz-waza:has(> .yc-w) .wz-d{padding-right:10px}
@Y@ .sz-waza@EPI@ > .yc-w.yc-w,@Y@ .sz-waza@ART@ > .yc-w.yc-w{width:22vw}
@Y@ .sz-waza > .yc-g{left:50px;font-size:52px}
@Y@ .sz-judge > .yc-st{right:5px;top:-14px;padding:0 6px 1px 8px;border-width:2px;font-size:12.5px;letter-spacing:.12em}
@Y@ .sz-judge > .yc-st::after{display:none}
@Y@ .sz-judge > .yc-st:is([data-o="落空"],[data-o="没成"]){font-size:11.5px}
@Y@ .sz-judge > .yc-dmg{right:16px;bottom:96px;font-size:26px}
@Y@ .yc-env{background-size:100% 200px}
@Y@ .yc-env::before{height:200px;animation:none}
}
'''


def build_css(A):
    kind = []
    for k, col, en, em in KINDS:
        kind.append('%s .yc-enter[data-c="%s"]{--ec:%s;--ek-en:"%s";--ek-zh:"%s";--yc-emi:url("%s")}' % (Y, k, col, en, k, A.get('em_' + em, '')))
    bg = []
    for k, keys, _, _ in YP.PATHS:
        if not A.get('bg_' + k):
            continue
        bg.append('%s .sz-waza:is(%s) > .yc-bg{--yc-bgi:url("%s");--yc-on:""}' % (Y, ','.join('[data-k*="%s"]' % w for w in keys), A['bg_' + k]))
    env = []
    TOD = {'dawn': 'linear-gradient(180deg,rgb(255 214 170 / .2),rgb(255 190 200 / .08) 50%,transparent)',
           'dusk': 'linear-gradient(180deg,rgb(255 150 70 / .22),rgb(200 90 110 / .08) 50%,transparent)',
           'night': 'linear-gradient(180deg,rgb(40 60 170 / .26),rgb(30 30 90 / .1) 55%,transparent)'}
    for k, hs in HOURS.items():
        env.append('%s .yc-env:is(%s){--yc-tod:%s}' % (Y, ','.join('[data-h="%d"]' % h for h in hs), TOD[k]))
    WX = {
        'rain': ('repeating-linear-gradient(100deg,transparent 0 13px,rgb(190 215 255 / .26) 13px 14px,transparent 14px 29px),repeating-linear-gradient(100deg,transparent 0 37px,rgb(220 235 255 / .2) 37px 38.5px,transparent 38.5px 71px)',
                 'yc-fall 1.6s linear backwards'),
        'snow': ('radial-gradient(circle at 23% 31%,rgb(255 255 255 / .85) 0 1.5px,transparent 2.3px) 0 0/97px 113px,radial-gradient(circle at 71% 64%,rgb(255 255 255 / .6) 0 2.2px,transparent 3.2px) 0 0/151px 137px,'
                 'radial-gradient(circle at 44% 82%,rgb(255 255 255 / .45) 0 1.1px,transparent 1.9px) 0 0/61px 71px,radial-gradient(circle at 88% 17%,rgb(255 255 255 / .5) 0 3px,transparent 4.2px) 0 0/233px 199px',
                 'yc-fall 3s ease-out backwards'),
        'fog': ('linear-gradient(180deg,rgb(210 220 235 / .22),rgb(210 220 235 / .1) 60%,transparent),radial-gradient(ellipse 60% 50% at 30% 20%,rgb(230 236 246 / .2),transparent 70%)', 'yc-rise 1.6s ease-out backwards'),
        'sand': ('linear-gradient(180deg,rgb(214 170 100 / .24),rgb(214 170 100 / .08) 60%,transparent),repeating-linear-gradient(172deg,transparent 0 17px,rgb(235 200 140 / .14) 17px 18px,transparent 18px 43px)', 'yc-rise 1.2s ease-out backwards'),
        'storm': ('linear-gradient(180deg,rgb(200 190 255 / .2),transparent 70%),repeating-linear-gradient(100deg,transparent 0 13px,rgb(190 215 255 / .28) 13px 14px,transparent 14px 29px)', 'yc-fall 1.2s linear backwards'),
    }
    for k, yes, no in WEATHER:
        sel = ':is(%s)' % ','.join('[data-w*="%s"]' % w for w in yes) + ''.join(':not([data-w*="%s"])' % w for w in no)
        env.append('%s .yc-env%s{--yc-wx:%s;--yc-wxa:%s}' % (Y, sel, WX[k][0], WX[k][1]))
    env.append('%s .yc-env:is([data-w*="雷"]):not([data-w*="无雷"])::after{animation:yc-bolt 1.2s linear .3s backwards;background:#dfe4ff}' % Y)
    css = CSS.replace('@KIND_CSS@', '\n'.join(kind)).replace('@BG_CSS@', '\n'.join(bg)).replace('@ENV_CSS@', '\n'.join(env))
    return css.replace('@LEG@', LEG).replace('@EPI@', EPI).replace('@ACT@', ACT).replace('@ART@', ART).replace('@Y@', Y)


ARTDIR = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '演出', 'web')
GH = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '图床', 'gh_st11_yc.json')
NAMES = dict([('bg_' + k, 'yc_bg_%s.webp' % k) for k, _, _, _ in YP.PATHS] + [('em_' + k, 'yc_em_%s.webp' % k) for k, _ in YP.EMBLEMS])


def art_urls(local):
    if local:
        return {k: 'file:///' + os.path.join(ARTDIR, v).replace('\\', '/') for k, v in NAMES.items() if os.path.exists(os.path.join(ARTDIR, v))}
    man = json.load(open(GH, encoding='utf-8'))
    A = {}
    for k, v in NAMES.items():
        if v not in man:
            raise SystemExit('图床清单里没有 %s（先 gh_img_up.py st11_yc）' % v)
        A[k] = man[v]['url']
    return A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-07d')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    ap.add_argument('--noart', action='store_true', help='不带美术（图还没出的时候）')
    a = ap.parse_args()
    css = build_css({} if a.noart else art_urls(a.local))
    sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
    fn = 'aldran_yc_%s.css' % sha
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
        url = '@YC_CSS@'
    import yc_lore
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': yc_lore.entries()},
           'assistantRegexReplace': regexes(url), 'injectStyles': '', 'voices': []}
    import safe_regex_py      # 平台的 safe-regex 检查，过不了的整条不用，这里拦住
    safe_regex_py.check_card(mod)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, '奥尔德兰模组_演出_%s%s.json' % (a.ver, '_本地测' if a.local else ''))
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('样式', fn, len(css.encode('utf-8')), '字节｜', url[:90])
    print('模组', out, os.path.getsize(out) // 1024, 'KB｜世界书', len(mod['prompt']['lorebook']), '条｜正则', len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
