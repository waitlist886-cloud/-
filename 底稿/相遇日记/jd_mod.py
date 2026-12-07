#!/usr/bin/env python3
# 12-05 夜 模组「相遇日记」第二版（用户：“相遇日记也更新一下吧，做好美化和正则的美术资源，适配一下现在的规则和风格，我发新dlc”）。
# 第一版是 9 月做的独立模组（Downloads/相遇日记MOD_修复版.json：每轮正文后一块写死的 HTML，人物关系网、势力关系网各一行一个）。
# 这一版照现行卡的规矩重做：模型只写记录行，本体照 §MOD 收进扩展页，模组的正则在本体之后接手（跟千风原一样），
# 一个人一条日记（头像借本体的立绘表、好感照十五级配色），一个势力一枚态度蜡封，整块挪到同行页的在场的人底下（没有同行页就留在扩展页）。
# 同一回本体骨架补了三句：同行那一段只写在场的人、离场的人下一轮就拿掉；装了这个模组的局，他们的那一行写进相遇日记。
#
# 记录行（模型写，世界书那一条教它）：
#   §MOD｜相遇日记｜名字｜身份或所属｜好感 Lv.n 等级名｜现状｜因果
#   §MOD｜相遇日记｜势力名｜主角在那一方的身份或权限｜态度（敌对、警戒、中立、认可、友善、尊敬、盟友）｜功勋、债务或通缉｜因果
# 本体展开以后是 <div class="sz-nw sz-card" data-k="MOD" data-m="相遇日记"><b class="sz-nwt"><span class="sz-modn">相遇日记 · </span>名字</b><span class="sz-arct">格 · 格 · 格 · 格</span></div>，
# 几行包在 <div class="sz-nw sz-mods" data-k="相遇日记"> 里。老写法（第一版的 HTML、整段字、几人一行）本体的稳规则已经理成同一种行。
#
#   python -I -X utf8 底稿/相遇日记/jd_mod.py [--push] [--ver 12-05h] [--local]
#   美术：底稿/相遇日记/美术/gen_jd_art.py，图床 st9_jd（清单 底稿/状态栏/comfy/out/图床/gh_st9_jd.json）
import argparse
import hashlib
import io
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
MAN = os.path.join(HERE, 'jd_manifest.json')
N = '相遇日记'
ROW = '<div class="sz-nw sz-card" data-k="MOD" data-m="%s"><b class="sz-nwt"><span class="sz-modn">%s · <\\/span>' % (N, N)
ATT = '(敌对|警戒|中立|认可|友善|尊敬|盟友)'
GONE = '(已故|阵亡|去世|长眠|下落不明|失踪|失联|)'
NAME = '([^<·])([^<·]{0,11})(·[^<]{1,16}|)'      # 头一个字（头像认不出时垫着）、名、姓（立绘照名认）
# 12-07 这一块到哪为止：原来只往后找“后头跟着下一块或者这一页结尾的 </div>”，日记那几行后头跟着别的东西（一段话、魔宠卡）时一路找过头，
#   找到后面哪一页的结尾去。现在本体（12-07d 起）在每一块模组记录的末尾垫一枚记号，照它认；老的本体没有记号，照旧找后头的接头，
#   可不许越过这一页、不许越过下一块（找不到就不挪，留在扩展页）
ME = '<i class="sz-me"><\\/i>'
IN = '(?:(?!<section|<div class="sz-nw sz-mods"|<div class="jd-book")[\\s\\S])*?'


def rx(regex, rep):
    return {'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': regex, 'replaceString': rep}


PERSON = ('<div class="jg-w jd-p" data-portrait="$1$2" data-lv="$5" data-st="$7"><i class="jd-av" data-i="$1"></i>'
          '<b class="jd-n">$1$2$3</b><span class="jd-bond"><em>Lv.$5</em>$6</span><small class="jd-id">$4</small>'
          '<span class="jd-now">$7$8</span><span class="jd-why">%s</span></div>')
