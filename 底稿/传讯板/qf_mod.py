#!/usr/bin/env python3
# 12-05 模组「千风原」：风之璐璐薇灵机一动，把神国千风原的一角顺着地脉铺给世人的论坛。方向稿 底稿/传讯板/方向稿_第三版.md，
# 用户又补：每轮几个当期热门、下面几个别的帖；热帖持续更新到热度散了；玩家和旅伴主动回帖，旅伴有自己的论坛 ID 和发言习惯。
#
# 记录行（模型写，本体照 §MOD 收进扩展页，模组的正则在本体之后接手）：
#   §MOD｜千风原｜开板｜迷宫纪1001年萌芽月上旬一日｜第 3 天｜风势 稳            （风势 稳/弱/断续，后头可加 ｜肃穆）
#   §MOD｜千风原｜热｜#12｜阿卡迪亚·井环｜铁刃团罗德｜标题｜热度 87｜ID：一句｜ID：一句   （当期热门，带最新两三楼）
#   §MOD｜千风原｜帖｜烬灭之都｜站台广播｜标题｜一句正文｜回 3                       （别的帖）
#   §MOD｜千风原｜关                                                                  （玩家关了，只留这一行）
#
#   python -I -X utf8 底稿/传讯板/qf_mod.py [--push] [--ver 12-05d]
import argparse
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', '外链样式'))
OUT = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
CSSOUT = os.path.join(ROOT, '底稿', '状态栏', '外链样式', 'out')
MAN = os.path.join(HERE, 'qf_manifest.json')
N = '千风原'
ROW = '<div class="sz-nw sz-card" data-k="MOD" data-m="%s"><b class="sz-nwt"><span class="sz-modn">%s · <\\/span>' % (N, N)
F = '([^<]*?)'


def rx(regex, rep):
    return {'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': regex, 'replaceString': rep}


PR = '§MOD｜千风原｜'
SUMMARY = '<summary><b class="sn-n">%s</b><span class="sn-d"></span><span class="sn-h"></span><small class="sn-o">展开</small></summary>' % N


def pre_regexes():
    """12-05 用户在平台上试：千风原原样进了扩展页，模组的正则一条没接上。12-05 那回探针（导进当前对话那一层）测出来模组排在本体后头，
    换一种装法次序可能反过来。这一组认模型写的原始那几行（模组排在本体前头时才有），自己拼成那一栏、挪到最后一条分支底下；
    模组排在本体后头时原始那几行早叫本体换掉了，这一组什么也不做，后头那一组照旧接手本体展开的 HTML。"""
    return [
        rx('/^%s(?:关|名册)[^\\n]*\\n?/gm' % PR, ''),
        rx('/^%s开板｜([^｜\\n]*)｜第 ?([^｜\\n]*?) ?天(?:｜风势 ?([^｜\\n]*?))?(?:｜(肃穆))?[ \\t]*$/gm' % PR,
           '<div class="qf-head" data-wind="$3" data-mood="$4"><span class="qd">开板 $1</span><span class="qn">第 $2 天</span><span class="qw">风势 $3</span></div>'),
        rx('/^%s热｜([^｜\\n]*)｜([^｜\\n]*)｜([^｜\\n]*)｜([^｜\\n]*)｜热度 ?([^｜\\n]*?)((?:｜[^\\n]*)?)[ \\t]*$/gm' % PR,
           '<div class="qf-hot"><div class="qh-h"><b class="qh-no">$1</b><b class="qh-w">$2</b><b class="qh-who">$3</b><i class="qh-heat">$5</i></div><b class="qh-t">$4</b><div class="qh-r">$6<i class="qh-e"></i></div></div>'),
        rx('/^%s帖｜([^｜\\n]*)｜([^｜\\n]*)｜([^｜\\n]*)｜([^｜\\n]*?)(?:｜回 ?([^｜\\n]*?))?[ \\t]*$/gm' % PR,
           '<div class="qf-post"><div class="qp-h"><b class="qp-w">$1</b><b class="qp-who">$2</b><i class="qp-re">$5</i></div><b class="qp-t">$3</b><span class="qp-x">$4</span></div>'),
        # 楼与楼之间的全角竖线换成本体那样的“ · ”，后头认楼的那一条才对得上
        rx('/｜(?=[^<\\n]*<i class="qh-e">)/g', ' · '),
        # 几行并成一行，再整块挪到最后一条分支底下
        rx('/(<\\/div>)\\n+(?=<div class="qf-(?:head|hot|post)")/g', '$1'),
        rx('/(^§分支｜[^\\n]*\\n)(?![\\s\\S]*?^§分支｜)([\\s\\S]*?)^(<div class="qf-(?:head|hot|post)"[^\\n]*)\\n?/m',
           '$1<details class="sz-net qf">%s<div class="sn-b">$3</div></details>\n$2' % SUMMARY),
        rx('/<span class="sn-d"><\\/span>(?=[\\s\\S]*?class="qn">([^<]*))/', '<span class="sn-d">$1</span>'),
        rx('/<span class="sn-h"><\\/span>(?=[\\s\\S]*?class="qh-t">([^<]*))/', '<span class="sn-h">$1</span>'),
    ]


