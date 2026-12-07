#!/usr/bin/env python3
# 风月版·五局一本（12-07）：一张卡加几卷 Mod 带五局（月银纪、纷争纪、山铜纪、迷宫纪前传、迷宫纪此刻）。
# 用户 12-07：“我打算做一下风月版了，风月是可以发mod的……我觉得索性做一个单卡包含全部的吧”。分法照 风月版_单卡加模组_方向稿.md 第三节的乙。
# 用法（仓库根上）：
#   python -I -X utf8 底稿/风月版/fy_uni.py build [--src 全本.json]      切卷、转钥匙
#   python -I -X utf8 底稿/风月版/fy_uni.py sim [--step N] [--part 部名]  对账（先跑过 build）
# 出：out/发布卡_风月_单卡/转换/世界书_<部>.json、转换报告.json、转换清单.md、对账报告.json、对账.md
#
# 怎么切（一条条目可以出几份“抄件”，各只在一局里醒，钥匙互不相交）：
#   · 文件夹不带纪名的（底卡、通用规则、1001 年新添）：一份，进卡，钥匙照日里的门控原样转（不收窄）。日里靠黑名单挡别纪的，这里写成
#     “整段文字里的纪元只许是没被挡的那几种”（fy_gate.safe_multi），玩家裸打的一句照旧醒。
#   · 文件夹带纪名的：五局逐局试，这一局里醒得了就出一份，钥匙收窄到这一局的锚（fy_gate.Ctx.convert 的 only）。
#       这一纪自己的局（月银纪→月银纪，迷宫纪→前传和此刻）：照条目自己的门控；
#       别的局（活过纪元交界的人、交界那一个月）：认得到那一局的锚才出（convert 的 foreign），跟原来五张卡“别纪文件夹、这一纪也醒”一样。
#     迷宫纪的条目在前传、此刻两局怎么分，照原来拆两张时的办法（这一局里照日里的判法醒不了、另一局醒得了的，归另一局）。
#   · 抄件进哪一部：
#       卡        不带纪名的全部；各纪「40·常驻与时钟」；加权条目（骰、种子、骰表，写成风月的概率模式，Mod 的编辑页没有这个开关）；
#                 此刻那一局里不在扩展文件夹的。
#       此刻扩展  此刻那一局里扩展文件夹的（EXT：命星详录、支线、羁绊、神谱、律法、风物、谱系、真龙志、宝物志、旅行、思想与技艺、生活技能）。
#       某纪卷    月银纪、纷争纪、山铜纪、前传那一局里别的全部（骨干和扩展都在这一卷里，玩哪一纪开哪一卷）。
# 对账：一份抄件该醒的时候＝日里的判法说醒，而且这一段文字是它那一局的（裸打的一句不分局）。五局的凭证、回复、逐年都拿来比，
#   自己那一局照原来的比法一样不落，别的局拿全部话题字接上再比（串纪：甲局的消息不许把乙局的抄件叫醒）。
#   另查一遍：日里在某一局醒得了、可那一局没出抄件的。
import collections
import datetime
import hashlib
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fy_gate as G     # noqa: E402
import fy_msgs as M     # noqa: E402
import fy_lore as L     # noqa: E402

ROOT = G.ROOT
OUT = os.path.join(ROOT, 'out', '发布卡_风月_单卡', '转换')
GAMES = ['moon', 'strife', 'bronze', 'pre', 'now']
GAME_NAME = dict(moon='月银纪', strife='纷争纪', bronze='山铜纪', pre='迷宫纪前传', now='迷宫纪此刻')
HOME = {'月银纪': ('moon',), '纷争纪': ('strife',), '山铜纪': ('bronze',), '迷宫纪': ('pre', 'now')}
TWIN = dict(pre='now', now='pre')
EXT = {49, 56, 57, 58, 61, 62, 63, 64, 65, 66, 67, 68}
CARD, NOWX = '卡', '此刻扩展'
VOL = dict(moon='月银纪卷', strife='纷争纪卷', bronze='山铜纪卷', pre='前传卷')
PARTS = [CARD, VOL['moon'], VOL['strife'], VOL['bronze'], VOL['pre'], NOWX]
ROLE_BIT = {'user': 2, 'assistant': 4}


