# 风月四张外壳的显示正则（11-25）。日里现行那一套（rules_convert.json、rules_frame.json，跟四纪大框一条流水线：补认不出纪元的那一条、
# four_era_art.rules、mod_page.apply_rules）转成风月的写法。转法照 11-04 的 make_fy_card.py，下面几处是这一回添的：
#   - 一张卡一纪：别纪的记号、字眼、认纪元、传唱战报碑那几行拿掉；这一纪的记号不看日期直接落（日期写歪了也照这一纪的字眼），
#     页上写齐四纪说法的那几处字（<span class="lw">）拆回这一纪的字。迷宫纪拆成前传、此刻两张（11-25 夜）：前传那一张只留前传的认纪元，认不出年份的照前传；
#     此刻那一张只留 1001 年的，认不出年份的照 1001 年。地图页两张都留（日里那边前传的回复也出地图页）。
#   - 回复里不能带 <style>：钟点换成空记号（照旧）；认纪元那几条只留空记号（样式照它换材质，见 fy_shell_css.py）；
#     主角立绘那三条原来往回复里写一段样式，换成给对话框、面板上那个人形挂 data-pc（预设）或者行内的大写变量（自己贴的图）。
#   - 行内 style 的自定义属性全换大写：这一个月新添的 --hv --hm --lv --cap --xv --xm --bn --pg --a --b 也在里头，名单从规则里现数。
#   - 转换那一组：此刻那一张顶替线上老卡，“转”（旧 HTML 回复转记录）和“稳”都放存、显两份；另外四张是新卡，只放“稳”两份。
# 这里不改日里的任何文件。用法见 fy_shell.py。
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BIG = os.path.join(ROOT, '底稿', '状态栏', '大框')
if BIG not in sys.path:
    sys.path.insert(0, BIG)
sys.dont_write_bytecode = True

# 五张卡。键是卡名（也是输出目录名）；key：图床文件名、简介页、快捷指令那几张表的键；eras：这一张里有哪几纪的材质（era-maze 是 1001 年，era-pre 是前传）；
# mark：这一纪的字眼记号；lw：页上那几处字取哪一格；fallback：认不出年份的回复算哪一纪；convert：顶替线上老卡，带“转”那一组、线上那张的旧样式整段留着
# （迷宫纪原来是一张，eras=['maze', 'pre']，11-25 夜拆成下面两张；fy_shell_css 两种材质切换那一段还认这种写法）
CARDS = {
    '迷宫纪前传': dict(key='pre', eras=['pre'], mark=None, lw='w0', fallback='pre', convert=False),
    '迷宫纪此刻': dict(key='now', eras=['maze'], mark=None, lw='w0', fallback='maze', convert=True),
    '月银纪': dict(key='moon', eras=['moon'], mark='Ⓜ', lw='wm', fallback='moon', convert=False),
    '纷争纪': dict(key='strife', eras=['strife'], mark='Ⓢ', lw='ws', fallback='strife', convert=False),
    '山铜纪': dict(key='bronze', eras=['bronze'], mark='Ⓑ', lw='wb', fallback='bronze', convert=False),
    # 12-07 单卡（用户：“我觉得索性做一个单卡包含全部的吧”）：五纪都认，跟日里那张卡一个路子（字眼照日期落、页上的字四纪的说法都留、
    # 四张前四纪地图页、专名表都在），认不出年份的算 1001 年；顶替线上那张老卡，带“转”那一组。all：别纪的东西一样不拿
    '单卡': dict(key='all', eras=['maze', 'pre', 'moon', 'strife', 'bronze'], mark=None, lw=None, fallback='maze', convert=True, all=True),
}
MODS_DIR = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
# 日里那四个模组（12-07 单卡带进卡里：平台的规矩是作品已有正则时 Mod 的正则不生效）。键是样式文件名里那一截，值是模组文件名里认它的那一截
MODS = [('js', '模组_结算_'), ('qf', '模组_千风原_'), ('jd', '模组_相遇日记_'), ('xera', '模组_跨纪的人_')]
ROW_OF = {'传唱': 'moon', '战报': 'strife', '团': 'bronze'}     # §面板｜旅印 那一行各纪自己的写法（data-k）
LW = re.compile(r'<span class="lw"><span class="w0">([^<]*)</span><span class="wm">([^<]*)</span><span class="ws">([^<]*)</span><span class="wb">([^<]*)</span></span>')
LW_IX = {'w0': 1, 'wm': 2, 'ws': 3, 'wb': 4}
STYLE = re.compile(r'<style>[\s\S]*?</style>')
TAG_OK = set('a abbr address area article aside audio b base bdi bdo blockquote body br button canvas caption cite code col colgroup data datalist dd del details dfn dialog div dl dt em embed fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 head header hgroup hr html i iframe img input ins kbd label legend li link main map mark meta meter nav noscript object ol optgroup option output p param picture pre progress q rp rt ruby s samp script section select slot small source span strong style sub summary sup table tbody td template textarea tfoot th thead time title tr track u ul var video wbr'.split())
STRIP = set('script iframe object embed applet link meta base html head body form style'.split())


