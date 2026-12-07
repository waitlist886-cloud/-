#!/usr/bin/env python3
# 风月版按纪元拆四张（用户 11-25：“风月直接按纪元拆卡，到时候我先把现有的卡替换为迷宫纪，然后发一个月银纪……”），这里出每一张的“外壳”：
# 提示词的风月切法、显示正则（状态栏）、样式（上图床）、简介页（薄壳）、快捷指令。纪元内容的世界书不在这里，另一支打包脚本读这一张、把转好的世界书并进去。
#
#   python -I -X utf8 底稿/风月版/fy_shell.py <纪> [日里全本.json] [--no-push] [--no-check]
#     <纪>：迷宫纪前传（前传）｜迷宫纪此刻（此刻）｜月银纪｜纷争纪｜山铜纪｜全部｜总表（11-25 夜迷宫纪拆成前传、此刻两张，一共五张）
#     日里全本：默认 out/发布卡_四纪大框/奥尔德兰_四纪大框_原介绍页_全本.json（这一纪的常驻、前置词、快捷指令从它取；显示正则拿它核一遍跟源稿同不同步）
#     --no-push：样式不推图床（卡里的地址写 NOPUSH，只看字数用）；--no-check：不跑规则回归
#   出：out/发布卡_风月_四纪/<纪>/外壳_<纪>.json      一张风月格式的卡，world_bk 里只有提示词切出来的常驻那几条
#       out/发布卡_风月_四纪/<纪>/外壳_<纪>.接口.json   给并世界书的那一支脚本看的：哪几条是常驻、日里全本里哪几条别再并进来、样式地址、各项的数
#       out/发布卡_风月_四纪/<纪>/样式_<纪>.css         推上图床的那一份（加好前缀的），留一份对照
#
# 12-07 单卡（五纪都认的一张，键 all；用户：“我觉得索性做一个单卡包含全部的吧”）：
#   python -I -X utf8 底稿/风月版/fy_shell.py 单卡 [日里全本.json] [--no-push] [--no-check] [--no-dice] [--no-mods] [--por-in-card] [--gate-has] [--vol-prefix=safe|id|none] [--dir=名]
#   出：out/发布卡_风月_单卡/外壳/外壳_单卡.json、外壳_单卡.接口.json、样式_单卡_<n>.css（卡的样式切成几份，各一行 @import）、
#       卷样式_<moon|strife|bronze|pre>.css（那一纪的立绘表加地图页样式，原文，给那一纪的卷 Mod 内嵌）、卷样式_跨纪的人.css（给「跨纪的人」那个小 Mod）。
#   「全部」不带单卡；那五张的目录这一条命令一个字不碰。做法见 外壳_说明.md 第十三节。
#
# 各部分在同目录：fy_shell_prompt.py（提示词）、fy_shell_rules.py（显示正则）、fy_shell_css.py（样式和推图床）、fy_shell_descr.py（简介页）、
# fy_shell_check.mjs（规则回归）。做法和验过什么见 外壳_说明.md。日里那一套脚本和源稿这里只读不改。
import copy
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import fy_shell_rules as FR       # noqa: E402
import fy_shell_prompt as FP      # noqa: E402
import fy_shell_css as FC         # noqa: E402
import fy_shell_descr as FD       # noqa: E402

BIG = os.path.join(ROOT, '底稿', '状态栏', '大框')
RILI = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_原介绍页_全本.json')
TEMPLATE = os.path.join(ROOT, 'out', '发布卡_风月_迷宫纪大框', '奥尔德兰_风月底卡_迷宫纪大框.json')    # 平台的各个字段照这一张（11-04 起导进风月的都是这一套字段名）
OUT = os.path.join(ROOT, 'out', '发布卡_风月_四纪')
# 风月保存时扫屏蔽词，命中就自动下架（11-04 客服回的）。整份文件一个字符一个字符查
BAN_RE = re.compile('rili|扣扣|日历|风月|fengyue', re.I)

# 快捷指令（风月上限十个）：日里那张卡输入框菜单里的，这一张用得上的
CMDS = {
    'maze': ['超程铭刻', '防抢话', '格式刷新', '旧档转换', '开局·迷宫纪前传', '难度', '节奏', '调子', '主角立绘'],     # 拆以前的那一张
    'pre': ['超程铭刻', '防抢话', '格式刷新', '开局·迷宫纪前传', '难度', '节奏', '调子', '主角立绘'],
    'now': ['超程铭刻', '防抢话', '格式刷新', '旧档转换', '难度', '节奏', '调子', '主角立绘'],      # 1001 年要凭证，没有一键开局
    'moon': ['超程铭刻', '防抢话', '格式刷新', '开局·月银纪', '难度', '节奏', '调子', '主角立绘'],
    'strife': ['超程铭刻', '防抢话', '格式刷新', '开局·纷争纪', '难度', '节奏', '调子', '主角立绘'],
    'bronze': ['超程铭刻', '防抢话', '格式刷新', '开局·山铜纪', '难度', '节奏', '调子', '主角立绘'],
    # 12-07 单卡：五纪都在门面的牌桌上开局，不放一键开局；多出来的两格给核心归纳、核心结算
    'all': ['超程铭刻', '防抢话', '格式刷新', '旧档转换', '难度', '节奏', '调子', '主角立绘', '核心归纳', '核心结算'],
}
# ---- 12-07 单卡（用户：“我觉得索性做一个单卡包含全部的吧”）：一张卡五纪都认，装不下的内容做成各纪的“卷”Mod。这里只出外壳，放 out/发布卡_风月_单卡/外壳/ ----
OUT_UNI = os.path.join(ROOT, 'out', '发布卡_风月_单卡')
UNI_DIR = '外壳'
UNI_PART = 800 * 1024       # 卡的样式拆成几份 @import，一份的字节数（图床这条线路上传慢，单个文件小一点）
# 卡名和简介是草稿，用户定。卡名照日里那一张“自初火至门扉｜奥尔德兰年代记”的意思；线上那一张叫（重制版）…，这一张原地顶替它
NAME_UNI = '（重制版）【日式史诗西幻·JRPG】自初火至门扉｜奥尔德兰年代记'
UNI_LEAD = ('（这一张卡带着整套规则和迷宫纪1001年这一局，打开就能玩。要玩月银纪、纷争纪、山铜纪、迷宫纪前传，在聊天页的 Mod 里启用那一纪的“卷”：一纪一个，玩哪一纪开哪一个，不用全开。）\n'
            '（介绍页和各项美化挂在外部的图床上，加载不出来的时候挂个梯子试试）\n'
            '（神秘小群1107412586）\n\n')
UNI_FROM = os.path.join(ROOT, 'out', '发布卡_四纪大框', '封面', '平台字段.json')      # 日里那一张的简介（用户在平台上定的），题诗和“这张卡里有什么”从它取


