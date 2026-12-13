# 生活技能的显示（12-01，生活技能DLC_方向稿.md 第十四节）。显示和样式进本体，内容（特性表、素材、菜谱……）进 DLC。
# 用户：“现在的物品栏，装备栏，点击上去后玩家可以看到类似elin那样的信息”。
#
# 记录（骨架 05_输出驱动_骨架.md 跟着添了说明，都可以不写；没装生活技能那一包的局模型不写，格子照旧）：
#   §物品、§装备 行末添两栏：｜特性 【爆汁】力量、【龙息之辛】魔力潜力、【腥】负　｜来历 派派做的、刚出锅、朱亚的圣火祝福过
#     （料理另认 ｜饭技能 甲、乙，骨架没写，模型照 DLC 的条目写了也画得出）
#   正文里开饭那一段末尾单起一行：§膳｜菜名｜品质档｜特性 甲、乙、丙｜饭技能 甲、乙｜管到 这一仗打完
#   家业添四种卡：祝福之田、发酵工房（酿酒所）、料理店、工房（estate_page.py 的 KIND_W），卡里一栏 ｜特性 【醇厚】七段、【甜度】四段 也画成特性条。
#
# 做法：
# - 小卡：§物品、§装备 展开出来的小卡，那一句（sz-tip-b）后头还带着 ｜特性 …｜来历 …，「小卡·特性来历」把它们挪出来各成一块
#   （<span class="sz-tp" data-p="特性">），一块里写成 §特性 甲、乙ⓝ特性，由现成的「拆行·顿号」拆成一行一条，再由「特性·条」「来历·条」画。
#   只认紧挨着小卡收尾（</span><label class="sz-tip-x">）的那一句，别的记录行里的竖线不碰。
#   装备那几条：「装备·外观」末一栏放宽成可以接这几栏；特效写「无」又接了这几栏的，另一条「装备·外观·无特效·带栏」（原来那一条一个字不改，没写新栏的格子跟原来一样）。
# - 特性一行：左边【味道词】，右边管哪一维，最右一排小方块亮几格。方块的格数和亮几格全在样式里：
#   味道词照方向稿第二节的表认（食材十二条一条七段、器物十三条一条五段），右边写了「几段」的照段数，右边写了器物那一维（耐火、坚……）的照五段；
#   认不出的不画方块。负特性（腥、苦、毒……，或者右边写「负」）暗红，右边写「稀有」的带一点光。
# - 开饭：§膳 一行在正文里展开成一张小卡（照检定面板那样插在正文里），左边一只盘子（先借 bagi 吃喝那几格），右边特性一列、饭技能、管到什么时候；
#   品质档七档（焦糊的、勉强能吃的、家常的、像样的、名店的、宫廷的、传说的）照字认，焦糊发黑、传说带光，都是样式。
# - 背包里的料理：品阶那一格写七档的叫法，格子照档换颜色和星数（焦糊整格发黑，传说照 Legend）；名字里带饭、锅、汤这些的先借 bagi 现成的几格当图标。
# 接法：make_rules_frame.py 三处插（RULES_MEAL 在检定面板后头、TIP_RULE 在「物品·简」后头、LINE_RULES 在「拆行·去空行」后头），
#   estate_page.py 添「业·特性」一条；make_css_frame.py 在 bag_icons 后头接 css()。
import os
import sys
from urllib.parse import quote

sys.dont_write_bytecode = True
R = '.rili-markdown-renderer:has(.sz-hud)'
RP = '.rili-markdown-renderer:has(.era-pre)'

LABELS = '特性|来历|饭技能'
# 装备那两条要接的尾巴：末一栏后头可以接 ｜特性 … ｜来历 …（[^\n]* 吃到行尾，这几栏的竖线由「小卡·特性来历」拆）
EXTRA_TAIL = r'(?:｜ ?(?:' + LABELS + r')[^\n]*|)'
EQUIP_NOFX = r'/§装备｜([^｜\n"]{1,12})｜([^｜\n"]{1,60})｜([^｜\n"]{0,40})｜([^｜\n]{0,200})｜([^｜\n]{1,300})｜(?:无|暂无|—|-)(｜ ?(?:' + LABELS + r')[^\n]*)$/gm'

# ---------------- 规则 ----------------
TIP_RULE = ('小卡·特性来历', r'/｜ ?(' + LABELS + r')[ ：:]{0,2}([^｜<\n]{0,400})(?=[^<\n]{0,900}<\/span><label class="sz-tip-x")/g',
            '</span><span class="sz-tp" data-p="$1">ⓔ\n§$1 $2ⓝ$1\n</span><span class="sz-tip-b">')

MEAL_HTML = ('<div class="sz-meal" data-g="$2" data-n="$1"><i class="ml-fx"></i><span class="ml-art"><i class="ml-st"></i><i class="sz-ic"></i></span>'
             '<span class="ml-b"><small class="ml-k">开饭</small><b class="ml-n">$1</b><span class="ml-g"><i class="ml-pip"></i><em>$2</em></span>'
             '<span class="ml-tr">ⓔ\n§特性 $3$4$7ⓝ特性\n</span><span class="ml-sk">ⓔ\n§饭技能 $5ⓝ饭技能\n</span>'
             '<span class="ml-to" data-v="$6"><small>管到</small>$6</span></span></div>ⓔ')   # 12-10 特性 $3（有名目）、$4（没名目、【 起头）、$7（写到下一行），饭技能 $5，管到 $6
