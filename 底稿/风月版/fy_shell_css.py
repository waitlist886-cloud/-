# 风月四张外壳的样式（11-25）。日里那一份 frame.css（make_css_frame.py 出的，这里不改它）转成风月的页面结构，一张卡一份，推上图床，
# 卡的样式格只留一行 @import。转法接着 11-04 的 make_fy_css.py（外壳那一层 shell()、认钟点 hours()、各个选择器都从它那里取）：
#   - 那一份只收到「玩家说的话」以前的模块样式，后头接的字眼、超凡演出、战斗特效、队友浮栏、检定演出、命星页、家业页、背包格子没带上；
#     这里把 frame.css 末尾那一大段（字眼起到背包格子）照同一套选择器换过来，再接四纪的立绘、神、史诗战的图（four_era_art.css）。
#   - 一张卡一纪：别纪的变量、别纪的立绘和 Boss 图、只认别纪记号的样式不带（照规则一条一条筛，不照行筛）。
#     这一纪的 --fm- 变量直接写在外壳和输入栏上（风月的回复里不能带 <style>）。
#   - 迷宫纪那一张有前传和 1001 年两种材质：默认 1001 年；最新一对问答里的空记号（.sz-era.era-pre，显示正则认年份落的）是前传就换前传，
#     最新一对没有状态栏（功能轮）的看列表里的。跟认钟点一个路子。平台的主题变量（钮、分页、弹层读的）跟着换。
#   - 行内 style 的自定义属性换大写（名单 fy_shell_rules.inline_vars 现数的），样式里读它们的地方跟着换。
#   - 主角立绘：回复里挂 data-pc（预设）的照预设表给图，挂 data-pcu 的读行内的大写变量。
#   - 样式是 @import 载进来的，平台不会替它加 #installedBuiltInCss 前缀，这里照平台的规矩先加好（照复刻台 static_bench_fy.mjs 那一段抄的）。
import colorsys
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BIG = os.path.join(ROOT, '底稿', '状态栏', '大框')
if BIG not in sys.path:
    sys.path.insert(0, BIG)
sys.dont_write_bytecode = True
import era_vars                 # noqa: E402
import make_fy_css as MF        # noqa: E402
import old_css_trim as OT       # noqa: E402

REPO = 'waitlist886-cloud/aldran-img'
BRANCH = 'fy_css'
# 12-07 单卡：fy_css 那一支攒到 44.8MB 了（三十五份旧文件都留着），再添就过镜像一个包 50MB 的线（过了线没人取过的新文件回 403，见 CLAUDE.md 12-07 图床那一条），
# 单卡的样式另开一支。这一支再满了照样往后换（fy_css3…），老卡钉在老提交上照旧取得到。
BRANCH_UNI = 'fy_css2'
CAP = 45 * 1024 * 1024
MAN = os.path.join(HERE, 'fy_css_manifest.json')
PFX = '#installedBuiltInCss'
SAFE = ':not(#__z)'      # 卷样式的权重：见 scoped() 的说明
CDN = os.path.join(ROOT, '底稿', '状态栏', '外链样式')
VOLS = ('moon', 'strife', 'bronze', 'pre')
MAP_OF = {'moon': 'moon', 'strife': 'strife', 'bronze': 'bronze', 'pre': 'maze'}      # 这一纪的地图页样式 大框/era_map/map_<键>.css（前传那一张的键是 maze）
ERAS = ('moon', 'strife', 'bronze', 'pre', 'maze')
R_FY = '.markdown-body:has(.sz-hud)'
FY_BASE = os.path.join(ROOT, 'src', 'fengyue_底卡_20261104.json')    # 线上那张卡原来带的旧样式从这里取（跟 make_fy_card.py 一个底）


def read(*p):
    return open(os.path.join(*p), encoding='utf-8', newline='').read().replace('\r\n', '\n')


def once(s, a, b, what=''):
    assert s.count(a) == 1, ('对不上', what, s.count(a), a[:70])
    return s.replace(a, b)


# ---------------- 一条一条的样式 ----------------
def rules_of(css):
    """顶层切成一条一条，@media 这一类往里再切。返回 [(头, 体或子表)]：普通规则是 (选择器, '{…}')，套着的是 (@media …, [子规则])，别的 @ 是 (整条, None)"""
    out = []
    for blk in OT.split_top(css):
        if blk.startswith('@'):
            if re.match(r'@(media|supports|layer|container)\b', blk) and '{' in blk:
                head, body = blk.split('{', 1)
                out.append((head, rules_of(body[:body.rindex('}')])))
            else:
                out.append((blk, None))
        elif '{' in blk:
            sel, body = blk.split('{', 1)
            out.append((sel, '{' + body))
    return out


