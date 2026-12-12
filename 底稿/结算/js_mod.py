#!/usr/bin/env python3
# 12-07 模组「结算」（用户：“我现在想要做一个更加美观的‘结算’，也是做成dlc外载上去就行，不用增加本体的负担。
# 大概就是各个方面的成长结算收获这些可以更加直观且美观，需要什么美术资源也是直接用codex跑就行。”）
# 做法跟千风原、相遇日记一样：模型只写记录行，本体照 §MOD 收进扩展页，模组的正则在本体之后接手，拼成一张结算卡，挪到正文页的分支上头。
# 另有一样不用模型多写字的：骨架里早有的“装备说明”那一段（【名】品阶·类型｜数值｜特效｜界限｜来历），在正文里画成一张器物卡。
#
# 记录行（模型写，世界书那一条教它，js_lore.py）：
#   §MOD｜结算｜题｜战斗胜利｜在哪里打了谁｜一句评语
#   §MOD｜结算｜经验｜全名｜+n｜a/b｜来由            §MOD｜结算｜阅历｜全名｜+n｜来由
#   §MOD｜结算｜升级｜全名｜LVL a→b｜新的小能级｜HP +n、MP +n、SP +n      §MOD｜结算｜突破｜全名｜旧位阶→新位阶｜一句
#   §MOD｜结算｜属性｜全名｜STR a→b｜DEX a→b
#   §MOD｜结算｜技能｜全名｜Skill 名｜生手→熟手｜一句      §MOD｜结算｜技艺｜全名｜Art 名｜一阶→二阶｜一句
#   §MOD｜结算｜习得（心得、印记、称号、历练、好感……）｜全名｜名目｜一句
#   §MOD｜结算｜获得｜物品名×数｜品阶｜类型｜来处      §MOD｜结算｜失去｜物品名×数｜品阶｜类型｜怎么没的
#   §MOD｜结算｜钱｜+数额｜来由                        §MOD｜结算｜名声（委托……）｜对象｜变化｜缘故
# 本体展开以后一行是 <div class="sz-nw sz-card" data-k="MOD" data-m="结算"><b class="sz-nwt"><span class="sz-modn">结算 · </span>经验</b><span class="sz-arct">格 · 格 · 格</span></div>，
# 几行包在 <div class="sz-nw sz-mods" data-k="结算"> 里；格子里的 → 本体会换成 <i class="sz-ar"></i>（记忆·箭头那一条），这里先换回字。
#
#   python -I -X utf8 底稿/结算/js_mod.py [--push] [--ver 12-07] [--local] [--noart]
#   美术：底稿/结算/美术/gen_js_art.py，图床 st10_js（清单 底稿/状态栏/comfy/out/图床/gh_st10_js.json）
#   本地看：--local 出 _本地测.json，tools/dryrun/js_probe.mjs 把它的正则接在本体卡后头给 render.mjs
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
MAN = os.path.join(HERE, 'js_manifest.json')
N = '结算'
SP = r'<span class="sz-modn">结算 · <\/span>'
AR = r'<i class="sz-ar"><\/i>'
E = r'<i class="js-e"><\/i><\/span><\/div>'          # 一行的结尾（头一条规则给每一行垫的记号）
NAME = r'([^<· ]{1,14})(·[^< ]{1,24}|)'               # 名、姓（立绘照名认）；格子之间是带空格的“ · ”，名字里的“·”不带空格
TAIL = r'(?: · ([^<]*)|)'                             # 末一格可有可无
Q = r'(Normal|Rare|Epic|Legend|Unique|普通|精良|稀有|史诗|传说|唯一)'
END = r'<div class="sz-nw sz-mods"|<div class="jd-book"|<\/ol><\/details>'      # 这一块的后头：别的模组的那一块（相遇日记留在扩展页时换了类名），或者这一页的结尾
# 12-07 这一块到哪为止：原来只往后找“后头跟着 END 的 </div>”，这几行后头跟着别的东西（一段话、魔宠卡、写错地方的分支和装备）时一路找过头，
#   找到后面哪一页的结尾去，把当中的几页一起拖进正文，分支落进了「记忆」页。现在本体（12-07d 起）在每一块模组记录的末尾垫一枚记号，照它认；
#   老的本体没有记号，照旧找后头的接头，可不许越过这一页、不许越过下一块（找不到就不挪，整块留在扩展页，页签还在）
ME = r'<i class="sz-me"><\/i>'
IN = r'(?:(?!<section|<div class="sz-nw sz-mods"|<div class="jd-book")[\s\S])*?'
ATTR = r'(STR|DEX|MANA|MIND|VGR|FTH)'
ASEP = r'(?: · |、|，|,|；|;| |)'                       # 属性一项一项之间的分隔
ANOTE = r'(?:[（(]([^（()）<→]{1,16})[）)]|)'            # 名字后头的括号注：MANA(光原力)
ANUM = r'(\d{1,7})(\+\d{1,6}|)'                        # 数，可以带装备加成：1966+20
ADELTA = r'(?:[（(][+\-]?\d{1,6}[）)]|)'                # 数后头只写涨了多少的括号：（+33），不显示
AEND = r'(?=[^<]*<i class="js-ae">)'


def row(kind):
    return r'<div class="sz-nw sz-card" data-k="MOD" data-m="结算"><b class="sz-nwt">' + SP + kind + r'<\/b><span class="sz-arct">'


def rx(regex, rep):
    return {'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': regex, 'replaceString': rep}


def P(inner, a=1):
    """一个人一张卡：头像借本体的立绘表（.jg-w 加 data-portrait，头像是检定面板那个 .jg-av），里头先只有这一行，后头把挨着的同一个人并起来"""
    return ('<div class="js-p jg-w" data-portrait="$%d" data-w="$%d$%d"><i class="jg-av" data-n="$%d"></i><b class="js-n">$%d$%d</b>%s</div>'
            % (a, a, a + 1, a, a, a + 1, inner))


HEAD = '<div class="js-head" data-k="$1"><b class="js-hk">$1</b><span class="js-ht">%s</span><small class="js-hc">%s</small></div>'
XP = ('<span class="js-r js-xp"><b class="js-rk">EXP</b><i class="js-bar" style="--v:$4;--m:$5"><i></i></i><em class="js-add">+$3</em>'
      '<small class="js-num">$4 / $5</small><span class="js-why">$6</span></span>')