def read(*p):
    return open(os.path.join(*p), encoding='utf-8', newline='').read().replace('\r\n', '\n')


def once(s, a, b, what=''):
    assert s.count(a) == 1, ('对不上', what, s.count(a), a[:70])
    return s.replace(a, b)


# ---------------- 日里那一头：照四纪大框的流水线拼一遍（带名字） ----------------
def rili_rules(with_convert, eram=False):
    """返回日里写法的规则表（带 name）。with_convert：留不留“转”那一组（四纪大框 11-23 拿掉了）；eram：添不添「纪元·旁记」那一条"""
    import four_era_art as FA
    import mod_page as MP
    convert = json.loads(read(BIG, 'rules_convert.json'))
    frame = json.loads(read(BIG, 'rules_frame.json'))
    if not with_convert:
        convert = [r for r in convert if not (r.get('name') or '').startswith('转')]
    rules = [dict(r) for r in convert + frame]
    k = max(i for i, r in enumerate(rules) if '<i class="sz-era era-' in r['replaceString']) + 1
    maze = next(r for r in rules if '<i class="sz-era era-maze"' in r['replaceString'])
    rules.insert(k, dict(maze, name='纪元·认不出', regex='/(<summary class="sz-head">)(?!<i class="sz-era)/',
                         replaceString=re.sub(r' data-y="[^"]*"', ' data-y=""', maze['replaceString'])))
    if eram:
        # 12-04 日里那头立绘表按纪拆开时添的那一条（make_four_era_card.py）：纪的记号再抄一枚放在状态栏前头，跟各页同级，一纪一份的立绘样式拿「记号 ~ 各页」认
        rules.insert(k + 1, dict(maze, name='纪元·旁记', regex='/(<details class="sz-hud"[^>]*>)(?=<summary class="sz-head"><i class="sz-era (era-[a-z]+)" data-y="([^"]*)")/',
                                 replaceString='<div class="sz-eram $2" data-y="$3"></div>$1'))
    rules = FA.rules(rules)
    MP.apply_rules(rules)
    assert all(r.get('name') for r in rules)
    return rules


def sync_check(rili_card):
    """源稿拼出来的（不带“转”）跟日里全本里的规则一不一样。返回 (一样不一样, 说明)"""
    # 12-07：日里打卡的时候另添三样，比的时候抹平：认纪的旁记那一条（这里照样添上再比）、各纪立绘表和地图页样式的 link（地址打卡时才有，两边都拿掉）、末一条插大样式的
    lk = re.compile(r'<link\b[^>]*>')
    mine = [(r['regex'], lk.sub('', r['replaceString']), r.get('applyMode')) for r in rili_rules(False, eram=True)]
    card = [(r['regex'], lk.sub('', r['replaceString']), r.get('applyMode')) for r in rili_card['assistantRegexReplace'] if 'data-aldran-css' not in r['replaceString']]
    if mine == card:
        return True, '跟日里全本的 %d 条一字不差' % len(card)
    n = next((i for i, (a, b) in enumerate(zip(mine, card)) if a != b), min(len(mine), len(card)))
    return False, '源稿拼出来 %d 条，日里全本 %d 条，从第 %d 条起不一样（源稿在日里全本打出来以后又改过，外壳照源稿）' % (len(mine), len(card), n)