def dump(rules):
    out = []
    for head, body in rules:
        if body is None:
            out.append(head)
        elif isinstance(body, list):
            inner = dump(body)
            if inner:
                out.append(head + '{' + inner + '}')
        else:
            out.append(head + body)
    return '\n'.join(out)


def walk(rules, fn):
    """fn(选择器, 体) 返回新的 (选择器, 体) 或者 None（这一条不要）"""
    out = []
    for head, body in rules:
        if body is None:
            out.append((head, body))
        elif isinstance(body, list):
            inner = walk(body, fn)
            if inner:
                out.append((head, inner))
        else:
            r = fn(head, body)
            if r:
                out.append(r)
    return out


_ERA_CLS = re.compile(r'\.era-(' + '|'.join(ERAS) + r')(?![\w-])')
_ERA_VAR = re.compile(r'--(' + '|'.join(ERAS) + r')-[\w-]+\s*:')


def era_filter(rules, eras):
    """别纪的不带：选择器只认别纪记号的；整条只定义别纪变量的。返回 (留下的, 拿掉几条)"""
    n = [0]

    def fn(sel, body):
        sels = OT.split_sel(sel)
        keep = []
        for s in sels:
            found = set(_ERA_CLS.findall(s))
            if not found or (found & set(eras)):
                keep.append(s)
        if not keep:
            n[0] += 1
            return None
        vs = set(_ERA_VAR.findall(body))
        if vs and not (vs & set(eras)) and re.match(r'^\{\s*--(?:' + '|'.join(ERAS) + r')-', body):
            n[0] += 1
            return None
        return (','.join(keep), body)
    return walk(rules, fn), n[0]


def prefix_one(e):
    e = e.strip()
    if e in ('body', 'html'):
        return PFX + ' ' + e
    if e == '.dark' or e.startswith('.dark ') or e.startswith('.dark:'):
        return PFX + e
    if e == 'html.dark' or e.startswith('html.dark '):
        r = e[9:].strip()
        return ('html.dark ' + PFX + ' ' + r) if r else ('html.dark ' + PFX)
    return PFX + ' ' + e


def prefixed(rules):
    return walk(rules, lambda sel, body: (','.join(prefix_one(s) for s in OT.split_sel(sel)), body))