def uni_abstract(dice=True):
    d = json.load(open(UNI_FROM, encoding='utf-8'))['description']
    a, b = d.find('长夜啊，你有多长？'), d.find('【这张卡里有什么】')
    assert 0 < a < b and d.count('【这张卡里有什么】') == 1, '日里那一张的简介认不出了'
    poem, what = d[a:b].rstrip() + '\n\n', d[b:].rstrip()
    what = what.replace('【这张卡里有什么】', '【这张卡和各纪的卷里有什么】', 1)
    lines = what.split('\n')
    if not dice:
        lines = [x for x in lines if not x.startswith('玩法重点：')]
    return UNI_LEAD + poem + '\n'.join(lines) + '\n'


# 回归用的几份模组样本（千风原、跨纪的人、自己贴图地址的立绘仓库里没有现成的样本，拿结算那一份战斗样本现改）
UNI_QF = ('§MOD｜千风原｜开板｜迷宫纪1001年炎潮月中旬一日｜第 3 天｜风势 稳\n'
          '§MOD｜千风原｜热｜#17｜阿卡迪亚·井环｜敲钟的不是我｜第十七层那口钟到底谁在敲｜热度 4821｜赞 912 踩 31 转 207｜敲钟的不是我：刚从底下上来，手还在抖｜卖烤栗子的：所以是骨头在敲？'
          '｜风铃草（艾莉娅）：是骨头，我烧断了绳子！｜敲钟的不是我：楼上是当事人吧｜路过的灰斗篷：闸门没落，记一功｜卖烤栗子的：今晚栗子半价\n'
          '§MOD｜千风原｜热｜#12｜星坠学院｜逃课的第七天｜求问论文晚交三天会怎样｜热度 2210｜赞 406 踩 12 转 55｜逃课的第七天：导师已经在看我了｜不睡觉的图书管理员：会被罚抄'
          '｜逃课的第七天：……｜星屑：加油！｜璐璐薇：风替你捎一句，交了就好\n'
          '§MOD｜千风原｜帖｜熔铁炉心｜三号炉的学徒｜炉子又炸了｜这回不怪我，是魔晶的批次不对｜回 37｜赞 88 踩 4 转 9｜老炉头：批次没错，是你手快｜三号炉的学徒：我不信\n'
          '§MOD｜千风原｜帖｜深潮蓝堡｜数浪的人｜今天浪是蓝的｜没有别的事，就是告诉大家一声｜回 5｜赞 61 踩 1 转 2｜看海的：收到\n')


def uni_extra_samples(tmp):
    base = open(os.path.join(ROOT, '底稿', '结算', '样本_结算_战斗.txt'), encoding='utf-8').read()
    mem, a, b, c = '\n§记忆｜修正｜无', '§角色｜艾莉娅·罗森塔尔｜人类 / 17 / 女｜立绘:艾莉娅', '§角色｜布罗姆·铁砧｜人类 / 24 / 男｜名牌', '§角色｜薇拉｜精灵 / 131 / 女｜名牌'
    out = {}
    if all(base.count(x) == 1 for x in (mem, a, b, c)):
        out['样本_单卡_千风原加结算.txt'] = base.replace(mem, '\n' + UNI_QF + mem.lstrip('\n'))
        out['样本_单卡_千风原肃穆.txt'] = base.replace(mem, '\n§MOD｜千风原｜开板｜迷宫纪1001年炎潮月中旬三日｜第 1 天｜风势 断续｜肃穆\n'
                                               '§MOD｜千风原｜帖｜阿卡迪亚·井环｜守灯的｜报平安｜第十七层营地十一个人都在｜回 3｜赞 20 踩 0 转 9｜东窗书记：收到，念名字' + mem)
        x = base.replace(b, '§角色｜茨维娅｜魔族 / 19 / 女｜立绘:纷争纪·茨维娅').replace(c, '§角色｜希尔妲｜人类 / 15 / 女｜立绘:月银纪传奇·希尔妲')
        out['样本_单卡_跨纪的人.txt'] = x
        out['样本_单卡_跨纪的人_山铜纪.txt'] = x.replace('纪元：迷宫纪1001年', '纪元：山铜纪661年')
        out['样本_单卡_同行者地址.txt'] = base.replace(a, '§角色｜艾莉娅·罗森塔尔｜人类 / 17 / 女｜立绘:https://example.org/img/npc_one.webp')
        # 千风原五纪的示范帖（底稿/传讯板/示范帖/<纪>.md 里那十一行记录），各放进那一纪的底子里
        for k, y in (('now', '迷宫纪1001年'), ('pre', '迷宫纪612年'), ('moon', '月银纪9981年'), ('strife', '纷争纪7166年'), ('bronze', '山铜纪661年')):
            p = os.path.join(ROOT, '底稿', '传讯板', '示范帖', k + '.md')
            if os.path.exists(p):
                rows = [ln for ln in open(p, encoding='utf-8').read().split('\n') if ln.startswith('§MOD｜千风原｜')]
                if rows:
                    out['样本_单卡_千风原示范帖_%s.txt' % k] = base.replace('纪元：迷宫纪1001年', '纪元：' + y).replace(mem, '\n' + '\n'.join(rows) + mem)
    two = os.path.join(BIG, '样本_装备两层.txt')
    if os.path.exists(two):
        t = open(two, encoding='utf-8').read()
        m = re.search('§面板｜立绘｜预设[^\n]*', t)
        if m:
            out['样本_单卡_主角地址加头像.txt'] = t.replace(m.group(0), '§面板｜立绘｜https://example.org/img/pc_full.webp｜头像:https://example.org/img/pc_face.webp｜衣着:常服')
            out['样本_单卡_主角只全身.txt'] = t.replace(m.group(0), '§面板｜立绘｜https://example.org/img/pc_full.webp｜衣着:常服')
    files = []
    for fn, text in out.items():
        p = os.path.join(tmp, fn)
        open(p, 'w', encoding='utf-8', newline='\n').write(text)
        files.append(p)
    return files
