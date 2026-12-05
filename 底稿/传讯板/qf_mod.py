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


def regexes(css_url):
    return [
        # 开板那一行：日期、第几天、风势（稳、弱、断续），可带肃穆
        rx('/%s开板<\\/b><span class="sz-arct">%s · 第 ?([^<·]*?) ?天(?: · 风势 ?([^<·]*?))?(?: · (肃穆))?<\\/span><\\/div>/g' % (ROW, F),
           '<div class="qf-head" data-wind="$3" data-mood="$4"><span class="qd">开板 $1</span><span class="qn">第 $2 天</span><span class="qw">风势 $3</span></div>'),
        # 名册（12-05 用户改了：ID 不预设、现场起，括号里写是谁，不用名册）：模型照旧写了也不显示
        rx('/%s名册<\\/b><span class="sz-arct">[^<]*<\\/span><\\/div>/g' % ROW, ''),
        # 热帖：帖号、地方、楼主、标题、热度，后头几楼
        rx('/%s热<\\/b><span class="sz-arct">%s · %s · %s · %s · 热度 ?%s((?: · [^<]*)?)<\\/span><\\/div>/g' % (ROW, F, F, F, F, F),
           '<div class="qf-hot"><div class="qh-h"><b class="qh-no">$1</b><b class="qh-w">$2</b><b class="qh-who">$3</b><i class="qh-heat">$5</i></div><b class="qh-t">$4</b><div class="qh-r">$6<i class="qh-e"></i></div></div>'),
        # 热帖底下那几楼：ID：一句（不用 ol、li：千风原插在分支那一块里，本体给分支的 li 画成大按钮）
        # 旅伴、主角写成 ID（名字）：括号那一截只给玩家看，另起一个小签
        rx('/ · ([^<·：:（(]{1,16})(?:[（(]([^）)<·]{1,12})[）)])?[：:]([^<]*?)(?=(?: · [^<]*)?<i class="qh-e">)/g',
           '<span class="qr"><b>$1</b><em class="qi">$2</em><i class="qc">：</i>$3</span>'),
        # 别的帖
        rx('/%s帖<\\/b><span class="sz-arct">%s · %s · %s · %s(?: · 回 ?([^<]*?))?<\\/span><\\/div>/g' % (ROW, F, F, F, F),
           '<div class="qf-post"><div class="qp-h"><b class="qp-w">$1</b><b class="qp-who">$2</b><i class="qp-re">$5</i></div><b class="qp-t">$3</b><span class="qp-x">$4</span></div>'),
        # 楼主、发帖人是旅伴或主角的，ID（名字）拆开
        rx('/(<b class="q[hp]-who">)([^<（(]{1,16})[（(]([^）)<]{1,12})[）)]<\\/b>/g', '$1$2</b><em class="qi">$3</em>'),
        # 关了：这一行不显示
        rx('/%s关<\\/b>(?:<span class="sz-arct">[^<]*<\\/span>)?<\\/div>/g' % ROW, ''),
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-05d')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    a = ap.parse_args()
    css = CSS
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