# ---------------- 主角立绘：回复里不能带 <style>，换成挂属性 ----------------
# 12-03 起日里那头预设的立绘自己就是挂 data-pc 的（主角·立绘·预设、浮栏·人·主角、判·主角、主角·立绘·人形四条，样式一个预设一条），风月照用。
# 只剩自己贴图地址的那两条还往回复里写 <style>：这里换成给主角的对话框、浮栏那一格、检定面板那一边、面板上那个人形挂 data-pcu 和行内的大写变量
# （--UFC 头像、--UAR 全身、--UDL 人形），样式照它给图（fy_shell_css.pc_css）。认地址的写法照日里那两条（立绘后头冒号竖线都认，地址前头许几个字）。
_URL = r'''(https?:\/\/[^\s"'<>()\\｜;]{8,400})'''
_URL_END = r'''(?![^\s"'<>()\\｜;])'''
_ART = r'§面板｜立绘[｜:：]\s*[^｜\nh<]{0,10}?' + _URL
_AVA = r'[^｜\n]{0,4}｜\s*头像[:：]\s*[^｜\nh<]{0,4}?' + _URL + _URL_END
_ONLY = _URL_END + r'(?![^｜\n]{0,4}｜\s*头像)'
_SAY = r'(<div class="sz-say" data-portrait="([^"<>]{1,14})")(?=[\s\S]*?§面板｜身份｜\2[·・（( ｜][^\n]*\n[\s\S]*?'
_PF = r'(<label class="sz-pfc" data-pc="[^"]*" data-portrait="[^"]*") style="(?=[\s\S]*?'
_JG = r'(<span class="jg-w [lr] jg-pc")(?=[\s\S]*?'
_DOLL = r'<i class="sz-doll-fig"((?: data-o="[^"]*"|))>(?=[\s\S]*?'


def _r(name, rx, rep):
    return {'name': name, 'regex': rx, 'replaceString': rep, 'enabled': True, 'messageRole': 'assistant', 'applyMode': 'front-end'}


PC_URL = [
    _r('主角·话·地址·头像', '/' + _SAY + _ART + _AVA + ')/g', '''$1 data-pcu="1" style="--ufc:url('$4');--uar:url('$3')"'''),
    _r('主角·话·地址', '/' + _SAY + _ART + _ONLY + ')/g', '''$1 data-pcu="1" style="--ufc:url('$3');--uar:url('$3')"'''),
    _r('主角·浮栏·地址·头像', '/' + _PF + _ART + _AVA + ')/g', '''$1 data-pcu="1" style="--ufc:url('$3');--uar:url('$2');'''),
    _r('主角·浮栏·地址', '/' + _PF + _ART + _ONLY + ')/g', '''$1 data-pcu="1" style="--ufc:url('$2');--uar:url('$2');'''),
    _r('主角·判·地址·头像', '/' + _JG + _ART + _AVA + ')/g', '''$1 data-pcu="1" style="--ufc:url('$3');--uar:url('$2')"'''),
    _r('主角·判·地址', '/' + _JG + _ART + _ONLY + ')/g', '''$1 data-pcu="1" style="--ufc:url('$2');--uar:url('$2')"'''),
]
PC_DOLL = [
    _r('主角·人形·地址', '/' + _DOLL + _ART + _URL_END + ')/', '''<i class="sz-doll-fig"$1 data-pcu="1" style="--udl:url('$2')">'''),
]
LINK = re.compile(r'<link\b[^>]*>')
ACT = re.compile(r' data-action="(?:set|append)-textinput" data-value="\$1"')