# 卡名和简介（11-25 夜用户定了五张的卡名，简介照新骨架重写：头一句说这张卡能做什么，一个人把这一纪是什么年代讲清楚，
# 玩家落进去时世道什么样，末一句落在“推开门吧”这一类上；中间一句这一张只装哪一纪；往后接【怎么开始】）。写法照 chinese-prose-register。
SERIES = '《奥尔德兰年代记》按纪元拆成五张卡：月银纪、纷争纪、山铜纪、迷宫纪前传、迷宫纪1001年。换纪元就换卡，上一张的存档拿到下一张里读档接着走。'
SERIES5 = SERIES
HOWTO = '【怎么开始】简介页打开是牌桌，翻开这一纪的书，挑一段主线，建档，复制凭证，回到聊天的输入框里粘贴再发送。不看门面也行，点输入框上头的开局快捷指令。'
# 11-25 夜五张用同一份简介页（门面全开），简介里说一句这一张只装哪一纪（用户：“简介里提一嘴这张卡只有这一纪元”）
ONLY = '这一张只装%s。简介页里别的纪元的书也翻得开，建档也走得通，凭证要拿到那一纪的卡里去用。'
INTRO = {   # 第二版（JRPG 片头旁白那一路：这是一个关于X的故事，那样东西在世界里是什么，世界几段，只装这一纪，建一个属于你的角色，收在出发上、跟卡名诗题呼应）
    'moon': ('这是一个关于火的故事。\n\n'
             '天亮以前，人只有火。长夜里第一堆火点起来的时候，人就围着它住了下来。火是暖，是光，也是把兽挡在外头的那道墙。往后一万年，人们点起的每一堆火，烧的都是同一个念头：活到天亮。\n\n'
             '这一张卡，是月银纪，奥尔德兰最早的一万零八十一年。\n\n'
             '前六千年是魔兽和刀兵的年代。大地上走着巨大的兽，王国一轮一轮地兴起又倒下，英雄的名字是一头一头大兽斩出来的，再由行吟的人一国一国唱过去。'
             '6007年，萨尔维斯从西陆的环山起家，8081年把两块大陆收进同一面旗下，帝都穹都分上下两城，住着几千万人。可到了10081年登神术那一夜，这个帝国自己塌了。\n\n'
             + ONLY % '月银纪' + '\n\n'
             '建一个属于你的角色吧。选你的种族与出身，看清你与生俱来的命星，在祭火、万兽、诸国、崛起、帝国、魔族之世、末年七段年月里挑一段落脚。'
             '这一纪还没有冒险者公会，也没有面板，人们量一个人，看他斩过什么，认一个人，先看他手里的兵器。斩下你的第一头兽，交几个肯陪你走远路的旅伴，等到有人开始传唱你的名字，那一段史诗里就有了你。\n\n'
             '举起火把，于长夜里燃起你的初火吧。'),
    'strife': ('这是一个关于一道墙的故事。\n\n'
               '月银纪最后那一夜，穹都城外的大地裂开，影子从裂缝里一个接一个站起来，比塔还高。人们退无可退，233年，诸族在地基上按剑为盟，一块一块砌起一道白石长垒，从北边的冰原一直砌到南段的尽头。'
               '墙这一边是诸族的城和炉火，墙那一边是魔族的高座。\n\n'
               '这一张卡，是纷争纪，墙两边打了一万年的那一万一千零三十四年。\n\n'
               '一万年里，墙上换了一茬又一茬守夜的人。1020年，魔神头一回亲自下场，正神一位接一位往南去，没有回来，南界以南烂成了死域。'
               '墙上架起魔晶炮，天上升起浮空塔，死域里走着发条机兵。灰、白石、灯、炮、浮塔、铁狼、号角，后世把这一万年分成七段，每一段都有人在墙上留下了名字。\n\n'
               + ONLY % '纷争纪' + '\n\n'
               '建一个属于你的角色吧。选你的种族与出身，看清你与生俱来的命星，从二十二张牌里抽一张，一张开一段主线的口子，抽到第二十二张，就自己报一个年份落进去。'
               '上墙守夜，出墙接战，在墙上打出你的名号，交几个肯替你挡一刀的旅伴。墙上的炉火边上，还有一只摇篮。\n\n'
               '号角响了。登上长垒，为摇篮守望黎明吧。'),
    'bronze': ('这是一个关于犁的故事。\n\n'
               '纷争纪10993年，打了一万年的仗停了。正神剩七位，魔神剩九尊，世上最大的那些东西一样一样睡去。擎天的机兵停在死域边上生锈，发条机兵弦尽了，一排一排跪着，人们把它们分批拖回炉里，打成了犁。'
               '山铜从兵器上退下来，铸成闸、桥、锁、界桩和王印，用得最多的，是碑。\n\n'
               '这一张卡，是山铜纪，从灰雨城南门的门洞里多出一只篮子的那个月算起，九百四十七年。\n\n'
               '仗其实没有真停，墙下年年还为一口泉、一段废墙死人。可大东西睡了以后，几个人的一支队伍又改得了一件事了，剑和魔法回到了人的手里。'
               '一件事做成了，就有人替它立一块碑。犁、长夜、白鸦、黎明、七城、麦，后世把这九百多年分成六段，每一段都立着几块碑。\n\n'
               + ONLY % '山铜纪' + '\n\n'
               '建一个属于你的角色吧。选你的种族与出身，看清你与生俱来的命星，挑一段年月落脚，或者站到无字碑跟前，自己报一个年份。接一桩差事，跟一支小队走一段路，交几个能托付后背的旅伴，等那件事做成了，碑上就有你的一笔。\n\n'
               '自余烬里拾起犁铧，出发吧。'),
    'pre': ('这是一个关于井的故事。\n\n'
            '山铜纪947年最后一夜，长垒中段的水门底下，大地裂开了，往下是一口深不见底的井。后世就从这个月记起迷宫纪。'
            '井里翻上来的东西翻过了长垒，墙两边的兵头一回朝同一个方向放箭。到了第三年，两个王坐到塌门里的一张桌边签了停战，那道门从此叫断门，水门段城的佣兵行会当天改叫冒险者公会，在井口边上立了起来。\n\n'
            '这一张卡，是迷宫纪前传，迷宫纪的头一千年。\n\n'
            '往后八百多年，是后人嘴里最好的时代。井口边上的几顶帐篷长成了整片大陆的中心，冒险团一支接一支往下走，一层一层把地图画深，世上的传奇从二三十位涨到一千零六位。'
            '可850年，黑潮从井里涌了上来，一打就是一百二十年。探井、共约、繁荣、深井、黑潮、垂暮，后世把这一千年分成六段，公会的库房里，每一段都收着几张委托。\n\n'
            + ONLY % '迷宫纪前传' + '\n\n'
            '建一个属于你的角色吧。选你的种族与出身，看清你与生俱来的命星，挑一段年月落脚，在公会报上名字，揭下一张委托，跟着一支冒险团往井底下走，交几个能托付后背的旅伴。\n\n'
            '带上你的旅印，去叩问那口深井吧。'),
}
NTH = {'moon': '这是第一张，往后接纷争纪。', 'strife': '这是第二张，前头是月银纪，往后接山铜纪。', 'bronze': '这是第三张，前头是纷争纪，往后接迷宫纪前传。',
       'pre': '这是第四张，前头是山铜纪，往后接迷宫纪1001年。'}
ERA_CN = {'moon': '月银纪', 'strife': '纷争纪', 'bronze': '山铜纪', 'pre': '迷宫纪前传'}
NAMES = {'moon': '【日式西幻·JRPG】奥尔德兰年代记·月银纪｜于长夜燃起初火',
         'strife': '【日式西幻·JRPG】奥尔德兰年代记·纷争纪｜为摇篮守望黎明',
         'bronze': '【日式西幻·JRPG】奥尔德兰年代记·山铜纪｜自余烬拾起犁铧',
         'pre': '【日式西幻·JRPG】奥尔德兰年代记·迷宫纪·前传｜以旅印叩问深井',
         'now': '（重制版）【日式西幻·JRPG】奥尔德兰年代记·迷宫纪·此刻｜迎长风推开门扉'}