def regexes(css_url):
    # pre_regexes() 不用：本地照“模组排在本体前头”模拟过，插进去的 HTML 会被本体当成模型写的 HTML 剥掉标签，只剩一串字堆在分支里。
    # 模组在本体前头时，模组什么 HTML 都插不进去（link 也一样），只能靠模组排在本体后头（12-05 探针在“当前对话”那一层测出来的次序）。
    return [
        # 12-05 平台上查出来：模组的正则过一道 safe-regex 那样的检查，量词套量词（可有可无的分组里头又带 *?、{1,16} 这类）
        # 的整条不用。所以这里一条正则里只许一层量词：可有可无的那一截拆成几条分开认，具体的排前头。改了跑 safe 检查（见文件末尾 safe_check）。
        # 开板那一行：日期、第几天、风势（稳、弱、断续），可带肃穆
        rx('/%s开板<\\/b><span class="sz-arct">%s · 第 ?([^<·]*?) ?天 · 风势 ?([^<·]*?) · 肃穆<\\/span><\\/div>/g' % (ROW, F),
           '<div class="qf-head" data-wind="$3" data-mood="肃穆"><span class="qd">开板 $1</span><span class="qn">第 $2 天</span><span class="qw">风势 $3</span></div>'),
        rx('/%s开板<\\/b><span class="sz-arct">%s · 第 ?([^<·]*?) ?天 · 风势 ?([^<·]*?)<\\/span><\\/div>/g' % (ROW, F),
           '<div class="qf-head" data-wind="$3" data-mood=""><span class="qd">开板 $1</span><span class="qn">第 $2 天</span><span class="qw">风势 $3</span></div>'),
        rx('/%s开板<\\/b><span class="sz-arct">%s · 第 ?([^<·]*?) ?天<\\/span><\\/div>/g' % (ROW, F),
           '<div class="qf-head" data-wind="" data-mood=""><span class="qd">开板 $1</span><span class="qn">第 $2 天</span><span class="qw">风势 稳</span></div>'),
        # 名册（12-05 用户改了：ID 不预设、现场起，括号里写是谁，不用名册）：模型照旧写了也不显示
        rx('/%s名册<\\/b><span class="sz-arct">[^<]*<\\/span><\\/div>/g' % ROW, ''),
        # 热帖：帖号、地方、楼主、标题、热度，后头几楼
        rx('/%s热<\\/b><span class="sz-arct">%s · %s · %s · %s · 热度 ?([^<·]*?)( · [^<]*|)<\\/span><\\/div>/g' % (ROW, F, F, F, F),
           '<div class="qf-hot"><div class="qh-h"><b class="qh-no">$1</b><b class="qh-w">$2</b><b class="qh-who">$3</b><i class="qh-heat">$5</i></div><b class="qh-t">$4</b><div class="qh-r">$6<i class="qh-e"></i></div></div>'),
        # 热帖底下那几楼：ID：一句（不用 ol、li：千风原插在分支那一块里，本体给分支的 li 画成大按钮）
        # 旅伴、主角写成 ID（名字）：括号那一截只给玩家看，另起一个小签
        # 先认带括号名字的（这时候几楼都还是字，往后看得见 qh-e），再认不带的（往后看到的可能是已经换好的那一楼）
        rx('/ · ([^<·：:（(]{1,16})[（(]([^）)<·]{1,12})[）)][：:]([^<]*?)(?=( · [^<]*|)<i class="qh-e">)/g',
           '<span class="qr"><b>$1</b><em class="qi">$2</em><i class="qc">：</i>$3</span>'),
        rx('/ · ([^<·：:（(]{1,16})[：:]([^<]*?)(?=( · [^<]*|)<(i class="qh-e"|span class="qr"))/g',
           '<span class="qr"><b>$1</b><em class="qi"></em><i class="qc">：</i>$2</span>'),
        # 别的帖
        rx('/%s帖<\\/b><span class="sz-arct">%s · %s · %s · %s · 回 ?([^<·]*?)<\\/span><\\/div>/g' % (ROW, F, F, F, F),
           '<div class="qf-post"><div class="qp-h"><b class="qp-w">$1</b><b class="qp-who">$2</b><i class="qp-re">$5</i></div><b class="qp-t">$3</b><span class="qp-x">$4</span></div>'),
        rx('/%s帖<\\/b><span class="sz-arct">%s · %s · %s · %s<\\/span><\\/div>/g' % (ROW, F, F, F, F),
           '<div class="qf-post"><div class="qp-h"><b class="qp-w">$1</b><b class="qp-who">$2</b><i class="qp-re"></i></div><b class="qp-t">$3</b><span class="qp-x">$4</span></div>'),
        # 楼主、发帖人是旅伴或主角的，ID（名字）拆开
        rx('/(<b class="q[hp]-who">)([^<（(]{1,16})[（(]([^）)<]{1,12})[）)]<\\/b>/g', '$1$2</b><em class="qi">$3</em>'),
        # 板块：地方最后一个“·”后头那一截记成 data-b，样式照它挂小图标（BOARDS）
        rx('/<b class="q([hp])-w">([^<]*)·([^<·]{1,8})<\\/b>/g', '<b class="q$1-w" data-b="$3">$2·$3</b>'),
        # 热度分三档：千以上狂风、百以上劲风、别的微风
        rx('/<i class="qh-heat">(?=\\d{4}|[\\d.]+万)/g', '<i class="qh-heat" data-t="3">'),
        rx('/<i class="qh-heat">(?=\\d{3}(?!\\d))/g', '<i class="qh-heat" data-t="2">'),
        rx('/<i class="qh-heat">/g', '<i class="qh-heat" data-t="1">'),
        # 璐璐薇本人上来（发帖人、楼里的 ID 写“璐璐薇”）：帖上一枚金羽、带祂的头像
        rx('/<b class="q([hp])-who">((?:风之)?璐璐薇)<\\/b>/g', '<b class="q$1-who qlu">$2</b>'),
        rx('/<span class="qr"><b>((?:风之)?璐璐薇)<\\/b>/g', '<span class="qr qlu"><b>$1</b>'),
        # 关了：这一行不显示
        rx('/%s关<\\/b><span class="sz-arct">[^<]*<\\/span><\\/div>/g' % ROW, ''),
        rx('/%s关<\\/b><\\/div>/g' % ROW, ''),
        # 整块从扩展页挪到正文页的分支底下，收成一栏：收着那一行写第几天和头一个热帖的标题
        rx('/(<div class="sz-choices"><ol>[\\s\\S]*?<\\/ol>)([\\s\\S]*?)<div class="sz-nw sz-mods" data-k="%s"><b class="sz-nwt"><i class="sz-ic"><\\/i>%s<\\/b>'
           '(?=(?:(?!<\\/section>)[\\s\\S])*?(?:class="qn">([^<]*)|$))(?=(?:(?!<\\/section>)[\\s\\S])*?(?:class="qh-t">([^<]*)|$))'
           '(<div class="qf-[\\s\\S]*?)<\\/div>(?=<\\/ol><\\/details>|<div class="sz-nw sz-mods")/' % (N, N),
           '$1<details class="sz-net qf"><summary><b class="sn-n">%s</b><span class="sn-d">$3</span><span class="sn-h">$4</span><small class="sn-o">展开</small></summary><div class="sn-b">$5</div></details>$2' % N),
        # 有千风原的回复，载样式
        rx('/^(?=[\\s\\S]*?class="sz-net qf")/', '<link rel="stylesheet" data-aldran-qf href="%s">' % css_url),
    ]