XP2 = '<span class="js-r js-xp"><b class="js-rk">EXP</b><em class="js-add">+$3</em><span class="js-why">$4</span></span>'
YL = '<span class="js-r js-yl"><b class="js-rk">阅历</b><em class="js-add">+$3</em><span class="js-why">$4</span></span>'
LV = '<span class="js-r js-lv"><b class="js-rk">LEVEL UP</b><i class="js-from">$3</i><em class="js-to">$4</em><span class="js-why">$5</span></span>'
GODLV = '<span class="js-r js-lv js-gh"><b class="js-rk">神力</b><i class="js-from">$3</i><em class="js-to">$4</em><span class="js-why">$5</span></span>'
BK = '<span class="js-r js-bk"><b class="js-rk">位阶突破</b><i class="js-from">$3</i><em class="js-to">$4</em><span class="js-why">$5</span></span>'
SK = '<span class="js-r js-sk" data-k="$1" data-to="%s"><b class="js-rk">$4</b><i class="js-from">%s</i><em class="js-to">%s</em><span class="js-why">%s</span></span>'
GEN = '<span class="js-r js-g" data-k="$1"><b class="js-rk">$4</b><span class="js-why">$5</span></span>'
IT = ('<span class="sz-it js-it" data-n="$1" data-q="%s" data-t="%s" data-c="未装备"><i class="js-pad"><i class="sz-ic"></i></i><u class="js-ct" data-v="$2">$2</u>'
      '<b class="js-inm">$1</b><small class="js-iq"><i>%s</i>%s</small><span class="js-why">%s</span></span>')
COIN = '<span class="js-coin" data-s="$1"><i class="js-pad"></i><b class="js-inm">$1$2</b><span class="js-why">$3</span></span>'
MISC = '<div class="js-m" data-k="$1"><b class="js-mk">$1</b><span class="js-mn">$2</span><em class="js-mv">%s</em><span class="js-why">%s</span></div>'
GEAR = ('<div class="js-gear sz-it" data-n="$1" data-q="$2" data-t="$3" data-c="未装备"><span class="js-gh"><i class="js-pad"><i class="sz-ic"></i></i>'
        '<b class="js-gn">$1</b><em class="js-gq">$2</em><small class="js-gt">$3</small></span><span class="js-gd"><span class="js-gl">$4</span><i class="js-ge"></i></span></div>')
CAT = r'/(class="sz-it js-it" data-n="[^"]*" data-q="[^"]*" data-t="[^"]*(?:%s)[^"]*" data-c=")未装备"/g'


def loot(cls, end, inner):
    return '<div class="%s">%s<i class="%s"></i></div>' % (cls, inner, end)


