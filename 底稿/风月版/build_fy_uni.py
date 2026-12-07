#!/usr/bin/env python3
# 风月版·五局一本 打包（12-07）：外壳（fy_shell.py 单卡 出的）加切好的世界书（fy_uni.py build 出的），出一张卡和几卷 Mod。
# 用法（仓库根上）：
#   python -I -X utf8 底稿/风月版/build_fy_uni.py [--ver 12-07] [--split] [--no-prob] [--shell 外壳.json]
#     --ver      版本记号，写进文件名和清单
#     --split    各纪的卷拆成“本篇”“扩展”两个 Mod（Mod 传不了九兆上下的大文件时用；扩展是 fy_uni.EXT 那几个文件夹）
#     --no-prob  不带加权条目（平台的概率模式不通的时候用；外壳那一头要照 --no-dice 出）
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
WHOLE = 11 * 1048576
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


def vol_css(tag):
    p = os.path.join(BASE, '外壳', '卷样式_%s.css' % tag)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else None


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
    card_lore, marks = [], {}
    skip_titles = set(iface.get('别再并进来') or [])
    for x in parts[U.CARD]:
        if x['_title'] in skip_titles:
            continue
        if no_prob and x['value_type'] == 1:
            continue
        e = clean(x)
        for part, g, vol, tag, blurb in VOLS:
            if x['_game'] == g and x['_title'].startswith(RESIDENT[g]):
                assert g not in marks, ('这一纪的常驻不止一条', g)
                e['value'] = e['value'] + CHECK % dict(vol=vol)
                marks[g] = dict(key=x['key'], key_region=x['key_region'], depth=x['depth'], sort=x['sort'])
        card_lore.append(e)
    assert set(marks) == {v[1] for v in VOLS}, ('有的纪没找到常驻', sorted(marks))
    total = len(res) + len(card_lore)
    if total > L.LIMIT_N:
        probs.append('卡的世界书一共 %d 条，过了 5000 条' % total)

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

    def put_mod(fname, name, wbk, css, what, extra=None):
        if len(wbk) > L.LIMIT_N:
            probs.append('%s 的世界书 %d 条，过了 5000 条' % (name, len(wbk)))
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
        css = vol_css(tag)
        if css is None:
            notes.append('《%s》没带样式（外壳那一头的 卷样式_%s.css 还没出）：这一纪的立绘和地图页样式要靠卡里带（外壳 --por-in-card）。' % (vol, tag))
        if split:
            main_ = [clean(x) for x in ents if L.folder_no(x_src(lb, x)) not in U.EXT]
            ext_ = [clean(x) for x in ents if L.folder_no(x_src(lb, x)) in U.EXT]
            put_mod('Mod_%s_本篇.json' % vol, vol + '·本篇', [marker] + main_, css, '%s（本篇：常驻以外的骨干）' % blurb, dict(game=g, role='本篇'))
            put_mod('Mod_%s_扩展.json' % vol, vol + '·扩展', ext_, '', '%s（扩展：命星详录、支线、羁绊、神谱、志书）' % blurb, dict(game=g, role='扩展'))
        else:
            put_mod('Mod_%s.json' % vol, vol, [marker] + [clean(x) for x in ents], css, blurb, dict(game=g, role='卷'))
    put_mod('Mod_此刻·扩展.json', '此刻·扩展', [clean(x) for x in parts[U.NOWX]], '', '迷宫纪 1001 年的扩展（命星详录、支线、羁绊、志书、生活技能）。不开也能玩，开了内容更全',
            dict(game='now', role='扩展'))
    # 日里那四个模组的世界书
    for name, head, tag in MODS:
        path = newest(head)
        wbk = convert_mod(ctx, path, probs)
        css = vol_css(tag) if tag else ''
        if tag and css is None:
            notes.append('《%s》没带样式（卷样式_%s.css 还没出）。' % (name, tag))
        put_mod('Mod_%s.json' % name, name, wbk, css, '模组「%s」的世界书（显示正则和样式在卡里）' % name, dict(game=None, role='模组', src=os.path.basename(path)))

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
    W += ['', '卡的世界书 %d 条（外壳常驻 %d、内容 %d，其中概率模式 %d 条），显示正则 %d 条。' % (c['total'], c['resident'], c['lore'], c['weighted'], c['regex_rp']), '']
    W += ['## 先后（照这个试）', '',
          '1. **先在一张私有的新卡上试**，别直接动线上那张。新建私有卡，导入 `%s`，保存。' % (c['whole'] or '单卡_小底卡.json'),
          ('   存不住（超时）的话换退路：导 `单卡_小底卡.json`，再到世界书里【导入模板】把 `单卡_世界书_第N份.json` 照号一份一份导，导一份存一回。' if c['whole'] else
           '   整卡过了 11MB，这一回只有退路：导完小底卡，再到世界书里【导入模板】把 `单卡_世界书_第N份.json` 照号一份一份导，导一份存一回。'),
          '2. 开这张卡的聊天页，先不开任何 Mod，照老办法开一局迷宫纪 1001 年（简介页建档，或者贴老凭证）。状态栏出来、世界书醒得了，卡本身就对了。',
          '3. 传《月银纪卷》：聊天页右上角【自定义配置】→【导入 JSON 文件】选 `Mod_月银纪卷.json` → 保存 →【上传为Mod】（专用 Mod，先设不公开、0 积分；名字见下表）。'
          '传完回自定义配置点【清空】再保存（不清的话这份配置自己也在生效，跟 Mod 重一遍）。',
          '4. 在 Mod 里启用《月银纪卷》，新开一段对话，从简介页翻月银纪那一本建档开局。回复正常、人物地点醒得了，就通了。',
          '5. 故意不开《月银纪卷》再开一局月银纪：头一轮正文最前头应当有一句提醒去启用它（载卷检查）。',
          '6. 都对了，再覆盖线上那张卡、把别的卷传上去。', '',
          '## 各个 Mod', '', '| 文件 | 建议的名字 | 条数 | 大小 | 什么时候开 |', '|---|---|---|---|---|']
    when = {'卷': '玩这一纪的时候开', '本篇': '玩这一纪的时候开（必开）', '扩展': '想要更全的内容再开', '模组': '想要这个功能就开，五纪通用'}
    for x in m['mods']:
        W.append('| `%s` | %s | %d | %s MB | %s |' % (x['file'], x['name'], x['entries'], mb(x['bytes']), when[x['role']]))
    W += ['', '- 玩哪一纪开哪一卷，不用全开。卷跟卷的钥匙互不相交，同时开着几卷也不会串纪、不会重。',
          '- 迷宫纪 1001 年不用开卷，卡自己带着；《此刻·扩展》开了内容更全。',
          '- 平台的规矩：作品已有显示正则时，Mod 里的正则不生效。所以结算、千风原、相遇日记、跨纪的人这四个的显示正则和样式都在卡里，Mod 里只有世界书（教模型怎么写的那一条）。没开对应的 Mod，卡里那几组正则碰不到东西，不碍事。',
          '- Mod 的名字是草稿，你定。', '',
          '## 对账', '']
    s = m['sim']
    if s:
        W += ['fy_uni.py sim（%s，逐年每 %d 年取一年）：抄件 %d 份，比了 %d 回。自己那一局不一样 %d，串纪 %d，裸打的一句不一样 %d，日里醒得了没出抄件 %d，RE2 不认 %d。' % (
            s['made'], s['step'], s['copies'], s['tests'], s['anchored_diff'], s['cross_diff'], s['bare_diff'], s['uncovered'], s['re2_bad']),
            '细目在 out/发布卡_风月_单卡/转换/对账.md。', '']
    else:
        W += ['还没跑。', '']
    W += ['## 没在真平台上验过的', '',
          '- Mod 的世界书认不认正则钥匙、跟卡是不是连着扫（探针第一轮在测）。不认的话各卷整个不醒，要换分法。',
          '- Mod 能传多大（探针第二轮）。传不上去就用 `--split` 重打，一纪拆成“本篇”“扩展”两个。',
          '- 卡的世界书“概率模式”（命运骰、种子、骰表 %d 条）。不通的话用 `--no-prob` 重打，外壳照 `--no-dice` 出。' % c['weighted'],
          '- 显示正则 %d 条存不存得住（以前试过 800 条）。' % c['regex_rp'],
          '- 载卷检查那一段是给模型的规矩，没在真模型上跑过。', '']
    return '\n'.join(W) + '\n'


if __name__ == '__main__':
    main()