CSS = r'''/* 千风原（模组）：收着一行，点开是热帖和别的帖。颜色借大框的，跟着纪走；风势弱、断续、肃穆各换一点样子（不用循环动画） */
.custom-styles .sz-net.qf{margin:14px 0 4px;border:1px solid color-mix(in srgb,var(--fm-acc,#c9a86a) 40%,transparent);border-radius:12px;background:color-mix(in srgb,var(--fm-bg2,#1c1a33) 88%,transparent);overflow:hidden}
.custom-styles .sz-net.qf>summary{list-style:none;display:flex;align-items:center;gap:10px;padding:9px 14px;cursor:pointer;user-select:none}
.custom-styles .sz-net.qf>summary::-webkit-details-marker{display:none}
.custom-styles .sz-net.qf>summary::after,.custom-styles .sz-net.qf>summary::before{content:none!important;display:none!important}
.custom-styles .sz-net.qf .sn-n{flex:none;font-weight:700;letter-spacing:.12em;color:var(--fm-acc2,#f0d48c);font-size:.92em;padding-left:22px;position:relative}
.custom-styles .sz-net.qf .sn-n::before{content:"";position:absolute;left:0;top:50%;width:15px;height:15px;margin-top:-8px;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M3 8c5-3 10 3 15 0M3 13c6-3 11 3 18 0M5 18c4-2 8 2 12 0' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M3 8c5-3 10 3 15 0M3 13c6-3 11 3 18 0M5 18c4-2 8 2 12 0' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round'/%3E%3C/svg%3E") center/contain no-repeat}
.custom-styles .sz-net.qf .sn-d{flex:none;font-size:.78em;opacity:.6}
.custom-styles .sz-net.qf .sn-h{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:.88em;opacity:.88}
.custom-styles .sz-net.qf .sn-h:not(:empty)::before{content:"热";font-size:.72em;font-weight:700;margin-right:7px;padding:0 5px;border-radius:4px;color:#2a1608;background:var(--fm-acc2,#f0d48c)}
.custom-styles .sz-net.qf .sn-o{flex:none;font-size:.78em;opacity:.65}
.custom-styles .sz-net.qf .sn-o::after{content:" ▾"}
.custom-styles .sz-net.qf[open] .sn-o{font-size:0}
.custom-styles .sz-net.qf[open] .sn-o::after{content:"收起 ▴";font-size:.78rem}
.custom-styles .sz-net.qf[open] .sn-h{visibility:hidden}
.custom-styles .sz-net.qf .sn-b{display:flex;flex-direction:column;gap:8px;padding:2px 12px 12px}
.custom-styles .qf-head{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.76em;opacity:.7;padding:0 2px 2px}
.custom-styles .qf-head .qw{margin-left:auto}
.custom-styles .qf-roster{font-size:.76em;opacity:.65;padding:0 2px}
.custom-styles .qf-roster b{font-weight:600;margin-right:8px}
.custom-styles .qf-hot,.custom-styles .qf-post{display:flex;flex-direction:column;gap:3px;padding:9px 12px;border-radius:9px;background:color-mix(in srgb,var(--fm-bg2,#1c1a33) 70%,#000 30%);border-left:2px solid color-mix(in srgb,var(--fm-acc,#c9a86a) 60%,transparent)}
.custom-styles .qf-hot{border-left-color:var(--fm-acc2,#f0d48c);background:color-mix(in srgb,var(--fm-acc,#c9a86a) 9%,color-mix(in srgb,var(--fm-bg2,#1c1a33) 70%,#000 30%))}
.custom-styles .qh-h,.custom-styles .qp-h{display:flex;align-items:center;gap:8px;font-size:.78em}
.custom-styles .qh-no{font-weight:700;color:var(--fm-acc2,#f0d48c);opacity:.85}
.custom-styles .qh-w,.custom-styles .qp-w{font-weight:600;padding:1px 7px;border-radius:999px;background:color-mix(in srgb,var(--fm-acc,#c9a86a) 18%,transparent);color:var(--fm-acc2,#f0d48c)}
.custom-styles .qh-who,.custom-styles .qp-who{font-weight:400;opacity:.7}
.custom-styles .qh-heat,.custom-styles .qp-re{margin-left:auto;font-style:normal;opacity:.6}
.custom-styles .qh-heat::before{content:"热度 "}
.custom-styles .qp-re:not(:empty)::before{content:"回 "}
.custom-styles .qh-t,.custom-styles .qp-t{font-size:.95em;margin-top:2px}
.custom-styles .qp-x{font-size:.88em;opacity:.85;line-height:1.6}
.custom-styles .qh-r{margin:2px 0 0;padding:0 0 0 10px;border-left:1px dashed color-mix(in srgb,var(--fm-acc,#c9a86a) 35%,transparent);display:flex;flex-direction:column;gap:2px}
.custom-styles .qh-r:not(:has(.qr)){display:none}
.custom-styles .qh-r .qr{display:block;font-size:.86em;line-height:1.55;opacity:.9}
.custom-styles .qh-r .qr b{font-weight:600;color:var(--fm-acc2,#f0d48c);margin-right:6px;opacity:.85}
.custom-styles .qh-r .qc{font-style:normal;margin-right:4px;opacity:.6}
/* ID（名字）：括号里的名字只给玩家看，世上的人只看得见 ID */
.custom-styles .sz-net.qf em.qi{font-style:normal;font-size:.74em;font-weight:500;padding:0 6px;margin-left:5px;border-radius:4px;border:1px dashed color-mix(in srgb,var(--fm-acc2,#f0d48c) 55%,transparent);color:var(--fm-acc2,#f0d48c);opacity:.8;vertical-align:1px}
.custom-styles .sz-net.qf em.qi:empty{display:none}
.custom-styles .sz-net.qf em.qi::before{content:"是 "}
.custom-styles .qf-hot+.qf-post{margin-top:6px}
.custom-styles .qf-hot+.qf-post::before{content:"别的帖";display:block;font-size:.72em;letter-spacing:.2em;opacity:.5;margin:-2px 0 4px}
/* 风势弱、断续：字发虚、边断开；肃穆：整栏暗下去，金色退成灰 */
.custom-styles .sz-net.qf:has(.qf-head[data-wind="弱"]) .sn-b{filter:saturate(.7)}
.custom-styles .sz-net.qf:has(.qf-head[data-wind="断续"]){border-style:dashed}
.custom-styles .sz-net.qf:has(.qf-head[data-wind="断续"]) :is(.qp-x,.qh-r .qr){opacity:.62;letter-spacing:.06em;text-shadow:1px 0 0 color-mix(in srgb,currentColor 30%,transparent),-1px 0 0 color-mix(in srgb,currentColor 20%,transparent)}
.custom-styles .sz-net.qf:has(.qf-head[data-mood="肃穆"]){--fm-acc2:#cfd3dc;--fm-acc:#8c93a3;background:color-mix(in srgb,#0e1016 92%,transparent)}
.custom-styles .sz-net.qf:has(.qf-head[data-mood="肃穆"]) .sn-h::before{content:"念";background:#cfd3dc}
/* 扩展页只装着千风原、被搬空了，页签藏起来 */
.custom-styles .rili-markdown-renderer:has(.sz-net.qf):not(:has(.p-mod .sz-mods)) .sz-tab.t-mod{display:none!important}
'''