# ---------------- 一张卡要的那一份（还是日里的写法） ----------------
def adapt(rules, card):
    """rules：rili_rules() 的结果。返回 (convert, frame, 账)。convert 是转换那一组（存、显各放一份），frame 只显示"""
    C = CARDS[card]
    ALL = bool(C.get('all'))
    acct = {'拿掉': [], '改': []}
    out = []
    pc_seen = 0
    for i, r in enumerate(rules):
        r = dict(r)
        n, rx, rep = r['name'], r['regex'], r['replaceString']
        drop = None
        # 一、字眼的记号：这一纪的不看日期直接落，别纪的拿掉（单卡五纪都认，照日里原样看日期落）
        if ALL:
            pass
        elif rep in ('$1Ⓜⓩ', '$1Ⓢⓩ', '$1Ⓑⓩ'):
            if rep[2] != C['mark']:
                drop = '别纪的记号'
            else:
                assert rx.startswith('/^((?:[\\s\\S]*\\n|)§底座｜纪元：') and rx.endswith('[\\s\\S]*)ⓩ\\s*$/'), rx
                rx = '/^((?:[\\s\\S]*\\n|)§底座｜[\\s\\S]*)ⓩ\\s*$/'
                acct['改'].append(n + '：不看日期')
        elif re.search(r'\(\?=\[\\s\\S\]\*[ⓂⓈⒷ]\)/g$', rx):          # 字眼·一处一条的那几条（/…(?=[\s\S]*Ⓜ)/g）
            if rx[-4] != C['mark']:
                drop = '别纪的字眼'
        # 二、认纪元：<style> 拿掉，只留空记号；一张卡里没有的纪拿掉；认不出的那一条照这一张的底
        m = re.search(r'<i class="sz-era era-(\w+)" data-y="([^"]*)"></i>', rep)
        if m and not drop:
            rep = STYLE.sub('', rep)
            if rx.endswith('(?!<i class="sz-era)/'):      # 只有末一条“认不出”的照这一张的底；照正文里的字兜底的那几条（纪元兜底·era-x）跟认纪元的一样照纪留、照纪拿掉
                rep = rep.replace('era-' + m.group(1), 'era-' + C['fallback'])
                acct['改'].append(n + '：认不出的算 ' + C['fallback'])
            elif m.group(1) not in C['eras']:
                drop = '别纪的纪元'
        # 三、钟点：换成空记号（只认到小时）
        if rep == '$1<style>.custom-styles{--sz-on:1;--sz-h:$2;--sz-m:$3}</style>':
            rep = '$1<i class="sz-hh" data-h="$2"></i>'
        # 三之二、骰盘（11-27，dice_fx.py）：回复里那一段认最新一条的 <style> 拿掉，风月照“最后一对问答是外壳的直接内容”认（dice_fx.fy_css）
        if n == '骰盘':
            rep = STYLE.sub('', rep)
            acct['改'].append(n + '：拿掉认最新一条的 <style>')
        # 四、主角立绘：自己贴图地址的那两条往回复里写样式，换成挂属性的几条；人形那一条后头接认地址的
        if n.startswith('主角·立绘·地址') and '<style>' in rep:
            pc_seen += 1
            if pc_seen == 1:
                out.extend(copy.deepcopy(PC_URL))
            continue
        # 四之二、同行者自己贴图地址（角色·立绘·地址）：样式拿掉，同行页那张卡上挂 data-npu 和行内的变量（对话框、浮栏里这个人的头像风月接不上）
        if n == '角色·立绘·地址' and '<style>' in rep:
            rep = STYLE.sub('', rep)
            rep = once(rep, '<div class="sz-npc" data-portrait="$2" data-o="$5">', '''<div class="sz-npc" data-portrait="$2" data-o="$5" data-npu="1" style="--unp:url('$4')">''', n)
            acct['改'].append(n + '：样式换成挂属性')
        # 五、各纪自己的那几行、地图页、专名表
        mk = re.search(r'<div class="sz-f sz-seal" data-k="(传唱|战报|团)">', rep)
        if mk and ROW_OF[mk.group(1)] not in C['eras']:
            drop = '别纪的旅印行'
        if 'sz-pane p-map' in rep:
            me = re.search(r'@MAPCSS_(\w+)@', rep)      # 12-02 前四纪的地图页：一纪一条，样式的 link 写在页里
            if me and not ALL and {'moon': 'moon', 'strife': 'strife', 'bronze': 'bronze', 'maze': 'pre'}[me.group(1)] not in C['eras']:
                drop = '别纪的地图页'
            elif not me and not ({'maze', 'pre'} & set(C['eras'])):
                drop = '地图页（只有迷宫纪）'
            if me:
                rep = LINK.sub('', rep)           # 回复里的 link 平台会拿掉，这一纪地图的样式走卷的样式（fy_shell_css）
                acct['改'].append(n + '：拿掉样式的 link')
        if C['mark'] and n == '名词·表':
            assert rx.endswith('(?=[\\s\\S]*\\nⓩ)/gm'), rx[-40:]
            drop = '专名表（1001 年的）'
        if drop:
            acct['拿掉'].append((n, drop))
            continue
        # 六、页上那几处字：拆回这一纪的（单卡照日里原样留四格，样式照纪显哪一格）
        if not ALL:
            rep = LW.sub(lambda x: x.group(LW_IX[C['lw']]), rep)
            assert 'class="lw"' not in rep, n
        # 六之二、入局那一条（11-26d，entry_page.py）：门扉退成一行字，“哪里不对”“填进输入框”两个钮拿掉
        if n.startswith('入局'):
            import entry_page as _EP
            rep2 = _EP.fy_rep(n, rep)
            if rep2 != rep:
                acct['改'].append(n + '：风月没有点击，钮拿掉')
            rep = rep2
        # 七、分支点不了
        if 'data-action="' in rep:
            rep, k = ACT.subn('', rep)
            assert k == 1 and 'data-action' not in rep, (n, rep[:200])
        r['regex'], r['replaceString'] = rx, rep
        out.append(r)
        if n == '主角·立绘·人形':
            out.extend(copy.deepcopy(PC_DOLL))
    assert pc_seen == 2, pc_seen
    assert sum(1 for r in out if r['name'].startswith('主角·人形·')) == 1
    k = next(i for i, r in enumerate(out) if r['name'] == '去外层围栏')
    convert, frame = out[:k], out[k:]
    assert all(r['applyMode'] == 'all' for r in convert), [r['name'] for r in convert if r['applyMode'] != 'all'][:5]
    check_platform(out)
    # 认纪元：这一张里每一纪一条（另有照正文里的字兜底的各一条），后头一条认不出的
    eras = sorted({m.group(1) for r in frame for m in [re.search(r'<i class="sz-era era-(\w+)" data-y="[^"]', r['replaceString'])] if m})
    assert eras == sorted(C['eras']), eras
    return convert, frame, acct