def regexes(css_url):
    # 平台给显示正则过一道 safe-regex：一条至多 25 个量词，量词不套量词，过不了整条静默丢掉。可有可无的写 (?:X|)。出模组时自动核（safe_regex_py）
    syn = lambda words, to: rx('/(' + SP + ')(?:' + words + r')<\/b>/g', '$1' + to + '</b>')
    out = [
        # 先把写走样的名目理顺：模组名写成战斗结算、结算面板；名目前头多空格；名目的别的叫法
        rx(r'/(data-[mk]="|<span class="sz-modn">|<i class="sz-ic"><\/i>)(?:战斗|成长|本轮|回合|旅途|战后|)结算(?:面板|卡|栏|单|页|)(?=[" <])/g', '$1结算'),
        rx('/(' + SP + ') +/g', '$1'),
        syn('EXP|Exp|exp|经验值', '经验'), syn('等级|LVL|Lv|Level|升阶', '升级'), syn('六维|属性成长|属性提升', '属性'),
        syn('Skill|skill|熟练|熟练度', '技能'), syn('Art|art', '技艺'), syn('入手|掉落|战利品|收获|拾取|所得|得到', '获得'),
        syn('消耗|损耗|用掉|损失', '失去'), syn('金钱|收入|支出|报酬|钱款|资金|货币', '钱'), syn('标题|总览|概览|场次|题头', '题'),
        # 每一行末尾垫一枚记号（后头的规则都认它收尾）；格子里只许是字和本体换出来的箭头，带别的标签的那一行不动，留成朴素的样子
        rx('/(' + SP + r'[^<]*<\/b><span class="sz-arct">)((?:[^<]|' + AR + r')*)<\/span><\/div>/g', '$1$2<i class="js-e"></i></span></div>'),
        # 箭头换回字（本体把 → 换成了 <i class="sz-ar">），别的写法也理成 →；全角加号理成半角
        rx('/ ?' + AR + ' ?(?=(?:[^<]|' + AR + r')*<i class="js-e">)/g', '→'),
        rx(r'/ ?(?:-&gt;|->|=&gt;|=>|➜|➔|⇒|＞) ?(?=[^<]*<i class="js-e">)/g', '→'),
        rx(r'/＋(?=[^<]*<i class="js-e">)/g', '+'),
        # 12-12 格子里带 > 的那一行（箭头写成 =>），本体不拆它前头那道竖线，整行就认不出格数：这里把剩下的竖线理成格子的分隔
        rx(r'/ ?｜ ?(?=[^<]*<i class="js-e">)/g', ' · '),
        # 题：这一回是哪一种（战斗胜利、委托完成……）、在哪打了谁、一句评语
        rx('/' + row('题') + r'([^<]*?) · ([^<]*?) · ([^<]*)' + E + '/g', HEAD % ('$2', '$3')),
        rx('/' + row('题') + r'([^<]*?) · ([^<]*)' + E + '/g', HEAD % ('$2', '')),
        rx('/' + row('题') + r'([^<]*)' + E + '/g', HEAD % ('', '')),
        # 经验：+n、结算以后的 a/b（画一条经验条）、来由；没写 a/b 的只出数
        rx('/' + row('经验') + NAME + r' · \+? ?(\d{1,9})[^<·\d]{0,8} · [^<·\d]{0,6}(\d{1,9}) ?\/ ?(\d{1,9})[^<·]{0,12}' + TAIL + E + '/g', P(XP)),
        rx('/' + row('经验') + NAME + r' · \+? ?(\d{1,9})[^<·\d]{0,8}' + TAIL + E + '/g', P(XP2)),
        rx('/' + row('阅历') + NAME + r' · \+? ?(\d{1,9})[^<·\d]{0,8}' + TAIL + E + '/g', P(YL)),
        # 升级、位阶突破
        rx('/' + row('升级') + NAME + r' · (?:LVL|Lv\.|Lv|等级|) ?(\d{1,3}) ?→ ?(?:LVL|Lv\.|Lv|) ?(\d{1,3})(?:级|)' + TAIL + E + '/g', P(LV)),
        # 12-12 成神以后 LVL 停在 300，升的是神力（骨架：神力 n 档，EXP 积累的是下一级神力）：神力 5→6、神力 5级→6级、神力 燃火·6→燃火·7、LVL 300｜神力 5→6
        rx('/' + row('升级') + NAME + r' · (?:LVL ?300 · |)(?:神力|GH)[ ：:]{0,2}([^<→]{1,12}?) ?→ ?(?:神力|GH|) ?([^<]*?)' + TAIL + E + '/g', P(GODLV)),
        rx('/' + row('突破') + NAME + r' · ([^<→]*?) ?→ ?([^<]*?)' + TAIL + E + '/g', P(BK)),
        # 属性：一行里几项，先整格收下，再一项一项认（STR 46→48，或者 STR +2）
        rx('/' + row('属性') + NAME + r' · ([^<]*)' + E + '/g', P('<span class="js-r js-at">$3<i class="js-ae"></i></span>')),
        # 12-12 玩家截图：MANA(光原力) 1671→1704、MIND 1966+20→1999+20 两项没认上，留成了原样的字。放宽：名字后头可以带一个括号注（玩家给属性起的叫法），
        #   名字和数之间可以有冒号，数可以带装备加成（1966+20），数后头只是涨了多少的括号（+33）拿掉，位数放到七位
        rx('/' + ASEP + ATTR + ANOTE + r'[ ：:]{0,2}' + ANUM + ADELTA + r' ?→ ?' + ANUM + ADELTA + AEND + '/g',
           '<span class="js-a" data-k="$1"><b>$1</b><u>$2</u><i>$3<small>$4</small></i><em>$5<small>$6</small></em></span>'),
        rx('/' + ASEP + ATTR + ANOTE + r'[ ：:]{0,2}\+ ?(\d{1,7})' + AEND + '/g', '<span class="js-a" data-k="$1"><b>$1</b><u>$2</u><em>+$3</em></span>'),
        # 技能、技艺：名字、前一档→后一档、一句；写成一格的（长剑 熟手→匠人）、没写前一档的也认
        rx('/' + row('(技能|技艺)') + NAME + r' · ([^<]*?) · ([^<→]*?) ?→ ?([^<]*?)' + TAIL + E + '/g', P(SK % ('$6', '$5', '$6', '$7'), 2)),
        rx('/' + row('(技能|技艺)') + NAME + r' · ([^<→ ]{1,24}) ([^<→ ]{1,8}) ?→ ?([^<]*?)' + TAIL + E + '/g', P(SK % ('$6', '$5', '$6', '$7'), 2)),
        rx('/' + row('(技能|技艺)') + NAME + r' · ([^<]*?) · ([^<]*?)' + TAIL + E + '/g', P(SK % ('$5', '', '$5', '$6'), 2)),
        # 按人记的别的几样：习得、心得、印记、称号、历练、好感……名目、一句
        rx('/' + row('(习得|心得|印记|称号|好感|历练|伟业|职业|命星|命路|领悟|解锁|觉醒|羁绊|契约)') + NAME + r' · ([^<]*?)' + TAIL + E + '/g', P(GEN, 2)),
    ]
    # 获得、失去：物品名×数、品阶、类型、来处；没写品阶的也认。一样一格，后头把挨着的并成一排
    for kind, cls, end in (('获得', 'js-loot', 'js-le'), ('失去', 'js-loss', 'js-se')):
        out += [
            rx('/' + row(kind) + r'([^<×]*?) ?(?:[×xX*] ?(\d{1,5})|) · ' + Q + r' · ([^<]*?)' + TAIL + E + '/g', loot(cls, end, IT % ('$3', '$4', '$3', '$4', '$5'))),
            rx('/' + row(kind) + r'([^<×]*?) ?(?:[×xX*] ?(\d{1,5})|)' + TAIL + E + '/g', loot(cls, end, IT % ('', '', '', '', '$3'))),
        ]
    out += [
        # 本体的背包图标先照名字认，认不出的照分类给兜底图标：从类型那一格猜分类
        rx(CAT % '素材|材料|矿|魔晶|结晶|兽材', '$1材料"'),
        rx(CAT % '药|剂|口粮|食物|料理|饮|卷轴|消耗|急救|照明', '$1消耗"'),
        rx(CAT % '证物|文书|地图|钥匙|信物|贵重|凭证', '$1贵重"'),
        # 钱：正负号、数额、来由（跟物品排在一起）
        rx('/' + row('钱') + r'([\-−－–]) ?([^<]*?)' + TAIL + E + '/g', loot('js-loss', 'js-se', COIN)),
        rx('/' + row('钱') + r'([+]|) ?([^<]*?)' + TAIL + E + '/g', loot('js-loot', 'js-le', COIN)),
        # 别的名目（名声、委托、功勋……）：对象、变化、缘故；认不出格数的整行当一句
        rx('/' + row('([^<]{1,8})') + r'([^<]*?) · ([^<]*?)' + TAIL + E + '/g', MISC % ('$3', '$4')),
        rx('/' + row('([^<]{1,8})') + r'([^<]*)' + E + '/g', MISC % ('', '')),
        rx(r'/<div class="sz-nw sz-card" data-k="MOD" data-m="结算"><b class="sz-nwt">' + SP + r'([^<]{1,200})<\/b><\/div>/g', '<div class="js-m js-m0"><span class="js-mn">$1</span></div>'),
        rx(r'/<div class="sz-f sz-row" data-k="MOD"><b>MOD<\/b><span>结算 · ([^<]*)<\/span><\/div>/g', '<div class="js-m js-m0"><span class="js-mn">$1</span></div>'),
    ]
    # 挨着的同一个人并成一张卡（一回并一对，过三回，八行以内）
    out += [rx(r'/(<div class="js-p jg-w" data-portrait="[^"]*" data-w="([^"]+)">(?:(?!<div)[\s\S])*?)<\/div><div class="js-p jg-w" data-portrait="[^"]*" data-w="\2">'
               r'<i class="jg-av" data-n="[^"]*"><\/i><b class="js-n">[^<]*<\/b>/g', '$1')] * 3
    out += [
        # 挨着的物品并成一排
        rx(r'/<i class="js-le"><\/i><\/div><div class="js-loot">/g', ''),
        rx(r'/<i class="js-se"><\/i><\/div><div class="js-loss">/g', ''),
        # 外壳
        # 外壳：本体那一层留着（千风原、相遇日记认它当一块的边界），里头套一层 js-box
        rx(r'/<div class="sz-nw sz-mods" data-k="结算"><b class="sz-nwt"><i class="sz-ic"><\/i>结算<\/b>/g', '<div class="sz-nw sz-mods" data-k="结算"><div class="js-box">'),
        rx(r'/(<div class="sz-nw sz-mods" data-k="结算"><div class="js-box">' + IN + r')(?:' + ME + r'<\/div>|<\/div>(?=' + END + '))/g', '$1<i class="js-be"></i></div></div>'),
    ]
    # 主角那一张卡带上建档立绘的键（浮栏里主角那一格写着 data-pc），认两回
    out += [rx(r'/(<label class="sz-pfc" data-pc="([^"]*)" data-portrait="([^"]+)"[\s\S]*?<div class="js-p jg-w") (data-portrait="\3")/', '$1 data-pc="$2" $4')] * 2
    # 整块从扩展页挪到正文页的分支上头（没有分支的回复留在扩展页）。结算行被别的模组的行隔成两截时本体会包成两块，挪两回，再并成一张
    out += [rx(r'/(<div class="sz-choices"><ol>[\s\S]*?<\/ol>[\s\S]*?)<div class="sz-nw sz-mods" data-k="结算">(<div class="js-box">' + IN + r'<i class="js-be"><\/i><\/div>)<\/div>/', '$2$1')] * 2
    out += [
        rx(r'/<i class="js-be"><\/i><\/div><div class="js-box">/g', ''),
        # 正文里的装备说明（骨架：【名】品阶·类型｜数值｜特效｜界限｜来历，竖线本体已经换成“ · ”）画成一张器物卡
        rx(r'/<p>【([^】<]{1,24})】 ?(Normal|Rare|Epic|Legend|Unique)[·・ ] ?([^<]{1,60}?) · ([^<]*)<\/p>/g', GEAR),
        rx(r'/ · (?=[^<]*<\/span><i class="js-ge">)/g', '</span><span class="js-gl">'),
        rx(r'/<span class="js-gl">(特效|界限|来历|效果|数值|修正|限制)[：:] ?/g', '<span class="js-gl" data-k="$1">'),
        # 有结算卡或器物卡的回复，载样式
        rx(r'/^(?=[\s\S]*?class="js-(?:box|gear))/', '<link rel="stylesheet" data-aldran-js href="%s">' % css_url),
    ]
    return out


