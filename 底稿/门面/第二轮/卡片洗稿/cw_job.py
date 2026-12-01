#!/usr/bin/env python3
# cw.py 的切活和收稿（cut、recv）。用法见 cw.py 开头。
import glob
import json
import os
import re

import cw

HERE = cw.HERE
IN = os.path.join(HERE, '输入')
PK = os.path.join(HERE, '包')
OUT = os.path.join(HERE, '成稿')
for d in (IN, PK, OUT):
    os.makedirs(d, exist_ok=True)

FIELDS_P = ('bg', 'meet', 'hook')
FIELDS_L = ('hook', 'open')


def trim(t, n):
    t = '\n'.join(l for l in t.split('\n') if not l.startswith('> 条目设置'))
    return t if len(t) <= n else t[:n] + '\n（后略）'


def cut(per=16):
    ents = cw.load_wb()
    byi = {e['i']: e for e in ents}
    M = cw.get_match()
    todo = json.load(open(os.path.join(cw.CACHE, 'star_todo.json'), encoding='utf-8'))
    brief = open(os.path.join(HERE, '派活说明.md'), encoding='utf-8').read()
    names = []
    for ji, k, era, fp in cw.cards_iter():
        C = json.load(open(fp, encoding='utf-8'))
        shown = {c['name'] for c in era.get('cast', [])} | {c['name'] for c in era.get('meet', [])}
        ppl = [(n, p) for n, p in C.get('people', {}).items() if n in shown and any(p.get(f) for f in FIELDS_P)]
        groups = [ppl[i:i + per] for i in range(0, len(ppl), per)] or [[]]
        for gi, grp in enumerate(groups):
            job = '%s_%s' % (ji, k) + ('_%d' % (gi + 1) if len(groups) > 1 else '')
            inp = {'活名': job, '纪': ji, '时代': '%s（%s）' % (era['title'], era.get('years', '')), 'lines': {}, 'people': {}}
            mats, seen = [], set()
            if gi == 0:
                for ln, v in C.get('lines', {}).items():
                    inp['lines'][ln] = {f: v[f] for f in FIELDS_L if v.get(f)}
                    for e in ents:
                        if e['f'].startswith('41·') and e['title'].endswith('｜' + ln):
                            mats.append('## 主线条目：%s\n\n%s' % (ln, trim(e['text'], 4500)))
                            break
            for n, p in grp:
                d = {'kind': p.get('kind'), 'head': p.get('head')}
                for f in FIELDS_P:
                    if p.get(f):
                        d[f] = p[f]
                if p.get('line'):
                    d['line'] = p['line']
                sc = todo.get('%s|%s' % (ji, k), {}).get(n)
                if sc:
                    d['stars_compress'] = sc
                inp['people'][n] = d
                m = M.get('%s|%s|%s' % (ji, k, n)) or {}
                ids = [x for x in (m.get('prim'), m.get('bg')) if x is not None]
                refs = []
                for i in ids:
                    if i not in seen:
                        seen.add(i)
                        mats.append('## 条目 #%d（%s）\n\n%s' % (i, byi[i]['f'], trim(byi[i]['text'], 5000 if i == m.get('prim') else 2500)))
                    refs.append('#%d' % i)
                inp['people'][n]['_材料'] = '、'.join(refs) or '世界书里没对上条目，照原稿只洗字句，不添事实'
            json.dump(inp, open(os.path.join(IN, job + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            out_rel = '底稿/门面/第二轮/卡片洗稿/成稿/%s.json' % job
            pk = [brief, '\n\n# 这一份的成稿路径\n\n`%s`\n' % out_rel,
                  '\n# 输入稿\n\n`_材料` 一栏告诉你这个人对应材料里哪几条条目。\n\n```json\n' + json.dumps(inp, ensure_ascii=False, indent=1) + '\n```\n',
                  '\n# 材料（世界书条目原文，只用来核对事实，不往卡片里搬往后的事）\n\n' + '\n\n'.join(mats)]
            open(os.path.join(PK, job + '.md'), 'w', encoding='utf-8', newline='\n').write(''.join(pk))
            names.append(job)
    open(os.path.join(HERE, '活名_全.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(names) + '\n')
    sizes = [os.path.getsize(os.path.join(PK, j + '.md')) for j in names]
    print(len(names), '份活，包最大 %dKB，合计 %dKB' % (max(sizes) // 1024, sum(sizes) // 1024))


# ---------------------------------------------------------------- 收稿
BAN_P_ANY = ['——', '—', '；', '...']
BAN_P_OUT = ['…', '！']
BAN_W = ['学宫', '客栈', '朝廷', '门客', '时辰', '掌柜', '客官', '百官', '丫头', '宗门', '长老', '功法', '镖局',
         '一丝', '一抹', '嘴角勾起', '玩味', '命运的齿轮', '历史的车轮', '山雨欲来', '不禁', '深不可测', '恐怖如斯', '威压', '修为',
         '封锁令', '军令', '除籍', '审批', '登记', '编制', '条例', '抚恤', '核验', '流程', '资质', '注册', '合规', '晋升',
         '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '月相', '量子', '熵', '坐标', '频率', '能量', '系统',
         '只给 AI', '只给AI', '玩家能改', '裁定', '★', '江湖', '师父', '徒弟', '既已', '便将', '原该', '头一回', '照旧', '作数', '咱们', '后头', '前头', '里头', '外头', '上头', '哪儿', '这儿', '甭', '啥', '俺', '修仙', '内力', '武功', '一脉', '城主']
han = lambda s: len(re.findall(r'[一-鿿]', s or ''))


def outside_quotes(s):
    return re.sub(r'“[^”]*”', '', s)


def nums(s):
    return re.findall(r'\d+', s)


def check_field(old, new, names, mat, kind, notes):
    why = []
    if not isinstance(new, str) or not new.strip():
        return ['空的']
    if new == old:
        return []
    for p in BAN_P_ANY:
        if p in new and p not in old:
            why.append('标点' + p)
    for p in BAN_P_OUT:
        if p in outside_quotes(new) and p not in outside_quotes(old):
            why.append('引号外' + p)
    if ('：' in new or ':' in new) and not ('：' in old or ':' in old):
        why.append('新添冒号')
    for w in BAN_W:
        if w in new and w not in old:
            why.append('禁词' + w)
    if new.count('祂') != old.count('祂') and not ('祂' in old):
        why.append('添了祂')
    a, b = han(old), han(new)
    if kind == 'star':
        pass
    elif a >= 30:
        if not (0.78 * a <= b <= 1.22 * a):
            why.append('篇幅%d→%d' % (a, b))
    elif abs(a - b) > 8:
        why.append('篇幅%d→%d' % (a, b))
    noted = ' '.join(notes)
    for n in nums(old):
        if n not in nums(new) and n not in noted and kind != 'star':
            why.append('丢了数' + n)
    for n in nums(new):
        if n not in nums(old) and n not in mat:
            why.append('添了材料里没有的数' + n)
    for t in re.findall(r'[【「《“]([^】」》”]{1,12})[】」》”]', old):
        if kind not in ('linehook', 'star') and t not in new and t not in noted:
            why.append('丢了专名' + t)
    for n in (names if kind != 'star' else ()):
        if n in old and n not in new and n not in noted:
            why.append('丢了名字' + n)
    if kind == 'linehook':
        if not (new.startswith('“') and new.endswith('”')) and old.startswith('“'):
            why.append('引号')
        if new.count('“') != old.count('“'):
            why.append('引号数')
    if '你' in new and kind == 'star':
        why.append('星里写了你')
    return why


TERMS = ['金血', '命星', '命路', '旅印', '位阶', '渊染', '残响', '凝名', '圣座', '胎骨', '誓心', '黄金裔', '面板', '启源', '共鸣', '灵格', '极境', '英雄', '传奇', '撼世', '天灾', '凡极']
_G = None


def global_terms():
    global _G
    if _G is None:
        _G = set(TERMS)
        for ji, k, era, fp in cw.cards_iter():
            for pl in era.get('places', []):
                _G.add(pl['name'])
            for c in era.get('cast', []) + era.get('meet', []) + era.get('legends', []):
                _G.add(c['name'])
        _G = {x for x in _G if x and len(x) >= 2}
    return _G


def names_for(era, C, ji):
    ns = set(global_terms())
    for n, p in C.get('people', {}).items():
        ns.add(n)
        ns.add(n.split('·')[0])
        for s in p.get('stars') or []:
            ns.add(s['name'])
    for c in era.get('cast', []) + era.get('meet', []) + era.get('legends', []):
        ns.add(c['name'])
        ns.add(c['name'].split('·')[0])
    for pl in era.get('places', []):
        ns.add(pl['name'])
    ns.add(era['title'])
    return {n for n in ns if n and len(n) >= 2}


def recv(write):
    rows = [['活名', '纪', '时代', '人或主线', '栏', '结果', '缘故', '旧', '新']]
    facts, unsure, missing = [], [], []
    stat = {'份': 0, '栏换了': 0, '栏没变': 0, '栏退回原样': 0, '星压了': 0, '星退回': 0, '人': set(), '旧字': 0, '新字': 0}
    jobs = [l.strip() for l in open(os.path.join(HERE, '活名_全.txt'), encoding='utf-8') if l.strip()]
    files = {}
    eras = {}
    for ji, k, era, fp in cw.cards_iter():
        eras[(ji, k)] = (era, fp)
    for job in jobs:
        op = os.path.join(OUT, job + '.json')
        if not os.path.exists(op):
            missing.append(job)
            continue
        raw = open(op, encoding='utf-8').read().strip()
        raw = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw)
        try:
            R = json.loads(raw)
        except Exception as ex:
            missing.append(job + '（JSON 读不出：%s）' % ex)
            continue
        stat['份'] += 1
        inp = json.load(open(os.path.join(IN, job + '.json'), encoding='utf-8'))
        ji = inp['纪']
        k = re.sub(r'^' + ji + '_', '', job).split('_')[0]
        era, fp = eras[(ji, k)]
        if fp not in files:
            files[fp] = json.load(open(fp, encoding='utf-8'))
        C = files[fp]
        mat = open(os.path.join(PK, job + '.md'), encoding='utf-8').read()
        names = names_for(era, C, ji)
        notes = [x for x in R.get('改了的事实', []) if isinstance(x, str)]
        for x in notes:
            facts.append('%s｜%s' % (job, x))
        for x in R.get('拿不准', []) or []:
            unsure.append('%s｜%s' % (job, x))
        for ln, v in inp['lines'].items():
            got = (R.get('lines') or {}).get(ln) or {}
            for f, old in v.items():
                new = got.get(f)
                mynotes = [x for x in notes if x.startswith(ln)]
                why = check_field(old, new, names, mat, 'linehook' if f == 'hook' else 'line', mynotes)
                if new == old:
                    stat['栏没变'] += 1
                    continue
                if why:
                    stat['栏退回原样'] += 1
                    rows.append([job, ji, k, ln, f, '退回', '、'.join(why), old, new or ''])
                    continue
                stat['栏换了'] += 1
                stat['旧字'] += cw_han(old)
                stat['新字'] += cw_han(new)
                rows.append([job, ji, k, ln, f, '换了', '', old, new])
                C['lines'][ln][f] = new
        for n, v in inp['people'].items():
            got = (R.get('people') or {}).get(n) or {}
            mynotes = [x for x in notes if x.split('｜')[0] in (n, n.split('·')[0])]
            for f in FIELDS_P:
                if f not in v:
                    continue
                old, new = v[f], got.get(f)
                why = check_field(old, new, names, mat, 'p', mynotes)
                if new == old:
                    stat['栏没变'] += 1
                    continue
                if why:
                    stat['栏退回原样'] += 1
                    rows.append([job, ji, k, n, f, '退回', '、'.join(why), old, new or ''])
                    continue
                stat['栏换了'] += 1
                stat['人'].add((ji, k, n))
                stat['旧字'] += cw_han(old)
                stat['新字'] += cw_han(new)
                rows.append([job, ji, k, n, f, '换了', '', old, new])
                C['people'][n][f] = new
            for sn, sv in (v.get('stars_compress') or {}).items():
                new = (got.get('stars') or {}).get(sn)
                why = check_field(sv['desc'], new, names, mat, 'star', mynotes) if new else ['没写']
                if new and han(new) > sv['max'] + 4:
                    why.append('超长%d>%d' % (han(new), sv['max']))
                st = [s for s in C['people'][n].get('stars') or [] if s['name'] == sn]
                if why or not st:
                    stat['星退回'] += 1
                    rows.append([job, ji, k, n, '星·' + sn, '退回（照旧）', '、'.join(why) or '卡片里找不到这颗', sv['old'], new or ''])
                    continue
                if sv['old'].endswith('。') and not new.endswith('。'):
                    new += '。'
                if not sv['old'].endswith('。'):
                    new = new.rstrip('。')
                st[0]['text'] = new
                stat['星压了'] += 1
                rows.append([job, ji, k, n, '星·' + sn, '换了', '', sv['old'], new])
    if write:
        for fp, C in files.items():
            cw.fmt_cards.save(fp, C)
    with open(os.path.join(cw.REC, '收稿.tsv'), 'w', encoding='utf-8', newline='\n') as w:
        for r in rows:
            w.write('\t'.join(str(x).replace('\t', ' ').replace('\n', ' ') for x in r) + '\n')
    with open(os.path.join(cw.REC, '改了的事实与拿不准.md'), 'w', encoding='utf-8', newline='\n') as w:
        w.write('# 以世界书为准改了的事实（Gemini 报的）\n\n' + '\n'.join('- ' + x for x in facts) + '\n\n# 拿不准\n\n' + '\n'.join('- ' + x for x in unsure) + '\n')
    stat['人'] = len(stat['人'])
    print(stat, '没收到：', missing, '（写了）' if write else '（没写，加 --write）')


# ---------------------------------------------------------------- 第二遍：头一遍退回的栏
OUT2 = os.path.join(HERE, '成稿2')
IN2 = os.path.join(HERE, '输入2')
PK2 = os.path.join(HERE, '包2')
BRIEF2 = """# 派活说明｜门面卡片洗稿·返工（11-30）

头一遍你洗过这些栏，收稿的机械核对没过，原稿留着。这一遍把每一栏重写一回，让它过核对。

每一项给了：`old` 原稿；`try` 头一遍你写的；`why` 没过的缘故；`han` 洗完以后汉字数要落在的范围（只数汉字）。

- 缘故是“篇幅”的：照 `try` 的意思收短（或者放长），汉字数落进 `han` 的范围。先删重复的话、解释过头的话、原稿里没有的添补。
- 缘故是“丢了名字X”“丢了专名X”“丢了数X”的：X 原样写回去。
- 缘故是“添了材料里没有的数X”的：那个数拿掉。
- 缘故是标点、冒号、禁词、“添了祂”的：换掉那一处。
- 口径照旧：写给头一回来的玩家看，平常通顺的白话，主语写出来，不写谜语，不用修仙武侠古风的词，不剧透，不添原稿和 `try` 里都没有的事实。不用破折号、分号、省略号、感叹号（引号里的台词除外），不新添冒号，不写月相字。主线 hook 保留一对“”引号。

交一个 JSON 文件（不要代码围栏），路径包里写着：`{"items": {"项的编号": "重写的字"}}`，每一项都要有。

不运行任何终端命令，只读包这一个文件，只写成稿这一个文件。做完回话一两行。
"""


def cut2(per=40):
    for d in (OUT2, IN2, PK2):
        os.makedirs(d, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(cw.REC, '收稿.tsv'), encoding='utf-8')][1:]
    items = []
    for r in rows:
        job, ji, k, who, f, res, why, old, new = r
        if not res.startswith('退回') or not new or why in ('空的', '没写'):
            continue
        a = han(old)
        lo, hi = (int(0.8 * a + 0.99), int(1.2 * a)) if a >= 30 else (max(1, a - 7), a + 7)
        items.append({'job': job, 'ji': ji, 'k': k, 'who': who, 'f': f, 'old': old, 'try': new, 'why': why, 'han': '%d到%d' % (lo, hi)})
    names = []
    for ji in cw.BOOK:
        its = [x for x in items if x['ji'] == ji]
        for gi in range(0, len(its), per):
            grp = its[gi:gi + per]
            job2 = '返工_%s_%d' % (ji, gi // per + 1)
            inp = {}
            for n, x in enumerate(grp):
                x['id'] = '%s.%d' % (job2, n + 1)
                inp[x['id']] = x
            json.dump(inp, open(os.path.join(IN2, job2 + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            show = {i: {'who': x['who'], 'field': x['f'], 'old': x['old'], 'try': x['try'], 'why': x['why'], 'han': x['han']} for i, x in inp.items()}
            out_rel = '底稿/门面/第二轮/卡片洗稿/成稿2/%s.json' % job2
            open(os.path.join(PK2, job2 + '.md'), 'w', encoding='utf-8', newline='\n').write(
                BRIEF2 + '\n# 成稿路径\n\n`%s`\n\n# 这一份的项\n\n```json\n%s\n```\n' % (out_rel, json.dumps(show, ensure_ascii=False, indent=1)))
            names.append(job2)
    open(os.path.join(HERE, '活名_返工.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(names) + '\n')
    print(len(items), '栏，', len(names), '份：', names)


def recv2(write, lst='活名_返工.txt', tag=''):
    eras = {}
    for ji, k, era, fp in cw.cards_iter():
        eras[(ji, k)] = (era, fp)
    files = {}
    rows = [['返工项', '纪', '时代', '人或主线', '栏', '结果', '缘故', '旧', '新']]
    st = {'换了': 0, '还是没过': 0, '没写': 0}
    for job2 in [l.strip() for l in open(os.path.join(HERE, lst), encoding='utf-8') if l.strip()]:
        inp = json.load(open(os.path.join(IN2, job2 + '.json'), encoding='utf-8'))
        op = os.path.join(OUT2, job2 + '.json')
        R = {}
        if os.path.exists(op):
            raw = re.sub(r'^```(?:json)?\s*|\s*```$', '', open(op, encoding='utf-8').read().strip())
            R = json.loads(raw).get('items', {})
        for i, x in inp.items():
            new = R.get(i)
            if not new:
                st['没写'] += 1
                rows.append([i, x['ji'], x['k'], x['who'], x['f'], '没写', '', x['old'], ''])
                continue
            era, fp = eras[(x['ji'], x['k'])]
            if fp not in files:
                files[fp] = json.load(open(fp, encoding='utf-8'))
            C = files[fp]
            mat = open(os.path.join(PK, x['job'] + '.md'), encoding='utf-8').read()
            f = x['f']
            kind = 'star' if f.startswith('星·') else ('linehook' if (f == 'hook' and x['who'] in C.get('lines', {})) else 'p')
            old = x['old']
            why = check_field(old, new, names_for(era, C, x['ji']), mat, kind, [])
            if x.get('cap'):
                why = [w for w in why if not w.startswith('篇幅')]
                if han(new) > x['cap']:
                    why.append('超过上限%d' % x['cap'])
            elif kind == 'star':
                lim = han(old) + 12
                if han(new) > lim:
                    why.append('超长')
            if why:
                st['还是没过'] += 1
                rows.append([i, x['ji'], x['k'], x['who'], f, '还是没过（照旧）', '、'.join(why), old, new])
                continue
            if kind == 'star':
                ss = [s for s in C['people'][x['who']].get('stars') or [] if s['name'] == f[2:]]
                if not ss:
                    continue
                ss[0]['text'] = new
            elif x['who'] in C.get('lines', {}) and f in ('hook', 'open') and x['who'] not in C.get('people', {}):
                C['lines'][x['who']][f] = new
            else:
                C['people'][x['who']][f] = new
            st['换了'] += 1
            rows.append([i, x['ji'], x['k'], x['who'], f, '换了', '', old, new])
    if write:
        for fp, C in files.items():
            cw.fmt_cards.save(fp, C)
    with open(os.path.join(cw.REC, '收稿_返工%s.tsv' % tag), 'w', encoding='utf-8', newline='\n') as w:
        for r in rows:
            w.write('\t'.join(str(v).replace('\t', ' ').replace('\n', ' ') for v in r) + '\n')
    print(st, '（写了）' if write else '（没写，加 --write）')


def cut3():
    """第二轮返工：照 check_cards 的字数上限（bg 旅伴 130、相遇 90，meet 80，hook 90，星 46，主线 open 66），
    这一轮改过、又超了上限的栏，压回上限以内；另收这一轮新带进来的禁词（城主）。old 记的是 HEAD 那一版。"""
    import subprocess
    caps_p = {'meet': 80, 'hook': 90}
    items = []
    for ji, k, era, fp in cw.cards_iter():
        rel = os.path.relpath(fp, cw.ROOT).replace(chr(92), '/')
        H = json.loads(subprocess.run(['git', '-C', cw.ROOT, 'show', 'HEAD:' + rel], capture_output=True).stdout.decode('utf-8'))
        C = json.load(open(fp, encoding='utf-8'))
        cast = {c['name'] for c in era.get('cast', [])}
        job = '%s_%s' % (ji, k)
        jobs = [j for j in os.listdir(PK) if j.startswith(job + '.') or j.startswith(job + '_')]
        mjob = jobs[0][:-3] if jobs else job

        def add(who, f, cur, old, cap):
            items.append({'job': mjob, 'ji': ji, 'k': k, 'who': who, 'f': f, 'old': old, 'try': cur, 'why': '超过上限' if han(cur) > cap else '禁词城主', 'han': '%d到%d' % (max(1, cap - 18), cap), 'cap': cap})
        for n, v in C.get('lines', {}).items():
            o = H.get('lines', {}).get(n, {})
            if v.get('open') != o.get('open') and han(v.get('open')) > 66:
                add(n, 'open', v['open'], o.get('open', ''), 66)
        for n, p in C.get('people', {}).items():
            o = H.get('people', {}).get(n, {})
            caps = dict(caps_p, bg=130 if n in cast else 90)
            for f, c in caps.items():
                cur = p.get(f)
                if cur and cur != o.get(f) and (han(cur) > c or ('城主' in cur and '城主' not in (o.get(f) or ''))):
                    add(n, f, cur, o.get(f, ''), c)
            ho = {x['name']: x for x in o.get('stars') or []}
            for st in p.get('stars') or []:
                if han(st.get('text')) > 46:
                    old = (ho.get(st['name']) or {}).get('text', '')
                    add(n, '星·' + st['name'], st['text'], old or st['text'], 46)
    names = []
    for ji in cw.BOOK:
        its = [x for x in items if x['ji'] == ji]
        for gi in range(0, len(its), 40):
            grp = its[gi:gi + 40]
            job2 = '返工二_%s_%d' % (ji, gi // 40 + 1)
            inp = {}
            for n, x in enumerate(grp):
                x['id'] = '%s.%d' % (job2, n + 1)
                inp[x['id']] = x
            json.dump(inp, open(os.path.join(IN2, job2 + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            show = {i: {'who': x['who'], 'field': x['f'], 'old': x['old'], 'try': x['try'], 'why': x['why'], 'han': x['han']} for i, x in inp.items()}
            out_rel = '底稿/门面/第二轮/卡片洗稿/成稿2/%s.json' % job2
            brief = BRIEF2.replace('头一遍你洗过这些栏，收稿的机械核对没过，原稿留着。', '这些栏洗过以后超过了门面卡片的字数上限（或者带进了禁词“城主”，西幻里写伯爵、领主）。`try` 是现在卡上的字，`old` 是洗以前的字，只作参考。').replace('缘故是“篇幅”的：照 `try` 的意思收短（或者放长），汉字数落进 `han` 的范围。', '缘故是“超过上限”的：照 `try` 的意思收短，汉字数落进 `han` 的范围，不许超过上限。')
            open(os.path.join(PK2, job2 + '.md'), 'w', encoding='utf-8', newline='\n').write(
                brief + '\n# 成稿路径\n\n`%s`\n\n# 这一份的项\n\n```json\n%s\n```\n' % (out_rel, json.dumps(show, ensure_ascii=False, indent=1)))
            names.append(job2)
    open(os.path.join(HERE, '活名_返工二.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(names) + '\n')
    print(len(items), '栏，', len(names), '份：', names)


def cw_han(s):
    return han(s)


def main(a):
    if a[0] == 'cut':
        cut(int(a[1]) if len(a) > 1 else 16)
    elif a[0] == 'recv':
        recv('--write' in a)
    elif a[0] == 'cut2':
        cut2()
    elif a[0] == 'recv2':
        recv2('--write' in a)
    elif a[0] == 'cut3':
        cut3()
    elif a[0] == 'recv3':
        recv2('--write' in a, '活名_返工二.txt', '二')
    else:
        print('不认得', a)