FACTION = ('<div class="jd-f" data-a="%s"><i class="jd-seal"></i><b class="jd-n">$1</b><span class="jd-att">%s</span><small class="jd-id">%s</small>'
           '<span class="jd-now">%s</span><span class="jd-why">%s</span></div>')
BOND = ' · 好感 ?(?:Lv\\.? ?|)(\\d{1,2})(?:级|) ?([^<·]*?) · '


def regexes(css_url):
    # 平台给显示正则（本体和模组都）过一道 safe-regex：一条至多 25 个量词，量词不套量词，过不了整条静默丢掉。可有可无的写 (?:X|)。改了出模组时自动核
    return [
        # 人（先认人：人那一行一定带“好感 Lv”，势力那几条就不会把现状以“认可了……”开头的人认成势力）：身份｜好感 Lv.n 等级名｜现状｜因果；少了因果的也认。现状以已故、下落不明这类开头的，记在 data-st 上
        rx('/%s%s<\\/b><span class="sz-arct">([^<]*?)%s%s([^<]*?) · ([^<]*)<\\/span><\\/div>/g' % (ROW, NAME, BOND, GONE),
           PERSON % '$9'),
        rx('/%s%s<\\/b><span class="sz-arct">([^<]*?)%s%s([^<]*)<\\/span><\\/div>/g' % (ROW, NAME, BOND, GONE),
           PERSON % ''),
        # 势力：态度在第二格（现行写法），或者在第一格（第一版的写法）
        rx('/%s([^<]{1,24})<\\/b><span class="sz-arct">([^<]*?) · %s[^<·]{0,4} · ([^<]*?) · ([^<]*)<\\/span><\\/div>/g' % (ROW, ATT),
           FACTION % ('$3', '$3', '$2', '$4', '$5')),
        rx('/%s([^<]{1,24})<\\/b><span class="sz-arct">([^<]*?) · %s[^<·]{0,4} · ([^<]*)<\\/span><\\/div>/g' % (ROW, ATT),
           FACTION % ('$3', '$3', '$2', '$4', '')),
        rx('/%s([^<]{1,24})<\\/b><span class="sz-arct">%s[^<·]{0,4} · ([^<]*?) · ([^<]*?) · ([^<]*)<\\/span><\\/div>/g' % (ROW, ATT),
           FACTION % ('$2', '$2', '$3', '$4', '$5')),
        # 第一版写成一段字的（“贝拉（文书员·好感 Lv.1 初次见面的关系·在柜台当值·替他登记）”，本体理成一行以后格子之间是不带空格的“·”）。
        #   现状里自己带“·”的会从那里断开，因果也一样，只是不丢字；标准写法（带空格的“ · ”）在上头那几条认
        rx('/%s%s<\/b><span class="sz-arct">([^<]*?)·好感 ?(?:Lv\.? ?|)(\d{1,2})(?:级|) ?([^<·]*?)·%s([^<·]*)(?:·([^<]*)|)<\/span><\/div>/g' % (ROW, NAME, GONE),
           PERSON % '$9'),
        # 认不出的（写歪了、只写一句的）：名字加一句，照样排进日记
        rx('/%s([^<]{1,24})<\\/b><span class="sz-arct">([^<]*)<\\/span><\\/div>/g' % ROW,
           '<div class="jd-x"><b class="jd-n">$1</b><span class="jd-now">$2</span></div>'),
        # 外壳：题头（横幅、书名、一句），人物、势力两道小标题（没有的那一道样式藏起来）
        rx('/<div class="sz-nw sz-mods" data-k="%s"><b class="sz-nwt"><i class="sz-ic"><\\/i>%s<\\/b>/g' % (N, N),
           '<div class="jd-book"><div class="jd-head"><b class="jd-t">%s</b><small class="jd-s">一路上碰到的人，走散了也记在这里</small></div>'
           '<i class="jd-h jd-hp">人物</i><i class="jd-h jd-hf">势力</i>' % N),
        # 整块从扩展页挪到同行页里头（在场的人底下，样式排次序）；末尾垫一枚记数的（计数器要排在条目后头才数得全）
        rx('/(<section class="sz-page sz-pane p-party">[\\s\\S]*?<div class="sz-pane-body">)([\\s\\S]*?)(<div class="jd-book">' + IN + ')(?:' + ME + '<\\/div>|<\\/div>'
           '(?=<div class="sz-nw sz-mods"|<\\/ol><\\/details>))/',
           '$1$3<i class="jd-cnt"></i></div>$2'),
        # 没有同行页的回复：留在扩展页，也垫记数的
        rx('/(<div class="jd-book">(?:(?!<i class="jd-cnt">|<section|<div class="sz-nw sz-mods"|<div class="jd-book")[\\s\\S])*?)(?:' + ME + '<\\/div>|<\\/div>(?=<div class="sz-nw sz-mods"|<\\/ol><\\/details>))/',
           '$1<i class="jd-cnt"></i></div>'),
        rx('/^(?=[\\s\\S]*?class="jd-book")/', '<link rel="stylesheet" data-aldran-jd href="%s">' % css_url),
    ]