def check_platform(rules):
    for r in rules:
        assert '<style' not in r['replaceString'] and 'data-action' not in r['replaceString'] and '<link' not in r['replaceString'], r['name']
        for t in re.findall(r'</?([a-zA-Z][\w-]*)', r['replaceString']):
            assert t.lower() in TAG_OK and (t.lower() not in STRIP), ('平台认不得或者会拿掉的标签', t, r['name'])


# ---------------- 日里那四个模组的显示正则（12-07 单卡）：排在本体后头，往回复里插样式 link 的那几条拿掉，样式并进卡和卷（fy_shell_css） ----------------
def mod_rules():
    """返回 (规则表（日里写法，带 name，link 那几条已经拿掉）, 原样的规则表, {模组键: [样式文件名…]}, {模组键: 条数})"""
    import glob
    rules, orig, css, cnt, files = [], [], {}, {}, []
    for key, pat in MODS:
        hit = sorted(glob.glob(os.path.join(MODS_DIR, '*%s*.json' % pat)))
        hit = [p for p in hit if '本地测' not in p]
        assert hit, ('模组文件没找到', pat)
        j = json.load(open(hit[-1], encoding='utf-8'))      # 同一个模组留着几版的，文件名排在最后的是最新一版
        files.append(os.path.basename(hit[-1]))
        n = 0
        for i, r in enumerate(j['assistantRegexReplace']):
            r = dict(r)
            r['name'] = '模组·%s·%d' % (key, i)
            assert r.get('applyMode') == 'front-end', (r['name'], r.get('applyMode'))
            orig.append(dict(r))
            m = LINK.search(r['replaceString'])
            if m:
                assert LINK.sub('', r['replaceString']).strip() == '', ('插样式的那一条里还有别的东西', r['name'])
                u = re.search(r'href="(https://[^"]*/([^"/]+\.css))"', m.group(0))
                assert u, r['name']
                css.setdefault(key, []).append({'文件': u.group(2), '地址': u.group(1)})
                continue
            rules.append(r)
            n += 1
        cnt[key] = n
    check_platform(rules)
    cnt['文件'] = files
    return rules, orig, css, cnt