# 12-05 美术（底稿/传讯板/美术/gen_qf_art.py 出的图，推图床 st8_qf）。图只在有千风原的回复里随样式一起载。
# 板块图标的次序跟 gen_qf_art.ICONS 一样；认字写在后头的盖前头的（军情、情报都带“情”，具体的排后头）
BOARDS = [
    (4, '杂谈 闲聊 八卦 吐槽 日常 灌水 闲话'),
    (11, '学 研究 书 术 知识 院'),
    (0, '交易 集市 买卖 收购 出售 商 市 换'),
    (1, '军 前线 防线 墙 哨 战况 战报 军情'),
    (5, '传闻 消息 情报 爆料 新闻 小道'),
    (6, '争鸣 辩 对线 论战 吵'),
    (7, '告示 公告 广播 站台 通告 布告'),
    (8, '组队 公会 招募 冒险 队'),
    (9, '委托 任务 悬赏 赏'),
    (2, '求助 求援 救 急'),
    (3, '寻人 找人 走失 失散 寻'),
    (10, '念 悼 平安 祈 祷 安息 报名'),
]
NICON = 12
def wind(p):
    return ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='" + p +
            "' fill='none' stroke='black' stroke-width='2.4' stroke-linecap='round'/%3E%3C/svg%3E")
