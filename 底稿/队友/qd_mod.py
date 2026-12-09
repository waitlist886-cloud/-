#!/usr/bin/env python3
# 12-08e 模组「队友能力簿」：同行的队友每人一本完整的能力簿，跟主角的成长与伟业同一个规格。
# 用户：“要不要给旅伴的面板也做成和玩家同样规格的完整伟业和能力簿”→“我觉得不如做成一个开关，全量和轻量队友状态栏”
#   →“做成一个dlc搭载后覆盖已有的状态栏正则会不会好一点？”→“就这样分”。本体照旧是轻量（§角色细 的命星·能力、职业能力两行），装了这个模组是全量。
#
# 记录行（模型写，世界书那一条 qd_lore.py 教它）：每一位同行的队友一组，从「伟业」那一行起，同一个人的几行连着写：
#   §MOD｜队友｜全名｜伟业｜位阶→下一位阶｜LVL a/b｜门槛
#   §MOD｜队友｜全名｜命星|Art|Passive|Active|Skill|职业能力｜……（各栏照骨架⑥主角那几行）
#   §MOD｜队友｜全名｜心得｜名、名×2
#   §MOD｜队友｜全名｜突破印记｜名(稀有度)·位阶｜一句
# 本体把每一行展开成 <div class="sz-nw sz-card" data-k="MOD" data-m="队友"><b class="sz-nwt"><span class="sz-modn">队友 · </span>全名</b><span class="sz-arct">类 · 格 · 格</span></div>，
# 整组包在 <div class="sz-nw sz-mods" data-k="队友">…<i class="sz-me"></i></div> 里（扩展页）。模组的正则在本体之后接手：
#   1. 一个人的几行认成一组（同名的下一行记 data-c，名字换了就是新的一组），每组开一本书（书签七枚，跟主角的技能书一样，单选组按人名分开）
#   2. 每一行还原成本体认得的 §能力｜……、§伟业｜心得｜……、§伟业｜突破印记｜……，再套本体同名的那几条规则（从 rules_frame.json 照名字抄），画成跟主角一样的条目
#   3. 每本书挪进同行页里那个人的卡（认 data-full，认不上再认 data-portrait），当成「能力」那一栏；找不到人的留在扩展页，书头写着名字
#   4. 样式：主角的技能书在宽屏上是左列表、右详情；挪进人物卡以后一律用窄屏那一版（列表，点开在条目底下展开），照 frame.css 窄屏那几条抄
# 要本体 12-07d 以后（每一块模组记录末尾有 sz-me 记号）。本体的条目、技能书规则改了，重跑这一支出新版。
#
#   python -I -X utf8 底稿/队友/qd_mod.py [--push] [--ver 12-09] [--local]
import argparse
import hashlib
import io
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
MAN = os.path.join(HERE, 'qd_manifest.json')
N = '队友'

MODN = '<span class="sz-modn">%s · <\\/span>' % N
ROW = '<div class="sz-nw sz-card" data-k="MOD" data-m="%s"><b class="sz-nwt">' % N + MODN
ROWC = '<div class="sz-nw sz-card" data-k="MOD" data-m="%s" data-c="1"><b class="sz-nwt">' % N + MODN
ROWC_OUT = '<div class="sz-nw sz-card" data-k="MOD" data-m="%s" data-c="1"><b class="sz-nwt"><span class="sz-modn">%s · </span>' % (N, N)
WHO = '([^<]{1,20})'      # 本体 MOD 那一条第二栏至多二十个字
CLOSE = '</div></div><i class="qd-bend"></i></div>'      # 收 sz-abs、sz-book，垫书尾记号，收 qd-book
BEND = '<i class="qd-bend"><\\/i><\\/div>'
# 照名字从本体抄的规则（次序照本体）：能力各行画成条目，心得拆开画成徽章，突破印记画成卡，最后去掉 ⓔ
COPY = ['星页·未觉醒', '星页·Art', '星页·Skill', '星页·卡', '星页·小标·拆', '星页·小标·认', '星页·用法',
        '能力', '能力·无', '能力·四栏', '能力·三栏', '能力·空', '心得·拆', '突破印记',
        '拆行·顿号', '拆行·去记号', '心得·一枚', '并块']


