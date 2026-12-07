#!/usr/bin/env python3
# 风月版·五局一本 打包（12-07）：外壳（fy_shell.py 单卡 出的）加切好的世界书（fy_uni.py build 出的），出一张卡和几卷 Mod。
# 用法（仓库根上）：
#   python -I -X utf8 底稿/风月版/build_fy_uni.py [--ver 12-07] [--split] [--no-prob] [--shell 外壳.json]
#     --ver      版本记号，写进文件名和清单
#     --split    各纪的卷拆成“本篇”“扩展”两个 Mod（Mod 传不了九兆上下的大文件时用；扩展是 fy_uni.EXT 那几个文件夹）
#     --no-prob  不带加权条目（平台的概率模式不通的时候用；外壳那一头要照 --no-dice 出）
#     --css auto|inline|import   各卷的样式（那一纪的立绘表和地图页，外壳那一头出的 卷样式_<纪>.css）怎么带：
#                inline 原文嵌进 Mod 的 custom_css；import 只写一行 @import（同一份内容外壳已经推上图床，地址在接口文件里）；
#                auto（默认）嵌了以后这个 Mod 不过 MOD_INLINE 就嵌，过了写 @import
#     --shell    外壳，默认 out/发布卡_风月_单卡/外壳/外壳_单卡.json；不在的时候拿 11-28 迷宫纪此刻那一张的外壳垫着把流水线跑通（清单里写明是垫的）
# 出在 out/发布卡_风月_单卡/导入/：
#   单卡_整卡.json                外壳加卡里的世界书，整张不过 11MB 才出
#   单卡_小底卡.json、单卡_世界书_第N份.json   整卡导不进去的退路：先导小底卡，再在世界书里一份一份【导入模板】
#   Mod_<卷名>.json               各卷，自定义配置的格式（pre_text、post_text、pre_prompt、custom_css、world_book、regex_replaces），导进【自定义配置】再【上传为Mod】
#   清单.json、导入说明.md
# 载卷检查（★ 这一回新起的）：每一卷多带一条短的“某某卷已载”，钥匙是那一局的锚；卡里那一纪的常驻末尾添一段，
#   这一轮没收到那一行就提醒玩家去启用那一卷。
import collections
import datetime
import hashlib
import json
import os
import re
import sys
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fy_gate as G     # noqa: E402
import fy_lore as L     # noqa: E402
import fy_uni as U      # noqa: E402

ROOT = G.ROOT
BASE = os.path.join(ROOT, 'out', '发布卡_风月_单卡')
OUT = os.path.join(BASE, '导入')
SHELL = os.path.join(BASE, '外壳', '外壳_单卡.json')
SHELL_FALLBACK = os.path.join(ROOT, 'out', '发布卡_风月_四纪', '迷宫纪此刻', '外壳_迷宫纪此刻.json')
DLC_DIR = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
PART = int(4.6 * 1048576)
MOD_INLINE = 10 * 1000 * 1000
WHOLE = 11 * 1048576
# 一条世界书多长还送得到模型手里：11-28 那几张卡里 17158 字的骨架送得到，12-07 单卡里 23265 字的骨架没送到（模型没照它写）。
# 线在这两个数当中，没有试准，过了 17158 的一律当问题停下，回去把那一条切开。
ENTRY_MAX = 17158
# 12-07c：这两条只在凭证进来的头一两轮醒，原来插入顺序 12、60，排在最末尾。照“装不下时从插入顺序小的砍起”的判断（见 fy_shell_prompt.py），挪到最大的一段。
TOP_SORT = [('# 首轮入局驱动', 9890), ('# 输出模板·完整版', 9895)]
# 卡里各纪的常驻、纪元钟、时段总纲（文件夹 40·X纪｜常驻与时钟，原来 7550 到 7554）是那一纪每轮都要的，挪到各卷（7550 到 8183）的上头：加 ERA_UP。
# 示范（8192）不动。Mod 里载卷的记号照旧抄原来的次序，Mod 文件不变。
ERA_UP = 2250
PROBE = ['【排查】这一条不走剧情，不写状态栏和任何 § 开头的行。请照实回答两件事：', '一、你这一轮收到的提示里，下面每个标题有没有？有就抄出它正文的头十个字，没有就写“没有”：', '# 角色声明｜# 世界与知情｜# 统一运行驱动｜# 检定、结算与记忆｜# 输出驱动·骨架｜# 正文输出档位｜# 正文怎么写｜# 单轮协议｜# 月银纪·常驻｜# 月银纪·示范｜〔月银纪卷已载〕｜本轮第一颗命运骰', '二、把你收到的所有以 # 开头的标题，照它们在提示里出现的先后列出来，一行一个，只列标题，不要漏。']