META = {k: (NAMES[k], INTRO[k] + '\n\n' + SERIES + NTH[k] + '\n\n' + HOWTO) for k in INTRO}
# 此刻那一张顶替线上那张 1001 年的卡：卡名照用户定的；封面、背景、标签照线上那张。简介：前头那几行（进化中、小群）照旧，
# “当界门的微光散去……你的旅印，将从这里开始。”那一大段换成新骨架的这一版（用户认了口气），后头接重制版那一段，再往后“这张卡里有什么”那一串照旧（破折号换成逗号）
NOW_HEAD = '（神秘小群1107412586）\n\n'
NOW_OLD = ('当界门的微光散去', '你的旅印，将从这里开始。')
NOW_INTRO = ('这是一个关于旅印的故事。\n\n'      # 第二版，用户那边给的原文照抄
             '在奥尔德兰，每一个踏上冒险之路的人，都会在冒险者公会按下自己的手印，领到一枚刻着名字的旅印。它记下你走过的路、斩下的魔物、许过的誓。等到哪一天，世界记住了你的名字，它就是你传奇的第一页。\n\n'
             '此刻，是迷宫纪1001年。\n\n'
             '一千年前，大地在长垒脚下裂开，百层深的大迷宫阿卡迪亚从黑暗里升起。它带来了魔物与遗迹，带来了数不尽的宝藏，也带来了冒险者的时代。'
             '三十一年前，席卷大陆的黑潮终于退去，上千位传奇只剩下四十八位还活在世上，他们的名字写进了公会的名录，也写进了孩子们的睡前故事。\n\n'
             '如今，魔导炉与蒸汽机在城市里一同轰鸣，列车穿过雪山，空艇驶入云海，迷宫都市的酒馆彻夜灯火通明。精灵的古森、龙栖的天脊、沉在海底的古王国，都还在地图的远方等着你。\n\n'
             '可今年，迷宫的潮汐比往年躁动。传说中的十道预兆，头一道已经应验。公会的布告板上，委托一天比一天多。\n\n'
             '建一个属于你的角色吧。选你的种族与出身，抽你与生俱来的命星，结识能托付后背的旅伴，一层一层走进迷宫深处，直到世界记住你的名字。\n\n'
             '推开门扉，迎着长风出发。\n\n'
             '你的旅印，从这里开始。')
NOW_REMAKE = ('【重制版】这一张是迷宫纪1001年那一局的重制版，状态栏、简介页和世界书都换了新的，老存档接着玩就行，旧回复会照新的样子显示。'
              '《奥尔德兰年代记》往前还有月银纪、纷争纪、山铜纪、迷宫纪前传四个纪元，各是另一张卡，陆续上架。' + ONLY % '迷宫纪1001年这一局')
NOW_COUNT = ('世界书 1381 条\n', '世界书照纪元拆过，这一张装的是迷宫纪1001年这一局\n')


def now_abstract(s):
    a, b = s.find(NOW_OLD[0]), s.find(NOW_OLD[1])
    assert s.count(NOW_HEAD) == 1 and s.count(NOW_COUNT[0]) == 1 and s.count(NOW_OLD[0]) == 1 and s.count(NOW_OLD[1]) == 1 and s.index(NOW_HEAD) < a < b, '线上那张卡的简介认不出了'
    s = s[:a] + NOW_INTRO + '\n\n' + NOW_REMAKE + s[b + len(NOW_OLD[1]):]
    head, tail = s[:a], s[a:]
    return head + tail.replace(*NOW_COUNT).replace('——', '，')


NAME_CN = {'maze': '迷宫纪', 'pre': '迷宫纪前传', 'now': '迷宫纪此刻', 'moon': '月银纪', 'strife': '纷争纪', 'bronze': '山铜纪'}
ALIAS = {'前传': '迷宫纪前传', '此刻': '迷宫纪此刻', 'pre': '迷宫纪前传', 'now': '迷宫纪此刻', 'all': '单卡', '五纪': '单卡'}


PROMPT_REV = None


def export_prompts(rev):
    """--prompt-rev=<git 的版本>：主提示词那一套（主提示词/ 下的 .md）不读工作区，照 git 里那一版取。
    另有子任务正在改工作区里那几份、还没收的时候用（比如 --prompt-rev=HEAD），等它收了再不带这一格重跑。
    导到 out/发布卡_风月_四纪/_主提示词_<版本>/，叫 prompt_src 改读它。四纪各自的常驻不走这里，是从日里全本那张卡里取的。"""
    rel = '底稿/状态栏/大框/主提示词'
    r = subprocess.run(['git', 'ls-tree', '-z', '--name-only', rev, rel + '/'], cwd=ROOT, capture_output=True)
    if r.returncode:
        raise SystemExit('git 里取不到 %s 的主提示词：%s' % (rev, r.stderr.decode('utf-8', 'replace')[-200:]))
    names = [n for n in r.stdout.decode('utf-8').split('\0') if n.endswith('.md')]
    assert len(names) >= 8, names
    dst = os.path.join(OUT, '_主提示词_%s' % re.sub(r'\W', '_', rev))
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    for n in names:
        data = subprocess.run(['git', 'show', '%s:%s' % (rev, n)], cwd=ROOT, capture_output=True, check=True).stdout
        with open(os.path.join(dst, os.path.basename(n)), 'wb') as f:
            f.write(data)
    return dst


def src_fp():
    """日里那头的源稿此刻的样子（内容的 sha1 前十二位）：规则和样式三份，主提示词那一套（主提示词/ 下的 .md）。
    另有子任务在改它们的时候，四张外壳要出自同一个样子：出每一张前后各量一回，半路变了就停、叫人重跑；
    量到的写进接口文件和总表，往后看得出这一张是照哪一份出的。（11-25 接手那天两样都撞上过：兜底那一份半路重出了规则，干跑修那一份半路改了主提示词）"""
    out = {}
    for fn in ('rules_convert.json', 'rules_frame.json', 'frame.css'):
        out[fn] = hashlib.sha1(open(os.path.join(BIG, fn), 'rb').read()).hexdigest()[:12]
    h = hashlib.sha1()
    pdir = FP.PSRC.SRC              # 平常是 大框/主提示词；带 --prompt-rev 的时候是从 git 里导出来的那一份
    out['主提示词取自'] = PROMPT_REV or '工作区'
    for fn in sorted(os.listdir(pdir)):
        if fn.endswith('.md') and fn != '说明.md':
            h.update(fn.encode('utf-8'))
            h.update(open(os.path.join(pdir, fn), 'rb').read())
    out['主提示词'] = h.hexdigest()[:12]      # 读它们的两支脚本是开头就载进来的，半路改了也不影响这一回，不量
    # 门面的指针配置（薄壳里写死的那一份提交号从它来）：11-25 夜五张用同一份薄壳，半路有人挪了指针，五张就不一样了（那一回撞上过一次）
    out['front.json'] = hashlib.sha1(open(os.path.join(ROOT, '底稿', '门面', '共用', 'front.json'), 'rb').read()).hexdigest()[:12]
    return out