# 好感十五级分五段配色（1–3 认识、4–6 朋友、7–8 伙伴、9–12 无可取代、13–15 命运相系），势力七档各一色
TIERS = [((1, 2, 3), '#a3916c'), ((4, 5, 6), '#4f86c8'), ((7, 8), '#3a9a73'), ((9, 10, 11, 12), '#cc5778'), ((13, 14, 15), '#c99325')]
ATTS = [('盟友', '#c18d16', 6), ('尊敬', '#8650bd', 5), ('友善', '#47963c', 4), ('认可', '#3a7fc2', 3), ('中立', '#7f8590', 2), ('警戒', '#cf7522', 1), ('敌对', '#ad3129', 0)]
NIC = 12      # 图标横条的格数（gen_jd_art.ICONS 的次序）
IX = {'人物': 7, '势力': 8, '好感': 9, '现状': 10, '因果': 11}


def pos(i):
    return '%.4f%% 0/%d00%% 100%%' % (i * 100 / (NIC - 1), NIC)


S = '.custom-styles .jd-book.jd-book'      # 叠一层类名：本体的 .jg-w（电脑 44px、手机 32px 一列）跟这里同权重时排在后头会赢

CSS = r'''/* 相遇日记（模组）：一本羊皮纸的日记，题头一张横幅；人一条一条照好感排，势力一枚一枚态度蜡封。颜色借大框的，跟着纪走 */
@S@{--jd-ink:#33261a;--jd-ink2:#6e5b3e;--jd-line:rgba(110,91,62,.26);position:relative;display:flex;flex-direction:column;margin:16px 0 8px;padding:0 0 10px;border-radius:12px;overflow:hidden;color:var(--jd-ink);counter-reset:jdp jdf;
  background:radial-gradient(ellipse at 12% 0%,rgba(255,255,255,.55),transparent 55%),radial-gradient(ellipse at 100% 100%,rgba(150,110,60,.18),transparent 60%),linear-gradient(180deg,#f4ecd6,#e7d9b6);
  box-shadow:0 0 0 1px color-mix(in srgb,var(--fm-acc,#c9a86a) 50%,transparent),inset 0 0 0 5px rgba(255,250,235,.35),inset 0 0 40px rgba(120,85,40,.16),0 10px 26px rgba(0,0,0,.38)}
@S@ .jd-head{order:0;position:relative;display:flex;flex-direction:column;justify-content:flex-end;min-height:104px;padding:16px 22px 13px;color:#fff6e0;
  background:linear-gradient(90deg,rgba(22,14,6,.88) 0%,rgba(22,14,6,.58) 36%,rgba(22,14,6,0) 72%),linear-gradient(0deg,rgba(22,14,6,.5) 0%,transparent 45%),url("@BANNER@") center 50%/cover no-repeat;
  border-bottom:1px solid color-mix(in srgb,var(--fm-acc,#c9a86a) 55%,transparent)}
@S@ .jd-t{font-family:var(--fm-serif,serif);font-size:1.45em;font-weight:700;letter-spacing:.22em;text-shadow:0 1px 8px rgba(0,0,0,.7),0 0 16px rgba(240,200,120,.35)}
@S@ .jd-s{margin-top:3px;font-size:.78em;letter-spacing:.08em;opacity:.85;text-shadow:0 1px 4px rgba(0,0,0,.8)}
@S@ .jd-cnt{position:absolute;top:12px;right:14px;padding:2px 11px;border-radius:999px;font-style:normal;font-size:.74em;letter-spacing:.06em;color:#fff3d6;background:rgba(22,14,6,.55);border:1px solid rgba(255,235,190,.3);backdrop-filter:blur(2px)}
@S@ .jd-cnt::before{content:"人物 " counter(jdp) "　势力 " counter(jdf)}
/* 两道小标题：人物（玉石小像）、势力（小旗）；哪一样没有就不出 */
@S@ .jd-h{display:flex;align-items:center;gap:8px;margin:14px 18px 4px;font-style:normal;font-size:.8em;font-weight:800;letter-spacing:.24em;color:#7a5a2a}
@S@ .jd-h::before{content:"";flex:none;width:22px;height:22px;background:url("@ICONS@") @P_人物@}
@S@ .jd-hf::before{background-position:@X_势力@ 0}
@S@ .jd-h::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,rgba(122,90,42,.45),transparent)}
@S@ .jd-hp{order:1}
@S@ .jd-hf{order:30}
@S@:not(:has(.jd-p,.jd-x)) .jd-hp,@S@:not(:has(.jd-f)) .jd-hf{display:none}
/* 一个人一条：左边头像（借本体的立绘表，没有立绘垫名字头一个字），名字和好感，身份，现状（罗盘），因果（红线） */
@S@ .jg-w.jd-p,@S@ .jd-x{counter-increment:jdp}
@S@ .jd-f{counter-increment:jdf}
@S@ .jg-w.jd-p{--jd-tier:#a3916c;display:grid;grid-template-columns:46px minmax(0,1fr) auto;grid-template-rows:auto;column-gap:12px;row-gap:2px;align-items:center;align-content:start;min-width:0;margin:0 14px;padding:10px 6px 11px;border-bottom:1px dashed var(--jd-line)}
@S@ .jd-av{grid-column:1;grid-row:1 / span 4;align-self:start;position:relative;display:grid;place-items:center;width:46px;height:46px;border-radius:50%;font-style:normal;font-family:var(--fm-serif,serif);font-size:19px;font-weight:700;color:#5a4424;
  background:var(--face, none) 0 0/var(--fsz, 300% 300%) no-repeat,radial-gradient(circle at 50% 32%,#fff7e4,#d9c49b);box-shadow:0 0 0 2px #fff8e8,0 0 0 4px var(--jd-tier),0 3px 8px rgba(60,40,10,.35)}
@S@ .jd-av::before{content:attr(data-i);display:var(--init, block)}
@S@ .jg-w.jd-p b.jd-n{grid-column:2;grid-row:1;display:block;min-width:0;margin:0;font-family:var(--fm-serif,serif);font-size:15px!important;font-weight:700!important;line-height:1.4;color:var(--jd-ink)!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:.03em;align-self:center}
@S@ .jd-bond{grid-column:3;grid-row:1;justify-self:end;display:inline-flex;align-items:center;gap:5px;padding:2px 10px 2px 4px;border-radius:999px;font-size:.74em;font-weight:600;line-height:1.35;color:#fff;background:var(--jd-tier);box-shadow:0 1px 3px rgba(60,40,10,.3);white-space:nowrap}
@S@ .jd-bond::before{content:"";flex:none;width:17px;height:17px;background:url("@ICONS@") @P_好感@;filter:drop-shadow(0 0 2px rgba(255,255,255,.6))}
@S@ .jd-bond em{font-style:normal;font-weight:800;margin-right:1px}
@S@ .jg-w.jd-p small.jd-id{grid-column:2 / span 2;grid-row:2;display:block;margin:0;font-size:12px!important;color:var(--jd-ink2)!important;letter-spacing:.02em;white-space:normal}
@S@ .jd-now,@S@ .jd-why{grid-column:2 / span 2;position:relative;display:block;padding-left:21px;font-size:.84em;line-height:1.6;color:var(--jd-ink)}
@S@ .jd-now::before,@S@ .jd-why::before{content:"";position:absolute;left:0;top:.18em;width:16px;height:16px;background:url("@ICONS@") @P_现状@}
@S@ .jd-why::before{background-position:@X_因果@ 0}
@S@ .jd-why{color:#7a3424;font-style:italic}
@S@ .jd-why:empty,@S@ .jd-now:empty{display:none}
@S@ .jg-w.jd-p .jd-now{grid-row:3}
@S@ .jg-w.jd-p .jd-why{grid-row:4}
/* 照好感排：深的在前（order 2 到 16） */
@TIER_ORDER@
/* 走了的、下落不明的 */
@S@ .jg-w.jd-p:is([data-st="已故"],[data-st="阵亡"],[data-st="去世"],[data-st="长眠"]){--jd-tier:#7d7468;opacity:.78}
@S@ .jg-w.jd-p:is([data-st="已故"],[data-st="阵亡"],[data-st="去世"],[data-st="长眠"]) .jd-av{filter:grayscale(1) sepia(.25)}
@S@ .jg-w.jd-p:is([data-st="已故"],[data-st="阵亡"],[data-st="去世"],[data-st="长眠"]) b.jd-n::after{content:" †";color:#7d7468}
@S@ .jg-w.jd-p:is([data-st="下落不明"],[data-st="失踪"],[data-st="失联"]) .jd-av{filter:saturate(.35) brightness(.92)}
@S@ .jg-w.jd-p:not([data-st=""]) .jd-now{color:#7d4a2a;font-weight:600}
/* 认不出的那一行 */
@S@ .jd-x{order:17;display:block;margin:0 14px;padding:9px 6px;border-bottom:1px dashed var(--jd-line)}
@S@ .jd-x b.jd-n{display:block;font-family:var(--fm-serif,serif);font-weight:700;color:var(--jd-ink)}
@S@ .jd-x .jd-now{padding-left:0}
@S@ .jd-x .jd-now::before{content:none}
/* 一个势力一条：左边态度蜡封，名字和态度，身份、功勋债务、因果 */
@S@ .jd-f{--jd-att:#7f8590;display:grid;grid-template-columns:42px minmax(0,1fr) auto;column-gap:12px;row-gap:2px;align-items:center;align-content:start;margin:0 14px;padding:10px 6px 11px;border-bottom:1px dashed var(--jd-line)}
@S@ .jd-seal{grid-column:1;grid-row:1 / span 4;align-self:start;width:42px;height:42px;background:url("@ICONS@") 0 0/@NIC@00% 100% no-repeat;filter:drop-shadow(0 2px 3px rgba(60,40,10,.35))}
@S@ .jd-f b.jd-n{grid-column:2;grid-row:1;min-width:0;font-family:var(--fm-serif,serif);font-weight:700;font-size:1.02em;color:var(--jd-ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@S@ .jd-att{grid-column:3;grid-row:1;justify-self:end;padding:2px 11px;border-radius:999px;font-size:.74em;font-weight:700;letter-spacing:.12em;color:#fff;background:var(--jd-att);box-shadow:0 1px 3px rgba(60,40,10,.3)}
@S@ .jd-f small.jd-id{grid-column:2 / span 2;grid-row:2;font-size:.78em;color:var(--jd-ink2)}
@S@ .jd-f .jd-now{grid-row:3}
@S@ .jd-f .jd-why{grid-row:4}
@ATT_CSS@
/* 放在同行页：在场的人在上头，日记排在底下 */
.custom-styles .p-party .sz-pane-body:has(> .jd-book){display:flex;flex-direction:column}
.custom-styles .p-party .sz-pane-body:has(> .jd-book) > *{flex-shrink:0}
.custom-styles .p-party .sz-pane-body > .jd-book{order:99;margin-top:20px}
/* 扩展页被搬空了，页签藏起来 */
/* 12-07 原来只看扩展页里还有没有别的模组的块；模组的行后头跟着一段话、相遇日记留在扩展页时，页签藏了那些字就点不到了。改成扩展页里一样东西都不剩才藏 */
.custom-styles .rili-markdown-renderer:has(.jd-book):not(:has(.p-mod .sz-pane-body > *)) .sz-tab.t-mod{display:none!important}
/* 手机：横幅换小图，头像小一号 */
@media (max-width:640px){
@S@ .jd-head{min-height:84px;padding:12px 16px 10px;background-image:linear-gradient(90deg,rgba(22,14,6,.88) 0%,rgba(22,14,6,.55) 45%,rgba(22,14,6,0) 80%),linear-gradient(0deg,rgba(22,14,6,.5) 0%,transparent 45%),url("@BANNER_M@")}
@S@ .jd-t{font-size:1.25em}
@S@ .jg-w.jd-p{grid-template-columns:40px minmax(0,1fr) auto;column-gap:10px;margin:0 10px}
@S@ .jd-av{width:40px;height:40px;font-size:16px}
@S@ .jd-f{grid-template-columns:36px minmax(0,1fr) auto;margin:0 10px}
@S@ .jd-seal{width:36px;height:36px}
@S@ .jd-h{margin:12px 12px 4px}
}
'''