def too_long(name, wbk, probs):
    for e in wbk:
        n = max(len(e.get('value') or ''), sum(len(x.get('value') or '') for x in (e.get('value_configs') or [])) if e.get('value_type') != 1 else 0)
        if n > ENTRY_MAX:
            probs.append('%s 里有一条 %d 字，过了 %d（以前送得到的最长一条）：%s' % (name, n, ENTRY_MAX, (e.get('value') or '')[:24].replace('\n', ' ')))
FIELDS = ['group', 'match_type', 'key', 'key_region', 'value_type', 'value', 'value_configs', 'value_region', 'sort', 'depth', 'probability', 'enable']
SERIES = '奥尔德兰年代记'
# 各卷：(部, 局, Mod 的名字, 卷样式文件的记号, 给玩家的一句)
VOLS = [
    ('月银纪卷', 'moon', '月银纪卷', 'moon', '月银纪（最早的一万年：祭火、万兽、诸国、萨尔维斯）'),
    ('纷争纪卷', 'strife', '纷争纪卷', 'strife', '纷争纪（神与魔神的一万年，长垒）'),
    ('山铜纪卷', 'bronze', '山铜纪卷', 'bronze', '山铜纪（双王与七城的九百年）'),
    ('前传卷', 'pre', '迷宫纪前传卷', 'pre', '迷宫纪前传（2 到 1000 年：探井到黑潮）'),
]
# 日里那四个模组：(名字, 文件名的头, 样式文件的记号)
MODS = [('结算', '奥尔德兰模组_结算_', None), ('千风原', '奥尔德兰模组_千风原_', None), ('相遇日记', '奥尔德兰模组_相遇日记_', None),
        ('跨纪的人', '奥尔德兰模组_跨纪的人_', '跨纪的人')]
RESIDENT = dict(moon='# 月银纪·常驻｜', strife='# 纷争纪·常驻｜', bronze='# 山铜纪·常驻｜', pre='# 迷宫纪·常驻｜这一局在迷宫纪前传')
MARK = '〔%s已载〕'
MARK_VALUE = MARK + '《%s》在这一局里开着。这一纪的人物、地点、主线、旅伴照世界书里醒来的条目写。'
CHECK = ('\n\n【载卷检查】这一纪的人物、地点、主线、旅伴放在 Mod《%(vol)s》里，这张卡本身只带规则和这一条常驻。'
         '这一轮收到的资料里有一行“〔%(vol)s已载〕”，就是开着，照常写，这一段不用理会。'
         '没有那一行，说明玩家还没有启用《%(vol)s》：在这一轮 §正文 的头一段前头单起一句“【这一局要在 Mod 里启用《%(vol)s》，眼下没有开，这一纪的人物和主线读不到。】”，'
         '然后照手里有的资料把这一轮写完，这张卡里没有的专名不现编。往后每隔十轮再提一回，玩家说了不用提就不再提。')


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def nbytes(o):
    return len(dumps(o).encode('utf-8'))


def clean(x):
    return collections.OrderedDict((k, x[k]) for k in FIELDS)


def title(v):
    return (v or '').lstrip().split('\n', 1)[0][:60]