# 12-10 群里一位玩家一直碰上开饭卡只有菜名和品质档、特性一条没有（模型自己在底下写了一句注，说特性都列全了）。
# 原来那一条要 名｜档｜特性…｜饭技能…｜管到… 一栏不差：特性两个字没写、栏的次序换了、多写一栏价钱或掌勺、品质档后头带注、
# 名字过四十个字，特性、饭技能、管到就整排不见，不报错。各种写法原来大半会丢（量法 node tools/dryrun/meal_probe.mjs <卡> <底子回复>）。
# 现在名和档以后，特性、饭技能、管到各用一个前瞻在整行里找，次序不论，别的栏不碍事（这一条正好 25 个量词，平台的上限，别再往里添）：
#   特性：名目写 特性、特性词条、词条、味道词、味道 的那一栏；没有名目的，头一栏 【 起头的；一条一栏写开的接着往后吃（后头的栏 【 起头就算）；
#   特性写到了下一行（行首写 特性、跟着 【）的也收进来。条与条之间写成逗号、分号、空格、竖线或者挨着的，由「拆行·顿号」在 【 前头拆开。
#   加粗、§膳：、挤在段落末尾的，由转换那一组「稳」那几条理顺（robust_rules.REC 添了 膳）。
TRAIT_LBL = '特性词条|特性|词条|味道词|味道'
TRAIT_END = r'(?=｜ ?[^【\s]|$)'
RULES_MEAL = [
    ('膳', r'/^§膳｜ ?([^｜\n"<>]{1,80})｜ ?([^｜\n"<>]{0,40})'
            r'(?=(?:[^\n]*?｜ ?(?:' + TRAIT_LBL + r')[ ：:]{0,2}([^\n"<>]{0,600}?)' + TRAIT_END + r'|[^\n]*?｜ ?(【[^\n"<>]{0,600}?)' + TRAIT_END + r'|))'
            r'(?=(?:[^\n]*?｜ ?饭技能[ ：:]{0,2}([^｜\n"<>]{0,200})|))'
            r'(?=(?:[^\n]*?｜ ?(?:管到|持续)[ ：:]{0,2}([^｜\n"<>]{0,80})|))'
            r'[^\n]*(?:\n[ 　]{0,2}(?:特性词条|特性|词条)[ ：:]{0,2}(【[^\n"<>]{0,600})|)$/gm',   # 下一行只收 特性 起头、跟着 【 的，正文里“味道……”起头的一段不吃
     MEAL_HTML),
]
LINE_RULES = [
    # 【味道词】哪一维；没写方括号的，头一段（到空格、间隔号、括号为止）算味道词
    ('特性·条', r'/^§特性 ?【?([^】\n"<>　 ·・（(｜]{0,14})】?[ ·・：:]{0,2}([^\n"<>]{0,160})$/gm',
     '<span class="sz-tr" data-w="$1" data-k="$2"><b>$1</b><small>$2</small><i></i></span>ⓔ'),
    ('来历·条', r'/^§(来历|饭技能) ?([^\n<>]{0,200})$/gm', '<span class="sz-or" data-p="$1">$2</span>ⓔ'),
]
ESTATE_RULE = ('业·特性', r'/^§业 ((?:母种|母曲|模子)?特性)[ ：:]+([^\n]{1,300})$/gm',
               '<li class="es-trs" data-k="$1"><small>$1</small><span class="es-tl">ⓔ\n§特性 $2ⓝ特性\n</span></li>ⓔ')


def rules():
    return [{"name": n, "regex": rx, "replaceString": rep, "enabled": True, "messageRole": "assistant", "applyMode": "front-end"}
            for n, rx, rep in RULES_MEAL + [TIP_RULE] + LINE_RULES + [ESTATE_RULE]]


# ---------------- 味道词的表（方向稿第二节，一段一个词） ----------------
FOOD = [   # 维，给经验的特性 七段，给潜力的特性 七段
    ('力量', '油脂', '干柴｜带油｜油润｜爆汁｜脂如熔金｜流火之脂｜巨人的筵油', '醇厚', '寡淡｜有味｜醇厚｜厚得化不开｜陈了一百年｜山脉的醇｜大地本身的味道'),
    ('敏捷', '鲜活', '放久了｜新鲜｜鲜跳｜活蹦｜刚离水｜还在动｜雷光一样鲜', '细腻', '粗粝｜细｜丝滑｜入口即化｜风过无痕｜羽毛落在舌上｜像没吃过一样轻'),
    ('魔力', '甜度', '发苦｜微甜｜蜜甜｜糖分炸弹｜甜到发光｜星屑糖霜｜吃一口能看见魔力流', '辛烈', '不辣｜微辛｜呛鼻｜辣到冒火｜舌尖打雷｜龙息之辛｜烧穿天灵盖'),
    ('精神', '清香', '发闷｜淡香｜清香｜沁心｜满室生香｜云上之香｜天顶的花开了', '清冽', '浑浊｜清｜冽｜寒泉｜雪线上的风｜星河之冽｜一口醒三天'),
    ('体魄', '分量', '一口｜一碟｜满满一盆｜小山一样｜巨人份｜泰坦份｜吃完能扛起一座城门', '筋道', '软塌塌｜有嚼劲｜筋道｜拉不断｜铁一样韧｜龙筋｜咬不动也咽得下'),
    ('感应', '光泽', '灰扑扑｜有光｜油亮｜七彩｜流光｜圣辉｜照得见祷词', '余韵', '没有｜留一点｜悠长｜绕梁三日｜回荡七夜｜不散｜一辈子记得这一口'),
]
GEAR = [   # 器物的特性，一到五段
    ('坚', '结实｜硬｜坚不可摧｜砸不出印子｜千年不朽'), ('锐', '快｜锋利｜吹毛断发｜切开影子｜斩断风'), ('韧', '不脆｜柔韧｜弯成环也不断｜龙筋一样｜随心所欲地弯'),
    ('轻', '不压手｜轻巧｜像拿着一根羽毛｜风托得住｜没有分量'), ('导魔', '通｜顺｜魔力自己流过去｜跟手指一样听话｜念头一动就到'),
    ('蓄魔', '留得住｜满溢｜一夜不散｜一季不散｜像一口井'), ('绝渊', '隔得开｜驱得走｜不沾｜净｜圣洁'), ('共鸣', '顺手｜默契｜认主｜人器合一｜器里有魂'),
    ('记忆', '留痕｜记事｜会讲故事｜会认仇｜会梦见'), ('生长', '不朽｜会自愈｜会长｜会开花｜会结果'), ('静', '闷｜轻声｜无声｜连心跳都盖住｜让周围也静下来'),
    ('香', '淡香｜木香｜满屋生香｜安神的香｜让人梦见故乡'), ('安眠', '好睡｜睡得沉｜一觉解乏｜梦里也在恢复｜睡一夜长一截功力'),
]
# 右边写这几维的是器物，方块五格（耐火这几样方向稿只写了“各五段”，没给词）
GEAR_DIMS = [d for d, _ in GEAR] + ['耐火', '耐寒', '耐雷', '耐蚀', '温', '凉']
NEG = ['腥', '苦', '涩', '臭', '焦', '柴', '霉', '馊', '毒', '麻', '致幻', '催吐', '渊染', '残响', '诅', '躁', '沉', '胀', '禁忌']
DUAN = [('一段', 1), ('二段', 2), ('两段', 2), ('三段', 3), ('四段', 4), ('五段', 5), ('六段', 6), ('七段', 7)]
# 七档（方向稿第六节第 3 小节）：认的字、颜色、几颗星
GRADES = [('焦糊', '#5b524b', 1), ('勉强', '#8a857b', 1), ('家常', '', 2), ('像样', '#7fc79a', 3), ('名店', '#6fa8ec', 4), ('宫廷', '#b98af0', 5), ('传说', '#f0b64e', 7)]


