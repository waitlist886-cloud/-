#!/usr/bin/env python3
# 12-09 模组「作弊器」：玩家装上以后可以让命运骰的最终结果偏向主角。
# 用户：“有玩家反馈希望能够让骰子简单一些，自己太倒霉了每次都是1或者很低的数字，想要通过修正作弊也做不到。
#   所以我想看下你能不能帮我做个功能性的dlc，就是玩家搭载后可以调节骰子的最终检定，比如无条件提升一档（上限大成功）
#   或者每次都是大成功/大失败，一个小小的作弊器”
#
# 骰子照旧是平台掷的，点数、骰印一个不改（本体「稳·骰印」「稳·判对骰」照样管用），作弊器只挪掷出来以后的结果。
# 骰点给的结果从坏到好五级（主提示词「检定与命运骰」）：大失手 1、坏一档 2 到 5、照定 6 到 15、好一档 16 到 19、大成功 20。
#   顺风 往好处挪一级（到大成功为止）；保底 低于照定的算照定；必成 一律大成功；必败 一律大失手；关 照常。
#   只管主角：主角出手的照这样挪，冲着主角来的检定（主角在 §判 的右边、应对方那一格）对方那一下反着挪。规矩在 zb_lore.py。
#
# 模型写的：底座多一格 `· 作弊 顺风`；§判 被挪动过的那一行，结果栏写成 `打实〔顺风〕`。
# 显示（本体之后接手）：
#   1. 结果栏带〔档名〕的检定面板：档名挪到 data-ch，结果词照常（绶带、演出模组的印都认得），面板角上盖一枚「作弊 · 顺风」的印
#   2. 档位尺上那一格（--s）、那一格的字、骰旁那一句照作弊挪过以后的算：骰子那一颗照真的点数画，骰旁写“2 到 5 · 坏一档 → 作弊·顺风：照定”
#      主角在右边（jg-pc 挂在 .jg-w.r 上）的，照对方那一下反着挪；骰出 1、20 那一身的演出，挪走了的把面板那一层收掉（骰子本身照旧裂、照旧亮）
#   3. 页头日期那一行末尾一枚小签「作弊·顺风」（底座里写着作弊、不是关的时候）
#
#   python -I -X utf8 底稿/作弊器/zb_mod.py [--push] [--ver 12-09] [--local]
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
FRAME = os.path.join(ROOT, '底稿', '状态栏', '大框')
sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', '外链样式'))
sys.path.insert(0, FRAME)
sys.path.insert(0, HERE)
OUT = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
CSSOUT = os.path.join(ROOT, '底稿', '状态栏', '外链样式', 'out')
MAN = os.path.join(HERE, 'zb_manifest.json')

MODES = ['顺风', '保底', '必成', '必败']
OB, CB = '[〔【\\[（(]', '[〕】\\]）)]'
MODE_RX = '(?:' + '|'.join(MODES) + ')'


def rx(regex, rep):
    return {'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': regex, 'replaceString': rep}


def regexes(css_url):
    R = []
    # 1. 结果栏带〔档名〕的面板：档名挪到 data-ch（插在 class 后头，演出模组认 `<div class="sz-judge" …data-o="词">` 照样认得），面板里垫一枚印
    R.append(rx('/<div class="sz-judge([^"]{0,12})"([^>]{0,240}?) data-o="([^"<>〔【\\[（(]{1,10}?) ?' + OB + '(' + '|'.join(MODES) + ')' + CB + '">/g',
                '<div class="sz-judge$1" data-ch="$4"$2 data-o="$3"><i class="zb-st"></i>'))
    # 绶带上的字去掉〔档名〕
    R.append(rx('/(<span class="jg-rb"><b>[^<〔【\\[（(]{1,10}?) ?' + OB + MODE_RX + CB + '/g', '$1'))
    # 2. 页头日期那一行末尾（时段词后头）一枚小签；底座那一格在页头点开以后的「档位」里，往后看认它
    R.append(rx('/(<span class="sz-tod">[^<]{0,24}<\\/span>)(?=[\\s\\S]{0,8000}?作弊[ ：:]{0,2}(' + '|'.join(MODES) + '))/',
                '$1<i class="zb-chip" data-ch="$2"></i>'))
    # 3. 插样式
    R.append(rx('/^(?=[\\s\\S]*?zb-(?:st|chip))/', '<link rel="stylesheet" data-aldran-zb href="%s">' % css_url))
    return R