def build_css(A):
    tier = []
    for lvs, c in TIERS:
        tier.append('%s .jg-w.jd-p:is(%s){--jd-tier:%s}' % (S, ','.join('[data-lv="%d"]' % v for v in lvs), c))
    for lv in range(1, 16):
        tier.append('%s .jg-w.jd-p[data-lv="%d"]{order:%d}' % (S, lv, 17 - lv))
    att = []
    for i, (nm, c, idx) in enumerate(ATTS):
        att.append('%s .jd-f[data-a="%s"]{--jd-att:%s;order:%d}' % (S, nm, c, 31 + i))
        att.append('%s .jd-f[data-a="%s"] .jd-seal{background-position:%.4f%% 0}' % (S, nm, idx * 100 / (NIC - 1)))
    css = CSS.replace('@TIER_ORDER@', '\n'.join(tier)).replace('@ATT_CSS@', '\n'.join(att))
    for k, i in IX.items():
        css = css.replace('@P_%s@' % k, pos(i) + ' no-repeat').replace('@X_%s@' % k, '%.4f%%' % (i * 100 / (NIC - 1)))
    return (css.replace('@S@', S).replace('@NIC@', str(NIC))
            .replace('@BANNER@', A['banner']).replace('@BANNER_M@', A['banner_m']).replace('@ICONS@', A['icons']))