def rx(regex, rep):
    return {'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': regex, 'replaceString': rep}


def frame_rules():
    rules = json.load(io.open(os.path.join(FRAME, 'rules_frame.json'), encoding='utf-8'))
    by = {}
    for r in rules:
        by.setdefault(r['name'], r)
    marks = None
    for r in rules:
        s = r['replaceString']
        if '<div class="sz-marks">' in s:
            marks = s[s.index('<div class="sz-marks">'):s.index('<div class="sz-abs">')]
            break
    assert marks and marks.count('name="sz-ac"') == 7, ('书签那一段没找到', marks and marks[:80])
    miss = [n for n in COPY if n not in by]
    assert not miss, ('本体里没有这几条', miss)
    for n in COPY:
        assert not re.search(r'@[A-Z_]+@', by[n]['regex'] + by[n]['replaceString']), ('抄的规则里还有占位', n)
    return by, marks


def regexes(css_url):
    by, marks = frame_rules()
    book_open = '<div class="sz-book">' + marks.replace('name="sz-ac"', 'name="qd-ac-$1"') + '<div class="sz-abs"><b class="sz-chap"></b>'
    head = '<div class="qd-book" data-who="$1"><b class="qd-who">$1</b>'
    R = []
    # 箭头：本体把记录行末尾那一截里的 → 换成了 <i class="sz-ar"></i>（「记忆·箭头」认的是所有 </span></div> 收尾的行），只在这几行里换回字，一行至多两个
    for _ in range(2):
        R.append(rx('/(' + MODN + '[^<]{1,20}<\\/b><span class="sz-arct">[^<]*)<i class="sz-ar"><\\/i>/g', '$1→'))
    # 同一个人的下一行记 data-c="1"（跑两遍：一遍只认得每两行里的一对）
    for _ in range(2):
        R.append(rx('/(' + MODN + WHO + '<\\/b><span class="sz-arct">[^<]*<\\/span><\\/div>)' + ROW + '\\2<\\/b>/g', '$1' + ROWC_OUT + '$2</b>'))
    # 外壳：开头垫一本空书（头一组开书时先收它，收尾时拿掉），末尾收最后一本
    R.append(rx('/<div class="sz-nw sz-mods" data-k="%s"><b class="sz-nwt"><i class="sz-ic"><\\/i>%s<\\/b>/g' % (N, N),
                '<div class="qd-wrap"><div class="qd-dummy"><div><div>'))
    R.append(rx('/(<div class="qd-wrap">(?:(?!<i class="sz-me">)[\\s\\S])*?)<i class="sz-me"><\\/i><\\/div>/g',
                '$1' + CLOSE + '<i class="qd-end"></i></div>'))
    # 一组的头一行开书：头一行是「伟业」的，伟业那一行画在书头；不是的，书头不画，这一行照旧当一行条目
    R.append(rx('/' + ROW + WHO + '<\\/b><span class="sz-arct">伟业 · ([^<]*)<\\/span><\\/div>/g',
                CLOSE + head + '<div class="qd-goal">$2</div>' + book_open))
    R.append(rx('/' + ROW + WHO + '<\\/b>/g', CLOSE + head + book_open + ROWC_OUT + '$1</b>'))
    # 伟业那一行没写在头一个的：画在书里
    R.append(rx('/' + ROWC + '[^<]{1,20}<\\/b><span class="sz-arct">伟业 · ([^<]*)<\\/span><\\/div>/g', '<div class="qd-goal qd-gin">$1</div>'))
    R.append(rx('/<div class="qd-goal( qd-gin|)">([^<→·]{1,8})→([^<·]{1,12}) · LVL ?(\\d{1,3}) ?[\\/／] ?(\\d{1,3})(?: · ([^<]*)|)<\\/div>/g',
                '<div class="qd-goal$1" style="--v:$4;--m:$5"><span class="qd-rk"><b>$2</b><i></i><b>$3</b></span>'
                '<span class="qd-lv"><small>LVL</small>$4<em> / $5</em></span><span class="qd-trk"></span><em class="qd-gate">$6</em></div>'))
    # 每一行还原成本体认得的那一行（格子之间本体换成了“ · ”，换回竖线），再套本体的规则
    R.append(rx('/' + ROWC + '[^<]{1,20}<\\/b><span class="sz-arct">(命星|Art|技艺|Passive|Active|Skill|技能|职业能力) · ([^<]*)<\\/span><\\/div>/g',
                '\n§能力｜$1｜$2ⓨ\n'))
    R.append(rx('/' + ROWC + '[^<]{1,20}<\\/b><span class="sz-arct">心得 · ([^<]*)<\\/span><\\/div>/g', '\n§伟业｜心得｜$1\n'))
    R.append(rx('/' + ROWC + '[^<]{1,20}<\\/b><span class="sz-arct">突破印记 · ([^<]*)<\\/span><\\/div>/g', '\n§伟业｜突破印记｜$1ⓨ\n'))
    R.append(rx('/ · (?=[^\\n]*ⓨ$)/gm', '｜'))
    R.append(rx('/ⓨ$/gm', ''))
    for n in COPY:
        R.append(rx(by[n]['regex'], by[n]['replaceString']))
    # 本体的规则认不出的（写歪了的）：一行字
    R.append(rx('/^§(?:能力|伟业)｜([^\\n]*)$/gm', '<div class="sz-f sz-row"><span>$1</span></div>'))
    R.append(rx('/^§得 ([^\\n]*)$/gm', '<div class="sz-f sz-row"><span>$1</span></div>'))
    R.append(rx('/<div class="qd-dummy"><div><div>\\s*<\\/div><\\/div><i class="qd-bend"><\\/i><\\/div>/g', ''))
    # 挪进同行页里那个人的卡，放在页签后头，当成「能力」那一栏（样式排到别的栏后头）。一条挪一本，人多跑几遍；先认全名，认不上再认短名
    mv = ('/(<div class="sz-npc"[^>]{0,200}? data-full="([^"]{1,40})"[^>]{0,80}>(?:(?!<div class="sz-npc" )[\\s\\S])*?'
          '<div class="sz-nts">(?:(?!<\\/div>)[\\s\\S])*<\\/div>)([\\s\\S]*?)<div class="qd-book" data-who="\\2">([\\s\\S]*?' + BEND + ')/')
    for _ in range(6):
        R.append(rx(mv, '$1<div class="sz-nc qd-book qd-in" data-t="能力" data-k="能力簿" data-who="$2">$4$3'))
    mv2 = ('/(<div class="sz-npc" data-portrait="([^"]{1,20})"[^>]{0,200}>(?:(?!<div class="sz-npc" )[\\s\\S])*?'
           '<div class="sz-nts">(?:(?!<\\/div>)[\\s\\S])*<\\/div>)([\\s\\S]*?)<div class="qd-book" data-who="(\\2(?:·[^"]{1,30}|))">([\\s\\S]*?' + BEND + ')/')
    for _ in range(4):
        R.append(rx(mv2, '$1<div class="sz-nc qd-book qd-in" data-t="能力" data-k="能力簿" data-who="$4">$5$3'))
    R.append(rx('/<div class="qd-wrap">\\s*<i class="qd-end"><\\/i><\\/div>/g', ''))
    R.append(rx('/^(?=[\\s\\S]*?qd-book)/', '<link rel="stylesheet" data-aldran-qd href="%s">' % css_url))
    return R