def samples(C):
    """规则回归的样本：这一纪的走甲乙两路，别纪的只走甲（前头带 @）；迷宫纪那一张添旧 HTML 回复"""
    def era_of(p):
        m = re.search(r'§底座｜(?:纪元：)?(月银纪|纷争纪|山铜纪|迷宫纪)(\d*)', open(p, encoding='utf-8').read())
        if m and m.group(1) == '迷宫纪' and m.group(2) and int(m.group(2)) <= 1000:
            return 'pre'        # 迷宫纪 2 到 1000 年是前传（拆两张以后要分开；拆以前那一张两样都认，结果一样）
        return {'月银纪': 'moon', '纷争纪': 'strife', '山铜纪': 'bronze', '迷宫纪': 'maze'}.get(m.group(1)) if m else None
    new = sorted(glob.glob(os.path.join(BIG, '样本_*.txt')) + glob.glob(os.path.join(BIG, '第三轮', '样本_*.txt')))
    files = [(p if era_of(p) in C['eras'] else '@' + p) for p in new]
    if C['convert']:
        files += sorted(glob.glob(os.path.join(BIG, '发布', '试写', '*.html')) + glob.glob(os.path.join(BIG, '发布', '试写', '*.txt'))
                        + glob.glob(os.path.join(ROOT, 'moon', 'samples', '*.html')) + glob.glob(os.path.join(ROOT, '底稿', '状态栏', '样张', '样本_*.html')))
    return files