def mend(lb):
    """日里全本里叫换行切成两半的触发词接回去（正则的方括号里带着一个真的换行，打包时照换行拆成了两个词，日里那头这一条因此醒不了）。
    返回接过的条目下标。切卷和对账都照接回去的算。"""
    fixed = []
    for i, e in enumerate(lb):
        for f in ('triggerWords', 'blackListWords'):
            ws = e.get(f) or []
            out, k = [], 0
            while k < len(ws):
                w = ws[k]
                if w.startswith('/') and not G.SL.parse(w) and k + 1 < len(ws) and ws[k + 1].endswith('/') and G.SL.parse(w + '\n' + ws[k + 1]):
                    out.append(w + '\n' + ws[k + 1])
                    k += 2
                    fixed.append(i)
                    continue
                out.append(w)
                k += 1
            if len(out) != len(ws):
                e[f] = out
    return sorted(set(fixed))


def is_weighted(e):
    return e.get('contentMethod') == 'weighted' or 'content' not in e


def part_of(e, g):
    """这一份抄件进哪一部。g 是局（不带纪名的条目是 None）。"""
    if g is None or is_weighted(e) or L.folder_no(e) == 40:
        return CARD
    if g == 'now':
        return NOWX if L.folder_no(e) in EXT else CARD
    return VOL[g]


def setup(lb):
    ctx = G.Ctx(G.UNI)
    msgs = collections.OrderedDict((g, M.Msgs(g)) for g in GAMES)
    ctx.known_tides = sorted({t for m in msgs.values() for t in m.tides()})
    ctx.known_opens = sorted({o for m in msgs.values() for o in L.known_opens(lb, m)})
    creds = []
    for m in msgs.values():
        creds.extend(m.creds())
    ctx.known_creds = creds
    gs = collections.OrderedDict((g, ctx.game_set(g)) for g in GAMES)
    allv = set()
    for g, s in gs.items():
        assert not (allv & s), '五局的锚相交了：' + g
        allv |= s
    assert frozenset(allv) == ctx.ALL, '五局的锚合起来不是全集'
    return ctx, msgs, gs