# ---- 样式 ----
S = '.custom-styles .rili-markdown-renderer:has(.sz-hud)'
# 骰点分五级（照定那一级里另分出“没掷骰”，骰旁那一句不一样）
GROUPS = [
    (0, ['1', '01'], '1 · 大失手'),
    (1, ['2', '3', '4', '5', '02', '03', '04', '05'], '2 到 5 · 坏一档'),
    (2, [str(n) for n in range(6, 16)] + ['06', '07', '08', '09'], '6 到 15 · 照定'),
    (2, [''], '照实力直接判'),
    (3, ['16', '17', '18', '19'], '16 到 19 · 好一档'),
    (4, ['20'], '20 · 大成功'),
]
RUNG = ['大失手', '坏一档', '照定', '好一档', '大成功']
SHIFT = [-1, -1, 0, 1, 1]
TIERS = ['几乎不可能', '不利', '五五', '有利', '稳']
ACT = {'顺风': lambda r: min(4, r + 1), '保底': lambda r: max(2, r), '必成': lambda r: 4, '必败': lambda r: 0}
DEF = {'顺风': lambda r: max(0, r - 1), '保底': lambda r: min(2, r), '必成': lambda r: 0, '必败': lambda r: 4}
SIDES = [('act', ':not(:has(.jg-w.r.jg-pc))', ACT, ''), ('def', ':has(.jg-w.r.jg-pc)', DEF, '对方')]


def dsel(ds):
    return ':is(%s)' % ','.join('[data-d="%s"]' % d for d in ds)