def make(card, rili_card, do_push=True, do_check=True, fp=None, sync='', outroot=None):
    C = FR.CARDS[card]
    key = C['key']
    outdir = os.path.join(outroot or OUT, card)
    os.makedirs(outdir, exist_ok=True)
    print('==== %s ====' % card)
    shell = copy.deepcopy(json.load(open(TEMPLATE, encoding='utf-8')))
    keys0 = list(shell.keys())

    # 一、提示词
    P = FP.build(key, C['eras'], rili_card)
    shell['pre_pt'], shell['ptx'], shell['posttxt'] = P['pre_pt'], P['ptx'], P['posttxt']
    shell['world_bk'] = P['wb']
    pa = P['acct']
    print('提示词：pre_pt %d 字，常驻 %d 条 %s 字，后置词 %d 字；每轮常驻合计 %s 字；改了 %s' % (
        pa['pre_pt'], len(P['wb']), pa['常驻'], pa['后置词'], pa['每轮常驻合计'], '、'.join(pa['改'])))
    for x in pa['提醒']:
        print('  提醒：' + x)

    # 二、显示正则
    fy, ref, names, ra = FR.build(card)
    assert len(fy) <= 800, len(fy)
    shell['regex_rp'] = fy
    print('显示正则：%d 条（转换那一组 %d 条放存、显两份，展开 %d 条），%d 字；别纪的拿掉 %d 条；行内变量换大写 %d 个' % (
        ra['风月'], ra['转换'], ra['展开'], ra['字数'], len(ra['拿掉']), len(names)))
    if do_check:
        dump = os.path.join(outdir, '_回归.json')
        json.dump({'card': card, 'fy': fy, 'ref': ref, 'orig': FR.rili_rules(C['convert']), 'names': names, 'lw': FR.LW_IX[C['lw']], 'eras': C['eras']},
                  open(dump, 'w', encoding='utf-8'), ensure_ascii=False)
        r = subprocess.run(['node', os.path.join(HERE, 'fy_shell_check.mjs'), dump] + samples(C), capture_output=True, text=True, encoding='utf-8')
        os.remove(dump)
        tail = (r.stdout + r.stderr).strip().split('\n')
        print('规则回归：' + tail[-1])
        if r.returncode:
            print('\n'.join('  ' + x[:400] for x in tail[:-1][:12]))
            raise SystemExit('规则回归没过，停')
        ra['回归'] = tail[-1]

    # 三、样式：上图床，卡里只留一行 @import
    css, ca = FC.build(key, C['eras'], names, ref['convert'] + ref['frame'], keep_old=C['convert'])
    scoped = FC.scoped(css)
    open(os.path.join(outdir, '样式_%s.css' % card), 'w', encoding='utf-8', newline='\n').write(scoped)
    url, pub = FC.publish(key, scoped, do_push)
    shell['built_in_css'] = '@import url("%s");\n' % url
    print('样式：%d 字（加前缀以后 %d 字节），%s；别纪的拿掉 %d 条；%s %s' % (ca['字'], pub['字节'], ca['图'], ca['别纪拿掉'], pub['怎么来的'], url))

    # 四、简介页
    descr, da = FD.build(key)
    shell['descr'] = descr
    print('简介页：薄壳 %d 字，直接翻开 %s，认 %s，图床连不上的退路%s，门面指针第 %s 代' % (da['字'], da['翻开'], da['认'], '有' if da['退路'] else '没有', da['指针'][1:]))

    # 五、快捷指令
    opt = {o['label']: o['value'] for o in rili_card['options']['items']}
    miss = [x for x in CMDS[key] if x not in opt]
    assert not miss, ('日里全本的菜单里没有', miss)
    shell['short_cmds'] = [{'label': x, 'command_text': opt[x]} for x in CMDS[key]]
    assert len(shell['short_cmds']) <= 10

    # 六、卡名和简介
    if key in META:
        shell['name'], shell['abstract'] = META[key]
    elif key == 'now':
        shell['name'], shell['abstract'] = NAMES['now'], now_abstract(shell['abstract'])

    # 核对
    assert list(shell.keys()) == keys0
    text = json.dumps(shell, ensure_ascii=False)
    hit = BAN_RE.search(text)
    assert not hit, ('外壳里有平台的屏蔽词', text[max(0, hit.start() - 30):hit.end() + 30])
    assert '日里' not in re.sub('[一-鿿]日里', '', text), '日里当平台的名字出现了'
    assert '<style' not in ''.join(r['replace_text'] for r in fy)
    path = os.path.join(outdir, '外壳_%s.json' % card)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(shell, f, ensure_ascii=False, separators=(',', ':'))
    side = {
        '卡': card, '外壳': os.path.basename(path),
        '日里源稿': dict(fp or src_fp(), 跟日里全本=sync),
        '说明': '外壳里 world_bk 只有提示词切出来的常驻条目（下面列的那几条，文件夹 00·核心运行）。并世界书的时候：这几条照留；日里全本里“别再并进来”的那几条（这一纪的常驻）外壳已经带了，别并第二份。',
        '常驻条目': [{'下标': i, '标题': h, '钥匙': e['key'], '深度': e['depth'], '次序': e['sort'], '字': len(e['value'])} for i, (h, e) in enumerate(zip(P['heads'], P['wb']))],
        '别再并进来': P['heads'][5:],
        '这一张里的纪': C['eras'],
        '认年份的钥匙': ({'前传': FP.KEY_PRE, '1001年': FP.KEY_1001} if key == 'maze' else {}),
        '样式': dict(pub, 地址=url, 字=ca['字']),
        '显示正则': {k: v for k, v in ra.items() if k not in ('拿掉', '改')},
        '显示正则拿掉的': sorted(set('%s（%s）' % (a, b) for a, b in ra['拿掉'])),
        '提示词': pa,
        '简介页': da,
        '快捷指令': CMDS[key],
        '外壳字节': os.path.getsize(path),
    }
    with open(os.path.join(outdir, '外壳_%s.接口.json' % card), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(side, f, ensure_ascii=False, indent=1)
    print('写好了', os.path.relpath(path, ROOT), '%d KB' % (os.path.getsize(path) // 1024))
    return side


def split_css(css, part_bytes):
    """卡的样式照顶层规则的次序切成几份（一份 part_bytes 上下），各自加前缀以后一份一个 @import，次序不变。返回 [没加前缀的一份…]"""
    rules = FC.rules_of(css)
    texts = [FC.dump([r]) for r in rules]
    total = sum(len(t.encode('utf-8')) for t in texts)
    n = max(1, -(-total // part_bytes))
    per = total / n
    parts, cur, size = [], [], 0
    for t in texts:
        b = len(t.encode('utf-8'))
        if cur and size + b / 2 > per and len(parts) < n - 1:
            parts.append('\n'.join(cur))
            cur, size = [], 0
        cur.append(t)
        size += b
    parts.append('\n'.join(cur))
    assert sum(p.count('{') for p in parts) == css.count('{'), '切样式的时候丢了规则'
    return parts


def make_uni(rili_card, opt, fp=None, sync='', outdir=None):
    """12-07 单卡的外壳。opt：push（推图床）、check（跑回归）、dice（命运骰真掷）、mods（带日里那四个模组的显示正则和样式）、
    por_in_card（各纪的立绘表、地图页样式、跨纪的人都并进卡）、gate（mark｜has）、vol_prefix（safe｜id｜none，卷样式的前缀写法）。
    出 外壳_单卡.json、外壳_单卡.接口.json、样式_单卡_<n>.css、卷样式_<纪>.css、卷样式_跨纪的人.css"""
    card = '单卡'
    C = FR.CARDS[card]
    key = C['key']
    outdir = outdir or os.path.join(OUT_UNI, UNI_DIR)
    os.makedirs(outdir, exist_ok=True)
    print('==== %s ====' % card)
    print('开关：' + '，'.join('%s=%s' % kv for kv in opt.items()))
    shell = copy.deepcopy(json.load(open(TEMPLATE, encoding='utf-8')))
    keys0 = list(shell.keys())

    # 一、提示词
    P = FP.build_all(rili_card, dice=opt['dice'])
    shell['pre_pt'], shell['ptx'], shell['posttxt'] = P['pre_pt'], P['ptx'], P['posttxt']
    shell['world_bk'] = P['wb']
    pa = P['acct']
    print('提示词：pre_pt %d 字（上限 %d），常驻 %d 条 %s 字，前置词 %d 字，后置词 %d 字；外壳每轮常驻合计 %d 字（那一纪的常驻另算）；改了 %s' % (
        pa['pre_pt'], pa['pre_pt上限'], len(P['wb']), pa['常驻'], pa['前置词'], pa['后置词'], pa['每轮常驻合计'], '、'.join(pa['改'])))
    print('  命运骰：' + pa['命运骰'])
    for x in pa['提醒']:
        print('  提醒：' + x)

    # 二、显示正则：本体（转换那一组存、显各一份，展开只显示），后头接模组的
    fy, ref, names, ra = FR.build(card, mods=opt['mods'])
    mods_orig = ra.pop('模组原样', [])
    n_mod = sum(v for k, v in (ra.get('模组') or {}).items() if k != '文件')
    parts_n = {'转换·存': ra['转换'], '转换·显': ra['转换'], '展开（本体）': ra['展开'] - n_mod, '模组': {k: v for k, v in (ra.get('模组') or {}).items() if k != '文件'}, '合计': len(fy)}
    shell['regex_rp'] = fy
    print('显示正则：%d 条（转换那一组 %d 条放存、显两份，本体展开 %d 条，模组 %d 条 %s），%d 字；行内变量换大写 %d 个' % (
        len(fy), ra['转换'], ra['展开'] - n_mod, n_mod, parts_n['模组'], ra['字数'], len(names)))
    if len(fy) > 800:
        print('  提醒：过了 800 条（11-23 探针试到 800 条是通的，再往上没试过）。要是平台不收：--no-mods 少 %d 条；转换那一组只放显示的一份少 %d 条' % (n_mod, ra['转换']))
    if opt['check']:
        tmp = os.path.join(outdir, '_回归样本')
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        files = samples(C)
        extra = []
        if opt['mods']:
            extra = sorted(glob.glob(os.path.join(ROOT, '底稿', '结算', '样本_*.txt')) + glob.glob(os.path.join(BIG, '发布', '试写', '写歪', '*.txt'))) + uni_extra_samples(tmp)
        dump = os.path.join(outdir, '_回归.json')
        json.dump({'card': card, 'fy': fy, 'ref': ref, 'orig': FR.rili_rules(C['convert']) + mods_orig, 'names': names, 'lw': None, 'eras': C['eras']},
                  open(dump, 'w', encoding='utf-8'), ensure_ascii=False)
        r = subprocess.run(['node', os.path.join(HERE, 'fy_shell_check.mjs'), dump] + files + extra, capture_output=True, text=True, encoding='utf-8')
        os.remove(dump)
        shutil.rmtree(tmp, ignore_errors=True)
        tail = (r.stdout + r.stderr).strip().split('\n')
        print('规则回归：' + tail[-1])
        print('  样本 %d 份（这五纪的甲乙两路都走 %d 份，认不出纪的只走甲 %d 份），其中模组的 %d 份' % (
            len(files) + len(extra), sum(1 for f in files if not f.startswith('@')) + len(extra), sum(1 for f in files if f.startswith('@')), len(extra)))
        if r.returncode:
            print('\n'.join('  ' + x[:400] for x in tail[:-1][:12]))
            raise SystemExit('规则回归没过，停')
        if '展开不干净 0' not in tail[-1]:
            print('\n'.join('  ' + x[:400] for x in tail[:-1][:12]))
            raise SystemExit('展开以后还剩记录行，停')
        ra['回归'] = tail[-1]

    # 三、样式：卡的（切成几份上图床，卡里几行 @import），各纪的卷样式、跨纪的人（原文，给那几个 Mod 内嵌；同一份也推上图床备着）
    uni = {'模组样式': ra.get('模组样式') or {}, 'por_in_card': opt['por_in_card'], 'gate': opt['gate']}
    css, ca = FC.build(key, C['eras'], names, ref['convert'] + ref['frame'], keep_old=True, uni=uni)
    vols, xera = ca.pop('卷'), ca.pop('跨纪')
    parts = [FC.scoped(p) for p in split_css(css, UNI_PART)]
    vp = opt['vol_prefix']
    side = [(e, '卷样式_%s.css' % e, FC.scoped(t, vp)) for e, t in vols.items()] + ([('xera', '卷样式_跨纪的人.css', FC.scoped(xera, vp))] if xera else [])
    for fn in os.listdir(outdir):
        if re.match(r'(?:样式_单卡(?:_\d+)?|卷样式_.*)\.css$', fn):
            os.remove(os.path.join(outdir, fn))
    for i, p in enumerate(parts):
        open(os.path.join(outdir, '样式_单卡_%d.css' % (i + 1)), 'w', encoding='utf-8', newline='\n').write(p)
    for e, fn, t in side:
        open(os.path.join(outdir, fn), 'w', encoding='utf-8', newline='\n').write(t)
    items = [('all_%d' % (i + 1), p) for i, p in enumerate(parts)] + [('all_vol_%s' % e, t) for e, fn, t in side]
    pubs = FC.publish_many(items, opt['push'], branch=FC.BRANCH_UNI)
    card_pub, side_pub = pubs[:len(parts)], pubs[len(parts):]
    shell['built_in_css'] = ''.join('@import url("%s");\n' % u for u, _ in card_pub)
    print('样式：卡 %d 字，切成 %d 份（加前缀以后 %s 字节，合计 %d），%s；%s' % (
        ca['字'], len(parts), [a['字节'] for _, a in card_pub], sum(a['字节'] for _, a in card_pub), ca['图'], card_pub[0][1]['怎么来的']))
    for u, _ in card_pub:
        print('  ' + u)
    for (e, fn, t), (u, a) in zip(side, side_pub):
        print('  %s %d 字节 %s' % (fn, a['字节'], u))
    if not side:
        print('  各纪的立绘表、地图页样式、跨纪的人都并进卡了（--por-in-card），不出卷样式')

    # 四、简介页：五本书都翻得开的那一份薄壳
    descr, da = FD.build(key)
    shell['descr'] = descr
    print('简介页：薄壳 %d 字，直接翻开 %s，认 %s，图床连不上的退路%s，门面指针第 %s 代' % (da['字'], da['翻开'], da['认'], '有' if da['退路'] else '没有', da['指针'][1:]))

    # 五、快捷指令
    menu = {o['label']: o['value'] for o in rili_card['options']['items']}
    miss = [x for x in CMDS[key] if x not in menu]
    assert not miss, ('日里全本的菜单里没有', miss)
    shell['short_cmds'] = [{'label': x, 'command_text': menu[x]} for x in CMDS[key]]
    assert len(shell['short_cmds']) <= 10

    # 六、卡名和简介（草稿，用户定）
    shell['name'], shell['abstract'] = NAME_UNI, uni_abstract(opt['dice'])

    # 核对
    assert list(shell.keys()) == keys0
    assert shell.get('no_css_mod') is False, '卡上“禁用含内置 CSS 的 Mod”要关着，各卷的样式才挂得上'
    text = json.dumps(shell, ensure_ascii=False)
    hit = BAN_RE.search(text)
    assert not hit, ('外壳里有平台的屏蔽词', text[max(0, hit.start() - 30):hit.end() + 30])
    assert '日里' not in re.sub('[一-鿿]日里', '', text), '日里当平台的名字出现了'
    assert '<style' not in ''.join(r['replace_text'] for r in fy) and '<link' not in ''.join(r['replace_text'] for r in fy)
    for e, fn, t in side:
        hit = BAN_RE.search(re.sub(r'url\("data:[^"]*"\)', 'url()', t))
        assert not hit, (fn, '有平台的屏蔽词', t[max(0, hit.start() - 30):hit.end() + 30])
    path = os.path.join(outdir, '外壳_单卡.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(shell, f, ensure_ascii=False, separators=(',', ':'))
    side_j = {
        '卡': card, '外壳': os.path.basename(path),
        '开关': {'命运骰': '真掷' if opt['dice'] else '不掷（--no-dice）', '模组的正则和样式': '带' if opt['mods'] else '不带（--no-mods）',
                 '各纪的立绘表和地图页': '并进卡（--por-in-card）' if opt['por_in_card'] else '各卷带着（卷样式）',
                 '认纪的写法': {'mark': '认状态栏前头那枚 .sz-eram 记号（显示正则「纪元·旁记」落的）', 'has': '照旧 :has(.sz-era.era-x)（--gate-has）'}[opt['gate']],
                 '卷样式的前缀': {'safe': '每条选择器前头垫 :not(#__z)（平台替不替 Mod 的样式加 #installedBuiltInCss 都认得上，权重是一个 ID）',
                              'id': '#installedBuiltInCss（--vol-prefix=id；平台要是也替 Mod 的样式加前缀就会叠成两层认不上）', 'none': '不加（--vol-prefix=none）'}[vp],
                 '推图床': '推了' if opt['push'] else '没推（--no-push，卡里的地址取不到）'},
        '日里源稿': dict(fp or src_fp(), 跟日里全本=sync),
        '说明': ('外壳里 world_bk 只有提示词切出来的常驻条目（下面列的几条，文件夹 00·核心运行，钥匙都是怎么都中的正则；骨架 12-07c 起在 pre_pt 里）。并世界书的时候这几条照留。'
                 '各纪的常驻由世界书那一头带（日里全本里文件夹「40·X纪｜常驻与时钟」的条目照纪带进来，纪元的锚在它们的钥匙里），外壳没带，所以“别再并进来”是空的。'),
        '常驻条目': [{'下标': i, '标题': h, '钥匙': e['key'], '深度': e['depth'], '次序': e['sort'], '字': len(e['value'])} for i, (h, e) in enumerate(zip(P['heads'], P['wb']))],
        '别再并进来': [],
        '这一张里的纪': C['eras'],
        '提示词': pa,
        '显示正则': dict({k: v for k, v in ra.items() if k not in ('拿掉', '改', '模组样式')}, 各部分=parts_n, 改了=ra['改']),
        '样式': {'卡': [dict(a, 地址=u) for u, a in card_pub], '卡的样式格': shell['built_in_css'], '卡合计字节': sum(a['字节'] for _, a in card_pub), '字': ca['字'],
                 '图床分支': FC.BRANCH_UNI, '账': {k: v for k, v in ca.items() if k != '字'}},
        '卷样式': {fn: dict(a, 地址=u, 给谁=('「跨纪的人」那个小 Mod' if e == 'xera' else '%s那一卷' % {'moon': '月银纪', 'strife': '纷争纪', 'bronze': '山铜纪', 'pre': '迷宫纪前传'}[e]),
                           用法='原文嵌进那个 Mod 的 custom_css；嵌不下或者 Mod 的样式里 @import 管用的话，写一行 @import url("地址"); 也行（同一份内容）')
                   for (e, fn, t), (u, a) in zip(side, side_pub)},
        '简介页': da,
        '快捷指令': CMDS[key],
        '卡名（草稿）': NAME_UNI,
        '简介（草稿）': '外壳的 abstract 那一格，%d 字：前头一段平常话说这一张带什么、别的纪开哪一卷，后头是日里那一张的题诗和“这张卡里有什么”' % len(shell['abstract']),
        '平台上的开关': {'no_css_mod': shell.get('no_css_mod'), 'mod_pm': shell.get('mod_pm')},
        '外壳字节': os.path.getsize(path),
    }
    with open(os.path.join(outdir, '外壳_单卡.接口.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(side_j, f, ensure_ascii=False, indent=1)
    print('写好了', os.path.relpath(path, ROOT), '%d KB' % (os.path.getsize(path) // 1024))
    return side_j


def summary():
    """四张外壳眼下的数和地址，从各张的接口文件里读，写 out/发布卡_风月_四纪/外壳_总表.md（每回出完「全部」重写；单要这张表：fy_shell.py 总表）"""
    rows, fps = [], set()
    for card in FR.CARDS:
        p = os.path.join(OUT, card, '外壳_%s.接口.json' % card)
        if not os.path.exists(p):
            continue
        j = json.load(open(p, encoding='utf-8'))
        rx, st, pt = j['显示正则'], j['样式'], j['提示词']
        tot = pt['每轮常驻合计']
        tot = '前传 %d／1001 年 %d' % (tot['前传的局'], tot['1001年的局']) if isinstance(tot, dict) else str(tot)
        rows.append('| %s | %d（转换 %d 条存显各一份，展开 %d） | %s | %d | %s | %s | %d |' % (
            card, rx['风月'], rx['转换'], rx['展开'], tot, st['字节'], '`%s`' % st['地址'] if st['提交'] != 'NOPUSH' else '没推（--no-push 出的，卡里的地址取不到）',
            '取回核过' if st.get('取回核过') else '没核', j['外壳字节']))
        fp = j.get('日里源稿') or {}
        fps.add('，'.join('%s %s' % (k, fp[k]) for k in ('rules_convert.json', 'rules_frame.json', 'frame.css', '主提示词', '主提示词取自', 'front.json') if k in fp))
    text = ('# 风月五张外壳｜眼下的数和样式地址\n\nfy_shell.py 每回出完「全部」重写这一张，别手改。做法见 底稿/风月版/外壳_说明.md。\n\n'
            '| 卡 | 显示正则 | 每轮常驻的字 | 样式字节 | 样式地址（卡的样式格里 @import 的就是它） | 图床 | 外壳字节 |\n|---|---|---|---|---|---|---|\n' + '\n'.join(rows) + '\n\n'
            '照日里那头哪一份源稿出的（内容指纹）：' + '；'.join(sorted(fps)) + ('。\n' if len(fps) == 1 else '。**这几张不是照同一份出的，整条命令重跑。**\n'))
    path = os.path.join(OUT, '外壳_总表.md')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    return path, text


def main():
    args = [ALIAS.get(a, a) for a in sys.argv[1:] if not a.startswith('--')]
    if args and args[0] == '总表':
        print(summary()[1])
        return
    if not args or (args[0] != '全部' and args[0] not in FR.CARDS):
        raise SystemExit('用法：python -I -X utf8 底稿/风月版/fy_shell.py <单卡|迷宫纪前传|前传|迷宫纪此刻|此刻|月银纪|纷争纪|山铜纪|全部|总表> [日里全本.json] [--no-push] [--no-check] [--prompt-rev=HEAD]\n'
                         '      单卡另认：--no-dice（命运骰不掷）、--no-mods（不带那四个模组的正则和样式）、--por-in-card（各纪的立绘表、地图页、跨纪的人都并进卡）、'
                         '--gate-has（认纪照旧 :has(.sz-era…)）、--vol-prefix=safe|id|none（卷样式的前缀）')
    rili_p = args[1] if len(args) > 1 else RILI
    rili_card = json.load(open(rili_p, encoding='utf-8'))
    ok, msg = FR.sync_check(rili_card)
    print(('同步：' if ok else '提醒：') + msg)
    n = FP.selftest()
    print('常驻的钥匙自验 %d 种，过了' % n)
    cards = [c for c in FR.CARDS if c != '单卡'] if args[0] == '全部' else [args[0]]      # 「全部」是那五张按纪拆的；单卡单独出
    global PROMPT_REV
    PROMPT_REV = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--prompt-rev=')), None)
    if PROMPT_REV:
        FP.PSRC.SRC = export_prompts(PROMPT_REV)
        print('主提示词照 git 里 %s 那一版取（不读工作区）' % PROMPT_REV)
    fp = src_fp()
    print('日里源稿：' + '，'.join('%s %s' % kv for kv in fp.items()))
    if cards == ['单卡']:
        # 单卡：出在 out/发布卡_风月_单卡/ 底下（那五张的目录一个字不碰）。先出在暂存目录里，源稿半路没变过才挪进 外壳/
        flag = lambda x: x in sys.argv
        vp = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--vol-prefix=')), 'safe')
        assert vp in ('safe', 'id', 'none'), vp
        opt = {'push': not flag('--no-push'), 'check': not flag('--no-check'), 'dice': not flag('--no-dice'), 'mods': not flag('--no-mods'),
               'por_in_card': flag('--por-in-card'), 'gate': 'has' if flag('--gate-has') else 'mark', 'vol_prefix': vp}
        stage = os.path.join(OUT_UNI, '_外壳暂存')
        shutil.rmtree(stage, ignore_errors=True)
        make_uni(rili_card, opt, fp=fp, sync=msg, outdir=stage)
        now = src_fp()
        if now != fp:
            shutil.rmtree(stage, ignore_errors=True)
            raise SystemExit('日里那头的源稿在出外壳的半路上变了（%s）。这一回出的没有落盘。等那一头改完了整条命令重跑。' % '、'.join(k for k in fp if now.get(k) != fp[k]))
        # --dir=<名>：落在 out/发布卡_风月_单卡/<名>/（不写就是 外壳/）。试别的开关、另出一份退路的时候用，免得盖掉正式那一份
        dst = os.path.join(OUT_UNI, next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--dir=')), UNI_DIR))
        assert os.path.dirname(os.path.abspath(dst)) == os.path.abspath(OUT_UNI) and os.path.basename(dst) not in ('导入', '转换'), dst
        os.makedirs(dst, exist_ok=True)
        for fn in os.listdir(dst):
            if re.match(r'(?:样式_单卡(?:_\d+)?|卷样式_.*)\.css$', fn):
                os.remove(os.path.join(dst, fn))
        for fn in os.listdir(stage):
            os.replace(os.path.join(stage, fn), os.path.join(dst, fn))
        shutil.rmtree(stage, ignore_errors=True)
        print('落盘：' + os.path.relpath(dst, ROOT))
        return
    # 先出在暂存目录里，这一回要出的几张都出完、源稿没变过，才一起挪进各张的目录：半路停了，原来那几张原样留着，不会一半新一半旧
    stage = os.path.join(OUT, '_暂存')
    shutil.rmtree(stage, ignore_errors=True)
    for c in cards:
        make(c, rili_card, do_push='--no-push' not in sys.argv, do_check='--no-check' not in sys.argv, fp=fp, sync=msg, outroot=stage)
        now = src_fp()
        if now != fp:
            shutil.rmtree(stage, ignore_errors=True)
            raise SystemExit('日里那头的源稿在出外壳的半路上变了（%s）。这一回出的都没有落盘，原来的外壳原样留着。等那一头改完了整条命令重跑。' % '、'.join(k for k in fp if now.get(k) != fp[k]))
    for c in cards:
        os.makedirs(os.path.join(OUT, c), exist_ok=True)
        for fn in os.listdir(os.path.join(stage, c)):
            os.replace(os.path.join(stage, c, fn), os.path.join(OUT, c, fn))
    shutil.rmtree(stage, ignore_errors=True)
    print('落盘：' + '、'.join(cards))
    print('总表：', os.path.relpath(summary()[0], ROOT))


if __name__ == '__main__':
    main()