# ---------------- 行内 style 的自定义属性：小写的会被平台改坏（--v 变成 -V），全换大写 ----------------
def inline_vars(rules):
    names = set()
    for r in rules:
        for m in re.finditer(r'style="([^"]*)"', r['replaceString']):
            names |= set(re.findall(r'(?:^|;)\s*--([\w-]+)\s*:', m.group(1)))
    return sorted(names, key=lambda s: (-len(s), s))


def upvar_re(names):
    return re.compile(r'(?<![\w-])--(' + '|'.join(re.escape(n) for n in names) + r')(?![\w-])')


def upvar(s, rx):
    return rx.sub(lambda m: '--' + m.group(1).upper(), s)


# ---------------- 日里的 /pat/flags 换成风月只认 g 的写法（照 make_fy_card.py 抄的，那一份是脚本，引不进来） ----------------
def scan(p):
    i, in_cls = 0, False
    while i < len(p):
        c = p[i]
        if c == '\\':
            yield i, p[i:i + 2], in_cls, True
            i += 2
            continue
        if in_cls:
            if c == ']':
                in_cls = False
        elif c == '[':
            in_cls = True
            yield i, c, False, False
            i += 1
            continue
        yield i, c, in_cls, False
        i += 1


def groups(p):
    n = 0
    for i, c, cls, esc in scan(p):
        if c == '(' and not cls and not esc:
            if p[i + 1:i + 2] != '?' or p[i + 1:i + 3] == '?<' and p[i + 3:i + 4] not in ('=', '!'):
                n += 1
    return n


def no_m(p):
    out, last = [], 0
    for i, c, cls, esc in scan(p):
        if cls or esc:
            continue
        if c == '^':
            out += [p[last:i], r'(?<![^\n])']
            last = i + 1
        elif c == '$':
            out += [p[last:i], r'(?![^\n])']
            last = i + 1
    out.append(p[last:])
    return ''.join(out)


def no_i(p):
    """不分大小写（/i）：风月的规则没有标志位，类外头的字母换成 [aA] 这样的一对；类里头的字母要本来就大小写都有"""
    out, last = [], 0
    for i, c, cls, esc in scan(p):
        if esc:
            continue
        if cls:
            continue
        if len(c) == 1 and c.isascii() and c.isalpha():
            out += [p[last:i], '[' + c.lower() + c.upper() + ']']
            last = i + 1
    out.append(p[last:])
    for body in re.findall(r'\[((?:\\.|[^\]\\])*)\]', p):
        b = re.sub(r'\\.', '', body)
        if re.search(r'[A-Za-z]', b):
            assert 'a-z' in b and 'A-Z' in b, ('不分大小写的规则里有只管一种大小写的字符类', body)
    return ''.join(out)