GUST = {1: 'M4 12c5-3 10 3 16 0', 2: 'M4 9c5-3 10 3 16 0M4 15c5-3 10 3 16 0', 3: 'M3 7c5-3 10 3 15 0M3 12c6-3 11 3 18 0M5 17c4-2 8 2 12 0'}


def art_css(A):
    ic = []
    for idx, words in BOARDS:
        sel = ','.join('.custom-styles .sz-net.qf [data-b*="%s"]::before' % w for w in words.split())
        ic.append('%s{background:url("%s") %.4f%% 0/%d00%% 100%% no-repeat}' % (sel, A['icons'], idx * 100 / (NICON - 1), NICON))
    gust = '\n'.join('.custom-styles .qh-heat[data-t="%d"]::after{-webkit-mask-image:url("%s");mask-image:url("%s")}' % (t, wind(p), wind(p)) for t, p in GUST.items())
    return ('''
/* ---------- 12-05 美术：横幅、徽记、羽叶、板块图标、风势、璐璐薇 ---------- */
/* 收着那一行：徽记换成金色风羽印，右边垫一截千风原 */
.custom-styles .sz-net.qf>summary{position:relative;background:linear-gradient(90deg,color-mix(in srgb,var(--fm-bg2,#1c1a33) 96%,transparent) 0%,color-mix(in srgb,var(--fm-bg2,#1c1a33) 90%,transparent) 48%,color-mix(in srgb,var(--fm-bg2,#1c1a33) 55%,transparent) 100%),url("@BANNER_M@") right 0 center/auto 230% no-repeat}
.custom-styles .sz-net.qf .sn-n{padding-left:26px}
.custom-styles .sz-net.qf .sn-n::before{width:21px;height:21px;margin-top:-11px;background:url("@SEAL@") center/contain no-repeat;-webkit-mask:none;mask:none;filter:drop-shadow(0 0 3px color-mix(in srgb,var(--fm-acc2,#f0d48c) 45%,transparent))}
.custom-styles .sz-net.qf[open]>summary{background:color-mix(in srgb,var(--fm-bg2,#1c1a33) 96%,transparent)}
/* 点开：头上一张千风原的横幅，开板的日子写在左边 */
.custom-styles .sz-net.qf .sn-b{padding-top:0}
.custom-styles .qf-head{position:relative;overflow:hidden;display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto auto;align-content:end;gap:0 12px;min-height:122px;margin:0 -12px 4px;padding:14px 18px 12px;opacity:1;font-size:.8em;
  background:linear-gradient(90deg,rgba(8,10,26,.82) 0%,rgba(8,10,26,.5) 34%,rgba(8,10,26,0) 62%),linear-gradient(0deg,color-mix(in srgb,var(--fm-bg2,#1c1a33) 92%,transparent) 0%,transparent 38%),url("@BANNER@") center 46%/cover no-repeat;
  border-top:1px solid color-mix(in srgb,var(--fm-acc,#c9a86a) 30%,transparent)}
.custom-styles .qf-head .qn{grid-column:1;grid-row:1;font-size:1.7em;font-weight:700;letter-spacing:.08em;color:#fff6dc;text-shadow:0 1px 8px rgba(0,0,0,.65),0 0 14px color-mix(in srgb,var(--fm-acc2,#f0d48c) 45%,transparent)}
.custom-styles .qf-head .qd{grid-column:1;grid-row:2;opacity:.85;color:#eef2ff;text-shadow:0 1px 4px rgba(0,0,0,.7)}
.custom-styles .qf-head .qw{position:absolute;top:10px;right:12px;margin:0;padding:2px 10px 2px 24px;border-radius:999px;color:#eef6ff;background:rgba(8,10,26,.55);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(2px)}
.custom-styles .qf-head .qw::before{content:"";position:absolute;left:8px;top:50%;width:13px;height:13px;margin-top:-6.5px;background:currentColor;-webkit-mask:url("''' + wind(GUST[3]) + '''") center/contain no-repeat;mask:url("''' + wind(GUST[3]) + '''") center/contain no-repeat}
.custom-styles .qf-head[data-wind="弱"] .qw::before{-webkit-mask-image:url("''' + wind(GUST[1]) + '''");mask-image:url("''' + wind(GUST[1]) + '''");opacity:.7}
.custom-styles .qf-head[data-wind="断续"] .qw::before{-webkit-mask-image:url("''' + wind(GUST[2]) + '''");mask-image:url("''' + wind(GUST[2]) + '''");opacity:.55}
.custom-styles .qf-head[data-wind="断续"]{filter:saturate(.55) brightness(.9)}
.custom-styles .qf-head[data-mood="肃穆"]{background-image:linear-gradient(90deg,rgba(6,7,12,.84) 0%,rgba(6,7,12,.5) 36%,rgba(6,7,12,0) 64%),linear-gradient(0deg,rgba(14,16,22,.92) 0%,transparent 38%),url("@MUTE@")}
.custom-styles .qf-head[data-mood="肃穆"] .qn{color:#e9ecf2;text-shadow:0 1px 8px rgba(0,0,0,.7)}
.custom-styles .sz-net.qf:has(.qf-head[data-mood="肃穆"])>summary{background-image:linear-gradient(90deg,rgba(14,16,22,.97) 0%,rgba(14,16,22,.9) 48%,rgba(14,16,22,.55) 100%),url("@MUTE_M@")}
/* 点开那一下，两根羽毛从横幅上掠过去（只播一回，播完不留层；风势断续、肃穆、减弱动画都不播） */
.custom-styles .qf-head::before,.custom-styles .qf-head::after{content:"";position:absolute;pointer-events:none;width:64px;height:64px;left:-80px;top:18px;opacity:0;background:url("@FEATHER@") center/contain no-repeat}
.custom-styles .qf-head::after{width:42px;height:42px;top:56px}
@media (prefers-reduced-motion:no-preference){
.custom-styles .sz-net.qf[open] .qf-head:not([data-mood="肃穆"]):not([data-wind="断续"])::before{animation:qf-gust 1.9s cubic-bezier(.3,.6,.4,1) .1s 1 backwards}
.custom-styles .sz-net.qf[open] .qf-head:not([data-mood="肃穆"]):not([data-wind="断续"])::after{animation:qf-gust2 2.3s cubic-bezier(.3,.6,.4,1) .35s 1 backwards}
}
@keyframes qf-gust{0%{opacity:0;transform:translate(0,22px) rotate(-30deg)}18%{opacity:.95}100%{opacity:0;transform:translate(min(820px,92vw),-26px) rotate(25deg)}}
@keyframes qf-gust2{0%{opacity:0;transform:translate(0,10px) rotate(10deg)}20%{opacity:.8}100%{opacity:0;transform:translate(min(700px,80vw),-40px) rotate(-30deg)}}
/* 热帖：右上角一根淡淡的羽叶；热度前头三档风 */
.custom-styles .qf-hot{position:relative;overflow:hidden}
.custom-styles .qf-hot>*{position:relative}
.custom-styles .qf-hot::before{content:"";position:absolute;right:-26px;top:-30px;width:150px;height:150px;background:url("@FEATHER@") center/contain no-repeat;opacity:.09;transform:rotate(24deg);pointer-events:none}
.custom-styles .qh-heat{display:inline-flex;align-items:center;gap:3px}
.custom-styles .qh-heat::after{content:"";order:-1;width:14px;height:14px;background:currentColor;-webkit-mask:center/contain no-repeat;mask:center/contain no-repeat}
''' + gust + '''
.custom-styles .qh-heat[data-t="3"]{opacity:1;color:var(--fm-acc2,#f0d48c);font-weight:700;text-shadow:0 0 8px color-mix(in srgb,var(--fm-acc2,#f0d48c) 50%,transparent)}
.custom-styles .qh-heat[data-t="2"]{opacity:.85;color:var(--fm-acc2,#f0d48c)}
/* 板块小图标：照 data-b 认字，认不出的垫风羽印 */
.custom-styles .qh-w,.custom-styles .qp-w{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.custom-styles .qh-h,.custom-styles .qp-h{flex-wrap:wrap;row-gap:4px}
.custom-styles .qh-who,.custom-styles .qp-who,.custom-styles .qh-heat,.custom-styles .qp-re{white-space:nowrap}
.custom-styles .qh-w::before,.custom-styles .qp-w::before{content:"";flex:none;width:17px;height:17px;margin:-3px 0 -3px -3px;background:url("@SEAL@") center/72% no-repeat;opacity:.95}
''' + '\n'.join(ic) + '''
/* 璐璐薇本人：头像（祂的表情图第二格）、名字后一枚金羽，整帖带一点风的青金 */
.custom-styles .sz-net.qf .qlu{display:inline-flex;align-items:center;gap:5px;color:#d9f5c8;font-weight:700;opacity:1}
.custom-styles .sz-net.qf .qlu::before{content:"";flex:none;width:22px;height:22px;border-radius:50%;background:url("@LULU@") 50% 0/300% 300% no-repeat;box-shadow:0 0 0 1px #e9d488,0 0 8px rgba(190,240,170,.55)}
.custom-styles .sz-net.qf .qlu::after{content:"";flex:none;width:13px;height:13px;background:url("@SEAL@") center/contain no-repeat}
.custom-styles .qh-r .qr.qlu{display:block}
.custom-styles .qh-r .qr.qlu b{display:inline-flex;align-items:center;gap:5px;color:#d9f5c8;opacity:1}
.custom-styles .qh-r .qr.qlu b::before{content:"";flex:none;width:18px;height:18px;border-radius:50%;background:url("@LULU@") 50% 0/300% 300% no-repeat;box-shadow:0 0 0 1px #e9d488}
.custom-styles .qf-post:has(.qp-who.qlu),.custom-styles .qf-hot:has(.qh-who.qlu){border-left-color:#bfe8a6;background:linear-gradient(100deg,rgba(150,210,140,.14),rgba(240,212,140,.08) 60%,transparent),color-mix(in srgb,var(--fm-bg2,#1c1a33) 70%,#000 30%);box-shadow:inset 0 0 0 1px rgba(200,235,170,.22)}
/* 手机：横幅矮一截、换小图 */
@media (max-width:640px){
.custom-styles .qf-head{min-height:92px;padding:10px 14px 9px;background-image:linear-gradient(90deg,rgba(8,10,26,.82) 0%,rgba(8,10,26,.45) 45%,rgba(8,10,26,0) 75%),linear-gradient(0deg,color-mix(in srgb,var(--fm-bg2,#1c1a33) 92%,transparent) 0%,transparent 40%),url("@BANNER_M@")}
.custom-styles .qf-head[data-mood="肃穆"]{background-image:linear-gradient(90deg,rgba(6,7,12,.84) 0%,rgba(6,7,12,.5) 45%,rgba(6,7,12,0) 75%),linear-gradient(0deg,rgba(14,16,22,.92) 0%,transparent 40%),url("@MUTE_M@")}
.custom-styles .qf-head .qn{font-size:1.45em}
.custom-styles .qf-head .qw{top:8px;right:8px}
.custom-styles .qf-hot::before{width:110px;height:110px}
}
''').replace('@BANNER@', A['banner']).replace('@BANNER_M@', A['banner_m']).replace('@MUTE@', A['banner_mute']).replace('@MUTE_M@', A['banner_mute_m']) \
        .replace('@SEAL@', A['seal']).replace('@FEATHER@', A['feather']).replace('@LULU@', A['lulu'])