NIC = 24      # 图标横条的格数（gen_js_art.py 两张拼图的次序）
IX = {'经验': 0, '升级': 1, 'STR': 2, 'DEX': 3, 'MANA': 4, 'MIND': 5, 'VGR': 6, 'FTH': 7, '技能': 8, '技艺': 9, '习得': 10, '心得': 11,
      '印记': 12, '称号': 13, '好感': 14, '名声': 15, '钱': 16, '阅历': 17, '失去': 18, '获得': 19, '突破': 20, '委托': 21, '休整': 22, '战斗': 23}
# 题那一格的字挑哪一枚徽画、底下一行小字写什么（排在后头的盖前头的）
BANNERS = [
    ('win', 'VICTORY', ['胜', '战', '讨伐', '击破', '击退', '斩']),
    ('quest', 'QUEST CLEAR', ['委托', '任务', '交付', '护送']),
    ('explore', 'DISCOVERY', ['探索', '所得', '发现', '搜', '开箱', '寻获']),
    ('train', 'GROWTH', ['修行', '锻', '训练', '成长', '领悟', '研习', '学']),
    ('break', 'BREAKTHROUGH', ['突破', '晋阶', '升华', '觉醒', '就职', '转职']),
    ('rest', 'REST', ['休整', '歇', '睡', '宿', '扎营', '整备']),
    ('lose', 'RETREAT', ['败', '撤', '失利', '逃', '溃']),
]
# 按人记的名目各用哪一格图标、什么颜色
GKIND = {'习得': ('习得', '#8fc1ff'), '领悟': ('习得', '#8fc1ff'), '解锁': ('习得', '#8fc1ff'), '心得': ('心得', '#ffe39a'), '印记': ('印记', '#e2a268'),
         '称号': ('称号', '#ffd66e'), '伟业': ('称号', '#ffd66e'), '好感': ('好感', '#ff9b8a'), '羁绊': ('好感', '#ff9b8a'), '历练': ('阅历', '#9be0b0'),
         '职业': ('技艺', '#c9b6ff'), '命星': ('经验', '#ffe39a'), '命路': ('突破', '#c9b6ff'), '觉醒': ('突破', '#c9b6ff'), '契约': ('印记', '#e2a268')}
MKIND = {'名声': '名声', '功勋': '名声', '信用': '名声', '声望': '名声', '委托': '委托', '任务': '委托', '通缉': '战斗', '休整': '休整'}
ACOL = {'STR': '#ff8f73', 'DEX': '#86d98f', 'MANA': '#74b6ff', 'MIND': '#84e4e8', 'VGR': '#ffb964', 'FTH': '#ffe394'}
SKTIER = [('生手', '一阶', 'Ⅰ', '1阶'), ('熟手', '二阶', 'Ⅱ', '2阶'), ('匠人', '三阶', 'Ⅲ', '3阶'), ('名匠', '四阶', 'Ⅳ', '4阶'), ('宗匠', '五阶', 'Ⅴ', '5阶')]

S = '.custom-styles .js-box.js-box.js-box'      # 叠三层类名：压过本体 .jg-w、.jg-av、.sz-ic 那几条（.custom-styles .rili-markdown-renderer:has(.sz-hud) .x）
G = '.custom-styles .js-gear.js-gear.js-gear'