def shift_backrefs(p, k=1):
    out, last = [], 0
    for i, c, cls, esc in scan(p):
        if esc and not cls and len(c) == 2 and c[1] in '123456789':
            assert p[i + 2:i + 3] not in '0123456789' or i + 2 >= len(p), ('两位数的反向引用', p[i:i + 4])
            out += [p[last:i], '\\%d' % (int(c[1]) + k)]
            last = i + 2
    out.append(p[last:])
    return ''.join(out)


def port(r, render_only, title=None):
    m = re.match(r'^/([\s\S]*)/([^/]*)$', r['regex'])
    assert m, r['regex'][:60]
    pat, flags = m.group(1), m.group(2)
    assert set(flags) <= set('gmi'), flags
    rep = r['replaceString']
    if 'i' in flags:
        pat = no_i(pat)
    if 'm' in flags:
        pat = no_m(pat)
    if 'g' not in flags:
        # 只换第一处：从字符串头懒惰地找到第一处，尾巴接在后面
        n = groups(pat)
        assert n + 2 < 100, (r['name'], n)
        rep = re.sub(r'\$(\d{1,2})', lambda x: '$%d' % (int(x.group(1)) + 1) if 1 <= int(x.group(1)) <= n else x.group(0), rep)
        pat = '^([\\s\\S]*?)(?:' + shift_backrefs(pat) + ')([\\s\\S]*)$'
        rep = '$1' + rep + '$%d' % (n + 2)
    return {'title': title or r['name'], 'match_regex': pat, 'replace_text': rep, 'scope': 1, 'is_enable': True, 'is_only_render': render_only}


def build(card, mods=False):
    """一张卡的风月规则。返回 (regex_rp, 日里写法的参照 {convert, frame}, 大写的变量名单, 账)。
    mods：日里那四个模组的显示正则接在本体后头（单卡用）。账里多 模组（各几条）、模组样式（各自的样式文件名）、模组原样（没拿掉 link 的，回归时接在日里原样的规则后头）"""
    C = CARDS[card]
    convert, frame, acct = adapt(rili_rules(C['convert'], eram=bool(C.get('all'))), card)
    if mods:
        mr, mo, mcss, mcnt = mod_rules()
        frame = frame + mr
        acct.update({'模组': mcnt, '模组样式': mcss, '模组原样': mo})
    names = inline_vars(convert + frame)
    rx = upvar_re(names)
    for r in convert + frame:
        r['regex'], r['replaceString'] = upvar(r['regex'], rx), upvar(r['replaceString'], rx)
    fy = [port(r, False, '存·' + r['name']) for r in convert] + [port(r, True, '显·' + r['name']) for r in convert] + [port(r, True) for r in frame]
    for r in fy:
        try:
            re.compile(r['match_regex'].replace('(?<![^\\n])', '(?<![^\n])'))
        except re.error as e:
            # (?=(X))\2 学原子组的那几条、反向引用写在组里头的，Python 不认、JS 认，交给 fy_shell_check.mjs 用 node 编
            assert 'open group' in str(e) or 'invalid group reference' in str(e), (r['title'], e)
    acct.update({'转换': len(convert), '展开': len(frame), '风月': len(fy), '字数': sum(len(r['match_regex']) + len(r['replace_text']) for r in fy)})
    return fy, {'convert': convert, 'frame': frame}, names, acct


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for c in CARDS:
        fy, ref, names, acct = build(c)
        print(c, '风月', acct['风月'], '条（转换', acct['转换'], '×2，展开', acct['展开'], '），', acct['字数'], '字；拿掉', len(acct['拿掉']), '条；大写变量', len(names))