# ---------------- 这一纪的颜色：平台的主题变量（钮、分页、弹层读的） ----------------
def _hsl(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100


def era_colors(frame):
    """frame.css 头上那几行里各纪的 band、edge、acc"""
    out = {}
    for k in ERAS:
        m = re.search(r'--%s-band:(#[0-9a-fA-F]{6});' % k, frame), re.search(r'--%s-edge:(#[0-9a-fA-F]{6});' % k, frame), re.search(r'--%s-acc:(#[0-9a-fA-F]{6});' % k, frame)
        assert all(m), k
        out[k] = tuple(x.group(1) for x in m)
    return out


def theme(k, colors):
    """照这一纪的 band、edge、acc 推平台的主题变量。迷宫纪那一份是 11-04 调好的，照旧；别的纪照同一套比例推（拿迷宫纪的颜色推出来跟它那一份差不到两个点）"""
    if k == 'maze':
        return MF.THEME
    band, edge, acc = colors[k]
    h, s, l = _hsl(band)
    bg = '%d %d%% %d%%' % (round(h), round(s), round(l))
    sec = '%d %d%% %d%%' % (round(h), round(s * .76), round(l + 7))
    eh, es, el = _hsl(edge)
    bd = '%d %d%% %d%%' % (round(eh), round(es * .88), round(el * .72))
    ah, a_s, al = _hsl(acc)
    fg = '42 44% 88%'
    return ('--background:{bg};--foreground:{fg};--card:{bg};--card-foreground:{fg};--popover:{bg};--popover-foreground:{fg};'
            '--secondary:{sec};--secondary-foreground:{fg};--muted:{sec};--muted-foreground:42 30% 76%;--accent:{sec};--accent-foreground:{fg};'
            '--text-main:{fg};--text-secondary:42 18% 68%;--text-tertiary:{fg};--input-placeholder:42 20% 66%;--border:{bd};--input:{bd};'
            '--primary-secondary:{ac} / .16').format(bg=bg, fg=fg, sec=sec, bd=bd, ac='%d %d%% %d%%' % (round(ah), round(a_s), round(al)))


# 分页那一条（宽屏上输入栏上头那一道）：线上那张卡的旧样式把它的底写死成 1001 年的藏青，别的纪和前传的框里它一条蓝的横在那里。
# 底、描边换成读变量：迷宫纪 1001 年的值就是旧样式里那几个（看着跟原来一样），别的纪照这一纪的 band、edge2。两头的小图照留。
PG_OLD = '--fy-pg1:rgba(32,38,61,.96);--fy-pg2:rgba(17,21,38,.96);--fy-pg3:rgba(17,21,38,.85);--fy-pgb:rgba(231,193,111,.45)'
PG_ERA = ('--fy-pg1:color-mix(in srgb, var(--fm-band) 96%, transparent);--fy-pg2:color-mix(in srgb, var(--fm-band2) 96%, transparent);'
          '--fy-pg3:color-mix(in srgb, var(--fm-band2) 85%, transparent);--fy-pgb:var(--fm-edge2)')


def fm_vars(k):
    return ';'.join('--fm-%s:var(--%s-%s)' % (n, k, n) for n in era_vars.NAMES) + ';' + (PG_OLD if k == 'maze' else PG_ERA)


def pager_css():
    """放在外壳那一层前头：窄屏上 11-04 那一份把分页的底拿掉了（同样的选择器、排在后头），不能盖过它"""
    old = json.load(open(FY_BASE, encoding='utf-8'))['built_in_css']
    m = re.search(r'#customized-pagination\{background-image:(url\("[^"]*"\)),(url\("[^"]*"\)),linear-gradient\(180deg,rgba\(32,38,61,\.96\),rgba\(17,21,38,\.96\)\)!important;', old)
    assert m, '线上那张卡旧样式里分页那一条认不出了'
    assert '#customized-pagination input{background:rgba(17,21,38,.85)!important' in old
    return ('@FT@ #customized-pagination{background-image:%s,%s,linear-gradient(180deg,var(--fy-pg1),var(--fy-pg2))!important;border-color:var(--fy-pgb)!important}\n'
            '@FT@ #customized-pagination input{background:var(--fy-pg3)!important;border-color:var(--fy-pgb)!important}' % m.groups())


# ---------------- 主角立绘：预设表（回复里挂 data-pc="族属-性别-体格"），自己贴的图读行内的变量 ----------------
def pc_css():
    """12-03 起日里那头预设的立绘一个预设一条规则认 data-pc（pc_portrait.css_lines，打卡时接在样式末尾），四处都挂：对话框、浮栏那一格、检定面板、面板人形，这里原样用。
    自己贴图地址的：日里是往回复里写一段 <style>（照名字认主角），风月不许，显示正则改成给那四处挂 data-pcu 和行内变量（fy_shell_rules.PC_URL、PC_DOLL），
    这里照日里那一段的声明给图。同行者自己贴地址的同理（data-npu，只有同行页那张卡）。行内变量在后头统一换成大写"""
    import pc_portrait as PC
    out = list(PC.css_lines())
    n = len(out)
    assert n > 100 and all(x.startswith(':is(.sz-say,.sz-pfc,.jg-w,.sz-doll-fig)[data-pc="') for x in out), '预设立绘那几行的写法变了'
    out.append(':is(.sz-say,.sz-pfc,.jg-w)[data-pcu]{--face:var(--ufc)!important;--fsz:cover!important;--fx:1!important;--fy:0!important;--init:none!important;--art:var(--uar)!important;--por:none!important}')
    out.append('.sz-doll-fig[data-pcu]{--pcd:var(--udl)!important;--pcsz:contain!important;--pcon:0!important;--art:var(--udl)!important;--por:none!important;--pczd:block!important}')
    out.append('.sz-npc[data-npu]{--por:var(--unp)!important;--face:var(--unp)!important;--art:var(--unp)!important;--fsz:cover!important;--fx:1!important;--fy:0!important;'
               '--init:none!important;--ot:block!important;--pw:auto!important;--p0:50%!important;--pk:0%!important;--oc:0!important}')
    return '\n'.join(out), n


# ---------------- 12-01 以后日里那一份多出来的几种整页写法 ----------------
def newforms(t):
    """has_scope.py（12-05）把挂在整页外壳上、后头还往下选的 :has() 改写过，入局页、功能轮另有几条写成 :root #conversation … 的，这里换成风月的结构；
    settle_anim.py 给日里自己那层外壳的入场动画补的收尾那一条不要（风月的外壳是 shell_four 自己画的，带上它会把那一层的图挪了位置）"""
    t = re.sub(r':root:has\(#conversation\):has\(\.sz-hud\)::before\{background-position:[^{}]*\}', '', t)
    assert not re.search(r':root:has\(#conversation\)[^{},]*::(?:before|after)', re.sub(r'url\("data:[^"]*"\)', 'url()', t)), '日里外壳那一层的伪元素规则漏进来了'
    t = t.replace(':root #conversation:has(.sz-hud) ', MF.ON + ' ')
    t = t.replace(':root #conversation:not(:has(.sz-hud)) ', MF.SH + ':not(:has(.sz-hud)) ')
    t = t.replace(':where(#conversation):has(.sz-zoom[open]) ', ':where(.chat-container):has(.sz-zoom[open]) ')
    t = re.sub(r':root((?::not\(#__z\))+) ', lambda m: MF.SH + m.group(1) + ' ', t)
    return t


# ---------------- 日里那几个模组的样式（图床上那一份是照日里的规矩加过 .custom-styles 作用域的） ----------------
def mod_css_text(item):
    """item：{'文件': 名, '地址': 图床地址}（fy_shell_rules.mod_rules 从模组插 link 的那一条里读的）。本机 外链样式/out/ 有就读本机的（那个目录不进库），没有照地址取"""
    p = os.path.join(CDN, 'out', item['文件'])
    if os.path.exists(p):
        return read(p)
    req = urllib.request.Request(item['地址'], headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode('utf-8').replace('\r\n', '\n')


def unscope(css, what=''):
    """拿掉日里的作用域前缀（每条选择器前头的 .custom-styles ），剩下的照 frame.css 那样再走一遍风月的换法"""
    css = re.sub(r'/\*[\s\S]*?\*/', '', css)

    def fn(sel, body):
        out = []
        for s in OT.split_sel(sel):
            s = s.strip()
            assert s.startswith('.custom-styles '), ('模组样式里有没带日里作用域的选择器', what, s[:120])
            out.append(s[len('.custom-styles '):])
        return (','.join(out), body)
    return dump(walk(rules_of(css), fn))


# ---------------- 外壳那一层：make_fy_css.shell() 是照迷宫纪一纪写的，四纪要用的另外几层在这里补 ----------------
def shell_four():
    """日里那一份宽屏最上头一层有十样（make_css_frame.py 的 TOPLAYERS）：四个框角、滚动那一颗、枪、楣、一双手、座。
    11-04 的风月外壳只画了那一颗、楣、座（迷宫纪用不着别的）。这里补上：
      月银纪的一双手（贴屏幕两个下角）和右上角那一截枪，没画四方的纪（前传）的四个框角；位置照日里那一份，顶栏的高换成风月的 --fm-hdr。
      上头两个框角、枪、手跟楣一起画在外壳的 ::before 上；下头两个框角跟座一起画在输入栏那一层（框的下沿跟着输入栏走）。
      纷争纪军册左边那一道红线，窄屏上推到窗外（日里那一份里有，风月那一份没带）。"""
    s = MF.shell()
    x1, x2 = 'calc(50% - var(--fm-win) / 2 + 29px)', 'calc(50% + var(--fm-win) / 2 - 29px)'
    yt = 'calc(var(--fm-hdr) + var(--fm-ftop) + 2px)'
    pos = ['left %s top %s' % (x1, yt), 'left %s top %s' % (x2, yt), None, 'left calc(50% + var(--fm-win) / 2) top 6dvh', 'center top',
           'left var(--fm-hx, 0px) bottom -8dvh', 'right var(--fm-hx, 0px) bottom -8dvh']
    img = ['var(--fm-c1, none)', 'var(--fm-c2, none)', 'var(--fm-gem)', 'var(--fm-lance, none)', 'var(--fm-top)', 'var(--fm-hl, none)', 'var(--fm-hr, none)']
    size = ['54px', '54px', '16px 16px', 'auto 25dvh', 'auto var(--fm-toph)', 'auto 37.6dvh', 'auto 37.6dvh']
    lay = ', '.join('%s %s/%s no-repeat' % (i, p or '@GEMTO@', z) for i, p, z in zip(img, pos, size))
    s = once(s, 'background:var(--fm-gem) @GEMTO@/16px 16px no-repeat, var(--fm-top) center top/auto var(--fm-toph) no-repeat;', 'background:' + lay + ';', '楣那一层')
    s = once(s, '@keyframes fm-gem{from{background-position:@GEMFROM@, center top}to{background-position:@GEMTO@, center top}}',
             '@keyframes fm-gem{from{background-position:%s}to{background-position:%s}}' % (', '.join(p or '@GEMFROM@' for p in pos), ', '.join(p or '@GEMTO@' for p in pos)), '那一颗的动画')
    # 座那一层：输入栏那一格的顶在这一层里离上沿 BOTH - KB，下头两个框角的下沿贴着它往上两像素
    yb = MF.BOTH - MF.KB - 2 - 54
    s = once(s, 'background:var(--fm-bot) center bottom/2500px 100% no-repeat;',
             'background:var(--fm-c3, none) left %s top %dpx/54px no-repeat, var(--fm-c4, none) left %s top %dpx/54px no-repeat, var(--fm-bot) center bottom/2500px 100%% no-repeat;' % (x1, yb, x2, yb), '座那一层')
    s += '\n@media (max-width:1099px){@ONF@{--fm-rl:-8px}}\n'
    return s


# ---------------- 一张卡的样式（还没加前缀） ----------------
def build(card_key, eras, names, ref_rules, keep_old=None, uni=None):
    """card_key：pre／now／moon／strife／bronze（拆以前的迷宫纪是 maze），单卡是 all；eras：这一张里的纪（头一个是默认的）；names：行内 style 里要换大写的变量；
    ref_rules：这一张卡的规则（日里写法，清旧样式时认活着的类名）；keep_old：线上那张卡的旧样式整段留着（顶替线上老卡的那一张，
    11-25 夜起是此刻；不写照原来的认法，maze 留着）。返回 (样式, 账)。
    uni（只给单卡）：{'模组样式': {模组键: [{文件, 地址}]}（fy_shell_rules.mod_rules 给的，空着就是不带模组）, 'por_in_card': 各纪的立绘表、地图页、跨纪的人都并进卡,
      'gate': 'mark'（各纪的立绘表认状态栏前头那枚 .sz-eram 记号，日里 12-04 的做法）或 'has'（照旧 :has(.sz-era.era-x)，11-25 那五张用的写法）}。
      账里多 '卷'：{moon|strife|bronze|pre: 这一纪的立绘表加地图页样式}、'跨纪'：跨纪的人五份立绘表合起来（都还没加前缀；并进卡的时候是空的）"""
    import four_era_art as FA
    import mod_page as MP
    import fy_shell_rules as FR
    ALL = card_key == 'all'
    assert ALL == bool(uni is not None), '单卡要带 uni，别的卡不带'
    acct = {}
    frame = read(BIG, 'frame.css')
    banner = re.search(r'header>div:nth-child\(2\)::before\{[^}]*background:(url\("[^"]*"\))', frame).group(1)
    colors = era_colors(frame)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        full = FA.css(frame)
    acct['图'] = buf.getvalue().strip().split('\n')[0]
    a = full.index('/* ---------- 整页：外壳的底')
    m0 = full.index('.rili-markdown-renderer:has(.sz-hud){background:none!important', a)
    b = full.index('/* 玩家说的话：一道细线')
    lab = full.index('/* ---------- 字眼：一纪一套')
    art = full.index('/* ==== 四纪的立绘、神、史诗战的图（four_era_art.py） ==== */')
    assert a < m0 < b < lab < art
    head = '\n'.join(ln.replace(MF.SH_OLD + '{', MF.SHF + '{') for ln in full[:a].split('\n'))
    k0 = eras[0]
    art_sec = full[art:]
    vols, xera = {}, ''
    if ALL:
        # 立绘那一段照纪拆开（css_cdn.split_era：整行带 :has(.sz-era…) 的规则照纪分，两纪共用的两边各放一份）。卡里留不认纪的（执政、认全名那一条）和 1001 年的；
        # 别的四纪各跟自己那一纪的地图页样式出成一份“卷样式”，由那一纪的卷带着。认纪的写法：mark 是 .sz-eram 那枚同级记号，has 照旧
        if CDN not in sys.path:
            sys.path.insert(0, CDN)
        import css_cdn as CC
        art_main, art_era, n_era = CC.split_era(art_sec)
        assert n_era > 2000 and all(art_era[e] for e in ERAS), n_era
        assert ':has(.sz-era' not in art_main, '立绘那一段里还有没照纪分出去的规则'
        gate = (lambda t, e: CC.era_strip(t, e)) if uni['gate'] == 'mark' else (lambda t, e: t)
        assert uni['gate'] in ('mark', 'has'), uni['gate']
        maps = {e: read(BIG, 'era_map', 'map_%s.css' % MAP_OF[e]) for e in VOLS}
        acct['立绘照纪'] = {e: art_era[e].count('\n') + 1 for e in ERAS}
        if uni['por_in_card']:
            art_sec = (art_sec if uni['gate'] == 'has' else art_main + '\n' + '\n'.join(gate(art_era[e], e) for e in ERAS)) + '\n' + '\n'.join(maps[e] for e in VOLS)
        else:
            art_sec = art_main + '\n' + gate(art_era['maze'], 'maze')
            vols = {e: gate(art_era[e], e) + '\n' + maps[e] for e in VOLS}
    parts = [head, '%s{%s}' % (MF.SHF, fm_vars(k0)), pager_css(), shell_four(), full[m0:b], full[lab:art], art_sec]
    out = '\n'.join(parts)
    gx = 'calc(50% + var(--fm-win) / 2)'
    place = [('@THEME@', theme(k0, colors)), ('@IDLE@', MF.IDLE), ('@ONF@', MF.ONF), ('@ON@', MF.ON), ('@SC@', MF.SC), ('@CO@', MF.CO), ('@FT@', MF.FT), ('@FI@', MF.FI),
             ('@HD@', MF.HD), ('@AN@', MF.AN), ('@KB@', str(MF.KB)), ('@BOTH@', str(MF.BOTH)),
             ('@GEMFROM@', 'left %s top calc(var(--fm-hdr) + var(--fm-ftop) + 70px)' % gx), ('@GEMTO@', 'left %s bottom calc(var(--fm-dock) + 64px)' % gx),
             ('@BANNER@', banner), ('@R@', '.rili-markdown-renderer:has(.sz-hud)'), ('@L@', MF.L_NEW)]

    def conv(t):
        """日里的选择器换成风月的页面结构"""
        for k, v in place:
            t = t.replace(k, v)
        t = newforms(t)
        t = t.replace(MF.L_NEW, MF.L_ALL).replace(MF.L_REND, MF.L_ALL).replace(MF.R_OLD, MF.L).replace(MF.O_OLD, MF.O)
        t = t.replace('.rili-markdown-renderer', MF.MD)
        t = t.replace(MF.SH_OLD, MF.SH)
        return t.replace('.is-assistant', MF.AN)

    rx = FR.upvar_re(names)

    def finish(t, what):
        """行内变量换大写、去注释、图的占位换地址，再核一遍没有日里那一头的选择器"""
        t = FR.upvar(t, rx)
        t = re.sub(r'/\*[\s\S]*?\*/', '', t)
        for fn, u in FA.URL.items():
            if '__ART__/' + fn in t:
                t = t.replace('__ART__/' + fn, u)
        assert '__ART__' not in t, re.findall(r'__ART__/[^"]*', t)[:5]
        bare = re.sub(r'url\("data:[^"]*"\)', 'url()', t)
        for bad in [':root', '#conversation', '.is-user', 'rili-markdown', 'contain: layout', 'contain: size', 'header>', 'custom-styles']:
            hit = [m.start() for m in re.finditer(re.escape(bad), bare)]
            assert not hit, (what, bad, len(hit), bare[max(0, hit[0] - 80):hit[0] + 80])
        assert not re.search(r'@[A-Z]{1,8}@', bare), (what, '还有没换掉的占位')
        hit = MF_BAN.search(bare)
        assert not hit, (what, '样式里有平台的屏蔽词', bare[max(0, hit.start() - 40):hit.end() + 40])
        return t

    out = conv(out)
    out = once(out, 'bottom:calc(var(--fm-dock) + 6px)', 'bottom:var(--fm-stk)', '页签的 sticky')
    out += '\n' + MF.hours('[data-item-index]', '.chat-container > .pt-24 > #customized-answer') + '\n'
    # 一张卡里不止一纪（单卡五纪；拆以前的迷宫纪那一张两纪）：默认照头一个纪；最新一对问答里的空记号（.sz-era.era-x，显示正则认年份落的）是哪一纪就换哪一纪的材质和主题，
    # 最新一对没有状态栏（功能轮）的看列表里的（列表里只有一种纪才认；两种以上认不准，照默认）。跟认钟点一个路子。最新一对那几条带着 ID，权重高过看列表的
    if len(eras) > 1:
        last = '.chat-container > .pt-24 > #customized-answer .sz-era.era-%s'
        sw = []
        for k, sel in ([(k, '%s:has([data-item-index] .sz-era.era-%s):not(:has(.sz-era:not(.era-%s)))' % (MF.SH, k, k)) for k in eras[1:]]
                       + [(k, '%s:has(%s)' % (MF.SH, last % k)) for k in eras]):
            sw.append('%s,%s ~ %s{%s;%s}' % (sel, sel, MF.FOOT, fm_vars(k), theme(k, colors)))
        out += '\n'.join(sw) + '\n'
    out += MP.css(MP.L_FY, MP.R_FY) + '\n'
    assert MP.L_FY + ':has(.t-news input:checked) .p-news{display:block}' in out, '扩展页的样式前缀跟这一张对不上'
    pc, n_pc = pc_css()
    out += pc + '\n'
    # 11-27 命运骰：最新一对问答里的骰盘才掷；等待那几秒占位那一格换成命运的丝线，生成中那条细线换成金线（dice_fx.py）
    import dice_fx as DZ
    out += DZ.fy_css()
    acct['主角预设'] = n_pc
    # 12-07 单卡：日里那几个模组的样式。结算、千风原、相遇日记不分纪，并进卡；跨纪的人那五份立绘表另出一份（由「跨纪的人」那个小 Mod 带着），并进卡的时候接在最后
    if ALL:
        acct['模组样式'] = {}
        for key, items in (uni.get('模组样式') or {}).items():
            text = '\n'.join(conv(unscope(mod_css_text(it), it['文件'])) for it in items)
            acct['模组样式'][key] = {'文件': [it['文件'] for it in items], '字': len(text)}
            if key == 'xera':
                xera = text
            else:
                out += '\n' + text + '\n'
        if uni['por_in_card']:
            out += '\n' + xera + '\n'
            xera = ''
    out = finish(out, '卡')
    # 平台把行内 style 重写过一遍，属性名和值之间多一个空格，照属性值认的那一处两种都认
    out = once(out, '[style*="--V:0;"]', ':is([style*="--V:0;"],[style*="--V: 0;"])', '血条见底')
    assert not re.search(r'\[style[*^$~|]?="--', out.replace(':is([style*="--V:0;"],[style*="--V: 0;"])', '')), '还有别的照行内变量的值认的选择器'
    rules = rules_of(out)
    rules, n_drop = era_filter(rules, eras)
    acct['别纪拿掉'] = n_drop
    new_css = dump(rules)
    # 线上那张卡原来带的旧样式：顶替它的那一张（此刻、单卡）照旧整段留着（老档里转不干净的旧回复还要它），另外几张是新卡，只留用得上的
    old = json.load(open(FY_BASE, encoding='utf-8'))['built_in_css']
    n = old.count('details:not([open])>summary')
    old = old.replace('details:not([open])>summary', 'details:not([open],.sz-hud)>summary')
    old = once(old, 'details>summary::after{content:"▾"', 'details:not(.sz-hud)>summary::after{content:"▾"', '旧样式')
    acct['旧样式'] = len(old)
    if keep_old is None:
        keep_old = card_key == 'maze'
    if not keep_old:
        old, n_old, c_old = OT.for_card(old, ref_rules, new_css)
        acct['旧样式'] = len(old)
        acct['旧样式删'] = n_old
    css = dump(rules_of(old)) + '\n' + new_css + '\n'
    hit = MF_BAN.search(re.sub(r'url\("data:[^"]*"\)', 'url()', css))
    assert not hit, ('样式里有平台的屏蔽词', css[max(0, hit.start() - 40):hit.end() + 40])
    acct['字'] = len(css)
    if ALL:
        def side(t, what):
            t = finish(conv(t), what)
            assert not re.search(r'\[style[*^$~|]?="--', t), (what, '照行内变量的值认的选择器')
            return dump(rules_of(t)) + '\n'
        acct['卷'] = {e: side(t, '卷样式 ' + e) for e, t in vols.items()}
        acct['跨纪'] = side(xera, '跨纪的人') if xera else ''
    return css, acct


MF_BAN = re.compile('rili|fengyue', re.I)


def scoped(css, how='id'):
    """照平台的规矩给每条选择器加 #installedBuiltInCss（@import 载进来的样式平台不管，先加好）。
    how='safe'（12-07，给 Mod 内嵌的卷样式用）：每条选择器前头垫一截 :not(#__z)（“随便哪个祖先”，权重跟一个 ID 一样）。
      Mod 的样式平台挂的时候替不替它加 #installedBuiltInCss 还没测出来：要是替它加，先加好的那种会叠成两层、一条都认不上；
      垫 :not(#__z) 的两种情形都认得上（平台不加：权重跟卡里的规则一样是一个 ID；平台加：多一个 ID，照样认）。不带 @charset（要嵌进 Mod 的样式格）。
    how='none'：不加，原样"""
    if how == 'id':
        out = dump(prefixed(rules_of(css)))
    elif how == 'safe':
        def fn(sel, body):
            ss = [s.strip() for s in OT.split_sel(sel)]
            assert not any(re.match(r'(?:html|body|\.dark)\b', s) for s in ss), ('卷样式里有认整页的选择器', sel[:80])
            return (','.join(SAFE + ' ' + s for s in ss), body)
        out = dump(walk(rules_of(css), fn))
    else:
        out = dump(rules_of(css))
    assert out.count('{') == css.count('{'), (out.count('{'), css.count('{'))
    return ('@charset "UTF-8";\n' if how == 'id' else '') + out + '\n'


# ---------------- 推图床：fy_css 分支，照内容起名，不强推，旧文件留着 ----------------
def git(cwd, *a, check=True):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if check and r.returncode:
        raise RuntimeError('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-400:]))
    return r


def push(files, branch=None):
    """files：{文件名: 字节}。返回提交号。branch 不写就是 fy_css（那五张）；单卡走 BRANCH_UNI。
    这条线路上传慢：推不上去隔一会儿再推，一共试四回。推以前数一遍这一支上的文件加起来过没过镜像一个包的线"""
    branch = branch or BRANCH
    tmp = tempfile.mkdtemp(prefix='ghfy_')
    try:
        url = 'https://github.com/%s.git' % REPO
        wd = os.path.join(tmp, 'r')
        if git(tmp, 'ls-remote', '--heads', url, branch).stdout.strip():
            git(tmp, 'clone', '-q', '--depth', '1', '--branch', branch, url, 'r')
        else:
            os.makedirs(wd)
            git(wd, 'init', '-q')
            git(wd, 'checkout', '-q', '-b', branch)
            with open(os.path.join(wd, '.gitattributes'), 'w', newline='\n') as fh:
                fh.write('* -text\n')
        for fn, data in files.items():
            with open(os.path.join(wd, fn), 'wb') as fh:
                fh.write(data)
        total = sum(os.path.getsize(os.path.join(wd, f)) for f in os.listdir(wd) if os.path.isfile(os.path.join(wd, f)))
        if total > CAP:
            raise SystemExit('图床 %s 这一支加上这一回的要 %.1f MB，过了镜像一个包的线（%d MB）。换一支新的分支（fy_shell_css.py 的 BRANCH_UNI 往后挪一号）再推。' % (branch, total / 1048576, CAP // 1048576))
        git(wd, 'add', '-A')
        if not git(wd, 'status', '--porcelain').stdout.strip():
            return git(wd, 'rev-parse', 'HEAD').stdout.strip()
        git(wd, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', '%s：%s' % (branch, '、'.join(sorted(files))))
        commit = git(wd, 'rev-parse', 'HEAD').stdout.strip()
        import time
        for i in range(4):
            r = git(wd, 'push', '-q', url, 'HEAD:refs/heads/%s' % branch, check=False)
            if not r.returncode:
                return commit
            print('  第 %d 回没推上去：%s' % (i + 1, (r.stderr or r.stdout).strip()[-200:]))
            time.sleep(20 * (i + 1))
        raise SystemExit('图床推了四回都没上去，停。等线路好了整条命令重跑（已经推上去的照清单不重推）。')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def fetch_check(url, size):
    import time
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read()
            if len(body) == size:
                return True
            print('  大小对不上', len(body), size)
        except Exception as ex:
            print('  第', i + 1, '回没取到：', ex)
        time.sleep(6 * (i + 1))
    return False


def publish(card_key, css_scoped, do_push=True):
    """返回 (地址, 账)。同一份内容推过了就照清单用原来那个地址"""
    return publish_many([(card_key, css_scoped)], do_push)[0]


def publish_many(items, do_push=True, branch=None):
    """items：[(起名用的键, 加好前缀的样式)]。文件名 fy_<键>_<内容的 sha 前十二位>.css；清单里有的不重推，没有的并成一回提交推上去，再一份一份取回来核大小。
    返回 [(地址, 账)]，次序同 items"""
    man = json.load(open(MAN, encoding='utf-8')) if os.path.exists(MAN) else {}
    rows, new = [], {}
    for key, text in items:
        data = text.encode('utf-8')
        fname = 'fy_%s_%s.css' % (key, hashlib.sha256(data).hexdigest()[:12])
        rows.append((key, fname, data))
        if fname not in man:
            new[fname] = data
    commit = None
    if new and do_push:
        commit = push(new, branch)
        for key, fname, data in rows:
            if fname in new:
                man[fname] = {'commit': commit, 'bytes': len(data), 'card': key}
                if branch:
                    man[fname]['branch'] = branch
        json.dump(man, open(MAN, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    out = []
    for key, fname, data in rows:
        if fname in man:
            c, how = man[fname]['commit'], ('新推' if fname in new else '推过了')
        else:
            c, how = 'NOPUSH', '没推'
        url = 'https://cdn.jsdelivr.net/gh/%s@%s/%s' % (REPO, c, fname)
        ok = None
        if c != 'NOPUSH':
            ok = fetch_check(url, len(data))
            if not ok:
                raise SystemExit('图床上的样式取不到或者大小不对：' + url)
        out.append((url, {'文件': fname, '字节': len(data), '提交': c, '怎么来的': how, '取回核过': ok}))
    return out