def newest(head):
    """DLC 目录里某个模组最新的一份（照文件名里的版本排）。"""
    fs = sorted(f for f in os.listdir(DLC_DIR) if f.startswith(head) and f.endswith('.json') and '本地测' not in f)
    assert fs, ('DLC 目录里没有', head)
    return os.path.join(DLC_DIR, fs[-1])


def mod_obj(wb, css=''):
    return collections.OrderedDict(pre_text='', post_text='', pre_prompt='', custom_css=css, world_book=wb, regex_replaces=[])


def vol_css(tag, iface=None, mode='auto', body=0):
    """这一卷的样式。返回 (写进 custom_css 的字, 怎么带的)；外壳那一头没出这一份就是 (None, None)。body 是这个 Mod 不算样式的大小。"""
    name = '卷样式_%s.css' % tag
    p = os.path.join(BASE, '外壳', name)
    if not os.path.exists(p):
        return None, None
    css = open(p, encoding='utf-8').read()
    url = (((iface or {}).get('卷样式') or {}).get(name) or {}).get('地址')
    if mode == 'import' or (mode == 'auto' and body + len(css.encode('utf-8')) > MOD_INLINE):
        assert url, ('接口文件里没有这一份卷样式的图床地址', name)
        return '@import url("%s");\n' % url, '外链'
    return css, '内嵌'


def convert_mod(ctx, path, probs):
    """日里的一个模组的世界书 → 风月的条目（不收窄，照它自己的门控）。"""
    j = json.load(open(path, encoding='utf-8'))
    out = []
    for i, e in enumerate((j.get('prompt') or {}).get('lorebook') or []):
        outs, info = ctx.convert(e, home=L.era_of(e))
        if info['skip']:
            probs.append('模组 %s 第 %d 条没转成：%s' % (os.path.basename(path), i, info['skip']))
            continue
        for key, region in outs:
            out.append(collections.OrderedDict(
                group=e.get('folder') or '', match_type=3, key=key, key_region=region, value_type=0, value=L.ban_fix(e['content'], []), value_configs=[],
                value_region=sum(L.RV.get(x, 0) for x in e.get('impactRange') or []) or 1, sort=e['priority'], depth=max(1, int(e.get('scanDepth') or 1)),
                probability=e.get('probability', 100), enable=bool(e.get('enabled', True))))
    return out