ARTDIR = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '相遇日记', 'web')
GH = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '图床', 'gh_st9_jd.json')
NAMES = {'banner': 'jd_banner.webp', 'banner_m': 'jd_banner_m.webp', 'icons': 'jd_icons.webp'}


def art_urls(local):
    if local:
        return {k: 'file:///' + os.path.join(ARTDIR, v).replace('\\', '/') for k, v in NAMES.items()}
    man = json.load(open(GH, encoding='utf-8'))
    A = {}
    for k, v in NAMES.items():
        if v not in man:
            raise SystemExit('图床清单里没有 %s（先 gh_img_up.py st9_jd）' % v)
        A[k] = man[v]['url']
    return A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-07d')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    a = ap.parse_args()
    css = build_css(art_urls(a.local))
    sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
    fn = 'aldran_jd_%s.css' % sha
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
        url = '@JD_CSS@'
    import jd_lore
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': jd_lore.entries()},
           'assistantRegexReplace': regexes(url), 'injectStyles': '', 'voices': []}
    import safe_regex_py      # 平台的 safe-regex 检查，过不了的整条不用，这里拦住
    safe_regex_py.check_card(mod)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, '奥尔德兰模组_相遇日记_%s%s.json' % (a.ver, '_本地测' if a.local else ''))
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('样式', fn, len(css.encode('utf-8')), '字节｜', url[:90])
    print('模组', out, os.path.getsize(out) // 1024, 'KB｜世界书', len(mod['prompt']['lorebook']), '条｜正则', len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