def build(lb, nb):
    ctx, msgs, gs = setup(lb)
    out = collections.OrderedDict((p, []) for p in PARTS)
    rep = dict(picked=collections.Counter(), kinds=collections.Counter(), skipped=[], flags=[], ban=[], split=0, weighted=0, sibling=0, copies=collections.Counter(),
               dead=[])
    wake_cache = {}

    def can_wake(g, i, e):
        k = (g, i)
        if k not in wake_cache:
            wake_cache[k] = msgs[g].can_wake(e)
        return wake_cache[k]

    def emit(i, e, g, outs, info, cls):
        part = part_of(e, g)
        title = M.title_of(e)
        rep['picked'][(part, cls)] += 1
        for k in info['kinds']:
            rep['kinds'][k] += 1
        for f in dict.fromkeys(info['flags']):
            rep['flags'].append(dict(i=i, game=g, folder=e['folder'], title=title, flag=f))
        if len(outs) > 1:
            rep['split'] += 1
        if is_weighted(e):
            rep['weighted'] += 1
            tot = sum(int(c.get('probability') or 0) for c in e['contents'])
            assert tot == 100, ('加权条目的概率合计不是一百', i, tot)
            val, cfg, vt = '', [dict(value=L.ban_fix(c['content'], rep['ban']), probability=int(c['probability'])) for c in e['contents']], 1
        else:
            val, cfg, vt = L.ban_fix(e['content'], rep['ban']), [], 0
        for key, region in outs:
            out[part].append(collections.OrderedDict(
                group=e.get('folder') or '', match_type=3, key=key, key_region=region, value_type=vt, value=val, value_configs=cfg,
                value_region=sum(L.RV.get(x, 0) for x in e.get('impactRange') or []) or 1, sort=e['priority'], depth=max(1, int(e.get('scanDepth') or 1)),
                probability=e.get('probability', 100), enable=bool(e.get('enabled', True)),
                _src=i, _game=g, _title=title, _part=({2: '玩家', 4: '回复'}[region] if len(outs) > 1 else None), _kinds=sorted(info['kinds'])))

    for i, e in enumerate(lb):
        fera = L.era_of(e)
        title = M.title_of(e)
        if fera is None:
            outs, info = ctx.convert(e, weighted=True)
            if info['skip']:
                (rep['dead'] if info['skip'].startswith('这张卡里醒不了') else rep['skipped']).append(
                    dict(i=i, game=None, folder=e['folder'], title=title, why=info['skip']))
                continue
            emit(i, e, None, outs, info, '底卡' if i < nb else '底卡后头不带纪名的')
            continue
        n = 0
        for g in GAMES:
            home = g in HOME[fera]
            outs, info = ctx.convert(e, foreign=not home, only=gs[g], home=fera, weighted=True)
            dead = bool(info['skip'] and info['skip'].startswith('这张卡里醒不了'))
            if dead or (not home and not outs):
                continue
            if info['skip']:
                rep['skipped'].append(dict(i=i, game=g, folder=e['folder'], title=title, why=info['skip']))
                continue
            if home and g in TWIN and not can_wake(g, i, e) and can_wake(TWIN[g], i, e):
                rep['sibling'] += 1         # 迷宫纪的条目：这一局里照日里的判法醒不了、另一局醒得了，归另一局
                continue
            emit(i, e, g, outs, info, '这一纪' if home else '别纪文件夹、这一局也醒')
            n += 1
        rep['copies'][n] += 1
        if n == 0:
            rep['dead'].append(dict(i=i, game='*', folder=e['folder'], title=title, why='五局里都没出抄件'))
    return out, rep


def check(out):
    probs = []
    for part, lst in out.items():
        for x in lst:
            tag = '〔%s〕#%d %s' % (part, x['_src'], x['_title'])
            bad = G.re2_problems(x['key'])
            if bad:
                probs.append('RE2 不认 %s：%s' % (tag, bad))
            for v in [x['value']] + [c['value'] for c in x['value_configs']]:
                if len(v) > L.LIMIT_VALUE:
                    probs.append('正文过四万字 %s（%d 字）' % (tag, len(v)))
                if L.BAN_RE.search(v):
                    probs.append('屏蔽词 %s：正文' % tag)
            for f in ('group', 'key'):
                m = L.BAN_RE.search(x[f])
                if m:
                    probs.append('屏蔽词 %s：%s 里有“%s”' % (tag, f, x[f][max(0, m.start() - 8):m.end() + 8]))
            if not x['key']:
                probs.append('空钥匙 ' + tag)
    return probs


def strip(x):
    return {k: v for k, v in x.items() if not k.startswith('_')}