def main():
    argv = sys.argv[1:]

    def opt(k, dflt=None):
        if k in argv:
            i = argv.index(k)
            v = argv[i + 1]
            del argv[i:i + 2]
            return v
        return dflt
    ver = opt('--ver', datetime.datetime.now().strftime('%m-%d'))
    shell_p = opt('--shell', SHELL)
    css_mode = opt('--css', 'auto')
    assert css_mode in ('auto', 'inline', 'import'), '用法见文件头'
    split = '--split' in argv
    no_prob = '--no-prob' in argv
    probs, notes = [], []
    fallback = not os.path.exists(shell_p)
    if fallback:
        shell_p = SHELL_FALLBACK
        notes.append('外壳是垫的（%s）：单卡的外壳还没出，这一包只能看数，不能导。' % os.path.relpath(shell_p, ROOT).replace(os.sep, '/'))
    raw = open(shell_p, 'rb').read()
    shell = json.loads(raw.decode('utf-8'))
    ip = shell_p[:-5] + '.接口.json'
    iface = json.load(open(ip, encoding='utf-8')) if os.path.exists(ip) else {}
    res = [e for e in (shell.get('world_bk') or [])]
    if fallback:
        res = [e for e in res if e['key'].startswith('[\\s\\S]')][:5]
    assert all(list(e) == FIELDS for e in res), '外壳里世界书条目的字段跟风月的对不上'
    parts = U.load_parts()
    rep = json.load(open(os.path.join(U.OUT, '转换报告.json'), encoding='utf-8'))
    sim_p = os.path.join(U.OUT, '对账报告.json')
    sim = json.load(open(sim_p, encoding='utf-8')) if os.path.exists(sim_p) else None
    lb = json.load(open(os.path.join(ROOT, rep['src']), encoding='utf-8'))['prompt']['lorebook']
    assert hashlib.sha256(open(os.path.join(ROOT, rep['src']), 'rb').read()).hexdigest() == rep['src_sha256'], '全本变了，先重跑 fy_uni.py build'
    U.mend(lb)
    ctx, msgs, gs = U.setup(lb)

    # 卡：外壳的常驻加“卡”那一部；各纪常驻末尾添载卷检查
    card_lore, marks, tops, era_up = [], {}, [], []
    skip_titles = set(iface.get('别再并进来') or [])
    for x in parts[U.CARD]:
        if x['_title'] in skip_titles:
            continue
        if no_prob and x['value_type'] == 1:
            continue
        e = clean(x)
        for head, st in TOP_SORT:
            if e['value'].startswith(head):
                e['sort'] = st
                tops.append(head)
        if (e.get('group') or '').startswith('40·') and int(e['sort']) < 7600:
            assert int(e['sort']) >= 7550, ('常驻与时钟那一夹的次序不在预想的那一段', e['sort'], e['value'][:20])
            e['sort'] = int(e['sort']) + ERA_UP
            era_up.append(e['sort'])
        for part, g, vol, tag, blurb in VOLS:
            if x['_game'] == g and x['_title'].startswith(RESIDENT[g]):
                assert g not in marks, ('这一纪的常驻不止一条', g)
                e['value'] = e['value'] + CHECK % dict(vol=vol)
                marks[g] = dict(key=x['key'], key_region=x['key_region'], depth=x['depth'], sort=x['sort'])
        card_lore.append(e)
    assert set(marks) == {v[1] for v in VOLS}, ('有的纪没找到常驻', sorted(marks))
    assert sorted(tops) == sorted(h for h, _ in TOP_SORT), ('要挪到末一段的条目没找全或者不止一条', tops)
    assert era_up and max(era_up) < 9890, ('各纪常驻挪上去以后撞了最大那一段', era_up[:5])
    assert all(e is not x for e in card_lore for x in parts[U.CARD]), 'clean 没有抄一份，改次序会改到切卷的数据'
    total = len(res) + len(card_lore)
    if total > L.LIMIT_N:
        probs.append('卡的世界书一共 %d 条，过了 5000 条' % total)
    too_long('卡', list(res) + card_lore, probs)

    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if re.match(r'(?:单卡_|Mod_).*\.json$', f) or f in ('清单.json', '导入说明.md'):
            os.remove(os.path.join(OUT, f))
    files = []

    def put(name, obj, what, n, kind):
        txt = dumps(obj)
        m = L.BAN_RE.search(txt)
        if m:
            probs.append('屏蔽词：%s 里有“%s”' % (name, txt[max(0, m.start() - 12):m.end() + 12]))
        if re.search('(?<![一-鿿])日里', txt):
            probs.append('“日里”当平台名出现在 %s 里' % name)
        b = txt.encode('utf-8')
        with open(os.path.join(OUT, name), 'wb') as f:
            f.write(b)
        files.append(dict(file=name, kind=kind, what=what, entries=n, bytes=len(b), sha256=hashlib.sha256(b).hexdigest()))
        return len(b)

    whole = dict(shell)
    whole['world_bk'] = res + card_lore
    wb = nbytes(whole)
    whole_name = None
    if wb <= WHOLE:
        whole_name = '单卡_整卡.json'
        put(whole_name, whole, '整卡（外壳加卡里的世界书）', total, '卡')
    else:
        notes.append('整卡 %.2f MB，过了 11MB 没出，照小底卡加世界书几份的路子导。' % (wb / 1048576))
    small = dict(shell)
    small['world_bk'] = res
    put('单卡_小底卡.json', small, '小底卡（外壳，常驻 %d 条）' % len(res), len(res), '卡·退路')
    chunk, size, k, acc = [], 16, 0, len(res)
    for e in card_lore + [None]:
        n = (nbytes(e) + 1) if e is not None else 0
        if chunk and (e is None or size + n > PART):
            k += 1
            acc += len(chunk)
            put('单卡_世界书_第%d份.json' % k, {'world_book': chunk}, '卡的世界书第 %d 份（导完累计 %d 条）' % (k, acc), len(chunk), '卡·退路')
            chunk, size = [], 16
        if e is not None:
            chunk.append(e)
            size += n

    # 各纪的卷
    mods = []

    def css_for(tag, name, wbk):
        css, how = vol_css(tag, iface, css_mode, nbytes(mod_obj(wbk)))
        if css is None:
            notes.append('《%s》没带样式（外壳那一头的 卷样式_%s.css 还没出）：这一纪的立绘和地图页样式要靠卡里带（外壳 --por-in-card）。' % (name, tag))
        return css, how

    def put_mod(fname, name, wbk, css, what, extra=None):
        if len(wbk) > L.LIMIT_N:
            probs.append('%s 的世界书 %d 条，过了 5000 条' % (name, len(wbk)))
        too_long(name, wbk, probs)
        for e in wbk:
            bad = G.re2_problems(e['key'])
            if bad:
                probs.append('RE2 不认：%s %s' % (name, bad))
        b = put(fname, mod_obj(wbk, css or ''), what, len(wbk), 'Mod')
        mods.append(dict(dict(file=fname, name='%s｜%s' % (SERIES, name), short=name, entries=len(wbk), bytes=b, css_chars=len(css or '')), **(extra or {})))

    for part, g, vol, tag, blurb in VOLS:
        mk = marks[g]
        marker = collections.OrderedDict(group='40·载卷', match_type=3, key=mk['key'], key_region=mk['key_region'], value_type=0, value=MARK_VALUE % (vol, vol),
                                         value_configs=[], value_region=1, sort=mk['sort'], depth=mk['depth'], probability=100, enable=True)
        ents = [x for x in parts[part] if not (no_prob and x['value_type'] == 1)]
        if split:
            main_ = [marker] + [clean(x) for x in ents if L.folder_no(x_src(lb, x)) not in U.EXT]
            ext_ = [clean(x) for x in ents if L.folder_no(x_src(lb, x)) in U.EXT]
            css, how = css_for(tag, vol, main_)
            put_mod('Mod_%s_本篇.json' % vol, vol + '·本篇', main_, css, '%s（本篇：常驻以外的骨干）' % blurb, dict(game=g, role='本篇', css=how))
            put_mod('Mod_%s_扩展.json' % vol, vol + '·扩展', ext_, '', '%s（扩展：命星详录、支线、羁绊、神谱、志书）' % blurb, dict(game=g, role='扩展'))
        else:
            wbk = [marker] + [clean(x) for x in ents]
            css, how = css_for(tag, vol, wbk)
            put_mod('Mod_%s.json' % vol, vol, wbk, css, blurb, dict(game=g, role='卷', css=how))
    put_mod('Mod_此刻·扩展.json', '此刻·扩展', [clean(x) for x in parts[U.NOWX]], '', '迷宫纪 1001 年的扩展（命星详录、支线、羁绊、志书、生活技能）。不开也能玩，开了内容更全',
            dict(game='now', role='扩展'))
    # 日里那四个模组的世界书
    for name, head, tag in MODS:
        path = newest(head)
        wbk = convert_mod(ctx, path, probs)
        css, how = css_for(tag, name, wbk) if tag else ('', None)
        put_mod('Mod_%s.json' % name, name, wbk, css, '模组「%s」的世界书（显示正则在卡里%s）' % (name, '，立绘表在这个 Mod 的样式里' if tag else '，样式也在卡里'),
                dict(game=None, role='模组', src=os.path.basename(path), css=how))

    man = collections.OrderedDict(
        ver=ver, made=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), shell=os.path.relpath(shell_p, ROOT).replace(os.sep, '/'), shell_fallback=fallback,
        shell_sha256=hashlib.sha256(raw).hexdigest(), src=rep['src'], src_sha256=rep['src_sha256'], split=split, prob=not no_prob,
        card=dict(resident=len(res), lore=len(card_lore), total=total, whole=whole_name, whole_bytes=wb, regex_rp=len(shell.get('regex_rp') or []),
                  css_chars=len(shell.get('built_in_css') or ''), descr_chars=len(shell.get('descr') or ''), name=shell.get('name'),
                  weighted=sum(1 for e in card_lore if e['value_type'] == 1)),
        mods=mods, files=files,
        sim=None if not sim else dict(made=sim['made'], step=sim['step'], copies=sim['copies'], tests=sim['tests'], anchored_diff=len(sim['anchored_diff']),
                                      cross_diff=len(sim['cross_diff']), bare_diff=len(sim['bare_diff']), uncovered=len(sim['uncovered']), re2_bad=sim['re2_bad']),
        skipped=len(rep['skipped']), notes=notes, problems=probs)
    with open(os.path.join(OUT, '清单.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, '导入说明.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(readme(man))
    # 头一批（卡和月银纪卷，用户：先出这两样，导进去玩一段再出别的）
    if whole_name and not probs and not fallback and not split:
        zp = os.path.join(OUT, '单卡加月银纪卷_%s.zip' % ver)
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for fn in [whole_name, 'Mod_月银纪卷.json', '单卡_小底卡.json'] + [f['file'] for f in files if f['file'].startswith('单卡_世界书_')] + ['导入说明.md']:
                z.write(os.path.join(OUT, fn), fn)
        print('头一批的包：%s %.2f MB' % (os.path.relpath(zp, ROOT).replace(os.sep, '/'), os.path.getsize(zp) / 1048576))
    mb = lambda b: b / 1048576
    print('卡：常驻 %d ＋ 世界书 %d ＝ %d 条，整卡 %.2f MB%s；显示正则 %d 条' % (len(res), len(card_lore), total, mb(wb), '' if whole_name else '（过 11MB，没出整卡）',
                                                                 man['card']['regex_rp']))
    for m in mods:
        print('  %-18s %5d 条 %6.2f MB 样式 %d 字' % (m['file'], m['entries'], mb(m['bytes']), m['css_chars']))
    for x in notes:
        print('  提醒：' + x)
    for x in probs[:30]:
        print('  ✗ ' + x)
    sys.exit(1 if probs else 0)


def x_src(lb, x):
    return lb[x['_src']]


def readme(m):
    mb = lambda b: '%.1f' % (b / 1048576)
    c = m['card']
    W = ['# 风月单卡加 Mod 导入说明（%s）' % m['ver'], '',
         '%s 打的，build_fy_uni.py 自己写的。一张卡带规则和迷宫纪 1001 年，别的四纪各一卷 Mod。' % m['made'], '']
    for x in m['notes']:
        W.append('> ' + x)
    if m['notes']:
        W.append('')
    W += ['## 这一包里有什么', '', '| 文件 | 是什么 | 条数 | 大小 |', '|---|---|---|---|']
    for f in m['files']:
        W.append('| `%s` | %s | %d | %s MB |' % (f['file'], f['what'], f['entries'], mb(f['bytes'])))
    W += ['', '卡的世界书 %d 条（外壳常驻 %d、内容 %d，其中概率模式 %d 条），显示正则 %d 条。' % (c['total'], c['resident'], c['lore'], c['weighted'], c['regex_rp']),
          '卡名眼下是草稿：`%s`。简介也是草稿（开头一段说这一张带什么、别的纪开哪一卷，后头照日里那一张的题诗）。你定了在平台上直接改就行。' % (c.get('name') or ''), '']
    W += ['## 先后（照这个试）', '',
          '1. **先在一张私有的新卡上试**，别直接动线上那张。新建私有卡，导入 `%s`，保存。' % (c['whole'] or '单卡_小底卡.json'),
          ('   存不住（超时）的话换退路：导 `单卡_小底卡.json`，再到世界书里【导入模板】把 `单卡_世界书_第N份.json` 照号一份一份导，导一份存一回。' if c['whole'] else
           '   整卡过了 11MB，这一回只有退路：导完小底卡，再到世界书里【导入模板】把 `单卡_世界书_第N份.json` 照号一份一份导，导一份存一回。'),
          '2. 开这张卡的聊天页，先不开任何 Mod，照老办法开一局迷宫纪 1001 年（简介页建档，或者贴老凭证）。状态栏出来、世界书醒得了，卡本身就对了。',
          '   状态栏不出、回复原样露着 § 开头的行，先看这段对话右上角【自定义配置】里是不是有东西：里头只要带着正则，卡自己的正则就整份不生效。清空保存、刷新页面再看。',
          '3. 传《月银纪卷》：聊天页右上角【自定义配置】→【导入 JSON 文件】选 `Mod_月银纪卷.json` → 保存 →【上传为Mod】（专用 Mod，先设不公开、0 积分；名字见下表）。'
          '传完回自定义配置点【清空】再保存（不清的话这份配置自己也在生效，跟 Mod 重一遍；自定义配置里留着带正则的东西，还会把卡的状态栏整个顶掉）。',
          '4. 在 Mod 里启用《月银纪卷》，新开一段对话，从简介页翻月银纪那一本建档开局。回复正常、人物地点醒得了，就通了。',
          '5. 故意不开《月银纪卷》再开一局月银纪：头一轮正文最前头应当有一句提醒去启用它（载卷检查）。',
          '6. 都对了，再覆盖线上那张卡、把别的卷传上去。', '',
          '## 各个 Mod', '', '| 文件 | 建议的名字 | 条数 | 大小 | 样式 | 什么时候开 |', '|---|---|---|---|---|---|']
    when = {'卷': '玩这一纪的时候开', '本篇': '玩这一纪的时候开（必开）', '扩展': '想要更全的内容再开', '模组': '想要这个功能就开，五纪通用'}
    for x in m['mods']:
        W.append('| `%s` | %s | %d | %s MB | %s | %s |' % (x['file'], x['name'], x['entries'], mb(x['bytes']), x.get('css') or '没有', when[x['role']]))
    W += ['', '- 样式那一栏：各纪的立绘表和地图页样式跟着那一纪的卷走（卡里只带通用的大框和 1001 年的）。“内嵌”是原文写在 Mod 的样式格里；'
          '“外链”是只写一行 @import、内容在图床上（嵌进去这个 Mod 就过十兆的才这样）。Mod 的样式要是挂不上，那一纪的立绘和地图页出不来，别的不受影响，告诉我换成全并进卡的那一种。']
    W += ['', '- 玩哪一纪开哪一卷，不用全开。卷跟卷的钥匙互不相交，同时开着几卷也不会串纪、不会重。',
          '- 迷宫纪 1001 年不用开卷，卡自己带着；《此刻·扩展》开了内容更全。',
          '- 平台的规矩：作品已有显示正则时，Mod 里的正则不生效。所以结算、千风原、相遇日记、跨纪的人这四个的显示正则和样式都在卡里，Mod 里只有世界书（教模型怎么写的那一条）。没开对应的 Mod，卡里那几组正则碰不到东西，不碍事。',
          '- Mod 的名字是草稿，你定。',
          '- 给玩家的公告里要提一句：自己的【自定义配置】里带了正则的，这张卡的状态栏会整个不出（平台拿自定义配置的正则顶掉卡的），状态栏不出先清空自定义配置、刷新页面。', '',
          '## 对账', '']
    s = m['sim']
    if s:
        W += ['fy_uni.py sim（%s，逐年每 %d 年取一年）：抄件 %d 份，比了 %d 回。自己那一局不一样 %d，串纪 %d，裸打的一句不一样 %d，日里醒得了没出抄件 %d，RE2 不认 %d。' % (
            s['made'], s['step'], s['copies'], s['tests'], s['anchored_diff'], s['cross_diff'], s['bare_diff'], s['uncovered'], s['re2_bad']),
            '细目在 out/发布卡_风月_单卡/转换/对账.md。', '']
    else:
        W += ['还没跑。', '']
    W += ['## 覆盖线上那张卡的时候', '',
          '- 先把线上那张导出一份留底。私有新卡上都走通了，再到线上那张的编辑页导入整卡覆盖，导完看一眼世界书是不是正好 %d 条（原来的还在、重了份就清掉重导）。' % c['total'],
          '- 线上那张卡上你自己改过的地方这一包没有并进来（提示词里拿掉的身份那一句和成年那两节、九位旅伴体态那一行）。要的话覆盖以后在新卡上再改一回。',
          '- 老玩家的存档跟着卡走，接着聊就行；头一轮点快捷指令「旧档转换」让模型照新样子重写状态。老凭证（头一行没有“纪元：”）照旧认，算 1001 年的局。',
          '- 原来按纪拆的另外四张（月银纪、纷争纪、山铜纪、前传）要是发过，存档拿到这一张里读档、开对应的卷接着走。', '',
          '## 12-07 在平台上试过的', '',
          '- 整卡 10.7 MB 导得进。',
          '- 显示正则 938 条生效：迷宫纪 1001 年开一局，状态栏正常（手机）。',
          '- 自定义配置里带着正则（哪怕是占位的几条），卡自己的正则整份不生效，回复原样露着 § 开头的行；清空自定义配置、刷新就好。',
          '- 《月银纪卷》9.1 MB 传成 Mod、启用以后开月银纪的局：通了。卷里的条目醒得了（Mod 的世界书认正则钥匙），月银纪的皮和地图页换得过来，六颗命运骰出得来。',
          '- **开着《月银纪卷》的局里，模型没照骨架写**：同行页没开出来、几个人的卡片落进背包页、检定和面板是普通的行。12-07、12-07b 两版都这样；'
          '12-07b 把骨架切成两条也没用，所以不是那一条太长。',
          '- 本地照卡和《月银纪卷》的钥匙模拟：月银纪一轮要叫醒一百条上下、十五万八千字，常驻那八条的插入顺序是 12 到 66，排在最末尾。'
          '眼下的判断（**没证实**）：平台一轮装不下这么多的时候，从插入顺序小的砍起，砍掉的正好是常驻。',
          '- 12-07c 改了三处：骨架进了卡的提示词（那一格每轮必送，不走世界书）；别的常驻条目、首轮入局驱动、输出模板的插入顺序挪到最大的一段（9890 到 9966）；'
          '卡里各纪的常驻、纪元钟、时段总纲挪到各卷的上头（9800 到 9804）。'
          '**只换卡就行，Mod 不用重传。**', '',
          '## 没在真平台上验过的', '',
          '- 12-07c 这一版模型照不照骨架写（再开一局月银纪看：同行页开不开得出来、面板上三条出不出、检定是不是成了面板）。',
          '- 平台一轮到底装得下多少、装不下时砍哪一头。请看一眼模型设置里“上下文长度”是多少、能拉到多大；再在月银纪那一局里发下面这一段排查的话，把模型的回答贴给我：',
          '', '```text'] + PROBE + ['```', '',
          '- Mod 的样式挂没挂上：看月银纪的地图页有没有底图和地标、有立绘的人（旅伴）头像出不出。',
          '- 命运骰的印字对不对得上（骰出得来，原文没看到）；种子、骰表那几条概率条目。',
          '- 载卷检查：故意不开卷开一局，头一轮正文前头有没有那一句提醒。',
          '- 模型设置里的“最大输出”：你存的那份配置里是 4096。带着同行的轮次一条回复要八千到一万字，输出上限低了排在最后的记忆会被截掉，建议调到 8000 以上，公告里也提一句。', '']
    return '\n'.join(W) + '\n'


if __name__ == '__main__':
    main()