CSS = r'''/* 结算（模组）：正文底下一张结算卡（题头徽画、按人的成长、所得、别的几样），正文里的装备说明画成器物卡。底色借大框那一纪的夜色，金线跟着纪走 */
@S@{--js-ic:url("@ICONS@");--js-gold:#ecc978;--js-gold2:#fff2c9;--js-ink:#ece6d6;--js-ink2:#aaa5b8;--js-line:color-mix(in srgb,var(--fm-acc2,#f0d48c) 26%,transparent);
  position:relative;display:flex;flex-direction:column;margin:28px 0 16px;border-radius:14px;overflow:hidden;color:var(--js-ink);font-size:13px;line-height:1.5;text-align:left;text-indent:0;
  background:radial-gradient(120% 70% at 88% 0%,color-mix(in srgb,var(--fm-acc2,#f0d48c) 15%,transparent),transparent 62%),radial-gradient(90% 60% at 0% 100%,rgba(90,110,255,.09),transparent 70%),var(--fm-base,linear-gradient(180deg,#0d0d2a,#08081c));
  box-shadow:0 0 0 1px color-mix(in srgb,var(--fm-acc2,#f0d48c) 58%,transparent),inset 0 0 0 4px rgba(255,255,255,.03),inset 0 0 0 5px color-mix(in srgb,var(--fm-acc2,#f0d48c) 16%,transparent),0 14px 34px rgba(0,0,0,.42);
  animation:js-in .5s cubic-bezier(.2,.8,.2,1) backwards}
@keyframes js-in{from{opacity:0;transform:translateY(12px)}}
@keyframes js-fill{from{transform:scaleX(0)}}
@keyframes js-pop{from{opacity:0;transform:scale(.86)}}
@keyframes js-shine{from{transform:translateX(-130%)}}
@S@ :is(i,em,u,b,small,span){font-style:normal;text-decoration:none}
@S@ .js-why{flex:1 1 100%;min-width:0;font-size:12px;line-height:1.55;color:var(--js-ink2);letter-spacing:.02em}
@S@ .js-why:empty{display:none}
/* 没写题的时候垫一行小题头 */
@S@:not(:has(.js-head))::before{content:"结　算";order:0;padding:10px 22px 9px;font-family:var(--fm-serif,serif);font-size:13.5px;font-weight:800;letter-spacing:.4em;color:var(--js-gold);
  border-bottom:1px solid var(--js-line);background:linear-gradient(90deg,rgba(0,0,0,.3),transparent 70%)}
/* 题头：左边三行字，右边一枚徽画（四周淡出去，哪一纪的底色都接得上） */
@S@ .js-head{order:0;position:relative;display:flex;flex-direction:column;justify-content:center;gap:3px;min-height:134px;padding:18px 196px 17px 26px;overflow:hidden;
  border-bottom:1px solid var(--js-line);background:linear-gradient(90deg,rgba(0,0,0,.36),rgba(0,0,0,.1) 58%,transparent);--js-em:url("@EM_explore@");--js-en:"RESULT"}
@S@ .js-head::before{content:"";position:absolute;right:-6px;top:50%;width:198px;height:198px;transform:translateY(-50%);background:var(--js-em) 50% 50%/cover no-repeat;
  -webkit-mask:radial-gradient(closest-side,#000 62%,transparent 99%);mask:radial-gradient(closest-side,#000 62%,transparent 99%);pointer-events:none}
@S@ .js-head::after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:linear-gradient(90deg,transparent,var(--js-gold) 16%,var(--js-gold2) 50%,var(--js-gold) 84%,transparent);opacity:.7}
@S@ .js-head b.js-hk{position:relative;font-family:var(--fm-serif,serif);font-size:25px!important;font-weight:800!important;line-height:1.25;letter-spacing:.3em;color:var(--js-gold2)!important;
  background:linear-gradient(180deg,#fff8de 12%,#f1cf7c 55%,#c9963a);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 2px 5px rgba(0,0,0,.65))}
@S@ .js-head b.js-hk::after{content:var(--js-en);display:block;margin-top:1px;font:700 10px/1.5 ui-sans-serif,system-ui,sans-serif;letter-spacing:.46em;-webkit-text-fill-color:color-mix(in srgb,var(--js-gold) 78%,transparent)}
@S@ .js-ht{position:relative;margin-top:3px;font-family:var(--fm-serif,serif);font-size:15px;font-weight:600;letter-spacing:.06em;color:#f6f0e0;text-shadow:0 1px 6px rgba(0,0,0,.75)}
@S@ .js-hc{position:relative;font-size:12.5px;color:#c3bdcb;letter-spacing:.03em;text-shadow:0 1px 4px rgba(0,0,0,.7)}
@S@ .js-ht:empty,@S@ .js-hc:empty{display:none}
@BANNER_CSS@
/* 一个人一张卡：左边头像（借本体的立绘表，没有立绘垫名字头一个字），右边名字，底下一行一样 */
@S@ .js-p.jg-w{order:10;display:grid;grid-template-columns:50px minmax(0,1fr);grid-template-rows:none;grid-auto-rows:auto;column-gap:14px;row-gap:7px;align-content:start;align-items:center;min-width:0;
  padding:15px 22px 15px 20px;border-bottom:1px dashed var(--js-line);text-align:left;animation:none}
@S@ .js-p .jg-av{grid-column:1;grid-row:1 / span 2;align-self:start;width:48px;height:48px;
  background:var(--face, none) calc(var(--fx, 0) * 50%) calc(var(--fy, 0) * 50%)/var(--fsz, 300% 300%) no-repeat,radial-gradient(circle at 50% 28%,#34326c,#15132f);box-shadow:0 0 0 2px #14122e,0 0 0 3.5px color-mix(in srgb,var(--js-gold) 85%,transparent),0 4px 10px rgba(0,0,0,.5)}
@S@ .js-p .jg-av::before{font-size:20px;color:var(--js-gold2)}
@S@ .js-p.jg-w b.js-n{grid-column:2;grid-row:auto;align-self:center;display:block;min-width:0;margin:0;font-family:var(--fm-serif,serif);font-size:15.5px!important;font-weight:700!important;line-height:1.4;letter-spacing:.05em;
  color:#f6ecd2!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@S@ .js-r{grid-column:2;position:relative;display:flex;flex-wrap:wrap;align-items:center;gap:5px 10px;min-width:0}
@S@ .js-p .js-r b.js-rk{display:inline-flex;align-items:center;gap:6px;flex:none;min-width:0;margin:0;font-family:inherit;font-size:11px!important;font-weight:800!important;line-height:1.4;letter-spacing:.14em;color:var(--js-gold)!important;white-space:nowrap;overflow:visible}
@S@ .js-r b.js-rk::before{content:"";flex:none;width:20px;height:20px;background:var(--js-ic) calc(var(--i,0) * 100% / @NICM@) 0/@NIC@00% 100% no-repeat;filter:drop-shadow(0 1px 2px rgba(0,0,0,.5))}
/* 经验条 */
@S@ .js-xp b.js-rk{min-width:62px}
@S@ .js-bar{flex:1 1 150px;height:9px;border-radius:99px;overflow:hidden;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1px rgba(255,255,255,.09),inset 0 2px 3px rgba(0,0,0,.5)}
@S@ .js-bar>i{display:block;height:100%;width:calc(var(--v) / var(--m) * 100%);max-width:100%;border-radius:inherit;background:linear-gradient(90deg,#a9792a,#f0cf7b 62%,#fff6d8);box-shadow:0 0 10px rgba(243,210,127,.55);
  transform-origin:0 50%;animation:js-fill 1.1s cubic-bezier(.2,.8,.2,1) .3s backwards}
@S@ .js-add{flex:none;font-family:var(--fm-serif,serif);font-size:16px;font-weight:800;letter-spacing:.02em;color:#ffe9a8;text-shadow:0 0 10px rgba(243,210,127,.55)}
@S@ .js-num{flex:none;font-size:11.5px;color:var(--js-ink2);font-variant-numeric:tabular-nums;letter-spacing:.02em}
@S@ .js-yl{--i:@I_阅历@}
@S@ .js-yl .js-add{color:#b8ecc6;text-shadow:0 0 10px rgba(120,220,150,.4)}
@S@ .js-yl .js-add::after{content:" 待结";font-family:inherit;font-size:10.5px;font-weight:600;color:var(--js-ink2);letter-spacing:.1em}
/* 升级：一条金带，数字放大，扫一道光 */
@S@ .js-lv,@S@ .js-bk{--i:@I_升级@;padding:8px 14px 8px 10px;border-radius:10px;overflow:hidden;background:linear-gradient(90deg,rgba(243,210,127,.24),rgba(243,210,127,.07) 62%,transparent);box-shadow:inset 0 0 0 1px rgba(243,210,127,.38)}
@S@ .js-lv::after,@S@ .js-bk::after{content:"";position:absolute;inset:0;background:linear-gradient(100deg,transparent 32%,rgba(255,255,255,.38) 50%,transparent 68%);transform:translateX(130%);animation:js-shine 1.3s ease-out .65s backwards;pointer-events:none}
@S@ .js-p .js-lv b.js-rk,@S@ .js-p .js-bk b.js-rk{padding:3px 11px 3px 6px;border-radius:7px;font-size:11.5px!important;letter-spacing:.2em;color:#231a04!important;background:linear-gradient(180deg,#fff3c6,#e3b24e);box-shadow:0 0 14px rgba(243,210,127,.55),inset 0 -1px 0 rgba(120,80,10,.4)}
@S@ .js-from{font-family:var(--fm-serif,serif);font-size:16px;color:#cfc8b6}
@S@ .js-from::after{content:"▸";margin:0 2px 0 9px;font-size:.8em;color:var(--js-gold)}
@S@ .js-from:empty{display:none}
@S@ .js-to{font-family:var(--fm-serif,serif);font-size:24px;font-weight:800;line-height:1.1;color:#fff3cc;text-shadow:0 0 14px rgba(243,210,127,.7)}
@S@ .js-lv .js-from::before{content:"LVL ";font-family:ui-sans-serif,system-ui,sans-serif;font-size:10.5px;letter-spacing:.12em;color:var(--js-ink2)}
@S@ .js-lv .js-why,@S@ .js-bk .js-why{flex:1 1 180px;color:#d8d0bd}
@S@ .js-lv.js-gh .js-from::before{content:none}
@S@ .js-bk{--i:@I_突破@;background:linear-gradient(90deg,rgba(190,170,255,.26),rgba(243,210,127,.16) 50%,transparent);box-shadow:inset 0 0 0 1px rgba(214,196,255,.5),0 0 18px rgba(170,150,255,.18)}
@S@ .js-bk .js-from{font-size:14.5px}
@S@ .js-bk .js-to{font-size:19px;letter-spacing:.06em}
/* 属性：一项一枚小签 */
@S@ .js-at{gap:6px 8px;font-size:12px;color:var(--js-ink2)}
@S@ .js-a{--ak:var(--js-gold);display:inline-flex;align-items:center;gap:6px;padding:3px 11px 3px 5px;border-radius:99px;font-size:12.5px;line-height:1.4;color:var(--js-ink);background:color-mix(in srgb,var(--ak) 11%,rgba(255,255,255,.03));box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ak) 55%,transparent)}
@S@ .js-a::before{content:"";flex:none;width:20px;height:20px;background:var(--js-ic) calc(var(--i,0) * 100% / @NICM@) 0/@NIC@00% 100% no-repeat}
@S@ .js-p .js-a b{margin:0;font-family:ui-sans-serif,system-ui,sans-serif;font-size:11.5px!important;font-weight:800!important;line-height:1.4;letter-spacing:.08em;color:var(--ak)!important;overflow:visible}
@S@ .js-a i{color:var(--js-ink2);font-variant-numeric:tabular-nums}
@S@ .js-a i::after{content:"▸";margin-left:6px;font-size:.78em;color:var(--ak)}
@S@ .js-a em{font-weight:800;font-size:13.5px;color:#fff;font-variant-numeric:tabular-nums}
@S@ .js-a u{text-decoration:none;font-size:11.5px;color:var(--js-ink2);margin-left:-2px}
@S@ .js-a u:empty,@S@ .js-a small:empty{display:none}
@S@ .js-a small{margin-left:1px;font-size:.8em;font-weight:600;opacity:.72}
@ATTR_CSS@
/* 技能、技艺：名字、前一档到后一档、五颗点 */
@S@ .js-sk{--i:@I_技能@;--n:0}
@S@ .js-sk[data-k="技艺"]{--i:@I_技艺@}
@S@ .js-p .js-sk b.js-rk,@S@ .js-p .js-g b.js-rk{font-family:var(--fm-serif,serif);font-size:14px!important;font-weight:700!important;letter-spacing:.05em;color:#f6ecd2!important}
@S@ .js-sk .js-from{font-size:12.5px;font-family:inherit}
@S@ .js-sk .js-to{display:inline-flex;align-items:center;gap:9px;font-family:inherit;font-size:14px;color:var(--js-gold2);text-shadow:0 0 10px rgba(243,210,127,.45)}
@S@ .js-sk .js-to::after{content:"";width:58px;height:8px;background:linear-gradient(90deg,var(--js-gold) calc(var(--n) * 20%),rgba(255,255,255,.16) 0);
  -webkit-mask:radial-gradient(circle 3.6px at 5.8px 50%,#000 96%,transparent) 0 0/11.6px 100% repeat-x;mask:radial-gradient(circle 3.6px at 5.8px 50%,#000 96%,transparent) 0 0/11.6px 100% repeat-x}
@S@ .js-sk[data-to=""] .js-to::after{display:none}
@S@ .js-sk .js-why{flex:1 1 170px}
@TIER_CSS@
/* 别的按人记的名目：前头一枚小签写名目 */
@S@ .js-g{--i:@I_习得@;--gk:#8fc1ff}
@S@ .js-g::before{content:attr(data-k);order:-1;flex:none;padding:1px 8px;border-radius:5px;font-size:10.5px;font-weight:800;letter-spacing:.14em;color:var(--gk);background:color-mix(in srgb,var(--gk) 13%,transparent);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--gk) 50%,transparent)}
@S@ .js-g .js-why{flex:1 1 160px}
@GK_CSS@
/* 所得：一样一格，品阶的颜色和图标借本体背包那一套 */
@S@ :is(.js-loot,.js-loss){order:20;position:relative;display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:8px 12px;padding:38px 22px 16px;border-bottom:1px dashed var(--js-line)}
@S@ .js-loss{order:25}
@S@ :is(.js-loot,.js-loss)::before{content:"所　得";position:absolute;left:50px;top:11px;font-family:var(--fm-serif,serif);font-size:12.5px;font-weight:800;line-height:22px;letter-spacing:.3em;color:var(--js-gold)}
@S@ :is(.js-loot,.js-loss)::after{content:"";position:absolute;left:22px;top:11px;width:22px;height:22px;background:var(--js-ic) calc(@I_获得@ * 100% / @NICM@) 0/@NIC@00% 100% no-repeat}
@S@ .js-loss::before{content:"消　耗";color:#c9b9a6}
@S@ .js-loss::after{background-position:calc(@I_失去@ * 100% / @NICM@) 0}
@S@ :is(.js-le,.js-se,.js-be){display:none}
@S@ :is(.js-it,.js-coin){--q:#8fa0b3;position:relative;display:grid;grid-template-columns:44px minmax(0,1fr);column-gap:11px;align-items:center;align-content:center;min-width:0;padding:6px 12px 6px 6px;border-radius:11px;
  background:linear-gradient(90deg,color-mix(in srgb,var(--q) 17%,transparent),rgba(255,255,255,.03) 70%);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--q) 42%,transparent);animation:js-pop .4s cubic-bezier(.2,.9,.3,1.2) calc(.25s + var(--d,0) * .07s) backwards}
@S@ .js-pad{grid-column:1;grid-row:1 / span 3;display:grid;place-items:center;width:44px;height:44px;border-radius:9px;background:radial-gradient(circle at 50% 32%,color-mix(in srgb,var(--q) 34%,#1b1938),#0c0b20);
  box-shadow:inset 0 0 0 1.5px var(--q),0 0 10px color-mix(in srgb,var(--q) 32%,transparent)}
@S@ .js-pad .sz-ic{display:block;width:36px;height:36px;margin:0}
@S@ .js-ct{position:absolute;left:30px;top:32px;min-width:20px;padding:0 5px;border-radius:99px;font-size:10.5px;font-weight:800;line-height:16px;text-align:center;color:#fff;background:#14122e;box-shadow:0 0 0 1px var(--q)}
@S@ .js-ct::before{content:"×"}
@S@ .js-ct[data-v=""]{display:none}
@S@ b.js-inm{grid-column:2;min-width:0;margin:0;font-family:var(--fm-serif,serif);font-size:13.5px!important;font-weight:700!important;line-height:1.4;letter-spacing:.03em;color:color-mix(in srgb,var(--q) 52%,#fff)!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@S@ .js-iq{grid-column:2;font-size:11px;line-height:1.4;color:var(--js-ink2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@S@ .js-iq i{margin-right:6px;font-weight:800;letter-spacing:.04em;color:var(--q)}
@S@ .js-iq:empty{display:none}
@S@ :is(.js-it,.js-coin) .js-why{grid-column:2;font-size:11px;line-height:1.45}
@S@ .js-it:is([data-q="Epic"],[data-q="史诗"]){--q:#b687f2}
@S@ .js-it:is([data-q="Legend"],[data-q="传说"]){--q:#f0b84a}
@S@ .js-it:is([data-q="Unique"],[data-q="唯一"]){--q:#f2685c}
@S@ .js-it:is([data-q="Rare"],[data-q="稀有"]){--q:#5fa8ee}
@S@ .js-it:is([data-q="Legend"],[data-q="传说"],[data-q="Unique"],[data-q="唯一"]) .js-pad{box-shadow:inset 0 0 0 1.5px var(--q),0 0 14px color-mix(in srgb,var(--q) 60%,transparent)}
@DELAY_CSS@
@S@ .js-coin{--q:#e8c15a}
@S@ .js-coin .js-pad{background:radial-gradient(circle at 50% 32%,#4a3a12,#14100a)}
@S@ .js-coin .js-pad::before{content:"";width:34px;height:34px;background:var(--js-ic) calc(@I_钱@ * 100% / @NICM@) 0/@NIC@00% 100% no-repeat}
@S@ .js-coin b.js-inm{font-size:15px!important;color:#ffe9a8!important;letter-spacing:.04em}
@S@ .js-coin:is([data-s="-"],[data-s="−"],[data-s="－"],[data-s="–"]){--q:#b9856f}
@S@ .js-coin:is([data-s="-"],[data-s="−"],[data-s="－"],[data-s="–"]) b.js-inm{color:#f0b9a4!important}
@S@ .js-loss .js-it{filter:saturate(.55);opacity:.86}
@S@ .js-loss .js-it b.js-inm::before{content:"− "}
/* 只写了名字的那一格：名字竖着居中 */
@S@ :is(.js-it,.js-coin):has(.js-why:empty):not(:has(.js-iq:not(:empty))) b.js-inm{grid-row:1 / span 3;align-self:center}
/* 名声、委托这类：一行一条 */
@S@ .js-m{--i:@I_名声@;order:30;display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:9px 22px;border-bottom:1px dashed var(--js-line)}
@S@ .js-m b.js-mk{display:inline-flex;align-items:center;gap:6px;flex:none;margin:0;font-family:var(--fm-serif,serif);font-size:12.5px!important;font-weight:800!important;letter-spacing:.24em;color:var(--js-gold)!important}
@S@ .js-m b.js-mk::before{content:"";flex:none;width:20px;height:20px;background:var(--js-ic) calc(var(--i,0) * 100% / @NICM@) 0/@NIC@00% 100% no-repeat}
@S@ .js-mn{font-family:var(--fm-serif,serif);font-size:13.5px;font-weight:600;color:#f6ecd2}
@S@ .js-mv{padding:1px 10px;border-radius:99px;font-size:12.5px;font-weight:800;color:#fff3cc;background:rgba(243,210,127,.14);box-shadow:inset 0 0 0 1px rgba(243,210,127,.4)}
@S@ .js-mv:empty{display:none}
@S@ .js-m .js-why{flex:1 1 200px}
@S@ .js-m0{order:35}
@MK_CSS@
/* 没认出来的行（格子里带了别的标签）：朴素地排在最后 */
@S@ > .sz-card{order:40;margin:6px 22px;opacity:.9}
@S@ > .sz-card .sz-modn{display:none}
/* 扩展页被搬空了，页签藏起来 */
/* 12-07 原来只看扩展页里还有没有别的模组的块；模组的行后头跟着一段话、相遇日记留在扩展页时，页签藏了那些字就点不到了。改成扩展页里一样东西都不剩才藏 */
.custom-styles .rili-markdown-renderer:has(.sz-prose .js-box):not(:has(.p-mod .sz-pane-body > *)) .sz-tab.t-mod{display:none!important}
/* 没有分支的回复，结算卡留在扩展页：本体那一层不排格子，让卡占满 */
.custom-styles .p-mod .sz-mods[data-k="结算"]{display:block}
/* 正文里的装备说明：一张器物卡。在手札页上，颜色跟着这一纪的纸和墨走 */
@G@{--js-ic:url("@ICONS@");--q:#8fa0b3;position:relative;display:block;margin:4px 0 24px;padding:13px 18px 13px 16px;border-radius:12px;text-indent:0;
  background:linear-gradient(135deg,color-mix(in srgb,var(--q) 15%,transparent),transparent 58%),var(--fm-panel,rgba(255,255,255,.035));
  box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--q) 48%,transparent),inset 3px 0 0 var(--q),0 6px 18px rgba(0,0,0,.22);animation:js-in .45s cubic-bezier(.2,.8,.2,1) backwards}
@G@:is([data-q="Rare"]){--q:#5fa8ee}
@G@:is([data-q="Epic"]){--q:#b687f2}
@G@:is([data-q="Legend"]){--q:#f0b84a}
@G@:is([data-q="Unique"]){--q:#f2685c}
@G@ :is(i,em,b,small,span){font-style:normal;text-decoration:none}
@G@ .js-gh{display:grid;grid-template-columns:48px minmax(0,1fr) auto;column-gap:13px;row-gap:1px;align-items:center}
@G@ .js-pad{grid-column:1;grid-row:1 / span 2;display:grid;place-items:center;width:48px;height:48px;border-radius:10px;background:radial-gradient(circle at 50% 32%,color-mix(in srgb,var(--q) 34%,#1b1938),#0c0b20);
  box-shadow:inset 0 0 0 1.5px var(--q),0 0 12px color-mix(in srgb,var(--q) 40%,transparent)}
@G@ .js-pad .sz-ic{display:block;width:40px;height:40px;margin:0}
@G@ b.js-gn{grid-column:2;grid-row:1;min-width:0;font-family:var(--fm-serif,serif);font-size:17px!important;font-weight:700!important;line-height:1.35;letter-spacing:.05em;color:color-mix(in srgb,var(--q) 38%,var(--fm-head,#f2e2b6))!important}
@G@ .js-gq{grid-column:3;grid-row:1;align-self:center;padding:1px 11px;border-radius:99px;font:800 11px/1.6 ui-sans-serif,system-ui,sans-serif;letter-spacing:.1em;color:#fff;background:color-mix(in srgb,var(--q) 78%,#1a1830);box-shadow:0 0 10px color-mix(in srgb,var(--q) 45%,transparent)}
@G@ .js-gt{grid-column:2 / span 2;grid-row:2;font-size:12.5px;line-height:1.4;letter-spacing:.03em;color:var(--fm-ink2,#b3ad9f)}
@G@ .js-gd{display:grid;gap:3px;margin-top:10px;padding-top:9px;border-top:1px dashed color-mix(in srgb,var(--q) 34%,transparent)}
@G@ .js-gl{display:grid;grid-template-columns:46px minmax(0,1fr);column-gap:10px;align-items:baseline;font-family:var(--fm-serif,serif);font-size:14.5px;line-height:1.75;color:var(--fm-ink,#ebe5d6)}
@G@ .js-gl::before{content:"数值";justify-self:start;padding:0 7px;border-radius:5px;font:800 10.5px/1.9 ui-sans-serif,system-ui,sans-serif;letter-spacing:.12em;color:color-mix(in srgb,var(--q) 62%,var(--fm-ink,#ebe5d6));
  background:color-mix(in srgb,var(--q) 13%,transparent);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--q) 40%,transparent)}
@G@ .js-gl:nth-of-type(2)::before{content:"特效"}
@G@ .js-gl:nth-of-type(3)::before{content:"界限"}
@G@ .js-gl:nth-of-type(4)::before{content:"来历"}
@G@ .js-gl:nth-of-type(n+5)::before{content:"另记"}
@G@ .js-gl[data-k]::before{content:attr(data-k)}
@G@ .js-ge{display:none}
@media (prefers-reduced-motion:reduce){@S@,@S@ *,@S@ *::after,@G@{animation:none!important}}
/* 手机：题头矮一点，一格一行 */
@media (max-width:640px){
@S@{margin:22px 0 12px;border-radius:12px}
@S@ .js-head{min-height:92px;padding:13px 118px 12px 16px}
@S@ .js-head::before{right:-26px;width:168px;height:168px}
@S@ .js-head b.js-hk{font-size:20px!important;letter-spacing:.22em}
@S@ .js-head b.js-hk::after{font-size:8.5px;letter-spacing:.36em}
@S@ .js-ht{font-size:13.5px}
@S@ .js-hc{font-size:11.5px}
@S@ .js-p.jg-w{grid-template-columns:40px minmax(0,1fr);column-gap:10px;padding:12px 14px 12px 12px}
@S@ .js-p .jg-av{width:40px;height:40px}
@S@ .js-p.jg-w b.js-n{font-size:14.5px!important}
@S@ .js-bar{flex-basis:90px}
@S@ .js-to{font-size:21px}
@S@ :is(.js-loot,.js-loss){grid-template-columns:minmax(0,1fr);gap:7px;padding:36px 14px 13px}
@S@ :is(.js-loot,.js-loss)::before{left:42px}
@S@ :is(.js-loot,.js-loss)::after{left:14px}
@S@ .js-xp .js-why{flex:1 1 120px}
@S@ .js-m{padding:8px 14px}
@G@{padding:11px 13px 11px 12px}
@G@ .js-gh{grid-template-columns:42px minmax(0,1fr) auto;column-gap:10px}
@G@ .js-pad{width:42px;height:42px}
@G@ .js-pad .sz-ic{width:34px;height:34px}
@G@ b.js-gn{font-size:15.5px!important}
@G@ .js-gl{grid-template-columns:42px minmax(0,1fr);column-gap:8px;font-size:13.5px}
}
'''