def g(n):
    """bagi.webp 的格号（清单.tsv 的 g 号）→ (列, 行)，跟 bag_icons.g 一样"""
    return ((n - 1) % 12, 6 + (n - 1) // 12)


# 名字里的字认图（先借 bagi 现成的吃喝几格占位，等第十四节第 4 小节那十六张图）。后写的盖先写的
ICON_NAME = [
    (g(104), ['肉', '排', '烤', '腌肉']), (g(105), ['饭', '烩', '炖', '汤', '粥', '锅', '羹', '面']), (g(108), ['糕', '甜', '点心', '糖', '派', '饼干']),
    ((0, 2), ['面包', '饼']), (g(106), ['酒']), (g(107), ['茶']), (g(103), ['旅粮', '干粮']),
]
# 类型写了食材的（还没下锅）：生肉、谷子、菜蔬另认，盖住上头照名字认的熟食
ICON_RAW = [((11, 2), ['果', '瓜']), ((6, 2), ['菜', '薯', '椒', '草', '叶', '花']), ((0, 2), ['米', '麦', '谷', '穗', '豆']), ((1, 2), ['肉', '心', '肝', '髓'])]   # 肉排在最后（雪花肉带个花字）


# 12-04 特性照 Elin 的写法（用户：“表上对应的属性或者效果那些，比如str什么的，表现出来就是str++++……它无坚不摧，它十分锋锐，它无法被摧毁，这种感觉的描述”）。
# 一条特性：左边一句“它……”，右边是它管的属性或者效果的代号，再跟几个加号（几段几个，负特性是减号）。
# 句子是 Gemini 写的（底稿/生活技能/特性句_1204/，收稿核过存成本目录 trait_lines.json）：food、gear 照味道词一段一句，gear_plain、func、neg 一样一句。
# 认不出的词照旧写出来，前头添“它带有”。模型的写法不用变（｜特性 【爆汁】力量、【吹毛断发】锐、【抗寒】三段、【腥】负）。
CODE = {'力量': 'STR', '敏捷': 'DEX', '魔力': 'MANA', '精神': 'MIND', '体魄': 'VGR', '感应': 'FTH'}
GEAR_CODE = {'坚': 'PV', '锐': 'ATK', '韧': '耐久', '轻': 'DV', '导魔': 'MAG', '蓄魔': 'MP', '绝渊': '抗渊', '共鸣': '共鸣', '记忆': '记忆', '生长': '生长', '静': '隐匿', '香': '安神', '安眠': '安眠',
             '耐火': '抗火', '耐寒': '抗寒', '耐雷': '抗雷', '耐蚀': '抗蚀', '温': '保暖', '凉': '消暑'}
FUNC = ('回血 回魔 回架势 止血 接骨 退烧 安眠 醒神 解乏 回潜力 抗寒 抗热 抗毒 抗雷 抗潮 抗渊 抗魅 抗恐 耐渴 耐饿 夜视 远视 灵鼻 听风 辨毒 识宝 '
        '轻身 稳脚 闭气 耐久行军 快手 好口才 好人缘 壮胆 敛气 香气 净 虔 供 养颜 长个子 催熟 延寿').split()
FUNC_CODE = {'回血': 'HP', '回魔': 'MP', '回架势': '架势'}     # 别的照名字写
CN_N = '一二三四五六七'
KEY_ALIAS = {'睡一夜长一截功力': '睡一夜长一岁的功力'}     # 规则层里是“一截”，方向稿和派给 Gemini 的键是“一岁的”，显示照规则层认
# 12-13 每条特性底下再添一行白话的解释（群里千叶琉璃：“很多词条都没解释”“我做了食物，然后食物词条看不懂了”）。
# 左边那一句是这样东西的样子（它一咬爆汁），右边 STR ++++ 是代号，都没说吃下去到底给什么。解释照规则层原话拼：
# 吃的特性照「吃下去给多少」（给经验的三段以下少量、四五段中量、六段大量、七段海量；给潜力的一成、两三成、五成、一倍），
# 功能特性照“一段管一顿饭的工夫，四段起管到这一仗打完，六段起管到下一回睡醒以后还剩一点”，器物照各维那半句。
# 拼法：段那一头的规则给 --x1（经验给多少）、--x2（潜力给多少）、--x3（功能管多久）、--xn（几段），管哪一样的规则给 --ex，行尾 ::after 画出来。
X1 = ['少量', '少量', '少量', '中量', '中量', '大量', '海量']
X2 = ['一成', '一成', '一成', '两三成', '两三成', '五成', '一倍']
X3 = ['管一顿饭的工夫', '管一顿饭的工夫', '管一顿饭的工夫', '管到这一仗打完', '管到这一仗打完', '睡醒以后还剩一点', '睡醒以后还剩一点']
GEAR_SAY = {'坚': '更耐用，PV 更高', '锐': '刃器的 ATK 更高', '韧': '不容易断、不容易裂', '轻': '省负重，DV 更高', '导魔': '当法器、施法更顺', '蓄魔': '存得住魔力',
            '绝渊': '挡渊染和残响', '共鸣': '跟主人、跟成套的东西呼应', '记忆': '记得打过什么、做过什么', '生长': '活的材料，自己会长', '静': '动静小',
            '香': '带香气', '安眠': '睡在上头恢复得好', '耐火': '不怕火', '耐寒': '不怕冻', '耐雷': '不怕雷', '耐蚀': '不怕锈蚀', '温': '冬天暖和', '凉': '夏天凉快'}
NEG_SAY = {'渊染': '吃多了会异化', '残响': '吃了会梦见它的过去', '诅': '被诅咒的东西做的', '躁': '吃了脾气差', '沉': '吃了犯困', '胀': '吃撑了',
           '禁忌': '信那位神的人吃了掉信仰', '焦': '别的味道盖不掉', '毒': '别的味道盖不掉，只能解或者去掉'}
EX_FOOD = lambda dim, pot: ('--ex:"吃一顿加%s潜力" var(--x2, "") var(--xn, "")' if pot else '--ex:"吃一顿涨%s经验" var(--x1, "") var(--xn, "")') % dim
EX_FUNC = '--ex:var(--x3, "没写几段") var(--xn, "")'
EX_GEAR = lambda d: '--ex:%s var(--xn, "")' % _q(GEAR_SAY[d])
EX_NEG = lambda x: '--ex:%s var(--xn, "")' % _q('负特性' + ('｜' + NEG_SAY[x] if x in NEG_SAY else ''))
TRAIT_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trait_lines.json')


def _q(t):
    return '"%s"' % t.replace('\\', '').replace('"', '')


def trait_lines():
    import json
    if os.path.exists(TRAIT_JSON):
        return json.load(open(TRAIT_JSON, encoding='utf-8'))
    return {}


def _tables():
    o = []
    w = o.append
    T = trait_lines()
    w('@R@ .sz-tr[data-k=""]{--ex:"只是风味，没写它管哪一项"}')
    w('@R@ .sz-tr[data-k*="负"]{--ex:"负特性" var(--xn, "")}')
    said = lambda grp, key, word: (T.get(grp) or {}).get(key) or '它' + word
    known = lambda sent, code: '--es:%s;--ea:"";--ek:0;--ec:%s' % (_q(sent), _q(code))
    food = {}
    for dim, f1, w1, f2, w2 in FOOD:
        for words in (w1, w2):
            for i, x in enumerate(words.split('｜')):
                food.setdefault(x, i + 1)
    lv = {}
    for x, n in food.items():
        lv.setdefault(n, []).append('[data-w="%s"]' % x)
    pm = lambda n: '--ep:"%s";--em:"%s";--x1:"｜%s";--x2:"｜%s";--x3:"%s";--xn:"（%s段）"' % ('+' * n, '−' * n, X1[n - 1], X2[n - 1], X3[n - 1], CN_N[n - 1])
    for n in sorted(lv):
        w('@R@ .sz-tr:is(%s){--tl:%d;--tb:block;%s}' % (','.join(lv[n]), n, pm(n)))
    # 器物的词：五段。跟食材的词、功能特性撞了的（淡香、净），只在右边写了那一维时算器物
    clash = set(food) | set(FUNC) | set(NEG)
    glv = {}
    for dim, words in GEAR:
        for i, x in enumerate(words.split('｜')):
            sel = '[data-w="%s"]' % x if x not in clash else '[data-w="%s"][data-k^="%s"]' % (x, dim)
            glv.setdefault(i + 1, []).append(sel)
    for n in sorted(glv):
        w('@R@ .sz-tr:is(%s){--tl:%d;--tn:5;--tb:block;%s}' % (','.join(glv[n]), n, pm(n)))
    w('@R@ .sz-sl .sz-tr,@R@ .sz-tr:is(%s){--tn:5}' % ','.join('[data-k^="%s"]' % d for d in GEAR_DIMS))
    # 右边写了几段的照段数（排在词表后头，写明了的算数）
    for t, n in DUAN:
        w('@R@ .sz-tr:is([data-k*="%s"],[data-w$="%s"]){--tl:%d;--tb:block;%s}' % (t, t, n, pm(n)))
        w('@R@ .sz-tr[data-k*="%s"]{--kk:0}' % t)
    # ---- 右边那一栏：写了哪一维的换成代号（原来的字收掉）
    for dim, code in CODE.items():
        w('@R@ .sz-tr[data-k^="%s"]{--ec:%s;--kk:0;--es:"它";--ea:"";%s}' % (dim, _q(code), EX_FOOD(dim, 0)))      # 表上没有的词写了哪一维的（【外酥里嫩】力量），也接成“它……”
        w('@R@ .sz-tr[data-k^="%s潜力"]{--ec:%s;--kk:0;%s}' % (dim, _q(code + '潜'), EX_FOOD(dim, 1)))
    for d, code in GEAR_CODE.items():
        w('@R@ .sz-tr[data-k^="%s"]{--ec:%s;--kk:0;%s}' % (d, _q(code), EX_GEAR(d)))
        w('@R@ .sz-tr[data-k^="%s"]{--es:"它";--ea:""}' % d)      # 右边写了器物那一维、词又不在表里的（【烧不穿】耐火），多半是一句形容，前头接“它”就成句
    w('@R@ .sz-tr[data-k^="负"]{--kk:0}')
    # ---- 左边那一句：先照味道词（一段一句），再照“特性名加几段”的写法（【醇厚】七段、【锐】三段，两样撞了名字的照后头这一种）
    late = []
    grp = []       # 12-13 解释那一行：一类一条（吃的十二类、器物一维一条、功能一条、负的一条加几样单说的），排在一词一句的后头
    for dim, f1, w1, f2, w2 in FOOD:
        for pot, (f, words, code) in enumerate(((f1, w1, CODE[dim]), (f2, w2, CODE[dim] + '潜'))):
            ex = EX_FOOD(dim, pot)
            w('@R@ .sz-tr[data-w="%s"]{--ec:%s;--es:"它带有【";--ea:"】"}' % (f, _q(code)))
            grp.append('@R@ .sz-tr:is(%s,[data-w="%s"],[data-w^="%s"][data-w$="段"]){%s}' % (','.join('[data-w="%s"]' % x for x in words.split('｜')), f, f, ex))     # 只写了特性名、没写几段的（【清冽】精神潜力）：名字是个名词，接不成句，照旧写 它带有【清冽】
            for i, x in enumerate(words.split('｜')):
                sent = said('food', x, x)
                w('@R@ .sz-tr[data-w="%s"]{%s}' % (x, known(sent, code)))
                late.append('@R@ .sz-tr:is([data-w="%s"][data-k*="%s段"],[data-w="%s%s段"]){%s}' % (f, CN_N[i], f, CN_N[i], known(sent, code)))
    for d, words in GEAR:
        code = GEAR_CODE[d]
        w('@R@ .sz-tr[data-w="%s"]{--ec:%s}' % (d, _q(code)))
        gsel = ['[data-w="%s"]' % d, '[data-w^="%s"][data-w$="段"]' % d]
        for i, x in enumerate(words.split('｜')):
            key = x if x not in food else d + '·' + x
            sent = said('gear', KEY_ALIAS.get(key, key), x)
            sel = '[data-w="%s"]' % x if x not in clash else '[data-w="%s"][data-k^="%s"]' % (x, d)
            w('@R@ .sz-tr%s{%s}' % (sel, known(sent, code)))
            gsel.append(sel)
            if d not in FUNC:       # 【安眠】三段 这种写法床和饭都会用，分不出是哪一样，照功能特性那一句（它带来安眠）；床的五句只认味道词
                late.append('@R@ .sz-tr:is([data-w="%s"][data-k*="%s段"],[data-w="%s%s段"]){%s}' % (d, CN_N[i], d, CN_N[i], known(sent, code)))
        grp.append('@R@ .sz-tr:is(%s){%s}' % (','.join(gsel), EX_GEAR(d)))
    for d in ('耐火', '耐寒', '耐雷', '耐蚀', '温', '凉'):
        w('@R@ .sz-tr:is([data-w="%s"],[data-w^="%s"][data-w$="段"]){%s}' % (d, d, known(said('gear_plain', d, d), GEAR_CODE[d])))
        grp.append('@R@ .sz-tr:is([data-w="%s"],[data-w^="%s"][data-w$="段"]){%s}' % (d, d, EX_GEAR(d)))
    for x in FUNC:
        w('@R@ .sz-tr:is([data-w="%s"],[data-w^="%s"][data-w$="段"]){%s}' % (x, x, known(said('func', x, x), FUNC_CODE.get(x, x))))
    for x in NEG:
        w('@R@ .sz-tr:is([data-w="%s"],[data-w^="%s"][data-w$="段"]){%s}' % (x, x, known(said('neg', x, x), x)))
    two = lambda xs: ','.join('[data-w="%s"],[data-w^="%s"][data-w$="段"]' % (x, x) for x in xs)
    grp.append('@R@ .sz-tr:is(%s){%s}' % (two(FUNC), EX_FUNC))
    grp.append('@R@ .sz-tr:is(%s){--ex:"负特性" var(--xn, "")}' % two(NEG))
    for x in NEG_SAY:
        grp.append('@R@ .sz-tr:is(%s){%s}' % (two([x]), EX_NEG(x)))
    o += late
    o += grp
    w('@R@ .sz-tr:is(%s,[data-k*="负"]){--tc:#c8544a;--tw:#ee8a7c}' % ','.join('[data-w="%s"]' % x for x in NEG))
    w('@R@ .sz-tr:is(%s,[data-k*="负"])>i::after{content:var(--em, "−")}' % ','.join('[data-w="%s"]' % x for x in NEG))
    w('@R@ .sz-tr[data-k*="稀有"]{--kk:1;--ec:""}')     # 稀有的那一栏照原样写出来（带一颗星）
    return '\n'.join(o)


def _grades():
    o = []
    for i, (k, col, stars) in enumerate(GRADES):
        o.append('@R@ .sz-meal[data-g*="%s"]{--mg:%d%s}' % (k, i + 1, ';--mc:%s' % col if col else ''))
        qcol = '--q:%s;' % col if col else ''
        if k != '传说':   # 背包格子里「传说」本来就照 Legend（bag_icons、modules_css 的 QUAL），不另改
            o.append('@R@ .sz-it[data-q*="%s"]{%s--qp:%d}' % (k, qcol, stars))
    o.append('@R@ .sz-meal[data-g*="糊"]{--mg:1;--mc:#5b524b}')
    return '\n'.join(o)


def _icons():
    o = []
    # 只认类型写了料理、器具的格子（和开饭卡），原来的格子照 bag_icons 认的图不动
    # 12-01 生活图标（life.webp，bag_icons 的 LIFE）出来以后，这几条退成兜底：包一层 :where 不占特异度，名字认得出生活图标的照生活图标
    o.append(':where(@R@ .sz-it[data-t*="料理"]){--ix:%d;--iy:%d;--isp:initial;--iny:17}' % g(105))
    o.append(':where(@R@ .sz-it[data-t*="器具"]:is([data-n*="锅"],[data-n*="釜"])){--ix:%d;--iy:%d;--isp:initial;--iny:17}' % g(105))
    for (x, y), words in ICON_NAME:
        o.append(':where(@R@ :is(.sz-it[data-t*="料理"],.sz-meal):is(%s)){--ix:%d;--iy:%d;--isp:initial;--iny:17}' % (','.join('[data-n*="%s"]' % k for k in words), x, y))
    for (x, y), words in ICON_RAW:
        o.append(':where(@R@ .sz-it[data-t*="食材"]:is(%s)){--ix:%d;--iy:%d;--isp:initial;--iny:17}' % (','.join('[data-n*="%s"]' % k for k in words), x, y))
    return '\n'.join(o)


def _svg(body, vb='0 0 24 24'):
    s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" fill="none" stroke="black" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % (vb, body)
    return 'url("data:image/svg+xml,%s")' % quote(s, safe="/:=' ")


SPARK = _svg('<path d="M12 3l1.800 6.200L20 12l-6.200 1.800L12 21l-1.800-7.200L4 12l6.200-2.800z" fill="black"/>')
LEAF = _svg('<path d="M12 21v-8M12 13c0-5-3.500-8-8-8 0 5 3.500 8 8 8zM12 15c0-4 3-6.500 8-6.500 0 4-3 6.500-8 6.500z"/>')
JAR = _svg('<path d="M8 3h8M9 3v3c-3 1-4 3.500-4 6.500V19a2 2 0 002 2h10a2 2 0 002-2v-6.500c0-3-1-5.500-4-6.500V3M5 12h14"/>')
MOLD = _svg('<path d="M4 7h16v12H4zM8 7V4h8v3M8 12h8M8 15.500h5"/>')

CSS = r'''
/* ==== 生活技能的显示（life_fx.py，12-01）：小卡的来历和特性、开饭的结算卡、背包里料理的七档 ==== */
/* ---------- 小卡：一句以后，来历一句一行，特性一行一条 ---------- */
@R@ .sz-tip-in:has(>.sz-tp){display:flex;flex-direction:column}
@R@ .sz-tip-in:has(>.sz-tp)>*{flex-shrink:0}
@R@ .sz-tip-in:has(>.sz-tp)>.sz-tip-b{order:1;padding-bottom:9px}
@R@ .sz-tip-in:has(>.sz-tp)>.sz-tip-b:empty{display:none}
@R@ .sz-tp{order:2;display:block;margin:0 15px;padding:9px 0 13px;border-top:1px solid rgb(255 255 255 / .09)}
@R@ .sz-tp[data-p="来历"]{order:3}     /* 12-04 特性挪到来历前头：特性是这样东西管什么用，来历长了会把它挤到要往下滚才看得见 */
@R@ .sz-tp[data-p="饭技能"]{order:4}
@R@ .sz-tip-in:has(>.sz-tp)>.sz-tip-x{order:9}
@R@ .sz-tp[data-p="来历"] .sz-or{position:relative;display:block;padding-left:13px;font-size:12.5px;line-height:1.75;color:#d8cdb2}
@R@ .sz-tp[data-p="来历"] .sz-or::before{content:"";position:absolute;left:2px;top:.72em;width:5px;height:5px;transform:rotate(45deg);background:color-mix(in srgb, var(--q, #c9b27a) 70%, #fff3d6)}
@R@ .sz-tp[data-p="饭技能"]::before,@R@ .sz-tp[data-p="特性"]::before{content:attr(data-p);display:block;margin-bottom:4px;font-size:10.5px;letter-spacing:.2em;color:color-mix(in srgb, var(--q, #c9b27a) 60%, #cfc3a6)}
@R@ .sz-tp[data-p="饭技能"] .sz-or{display:inline-flex;align-items:center;gap:5px;margin:3px 6px 0 0;padding:2px 10px 2px 8px;border-radius:999px;font-size:12px;line-height:1.6;color:#fff1cf;background:rgb(240 182 78 / .14);box-shadow:inset 0 0 0 1px rgb(240 182 78 / .42)}
@R@ .sz-tp[data-p="饭技能"] .sz-or::before{content:"";width:10px;height:10px;background:#f0c76a;-webkit-mask:@SPARK@ center/contain no-repeat;mask:@SPARK@ center/contain no-repeat}
@R@ .sz-or:empty{display:none!important}
/* 一条特性（12-04 照 Elin 的写法）：一句“它……”，右边是它管的属性或者效果，再跟几个加号（负的是减号）。认不出的词写成 它带有【词】 */
@R@ .sz-tr{--tc:#e9bd5c;--tw:#f6d68a;display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:baseline;column-gap:6px;padding:2px 0;font-size:13px;line-height:1.55}
@R@ .sz-tr[data-w=""][data-k=""]{display:none}
@R@ .sz-tr>b{font-weight:700!important;color:var(--tw)!important;font-size:calc(13px * var(--ek, 1))}
@R@ .sz-tr>b:not(:empty)::before{content:var(--es, "它带有【");font-size:13px}
@R@ .sz-tr>b:not(:empty)::after{content:var(--ea, "】");font-size:13px}
@R@ .sz-tr>small{font-size:calc(12px * var(--kk, 1));color:#c4baa3;white-space:nowrap;text-align:right}
@R@ .sz-tr>small::before{content:var(--ec, "");font-size:11.5px;letter-spacing:.05em;color:#d9cfb6}
@R@ .sz-tr>i{font-style:normal;font-size:13px;font-weight:700;line-height:1;letter-spacing:.03em;color:var(--tc);white-space:nowrap}
@R@ .sz-tr>i::after{content:var(--ep, "")}
/* 12-13 每条底下一行白话的解释（--ex 由下面那张表给；没有的是空的，不占地方） */
@R@ .sz-tr::after{content:var(--ex, "");grid-column:1 / -1;margin-top:-1px;font-size:11.5px;line-height:1.5;letter-spacing:.02em;color:#a9a08a;overflow-wrap:anywhere}
@R@ .sz-tr[data-k*="稀有"]::after{content:""}
@R@ .sz-tr[data-k*="稀有"]>b{color:#fff3cf!important;text-shadow:0 0 6px rgb(255 214 120 / .9), 0 0 14px rgb(240 170 60 / .55)}
@R@ .sz-tr[data-k*="稀有"]>small{color:#f6d68a}
@R@ .sz-tr[data-k*="稀有"]>small::before{content:"";display:inline-block;width:10px;height:10px;margin-right:4px;vertical-align:-1px;background:#f6d68a;-webkit-mask:@SPARK@ center/contain no-repeat;mask:@SPARK@ center/contain no-repeat;animation:ml-tw 2.4s ease-in-out infinite}
@keyframes ml-tw{0%,100%{opacity:.45;transform:scale(.8)}50%{opacity:1;transform:scale(1.15)}}
@TABLES@

/* ---------- 开饭的结算卡：插在正文里，左边一只盘子，右边特性一列 ---------- */
@R@ .sz-meal{--mg:3;--mc:var(--fm-acc2, #f0d48c);position:relative;isolation:isolate;display:grid;grid-template-columns:132px minmax(0,1fr);column-gap:20px;align-items:center;
  max-width:600px;margin:24px auto;padding:18px 22px 16px 18px;border-radius:12px;font-size:13px;line-height:1.5;text-indent:0;text-align:left;color:var(--fm-ink);
  background:radial-gradient(70% 90% at 0% 50%, color-mix(in srgb, var(--mc) 16%, transparent), transparent 70%), linear-gradient(180deg, rgb(255 255 255 / .045), transparent 38%, rgb(0 0 0 / .16)), var(--fm-matc, #191842);
  box-shadow:inset 0 0 0 1px color-mix(in srgb, var(--mc) 72%, transparent), inset 0 0 0 5px rgb(0 0 0 / .16), inset 0 0 0 6px color-mix(in srgb, var(--mc) 28%, transparent), 0 12px 30px rgb(0 0 0 / .42);
  animation:ml-in .5s cubic-bezier(.2,.9,.3,1) both}
@keyframes ml-in{from{opacity:0;transform:translateY(10px) scale(.98)}to{opacity:1;transform:none}}
@R@ .sz-meal :is(i,em){font-style:normal}
:where(@R@ .sz-meal){--ix:8;--iy:14;--isp:initial;--iny:17}
@R@ .ml-fx{position:absolute;inset:0;z-index:-1;border-radius:12px;overflow:hidden;pointer-events:none}
@R@ .ml-art{position:relative;display:block;width:132px;height:132px;border-radius:50%;
  background:radial-gradient(circle at 50% 42%, rgb(255 255 255 / .16), rgb(255 255 255 / .04) 58%, transparent 60%), radial-gradient(circle at 50% 50%, color-mix(in srgb, var(--mc) 34%, transparent) 0 62%, transparent 64%);
  box-shadow:inset 0 0 0 2px color-mix(in srgb, var(--mc) 55%, transparent), inset 0 -6px 14px rgb(0 0 0 / .3), 0 8px 18px rgb(0 0 0 / .35)}
@R@ .ml-art>.sz-ic{position:absolute;inset:16px;filter:drop-shadow(0 6px 8px rgb(0 0 0 / .5));animation:ml-bob 4.8s ease-in-out infinite}
@keyframes ml-bob{0%,100%{transform:translateY(2px)}50%{transform:translateY(-3px)}}
/* 刚出锅的热气：三缕 */
@R@ .ml-st{position:absolute;left:30%;right:30%;top:-14px;height:46px;z-index:2;pointer-events:none;opacity:.7;
  background:radial-gradient(closest-side, rgb(255 255 255 / .55), transparent) 10% 100%/9px 26px no-repeat, radial-gradient(closest-side, rgb(255 255 255 / .5), transparent) 50% 100%/10px 32px no-repeat, radial-gradient(closest-side, rgb(255 255 255 / .45), transparent) 90% 100%/9px 24px no-repeat;
  filter:blur(2px);animation:ml-steam 3.2s ease-out infinite}
@keyframes ml-steam{0%{transform:translateY(10px) scaleY(.7);opacity:0}30%{opacity:.75}100%{transform:translateY(-14px) scaleY(1.2);opacity:0}}
@R@ .ml-b{display:block;min-width:0}
@R@ .ml-k{display:block;font-size:10.5px!important;letter-spacing:.32em;color:var(--mc);opacity:.9}
@R@ .ml-n{display:block;margin:2px 0 6px;font-family:var(--fm-serif);font-size:20px!important;font-weight:700!important;line-height:1.35;letter-spacing:.06em;color:var(--fm-head)!important;overflow-wrap:anywhere}
@R@ .ml-g{display:flex;align-items:center;gap:10px}
@R@ .ml-g>em{padding:1px 11px;border-radius:999px;font-family:var(--fm-serif);font-size:12.5px;font-weight:700;letter-spacing:.14em;color:var(--fm-head);background:color-mix(in srgb, var(--mc) 22%, transparent);box-shadow:inset 0 0 0 1px color-mix(in srgb, var(--mc) 60%, transparent)}
@R@ .ml-g>em:empty{display:none}
@R@ .ml-pip{display:block;width:82px;height:10px;background:linear-gradient(90deg, var(--mc) 0 calc(var(--mg) * 12px), rgb(255 255 255 / .16) 0);
  -webkit-mask:repeating-linear-gradient(90deg, #000 0 9px, transparent 9px 12px);mask:repeating-linear-gradient(90deg, #000 0 9px, transparent 9px 12px)}
@R@ .ml-tr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:18px;margin-top:11px;padding-top:9px;border-top:1px solid color-mix(in srgb, var(--mc) 30%, transparent)}
@R@ .ml-tr:not(:has(.sz-tr:not([data-w=""]))){display:none}
@R@ .ml-tr .sz-tr{color:var(--fm-ink)}
@R@ .ml-sk{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px}
@R@ .ml-sk:not(:has(.sz-or:not(:empty))){display:none}
@R@ .ml-sk .sz-or{display:inline-flex;align-items:center;gap:5px;padding:2px 11px 2px 8px;border-radius:999px;font-size:12px;line-height:1.6;color:var(--fm-head);background:color-mix(in srgb, var(--mc) 16%, transparent);box-shadow:inset 0 0 0 1px color-mix(in srgb, var(--mc) 50%, transparent)}
@R@ .ml-sk .sz-or::before{content:"";width:10px;height:10px;background:var(--mc);-webkit-mask:@SPARK@ center/contain no-repeat;mask:@SPARK@ center/contain no-repeat}
@R@ .ml-to{display:block;margin-top:9px;font-size:12px;color:var(--fm-ink2)}
@R@ .ml-to[data-v=""]{display:none}
@R@ .ml-to>small{margin-right:8px;font-size:10.5px;letter-spacing:.2em;color:var(--mc)}
/* 七档 */
@GRADES@
@R@ .sz-meal[data-g*="焦糊"],@R@ .sz-meal[data-g*="糊"]{background:radial-gradient(70% 90% at 0% 50%, rgb(0 0 0 / .35), transparent 70%), linear-gradient(180deg, rgb(255 255 255 / .03), rgb(0 0 0 / .3)), var(--fm-matc, #191842)}
@R@ .sz-meal:is([data-g*="焦糊"],[data-g*="糊"]) .ml-art>.sz-ic{filter:brightness(.26) sepia(.5) contrast(1.25) drop-shadow(0 6px 8px rgb(0 0 0 / .5))}
@R@ .sz-meal:is([data-g*="焦糊"],[data-g*="糊"]) .ml-st{background:radial-gradient(closest-side, rgb(70 64 60 / .8), transparent) 30% 100%/14px 30px no-repeat, radial-gradient(closest-side, rgb(60 56 52 / .7), transparent) 70% 100%/16px 36px no-repeat}
@R@ .sz-meal:is([data-g*="焦糊"],[data-g*="糊"]) .ml-n{color:color-mix(in srgb, var(--fm-head) 62%, #6b625a)!important}
@R@ .sz-meal[data-g*="勉强"] .ml-art>.sz-ic{filter:saturate(.45) brightness(.82) drop-shadow(0 6px 8px rgb(0 0 0 / .5))}
@R@ .sz-meal[data-g*="宫廷"] .ml-art{box-shadow:inset 0 0 0 2px color-mix(in srgb, var(--mc) 70%, transparent), 0 0 0 4px color-mix(in srgb, var(--mc) 18%, transparent), inset 0 -6px 14px rgb(0 0 0 / .3), 0 8px 22px color-mix(in srgb, var(--mc) 30%, rgb(0 0 0 / .35))}
/* 传说：盘子外头一圈慢慢转的光，整张卡隔一会儿扫过一道亮 */
@R@ .sz-meal[data-g*="传说"] .ml-art::before{content:"";position:absolute;inset:-9px;z-index:-1;border-radius:50%;background:conic-gradient(from 0deg, #ffe3a0, #f0b64e, #ff9a6a, #ffe3a0, #f6d680, #f0b64e, #ffe3a0);filter:blur(7px);opacity:.85;animation:ml-halo 7s linear infinite}
@keyframes ml-halo{to{transform:rotate(360deg)}}
@R@ .sz-meal[data-g*="传说"] .ml-fx::after{content:"";position:absolute;top:-20%;bottom:-20%;left:0;width:30%;background:linear-gradient(100deg, transparent, rgb(255 236 190 / .22) 50%, transparent);transform:translateX(-140%) skewX(-18deg);animation:ml-sheen 5.6s ease-in-out infinite}
@keyframes ml-sheen{0%,55%{transform:translateX(-140%) skewX(-18deg)}100%{transform:translateX(420%) skewX(-18deg)}}
@R@ .sz-meal[data-g*="传说"] .ml-n{text-shadow:0 0 14px rgb(240 182 78 / .55)}
/* 背包里料理的七档：焦糊整格发黑 */
@R@ .sz-it[data-q*="焦糊"] .sz-pad .sz-ic,@R@ .sz-it[data-q*="焦糊"] .sz-tip-h>.sz-ic{filter:brightness(.26) sepia(.5) contrast(1.25) drop-shadow(0 3px 3px rgb(0 0 0 / .42))}
@R@ .sz-it[data-q*="勉强"] .sz-pad .sz-ic{filter:saturate(.45) brightness(.82) drop-shadow(0 3px 3px rgb(0 0 0 / .42))}
@ICONS@

/* ---------- 家业：祝福之田、发酵工房（酿酒所）、料理店、工房（卡的样子照产业那一张；母种、母曲一格压一枚记号，育了几代、陈了几年一个大数） ---------- */
@R@ .sz-es:is([data-k="祝福之田"],[data-k="发酵工房"],[data-k="酿酒所"],[data-k="料理店"],[data-k="工房"]){grid-column:auto}
@R@ .sz-es:is([data-k="祝福之田"],[data-k="发酵工房"],[data-k="酿酒所"],[data-k="料理店"],[data-k="工房"]) .es-h{grid-template-columns:auto minmax(0,1fr);grid-template-rows:auto auto auto}
@R@ .sz-es:is([data-k="祝福之田"],[data-k="发酵工房"],[data-k="酿酒所"],[data-k="料理店"],[data-k="工房"]) .es-s{grid-column:2;grid-row:3;justify-self:start;margin-top:6px;max-width:100%}
@R@ .sz-es:is([data-k="祝福之田"],[data-k="发酵工房"],[data-k="酿酒所"],[data-k="料理店"],[data-k="工房"]) .es-ic{align-self:start}
@R@ .sz-es[data-k="祝福之田"]{--ec:color-mix(in srgb, var(--fm-acc) 35%, #8fd47a)}
@R@ .sz-es:is([data-k="发酵工房"],[data-k="酿酒所"]){--ec:color-mix(in srgb, var(--fm-acc) 40%, #d8915a)}
@R@ .sz-es[data-k="料理店"]{--ec:color-mix(in srgb, var(--fm-acc) 40%, #ec8468)}
@R@ .sz-es[data-k="工房"]{--ec:color-mix(in srgb, var(--fm-acc) 45%, #c9a46e)}
@R@ @KS@ .es-r:is([data-k^="母种"],[data-k^="母曲"],[data-k^="模子"],[data-k^="招牌"]){grid-column:1 / -1;padding:9px 12px 10px 46px;border-radius:9px;
  background:linear-gradient(100deg, color-mix(in srgb, var(--ec) 18%, transparent), transparent 85%);box-shadow:inset 0 0 0 1px color-mix(in srgb, var(--ec) 40%, transparent)}
@R@ @KS@ .es-r:is([data-k^="母种"],[data-k^="母曲"],[data-k^="模子"],[data-k^="招牌"])::before{content:"";position:absolute;left:12px;top:50%;width:24px;height:24px;margin-top:-12px;background:var(--fm-acc2);-webkit-mask:var(--g) center/contain no-repeat;mask:var(--g) center/contain no-repeat}
@R@ @KS@ .es-r[data-k^="母种"]{--g:@LEAF@}
@R@ @KS@ .es-r[data-k^="母曲"]{--g:@JAR@}
@R@ @KS@ .es-r:is([data-k^="模子"],[data-k^="招牌"]){--g:@MOLD@}
@R@ @KS@ .es-r:is([data-k^="母种"],[data-k^="母曲"],[data-k^="模子"],[data-k^="招牌"])>span{font-family:var(--fm-serif);font-size:15px;font-weight:700;letter-spacing:.06em;color:var(--fm-head)}
@R@ @KS@ .es-r:is([data-k^="育"],[data-k^="陈了"],[data-k^="陈年"],[data-k^="养了"],[data-k="代"],[data-k="代数"])>span{font-family:var(--fm-serif);font-size:19px;font-weight:700;line-height:1.35;color:var(--fm-head)}
@R@ @KS@ .es-r:is([data-k^="看田"],[data-k^="看坊"],[data-k^="看窖"],[data-k^="看馆"],[data-k^="厨子"],[data-k^="掌勺"],[data-k^="匠人"]){padding-left:25px;--g:@PEOPLE@}
@R@ @KS@ .es-r:is([data-k^="看田"],[data-k^="看坊"],[data-k^="看窖"],[data-k^="看馆"],[data-k^="厨子"],[data-k^="掌勺"],[data-k^="匠人"])::before{content:"";position:absolute;left:0;top:3px;width:17px;height:17px;background:var(--fm-acc);-webkit-mask:var(--g) center/contain no-repeat;mask:var(--g) center/contain no-repeat}
@R@ .sz-es:is([data-k="祝福之田"],[data-k="发酵工房"],[data-k="酿酒所"],[data-k="料理店"],[data-k="工房"])>ul.es-b{grid-template-columns:minmax(0,1fr)}
@R@ .es-trs{grid-column:1 / -1}
@R@ .es-trs>small{display:block;margin-bottom:1px;font-size:10.5px!important;letter-spacing:.16em;color:var(--fm-acc);opacity:.92}
@R@ .es-tl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:16px;margin-top:3px}
@R@ .sz-es:is([data-k="祝福之田"],[data-k="发酵工房"],[data-k="酿酒所"],[data-k="料理店"],[data-k="工房"]) .es-tl{grid-template-columns:minmax(0,1fr)}
@R@ .es-tl .sz-tr{color:var(--fm-ink)}
@RP@ .es-tl .sz-tr:not([data-k*="负"]){--tw:#7a4f12;--tc:#b8862c}
@R@ .es-tl .sz-tr>small{color:var(--fm-ink2)}
@RP@ .sz-meal .ml-n{color:var(--fm-head)!important}
@media (max-width:639px){
  @R@ .sz-meal{grid-template-columns:84px minmax(0,1fr);column-gap:13px;margin:18px auto;padding:14px 14px 13px 12px}
  @R@ .ml-art{width:84px;height:84px;align-self:start;margin-top:6px}
  @R@ .ml-art>.sz-ic{inset:10px}
  @R@ .ml-n{font-size:17px!important}
  @R@ .ml-pip{width:68px;background:linear-gradient(90deg, var(--mc) 0 calc(var(--mg) * 10px), rgb(255 255 255 / .16) 0);-webkit-mask:repeating-linear-gradient(90deg, #000 0 7px, transparent 7px 10px);mask:repeating-linear-gradient(90deg, #000 0 7px, transparent 7px 10px)}
  @R@ .ml-tr{grid-template-columns:minmax(0,1fr);margin-left:-97px}
  @R@ .ml-sk,@R@ .ml-to{margin-left:-97px}
  @R@ .es-tl{grid-template-columns:minmax(0,1fr)}
}
@media (prefers-reduced-motion:reduce){@R@ :is(.sz-meal,.ml-art>.sz-ic,.ml-st,.ml-art::before,.ml-fx::after){animation:none!important}}
'''

KS = '.sz-es:is([data-k="祝福之田"],[data-k="发酵工房"],[data-k="酿酒所"],[data-k="料理店"],[data-k="工房"])'   # 家业这几样只认生活技能那四种卡，别的卡里同名的栏照旧
PEOPLE = _svg('<circle cx="8.500" cy="8" r="3"/><path d="M2.500 20c.3-4 2.700-6.500 6-6.500s5.700 2.500 6 6.500"/><circle cx="17" cy="9" r="2.400"/><path d="M16 14c3 0 5 2 5.500 5.500"/>')


def css():
    out = CSS
    for a, b in [('@TABLES@', _tables()), ('@GRADES@', _grades()), ('@ICONS@', _icons()), ('@SPARK@', SPARK), ('@LEAF@', LEAF), ('@JAR@', JAR), ('@MOLD@', MOLD),
                 ('@PEOPLE@', PEOPLE), ('@KS@', KS), ('@RP@', RP), ('@R@', R)]:
        out = out.replace(a, b)
    assert '@' not in out.replace('@media', '').replace('@keyframes', ''), [x for x in out.split('@')[1:] if not x.startswith(('media', 'keyframes'))][:3]
    return out.strip() + '\n'


if __name__ == '__main__':
    import json
    rs = rules()
    for r in rs:
        rx = r['regex']
        print(r['name'], '量词', len(__import__('re').findall(r'(?<!\\)(?:[*+?](?!\?)|\{\d+(?:,\d*)?\})', rx)))
    c = css()
    print(len(rs), '条规则', len(c), '字样式')