# ---- 样式 ----
P = '.rili-markdown-renderer:has(.sz-hud) '
S = '.custom-styles .rili-markdown-renderer:has(.sz-hud)'
B = S + ' .qd-book.qd-book'
# 主角的技能书在窄屏上的样子（frame.css 里 @media (max-width:1099px) 那几条），挪进人物卡以后一律照这一版
NARROW = ['.sz-ab .sz-nm', '.sz-hx', '.sz-hx::after', '.sz-book', '.sz-marks', '.sz-cat', '.sz-cat i', '.sz-cat b', '.sz-abs', '.sz-chap',
          '.sz-abs .sz-row', '.sz-abs .sz-tip', '.sz-abs .sz-ab>.sz-face', '.sz-abs .sz-it>.sz-face::before', '.sz-abs .sz-tip .sp-ch.big']


def narrow_css():
    css = io.open(os.path.join(FRAME, 'frame.css'), encoding='utf-8').read()
    got = {}
    for m in re.finditer(r'@media \(max-width:1099px\)\{', css):
        i = j = m.end()
        depth = 1
        while depth and j < len(css):
            depth += {'{': 1, '}': -1}.get(css[j], 0)
            j += 1
        for sel, decl in re.findall(r'([^{}]+)\{([^{}]*)\}', css[i:j - 1]):
            sel = sel.strip()
            if sel.startswith(P) and sel[len(P):] in NARROW:
                got[sel[len(P):]] = decl
    miss = [k for k in NARROW if k not in got]
    assert not miss, ('frame.css 窄屏那几条找不到', miss)
    return '\n'.join('%s %s{%s}' % (B, k, got[k]) for k in NARROW)