def build_css(A):
    ban = []
    for key, en, words in BANNERS:
        sel = ','.join('[data-k*="%s"]' % w for w in words)
        ban.append('%s .js-head:is(%s){--js-em:url("%s");--js-en:"%s"}' % (S, sel, A.get(key, ''), en))
    attr = ['%s .js-a[data-k="%s"]{--ak:%s;--i:%d}' % (S, k, c, IX[k]) for k, c in ACOL.items()]
    tier = []
    for n, names in enumerate(SKTIER, 1):
        tier.append('%s .js-sk:is(%s){--n:%d}' % (S, ','.join('[data-to^="%s"]' % x for x in names), n))
    gk = ['%s .js-g[data-k="%s"]{--i:%d;--gk:%s}' % (S, k, IX[ic], c) for k, (ic, c) in GKIND.items()]
    mk = ['%s .js-m[data-k="%s"]{--i:%d}' % (S, k, IX[ic]) for k, ic in MKIND.items()]
    delay = ['%s :is(.js-loot,.js-loss) > :nth-child(%d){--d:%d}' % (S, n, n - 1) for n in range(2, 13)]
    css = (CSS.replace('@BANNER_CSS@', '\n'.join(ban)).replace('@ATTR_CSS@', '\n'.join(attr)).replace('@TIER_CSS@', '\n'.join(tier))
           .replace('@GK_CSS@', '\n'.join(gk)).replace('@MK_CSS@', '\n'.join(mk)).replace('@DELAY_CSS@', '\n'.join(delay)))
    for k, i in IX.items():
        css = css.replace('@I_%s@' % k, str(i))
    return (css.replace('@S@', S).replace('@G@', G).replace('@NICM@', str(NIC - 1)).replace('@NIC@', str(NIC))
            .replace('@EM_explore@', A.get('explore', '')).replace('@ICONS@', A.get('icons', '')))


