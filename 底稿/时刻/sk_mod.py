#!/usr/bin/env python3
# 12-07 模组「时刻」（群里羽毛提灯怕在月银纪随手做点事把后世弄没；用户的点子：“历史上绝对的时间点，几乎不可违逆的【时刻】”，方向稿 根目录 时刻DLC_方向稿.md，用户回“时刻的ok”）。
# 世界书在 sk_lore.py（核心规矩常亮一条、五张小单子、各纪时刻条）。这里是显示：模型有事的那一轮在 §记忆 前头写
#   §MOD｜时刻｜兆｜刻名｜兆头一句
#   §MOD｜时刻｜临｜刻名｜纪年｜落下来的是什么，一句｜主角 在场
#   §MOD｜时刻｜过｜刻名｜如常／补位／改写｜一句
#   §MOD｜时刻｜世界线｜大势 一句｜改写 一句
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


def regexes(css_url):
    # 平台给显示正则过一道 safe-regex：一条至多 25 个量词，量词不套量词。可有可无的写 (?:X|)。出模组时自动核（safe_regex_py）
    syn = lambda words, to: rx('/(' + SP + ')(?:' + words + r')<\/b>/g', '$1' + to + '</b>')
    return [
        rx(r'/(data-[mk]="|<span class="sz-modn">|<i class="sz-ic"><\/i>)(?:历史|命运|世界|)时刻(?:面板|栏|记录|)(?=[" <])/g', '$1时刻'),
        rx('/(' + SP + ') +/g', '$1'),
        syn('兆头|预兆|征兆|前兆', '兆'), syn('降临|落下|来临|到来|临近|至', '临'), syn('已过|过后|之后|过去', '过'), syn('世界线变动|世界线收束|世界线分歧|分歧|变动', '世界线'),
        # 兆
        rx('/' + row('兆') + r'([^<]*?) · ([^<]*)' + EOL + '/g', OMEN % ('$1', '$2')),
        rx('/' + row('兆') + r'([^<]*)' + EOL + '/g', OMEN % ('$1', '')),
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
        rx(r'/(<div class="sz-nw sz-mods" data-k="时刻"><div class="sk-box">[\s\S]*?)<\/div>(?=' + END + ')/g', '$1<i class="sk-be"></i></div></div>'),
        # 整块从扩展页挪到正文页的地名牌前头（没有正文的回复留在扩展页）
        rx(r'/(<div class="sz-sec">[\s\S]*?)<div class="sz-nw sz-mods" data-k="时刻">(<div class="sk-box">[\s\S]*?<\/div>)<\/div>(?=' + END + ')/', '$2$1'),
        # 载样式
        rx(r'/^(?=[\s\S]*?class="sz-hud")/', '<link rel="stylesheet" data-aldran-sk href="%s">' % css_url),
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
@Y@ .sk-box{display:block;margin:2px 0 6px;text-indent:0;text-align:left}
@Y@ .sk-box:not(:has(.sk-omen,.sk-fall,.sk-past,.sk-line,.sk-raw)){display:none}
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
/* 扩展页被搬空了，页签藏起来；没有正文的回复，这一块留在扩展页，本体那一层不排格子 */
.custom-styles .rili-markdown-renderer:has(.sz-prose > .sk-box):not(:has(.p-mod .sz-mods)) .sz-tab.t-mod{display:none!important}
.custom-styles .p-mod .sz-mods[data-k="时刻"]{display:block}
@media (prefers-reduced-motion:reduce){@Y@ :is(.sk-box *,.sk-box *::before,.sk-box *::after){animation:none!important}}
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
}
'''


def build_css():
    return CSS.replace('@Y@', Y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-07')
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