CSS = r'''/* 队友能力簿（模组）：同行页里每一位队友一本能力簿，跟主角的技能书同一套条目，样子照主角的技能书在窄屏上那一版 */
@NARROW@
/* 点开的那一枚才在条目底下展开（主角那本宽屏上悬停、默认摆头一枚，挪进人物卡以后不要） */
@B@ .sz-abs .sz-it:not(:has(>.sz-face input:checked)) .sz-tip{display:none!important}
@B@ .sz-abs>.sz-nw.sz-card{grid-column:1 / -1}
@B@ .sz-book{margin:4px 0 6px}
/* 书头：位阶到下一位阶、LVL 条、这一道门槛 */
@B@ .qd-goal{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;column-gap:10px;row-gap:5px;margin:0 2px 12px;padding:10px 14px 11px;border-radius:10px;color:#2f2415;
  background:radial-gradient(ellipse at 10% 0%,rgba(255,255,255,.5),transparent 60%),linear-gradient(180deg,#f3ead2,#e4d5b1);box-shadow:inset 0 0 0 1px rgba(122,90,42,.35),0 4px 12px rgba(0,0,0,.22)}
@B@ .qd-goal.qd-gin{grid-column:1 / -1;margin:2px 0 8px}
@B@ .qd-rk{grid-column:1 / 3;display:inline-flex;align-items:center;gap:8px;font-family:var(--fm-serif,serif);font-size:15px;font-weight:700;letter-spacing:.1em}
@B@ .qd-rk b{font-weight:700!important;color:#2a1a0c!important}
@B@ .qd-rk b:last-child{color:#7a2e1d!important}
@B@ .qd-rk i{position:relative;display:block;width:30px;height:1px;background:#8a6a3a}
@B@ .qd-rk i::after{content:"";position:absolute;right:-1px;top:-3px;border:3.5px solid transparent;border-left:6px solid #8a6a3a;border-right:0}
@B@ .qd-lv{grid-column:3;justify-self:end;font-family:var(--fm-serif,serif);font-size:16px;font-weight:700;color:#2a1a0c;white-space:nowrap}
@B@ .qd-lv small{margin-right:4px;font-size:11px;letter-spacing:.08em;color:#8a6a3a}
@B@ .qd-lv em{font-style:normal;font-size:12px;font-weight:600;color:#8a6a3a}
@B@ .qd-trk{grid-column:1 / -1;position:relative;height:5px;border-radius:3px;overflow:hidden;background:rgba(122,90,42,.18)}
@B@ .qd-trk::before{content:"";position:absolute;left:0;top:0;bottom:0;width:calc(var(--v,0) / var(--m,1) * 100%);max-width:100%;border-radius:3px;background:linear-gradient(90deg,#b8893e,#e7c77f)}
@B@ .qd-gate{grid-column:1 / -1;font-style:normal;font-size:12.5px;line-height:1.6;color:#5e4a2c}
@B@ .qd-gate:empty{display:none}
/* 书头的名字：只在没挪进人物卡、留在扩展页的时候写 */
@B@>.qd-who{display:none}
@S@ .qd-book.qd-book:not(.qd-in){display:block;margin:10px 0 18px}
@S@ .qd-book.qd-book:not(.qd-in)>.qd-who{display:block;margin:0 4px 8px;font-family:var(--fm-serif,serif);font-size:16px;font-weight:700;letter-spacing:.08em;color:var(--fm-acc,#c9a86a)}
/* 挪进人物卡：横跨整张卡，排在别的栏后头（本体的职业那一栏 order 11，书排在它后头，职业也横跨整张卡）；有了能力簿，命星·能力、职业能力两行就藏起来 */
@S@ .sz-npc-b>.qd-in{grid-column:1 / -1;order:12}
@S@ .sz-npc-b:has(>.qd-in)>.sz-nc[data-k="职业"]{grid-column:1 / -1}
@S@ .sz-npc-b:has(>.qd-in)>.sz-nc:is([data-k="命星·能力"],[data-k="职业能力"]){display:none!important}
/* 12-09：本体的立绘和装备那一列是 sticky（top:116px），粘的范围是整张卡（不是它那几格），书一长，往下滚时立绘、装备、外层饰品内层那一排就压在书上。
   点开「能力」那一页时这两样不粘，照常跟着卡往上走；别的页签照旧粘着 */
@S@ .sz-npc-b:has(>.qd-in):has(.sz-nt[data-t="能力"] input:checked)>:is(.sz-por,.sz-nc[data-k="装备"],.sz-nc[data-k="饰品"],.sz-nc[data-k="内层"]){position:relative!important;top:auto!important}
/* 扩展页被搬空了，页签藏起来（扩展页里一样东西都不剩才藏） */
@S@:has(.qd-in):not(:has(.p-mod .sz-pane-body > *)) .sz-tab.t-mod{display:none!important}
'''


def build_css():
    return CSS.replace('@NARROW@', narrow_css()).replace('@B@', B).replace('@S@', S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-09')
    ap.add_argument('--local', action='store_true', help='样式地址写成本地文件名，给 render.mjs 测')
    a = ap.parse_args()
    css = build_css()
    sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
    fn = 'aldran_qd_%s.css' % sha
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
        url = '@QD_CSS@'
    import qd_lore
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': qd_lore.entries()},
           'assistantRegexReplace': regexes(url), 'injectStyles': '', 'voices': []}
    import safe_regex_py      # 平台的 safe-regex 检查，过不了的整条不用，这里拦住
    safe_regex_py.check_card(mod)
    for r in mod['assistantRegexReplace']:
        m = re.match(r'^/(.*)/([a-z]*)$', r['regex'], re.S)
        assert m, r['regex'][:60]
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, '奥尔德兰模组_队友能力簿_%s%s.json' % (a.ver, '_本地测' if a.local else ''))
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('样式', fn, len(css.encode('utf-8')), '字节｜', url[:90])
    print('模组', out, os.path.getsize(out) // 1024, 'KB｜世界书', len(mod['prompt']['lorebook']), '条｜正则', len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