LULU_FACE = 'https://cdn.jsdelivr.net/gh/waitlist886-cloud/aldran-img@30ec5d517b23761e5149c9123b5871d4d72964fa/face_gwp_lixian.webp'
ARTDIR = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '千风原', 'web')
GH = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '图床', 'gh_st8_qf.json')
NAMES = {'banner': 'qf_banner.webp', 'banner_m': 'qf_banner_m.webp', 'banner_mute': 'qf_banner_mute.webp', 'banner_mute_m': 'qf_banner_mute_m.webp',
         'seal': 'qf_seal.webp', 'feather': 'qf_feather.webp', 'icons': 'qf_icons.webp'}


def art_urls(local):
    """local：本机文件地址给 render.mjs 测；不然照 gh_img_up 写的清单取钉在提交上的地址"""
    if local:
        A = {k: 'file:///' + os.path.join(ARTDIR, v).replace('\\', '/') for k, v in NAMES.items()}
        A['lulu'] = 'file:///' + os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '立绘_神明', 'art', 'face_gwp_lixian.webp').replace('\\', '/')
        return A
    man = json.load(open(GH, encoding='utf-8'))
    A = {}
    for k, v in NAMES.items():
        if v not in man:
            raise SystemExit('图床清单里没有 %s（先 gh_img_up.py st8_qf）' % v)
        A[k] = man[v]['url']
    A['lulu'] = LULU_FACE
    return A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-05d')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    ap.add_argument('--noart', action='store_true', help='不带美术（图还没推的时候）')
    a = ap.parse_args()
    css = CSS if a.noart else CSS + art_css(art_urls(a.local))
    sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
    fn = 'aldran_qf_%s.css' % sha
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
        url = '@QF_CSS@'
    import qf_lore
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': qf_lore.entries()},
           'assistantRegexReplace': regexes(url), 'injectStyles': '', 'voices': []}
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, '奥尔德兰模组_千风原_%s%s.json' % (a.ver, '_本地测' if a.local else ''))
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('样式', fn, len(css.encode('utf-8')), '字节｜', url[:90])
    print('模组', out, os.path.getsize(out) // 1024, 'KB｜世界书', len(mod['prompt']['lorebook']), '条｜正则', len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