def build_css():
    o = ['/* 作弊器（模组）：命运骰照真的点数画，档位尺、骰旁那一句、绶带照作弊挪过以后的结果；面板角上一枚印，页头一枚小签 */']
    w = o.append
    J = S + ' .sz-judge'
    # 印
    w(J + '>.zb-st{position:absolute;left:14px;top:-13px;z-index:6;display:inline-flex;align-items:center;gap:6px;padding:2px 11px 3px 9px;border:2px solid currentColor;border-radius:7px;'
      'color:var(--zb-c,#f2c96b);background:rgb(22 16 40 / .88);box-shadow:0 0 0 1px rgb(0 0 0 / .35),0 0 16px color-mix(in srgb, currentColor 45%, transparent);'
      'font-family:var(--fm-serif,serif);font-size:13px;font-weight:800;line-height:1.3;letter-spacing:.16em;white-space:nowrap;pointer-events:none;transform:rotate(-6deg);'
      'animation:zb-stamp .38s cubic-bezier(.2,1.5,.4,1) 2.2s both}')
    w(J + '>.zb-st::before{content:"作弊";font-size:11px;letter-spacing:.2em;opacity:.8}')
    for m in MODES:
        w(J + '[data-ch="%s"]>.zb-st::after{content:"%s"}' % (m, m))
    w(J + '[data-ch="必败"]{--zb-c:#ef6a62}')
    w('@keyframes zb-stamp{0%{opacity:0;transform:rotate(-6deg) scale(1.9)}60%{opacity:1;transform:rotate(-6deg) scale(.92)}100%{opacity:1;transform:rotate(-6deg) scale(1)}}')
    # 档位尺：先把各格落定的那个字清掉，再照挪过以后的那一格写
    w(J + '[data-ch][data-ch] .jg-tr>i:not(.jg-pt)::after{content:none}')
    land = {f: [] for f in range(1, 6)}
    for side, ssel, fn, who in SIDES:
        for m in MODES:
            for r, ds, base in GROUPS:
                r2 = fn[m](r)
                sel = J + '[data-ch="%s"]%s%s' % (m, dsel(ds), ssel)
                dc = '' if r2 == r else (';--jg-dc:#f2c96b' if r2 > r else ';--jg-dc:#ee7362')
                w('%s{--s:%d%s}' % (sel, SHIFT[r2], dc))
                txt = base + (' → 作弊·%s：%s%s' % (m, who, RUNG[r2]) if r2 != r else ' · 作弊·%s 没挪动' % m)
                w('%s .jg-dn::after{content:"%s"}' % (sel, txt))
                for t in range(1, 6):
                    f = min(5, max(1, t + SHIFT[r2]))
                    land[f].append(J + '[data-ch="%s"][data-t="%s"]%s%s .jg-tr .t%d::after' % (m, TIERS[t - 1], dsel(ds), ssel, f))
                # 骰出 1、20 那一身面板上的演出：挪走了的收掉（骰子自己照旧裂、照旧亮，那是真掷出来的）
                if r == 0 and r2 >= 1:
                    w('%s{animation:sz-jg-enter .5s cubic-bezier(.2,.9,.3,1) both}' % sel)
                    w('%s .jg-fl::before,%s .jg-fl::after{background:none;box-shadow:none;animation:none}' % (sel, sel))
                    w('%s .jg-pt::before{content:none}' % sel)
                if r == 4 and r2 <= 3:
                    w('%s .jg-fl::before,%s .jg-fl::after{background:none;box-shadow:none;animation:none}' % (sel, sel))
                    w('%s .jg-pt::before{content:none}' % sel)
                # 挪到大成功、大失手的（骰子本来不是 20、1）：指针那一圈照大成功、大失手的光
                if r2 == 4 and r != 4:
                    w('%s .jg-pt::before{content:"";position:absolute;inset:0;border-radius:9px;box-shadow:0 0 0 2px #ffe9a8, 0 0 22px #ffd36e, inset 0 0 14px rgb(255 214 110 / .5);opacity:0;animation:sz-jg-fade .25s ease-out 1.75s both}' % sel)
                if r2 == 0 and r != 0:
                    w('%s .jg-pt::before{content:"";position:absolute;inset:0;border-radius:9px;box-shadow:0 0 0 2px #e0685a, 0 0 16px rgb(216 40 28 / .7), inset 0 0 12px rgb(216 40 28 / .35);opacity:0;animation:sz-jg-fade .25s ease-out 1.75s both}' % sel)
    for f in range(1, 6):
        w(','.join(land[f]) + '{content:"%s"}' % TIERS[f - 1])
    # 页头的小签
    w(S + ' .zb-chip{display:inline-flex;align-items:center;flex:none;align-self:center;margin:0 0 0 10px;padding:1px 9px 2px;border:1px solid color-mix(in srgb, var(--zb-c,#f2c96b) 70%, transparent);border-radius:999px;'
      'color:var(--zb-c,#f2c96b);background:rgb(22 16 40 / .55);font-size:11px;font-weight:700;line-height:1.5;letter-spacing:.12em;white-space:nowrap;font-style:normal}')
    for m in MODES:
        w(S + ' .zb-chip[data-ch="%s"]::before{content:"作弊·%s"}' % (m, m))
    w(S + ' .zb-chip[data-ch="必败"]{--zb-c:#ef6a62}')
    w('@media (max-width:639px){' + S + ' .zb-chip{margin:0 0 0 8px;padding:0 6px 1px;font-size:10px;letter-spacing:.04em}' + J + '>.zb-st{left:10px;top:-12px;font-size:12px}}')
    w('@media (prefers-reduced-motion:reduce){' + J + '>.zb-st{animation:none}}')
    return '\n'.join(o) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-09')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    a = ap.parse_args()
    css = build_css()
    sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
    fn = 'aldran_zb_%s.css' % sha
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
        url = '@ZB_CSS@'
    import zb_lore
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': zb_lore.entries()},
           'assistantRegexReplace': regexes(url), 'injectStyles': '', 'voices': []}
    import safe_regex_py      # 平台的 safe-regex 检查，过不了的整条不用，这里拦住
    safe_regex_py.check_card(mod)
    for r in mod['assistantRegexReplace']:
        assert re.match(r'^/(.*)/([a-z]*)$', r['regex'], re.S), r['regex'][:60]
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, '奥尔德兰模组_作弊器_%s%s.json' % (a.ver, '_本地测' if a.local else ''))
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('样式', fn, len(css.encode('utf-8')), '字节｜', url[:90])
    print('模组', out, os.path.getsize(out) // 1024, 'KB｜世界书', len(mod['prompt']['lorebook']), '条｜正则', len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