ARTDIR = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '结算', 'web')
GH = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '图床', 'gh_st10_js.json')
NAMES = dict([(k, 'js_%s.webp' % k) for k, _, _ in BANNERS] + [('icons', 'js_icons.webp')])


def art_urls(local):
    if local:
        return {k: 'file:///' + os.path.join(ARTDIR, v).replace('\\', '/') for k, v in NAMES.items()}
    man = json.load(open(GH, encoding='utf-8'))
    A = {}
    for k, v in NAMES.items():
        if v not in man:
            raise SystemExit('图床清单里没有 %s（先 gh_img_up.py st10_js）' % v)
        A[k] = man[v]['url']
    return A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-12b')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    ap.add_argument('--noart', action='store_true', help='不带美术（图还没出的时候）')
    a = ap.parse_args()
    css = build_css({} if a.noart else art_urls(a.local))
    sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
    fn = 'aldran_js_%s.css' % sha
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
        url = '@JS_CSS@'
    import js_lore
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': js_lore.entries()},
           'assistantRegexReplace': regexes(url), 'injectStyles': '', 'voices': []}
    import safe_regex_py      # 平台的 safe-regex 检查，过不了的整条不用，这里拦住
    safe_regex_py.check_card(mod)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, '奥尔德兰模组_结算_%s%s.json' % (a.ver, '_本地测' if a.local else ''))
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('样式', fn, len(css.encode('utf-8')), '字节｜', url[:90])
    print('模组', out, os.path.getsize(out) // 1024, 'KB｜世界书', len(mod['prompt']['lorebook']), '条｜正则', len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