def write(out, rep, src_path, src_sha):
    os.makedirs(OUT, exist_ok=True)
    R = dict(made=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), src=os.path.relpath(src_path, ROOT).replace(os.sep, '/'), src_sha256=src_sha, parts={},
             picked={'%s｜%s' % k: v for k, v in rep['picked'].items()}, kinds=dict(rep['kinds'].most_common()), split=rep['split'], weighted=rep['weighted'],
             sibling=rep['sibling'], copies={str(k): v for k, v in sorted(rep['copies'].items())}, skipped=rep['skipped'], dead=rep['dead'], flags=rep['flags'],
             ban=[dict(old=a, new=b, n=n) for a, b, n in rep['ban']], mended=rep.get('mended') or [])
    W = ['# 风月·五局一本 世界书转换清单', '', '%s 从 %s 转的。fy_uni.py 自己写的，重跑会盖掉。' % (R['made'], R['src']), '', '| 部 | 条数 | 日里条目 | 大小 | 钥匙中位 | 九成 | 最长 | 过 1200 字 |', '|---|---|---|---|---|---|---|---|']
    for part, lst in out.items():
        klen = [len(x['key']) for x in lst]
        size = sum(L.jbytes(strip(x)) + 1 for x in lst)
        R['parts'][part] = dict(entries=len(lst), src_entries=len({x['_src'] for x in lst}), bytes=size,
                                key_chars=dict(p50=L.pct(klen, .5), p90=L.pct(klen, .9), p99=L.pct(klen, .99), max=max(klen or [0]), over1200=sum(k > 1200 for k in klen)),
                                longest=[dict(i=x['_src'], title=x['_title'], chars=len(x['key'])) for x in sorted(lst, key=lambda x: -len(x['key']))[:8]],
                                games=dict(collections.Counter(str(x['_game']) for x in lst)), value_max=max((len(x['value']) for x in lst), default=0))
        P = R['parts'][part]
        W.append('| %s | %d | %d | %.2f MB | %d | %d | %d | %d |' % (part, P['entries'], P['src_entries'], size / 1048576, P['key_chars']['p50'], P['key_chars']['p90'],
                                                                   P['key_chars']['max'], P['key_chars']['over1200']))
        with open(os.path.join(OUT, '世界书_%s.json' % part), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(part=part, src_sha256=src_sha, entries=lst), f, ensure_ascii=False, separators=(',', ':'))
    W += ['', '- 一条日里条目出几份抄件：' + '；'.join('%s 份 %d 条' % kv for kv in R['copies'].items()),
          '- 拆成“只扫玩家”“只扫回复”两条的 %d 份；加权条目（写成概率模式）%d 份；迷宫纪的条目照前传、此刻分局时归了另一局的 %d 回' % (R['split'], R['weighted'], R['sibling']),
          '- 怎么来的：' + '；'.join('%s %d' % kv for kv in R['picked'].items()),
          '- 用到的改法（一份可以占几样）：' + '；'.join('%s %d' % kv for kv in R['kinds'].items()), '']
    by = collections.defaultdict(list)
    for s in R['skipped']:
        by[re.sub(r'：.*', '', s['why'])].append(s)
    W += ['## 没转成的 %d 份' % len(R['skipped']), '']
    for why, lst in by.items():
        W += ['### %s（%d 份）' % (why, len(lst)), ''] + ['- #%d 〔%s〕%s（%s）%s' % (s['i'], s['folder'], s['title'], GAME_NAME.get(s['game'], '不分局'), '｜' + s['why'] if '：' in s['why'] else '')
                                                       for s in lst[:80]] + ['']
    W += ['## 哪一局都醒不了、没带的 %d 条' % len(R['dead']), ''] + ['- #%d 〔%s〕%s｜%s' % (s['i'], s['folder'], s['title'], s['why']) for s in R['dead'][:120]] + ['']
    fb = collections.defaultdict(list)
    for s in R['flags']:
        fb[re.sub(r'（.*?）|：.*', '', s['flag'])].append(s)
    W += ['## 转了、可有地方不是原样的 %d 处' % len(R['flags']), '']
    for why, lst in fb.items():
        W += ['### %s（%d 处）' % (why, len(lst)), ''] + ['- #%d 〔%s〕%s（%s）｜%s' % (s['i'], s['folder'], s['title'], GAME_NAME.get(s['game'], '不分局'), s['flag']) for s in lst[:40]]
        W += (['- …另有 %d 处，见 转换报告.json' % (len(lst) - 40)] if len(lst) > 40 else []) + ['']
    if R['mended']:
        W += ['## 触发词叫换行切成两半、这里接回去的（日里那头这几条醒不了，要在源稿里修）', ''] + ['- #%(i)d 〔%(folder)s〕%(title)s' % x for x in R['mended']] + ['']
    if R['ban']:
        W += ['## 屏蔽词换掉的字（只换这一份）', ''] + ['- %s → %s（%d 处）' % (x['old'], x['new'], x['n']) for x in R['ban']] + ['']
    with open(os.path.join(OUT, '转换报告.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, '转换清单.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(W) + '\n')
    return R


# ---------------- 对账 ----------------
def era_dep(e, era, home):
    """这一条的触发或黑名单里有没有认这一纪年份的（有的逐年一年不落，没有的隔一段取一年）。"""
    for w in (e.get('triggerWords') or []) + (e.get('blackListWords') or []):
        if re.search(era + r'[^|/]*?(?:\d|\\d|元)', w) or (home and '年份：' in w):
            return True
    return False


def load_parts(only=None):
    parts = collections.OrderedDict()
    for p in PARTS:
        if only and p != only:
            continue
        parts[p] = json.load(open(os.path.join(OUT, '世界书_%s.json' % p), encoding='utf-8'))['entries']
    return parts


def sim(lb, step, only=None):
    parts = load_parts(only)
    msgs = collections.OrderedDict((g, M.Msgs(g)) for g in GAMES)
    pack = {}
    for g, ms in msgs.items():
        main = ms.main
        first = [(n, r, t) for n, r, t in main if r == 'assistant' and (n.endswith('·一幕') or n == '回复·1001')]
        pack[g] = dict(main=main, creds=[(n, r, t) for n, r, t in main if r == 'user'], first=first,
                       rest=[(n, r, t) for n, r, t in main if r == 'assistant' and not (n.endswith('·一幕') or n == '回复·1001')],
                       sweep=list(ms.sweep()), locs=ms.loc_replies(), free=bool(ms.free), era=ms.era)
    # 抄件：(部, 条目, 局) → [(正则, 范围位)]
    by, kinds = collections.OrderedDict(), {}
    bad_re2 = []
    for p, lst in parts.items():
        for x in lst:
            k = (p, x['_src'], x['_game'])
            if G.re2_problems(x['key']):
                bad_re2.append(k)
            by.setdefault(k, []).append((re.compile(x['key']), x['key_region']))
            kinds.setdefault(k, set()).update(x.get('_kinds') or [])
    R = dict(made=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), step=step, copies=len(by), pieces=sum(len(v) for v in by.values()), tests=0, re2_bad=len(bad_re2),
             anchored_diff=[], cross_diff=[], bare_diff=[], bare_twice=0, old_cred=0, bare_noseat=0, nolit=0, tide_lits=0, uncovered=[], by_part={})
    t0 = time.time()

    def fy_woke(pieces, text, role):
        b = ROLE_BIT[role]
        return any((r & b) and rx.search(text) for rx, r in pieces)

    for (p, i, g), pieces in by.items():
        e = lb[i]
        fera = L.era_of(e)
        lits = M.topic_literals(e)
        nt = len(lits)
        lits = [l for l in lits if not M.is_tide(l)]
        R['tide_lits'] += nt - len(lits)
        own = [c for c in lits if G.SL._hit(e.get('triggerWords'), 'OR', c)]
        lits = lits + M.topic_samples(e)
        if not lits:
            R['nolit'] += 1
        cands = lits or ['']
        joined = '\n'.join(lits)
        pre = ('\n§预载｜' + '、'.join(lits)) if lits else ''
        diffs, xdiffs = [], []
        kk = kinds[(p, i, g)]

        def cmp(label, role, text, h):
            """h：这一段文字是哪一局的。"""
            R['tests'] += 1
            a = M.rili_woke(e, text, role) and (g is None or h == g)
            b = fy_woke(pieces, text, role)
            if a != b:
                if b and not a and '纪元：' not in text and '命途已确认' in text and (g is None or h != g):
                    R['old_cred'] += 1          # 1001 年老凭证（没有“纪元：”那一行）：照裸打的一句算，别局的抄件不认得它是哪一局的
                    return
                (diffs if (g is None or h == g) else xdiffs).append(('%s·%s' % (GAME_NAME[h], label), '日里醒、风月不醒' if a else '日里不醒、风月醒'))

        for h in GAMES:
            P = pack[h]
            near = g is None or h == g      # 自己那一局（不分局的抄件五局都算自己的）
            for n, role, t in P['main']:
                cmp(n + '（原样）', role, t, h)
            if near:
                for n, role, t in P['creds'] + P['first']:
                    for c in cands:
                        if c:
                            cmp(n + '＋' + c, role, t + '\n' + c, h)
                    if role == 'assistant' and pre:
                        cmp(n + '＋预载', role, t + pre, h)
                for n, role, t in P['rest']:
                    if lits:
                        cmp(n + '＋全部的字', role, t + '\n' + joined + pre, h)
                for n, fmt in P['locs']:
                    for c in own:
                        cmp(n + '·地点写“' + c + '”', 'assistant', fmt.replace('%s', c, 1), h)
            elif lits:
                # 串纪：别的局的凭证和回复接上这一条全部的字，不许醒
                for n, role, t in P['main']:
                    cmp(n + '＋全部的字', role, t + '\n' + joined + (pre if role == 'assistant' else ''), h)
                for n, fmt in P['locs'][::7]:
                    for c in own[:3]:
                        cmp(n + '·地点写“' + c + '”', 'assistant', fmt.replace('%s', c, 1), h)
            yd = era_dep(e, P['era'], fera == P['era'])
            k = step if yd else max(step, 173)
            per = 2 if P['free'] else 1
            for j, (yt, role, t) in enumerate(P['sweep']):
                if j % (per * k) >= per and yt[0].isdigit():
                    continue
                lab = '逐年·%s·%s' % (yt, '回复' if role == 'assistant' else '凭证')
                cmp(lab + '（原样）', role, t, h)
                if lits:
                    cmp(lab, role, t + '\n' + joined + (pre if role == 'assistant' else ''), h)
        rec = dict(part=p, i=i, game=g, folder=e['folder'], title=M.title_of(e))
        if diffs:
            R['anchored_diff'].append(dict(rec, n=len(diffs), first=diffs[:4], kinds=dict(collections.Counter(x[1] for x in diffs))))
        if xdiffs:
            R['cross_diff'].append(dict(rec, n=len(xdiffs), first=xdiffs[:4]))
        # 裸打的一句
        bdiff = []
        for role in ('user', 'assistant'):
            for c in cands + ([joined] if len(lits) > 1 else []):
                if not c:
                    continue
                R['tests'] += 1
                a, b = M.rili_woke(e, c, role), fy_woke(pieces, c, role)
                if a == b:
                    continue
                if a and not b and role == 'assistant' and '拆两条' in kk:
                    R['bare_noseat'] += 1
                elif a and not b and g is not None and g not in HOME.get(fera, ()):
                    pass        # 别纪文件夹的抄件不认裸打的一句（它自己那一局的抄件认）
                else:
                    bdiff.append((role, c[:20], '日里醒、风月不醒' if a else '日里不醒、风月醒'))
        if bdiff:
            R['bare_diff'].append(dict(rec, n=len(bdiff), first=bdiff[:3], kinds=sorted(kk)))
    # 裸打的一句上会重的：同一条条目有两份自己那一局的抄件（迷宫纪前传、此刻），都不要锚
    twice = collections.Counter()
    for (p, i, g), pieces in by.items():
        if g in TWIN:
            e = lb[i]
            for c in M.topic_literals(e)[:6]:
                if fy_woke(pieces, c, 'user'):
                    twice[i] += 1
                    break
    R['bare_twice'] = sum(1 for v in twice.values() if v > 1)
    # 日里在某一局醒得了、可没出抄件的
    if not only:
        have = collections.defaultdict(set)
        for (p, i, g) in by:
            have[i].add(g)
        rep = json.load(open(os.path.join(OUT, '转换报告.json'), encoding='utf-8'))
        skipped = {(x['i'], x['game']) for x in rep['skipped']}
        for i, e in enumerate(lb):
            fera = L.era_of(e)
            if None in have[i]:
                continue
            for g in GAMES:
                if g in have[i] or (i, g) in skipped or (i, None) in skipped:
                    continue
                home = fera is None or g in HOME[fera]
                if (msgs[g].can_wake(e, 97) if home else msgs[g].can_wake_foreign(e, 97)):
                    if g in TWIN and TWIN[g] in have[i] and not home:
                        continue
                    R['uncovered'].append(dict(i=i, game=g, folder=e['folder'], title=M.title_of(e)))
    R['seconds'] = round(time.time() - t0)
    for p in parts:
        R['by_part'][p] = dict(copies=sum(1 for k in by if k[0] == p), anchored=sum(1 for x in R['anchored_diff'] if x['part'] == p),
                               cross=sum(1 for x in R['cross_diff'] if x['part'] == p), bare=sum(1 for x in R['bare_diff'] if x['part'] == p))
    tag = ('_' + only) if only else ''
    with open(os.path.join(OUT, '对账报告%s.json' % tag), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    W = ['# 风月·五局一本 对账（日里的判法对风月的钥匙）', '', '%s，fy_uni.py 自己写的。' % R['made'], '',
         '- 抄件 %d 份（风月 %d 条），比了 %d 回，%d 秒；逐年每 %d 年取一年（不认那一纪年份的条目每 173 年取一年）' % (R['copies'], R['pieces'], R['tests'], R['seconds'], step),
         '- RE2 不认的钥匙：%d 份' % R['re2_bad'],
         '- 自己那一局的消息上不一样：%d 份' % len(R['anchored_diff']),
         '- 串纪（别的局的消息把它叫醒了，或者该醒没醒）：%d 份' % len(R['cross_diff']),
         '- 玩家裸打的一句上不一样：%d 份' % len(R['bare_diff']),
         '- 日里在某一局醒得了、可那一局没出抄件的：%d 处' % len(R['uncovered']),
         '- 记数不算毛病的：1001 年老凭证（没有“纪元：”那一行）上别局的抄件醒了 %d 回；没有 §底座 的“回复”里提到话题、拆两条的条目没醒 %d 回；'
         '裸打一句上前传、此刻两份抄件都醒的 %d 条' % (R['old_cred'], R['bare_noseat'], R['bare_twice']),
         '- 条目的字里是潮汐一截的 %d 个（不当话题接）；没有话题字可接的 %d 份' % (R['tide_lits'], R['nolit']), '',
         '| 部 | 抄件 | 自己那一局不一样 | 串纪 | 裸打不一样 |', '|---|---|---|---|---|']
    W += ['| %s | %d | %d | %d | %d |' % (p, x['copies'], x['anchored'], x['cross'], x['bare']) for p, x in R['by_part'].items()] + ['']
    for name, key in (('自己那一局的消息上不一样', 'anchored_diff'), ('串纪', 'cross_diff')):
        if R[key]:
            W += ['## ' + name, '']
            for x in R[key][:300]:
                W.append('- 〔%s〕#%d 〔%s〕%s（%s）：%d 回；头几回：%s' % (x['part'], x['i'], x['folder'], x['title'], GAME_NAME.get(x['game'], '不分局'), x['n'],
                                                                 '；'.join('%s→%s' % (a.replace('\n', ' ')[:80], b) for a, b in x['first'])))
            W.append('')
    if R['bare_diff']:
        W += ['## 裸打的一句上不一样', '']
        for x in R['bare_diff'][:300]:
            W.append('- 〔%s〕#%d 〔%s〕%s（%s）：%d 回；%s；改法 %s' % (x['part'], x['i'], x['folder'], x['title'], GAME_NAME.get(x['game'], '不分局'), x['n'],
                                                              '；'.join('%s 说“%s”→%s' % t for t in x['first']), '、'.join(x['kinds'])))
        W.append('')
    if R['uncovered']:
        W += ['## 日里醒得了、没出抄件的', ''] + ['- #%d 〔%s〕%s（%s）' % (x['i'], x['folder'], x['title'], GAME_NAME[x['game']]) for x in R['uncovered'][:300]] + ['']
    with open(os.path.join(OUT, '对账%s.md' % tag), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(W) + '\n')
    print('对账：抄件 %d 份，比了 %d 回（%d 秒）；RE2 不认 %d；自己那一局不一样 %d；串纪 %d；裸打不一样 %d；没出抄件可醒得了 %d' % (
        R['copies'], R['tests'], R['seconds'], R['re2_bad'], len(R['anchored_diff']), len(R['cross_diff']), len(R['bare_diff']), len(R['uncovered'])))
    return R


def main():
    argv = sys.argv[1:]

    def opt(k, dflt=None):
        if k in argv:
            i = argv.index(k)
            v = argv[i + 1]
            del argv[i:i + 2]
            return v
        return dflt
    src = opt('--src', L.SRC)
    step = int(opt('--step', '1'))
    only = opt('--part')
    cmd = argv[0] if argv else ''
    assert cmd in ('build', 'sim'), '用法见文件头'
    raw = open(src, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    lb = json.loads(raw.decode('utf-8'))['prompt']['lorebook']
    nb = L.base_count()
    assert all(L.era_of(e) is None for e in lb[:nb]) and L.era_of(lb[nb]) is not None, '底卡那一段的条数跟 src/rili_v7.json 对不上'
    mended = mend(lb)
    if cmd == 'build':
        print('全本 %s：世界书 %d 条（底卡 %d）' % (os.path.basename(src), len(lb), nb))
        if mended:
            print('触发词叫换行切成两半、接回去的：' + '、'.join('#%d %s' % (i, M.title_of(lb[i])) for i in mended))
        out, rep = build(lb, nb)
        probs = check(out)
        rep['mended'] = [dict(i=i, folder=lb[i]['folder'], title=M.title_of(lb[i])) for i in mended]
        R = write(out, rep, src, sha)
        for p, x in R['parts'].items():
            print('【%s】%d 条（日里 %d 条），%.2f MB；钥匙最长 %d 字、过 1200 字 %d 条；局 %s' % (
                p, x['entries'], x['src_entries'], x['bytes'] / 1048576, x['key_chars']['max'], x['key_chars']['over1200'], x['games']))
        print('一条出几份：%s；拆两条 %d；加权 %d；归另一局 %d；没转成 %d 份；哪一局都醒不了 %d 条；要看的 %d 处' % (
            R['copies'], R['split'], R['weighted'], R['sibling'], len(R['skipped']), len(R['dead']), len(R['flags'])))
        print('   ' + '；'.join('%s %d' % kv for kv in R['kinds'].items()))
        for pr in probs[:30]:
            print('   ✗', pr)
        over = [p for p, x in R['parts'].items() if x['entries'] > L.LIMIT_N]
        if over:
            print('   ✗ 过了 5000 条：' + '、'.join(over))
        sys.exit(1 if (probs or over) else 0)
    else:
        R = sim(lb, step, only)
        sys.exit(1 if (R['re2_bad'] or R['anchored_diff'] or R['cross_diff'] or R['uncovered']) else 0)


if __name__ == '__main__':
    main()
