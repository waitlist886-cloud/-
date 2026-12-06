#!/usr/bin/env python3
# 12-05 夜：前四纪地图页（月银纪、纷争纪、山铜纪、迷宫纪前传）960 处地标的介绍交 Claude API 照文风约束写。
# 原来卡片上只有地点谱「位置」那一句地理说明（三十来个字），这一回照 1001 年那一回（map_wash.py）的口径写成两段介绍。
# 跟 1001 年不一样的地方：一处地标在地图上挂一段年份（月银纪的神渡城挂了九千年），玩家在哪一年点开都是这一段，
# 所以只写这一处在这一纪里一直是什么样，后来出的事、后世的叫法不写；材料只取这一纪、这一段年份里醒得了的条目。
#   python -I -X utf8 底稿/地图/介绍洗稿/era_wash.py show <纪> <地名…>       印提示多长、带了哪几条材料
#   python -I -X utf8 底稿/地图/介绍洗稿/era_wash.py try <纪> <地名…>        直接发（不走批处理），写 试写_前四纪/<纪>_<地名>.md
#   纪写 moon / strife / bronze / maze
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_wash as MW  # noqa: E402

AW = MW.AW
ROOT = MW.ROOT
ERA_DIR = os.path.join(ROOT, '底稿', '状态栏', '大框', 'era_map')
HEBIAO = os.path.join(ROOT, '底稿', '地图', '地点谱', '合表.tsv')
TRY = os.path.join(HERE, '试写_前四纪')
MODEL = MW.MODEL

ERA = {
    'moon': {'ji': '月银纪', 'gate': '月银纪', 'y0': 1, 'y1': 10081},
    'strife': {'ji': '纷争纪', 'gate': '纷争纪', 'y0': 0, 'y1': 11034},
    'bronze': {'ji': '山铜纪', 'gate': '山铜纪', 'y0': 1, 'y1': 947},
    'maze': {'ji': '迷宫纪前传', 'gate': '迷宫纪', 'y0': 1, 'y1': 1000},
}

RULES = MW.RULES.replace('宁短勿长。', '宁短勿长，不过二百五十。').replace(
    '玩家在迷宫纪 1001 年的局里点开状态栏的“大陆全图”，点地图上的一处地方，底下出一张小卡：地名、所属、等级、一段介绍。',
    '玩家在【纪】的局里点开状态栏的地图页，点地图上的一处地方，底下出一张小卡：地名、种类、这一处在地图上挂着的年份、一段介绍。'
).replace(
    '- 东方语感的字和中式口语、古文不用（爹、娘、俺、啥、咱、吾、汝、灶、庙、师父、徒弟、银子、铜钱、客栈、掌柜、时辰、丈、尺、寸、刻当时间单位、营寨……）。钱照这一纪写索恩、巴尔、便士。',
    '- 东方语感的字和中式口语、古文不用（爹、娘、俺、啥、咱、吾、汝、灶、庙、师父、徒弟、银子、铜钱、客栈、掌柜、时辰、丈、尺、寸、刻当时间单位、营寨……）。钱照材料里这一纪的叫法。'
).replace('# 卡面标点和禁字', '''# 这一纪、这一段年份

- 这一处在地图上挂着一段年份（原稿前头写了），玩家在这一段里哪一年点开都看到同一段介绍。先写它在这一段年份里一直是什么样、做什么用。
- 这一段年份里出过的小事、立下的规矩、修起来的东西可以写，带上年份（“约 300 年，村里的畜栏底下开过一口井”），像地方志那样记。这一纪的大转折不写：大战、围城、陷落、毁城、易主、黑潮、天灾，有名有姓的人死在这里。
- 后世的叫法、它往后变成了什么（地点谱里“后世叫什么”那一类）不写。这一纪还没有的东西不写：月银纪、纷争纪、山铜纪没有冒险者公会、旅印、面板、等级；迷宫纪前传照材料里那一段年份有的写。
- 材料里别的纪、别的年份的事只当背景，不拿来写这一处。
- 材料里不少条目只管其中一小段年份（【调用】里写着“管多少年到多少年”“探井的年月的回合里”这一类）。那一小段的样子、那几年才有的怪事和人，不当成这一处一直如此，要写就带上年份。挂着的年份很长的大地方，宁可写得概括一点。
- 材料里说的是这一处底下的迷宫、井里的层、附近别处的东西，就照原样说它在哪，别安到这一处的地面上。
- 材料少的小地方写一段八十到一百五十字就够，不硬凑两段，不拿“你路过这里可以问路”这类话填。

# 卡面标点和禁字''')


def rd(p):
    return io.open(p, encoding='utf-8').read()


def hebiao(ji):
    import csv
    return {r['名字'].strip(): r for r in csv.DictReader(io.open(HEBIAO, encoding='utf-8'), delimiter='\t') if r['纪'] == ji}


def pins(key):
    d = json.load(io.open(os.path.join(ERA_DIR, 'map_%s.json' % key), encoding='utf-8'))
    H = hebiao(ERA[key]['ji'])
    out = []
    for p in d['pins']:
        r = H.get(p['full'], {})
        out.append(dict(p, hist=(r.get('时段与年份') or '').strip(), src=(r.get('出处') or '').strip()))
    return out


def years_text(p, E):
    yn = lambda y: '元年' if y == 0 else '%d 年' % y
    if p['a'] <= E['y0'] and p['b'] >= E['y1']:
        return '这一纪一直都在'
    if p['b'] >= E['y1']:
        return '%s起' % yn(p['a'])
    if p['a'] <= E['y0']:
        return '到 %s为止' % yn(p['b'])
    return '%s至 %s' % (yn(p['a']), yn(p['b']))


_ENT = None


def entries():
    """全本卡每一条：(标题, 正文, 条目设置)"""
    global _ENT
    if _ENT is None:
        c = json.load(io.open(AW.FULLCARD, encoding='utf-8'))
        _ENT = []
        for e in c['prompt']['lorebook']:
            s = e.get('content', '')
            m = re.match(r'#+ ?(.+)', s)
            if m:
                _ENT.append((m.group(1).strip(), s, e))
    return _ENT


_RX = {}


def _rx(w):
    if w not in _RX:
        r = None
        if len(w) > 2 and w.startswith('/') and w.endswith('/'):
            try:
                r = re.compile(w[1:-1])
            except re.error:
                r = None
        else:
            r = re.compile(re.escape(w))
        _RX[w] = r
    return _RX[w]


_OK = {}


def era_entries(key, p):
    """这一处挂着的那段年份里醒得了的条目（同一段年份的几处共用）"""
    k = (key, p['a'], p['b'])
    if k not in _OK:
        _OK[k] = [x for x in entries() if era_ok(x[2], key, p)]
    return _OK[k]


def era_ok(e, key, p):
    """这一条在这一处挂着的那段年份里醒不醒得了：拿“纪元：X纪N年”去试触发和黑名单（起、中、止三个年份）"""
    E = ERA[key]
    gate = E['gate']
    ys = sorted({max(p['a'], 1), (p['a'] + p['b']) // 2 or 1, max(p['b'], 1)})
    probes = ['纪元：%s%d年' % (gate, y) for y in ys]
    trig = [_rx(w) for w in e.get('triggerWords') or []]
    trig = [t for t in trig if t]
    bl = [_rx(w) for w in e.get('blackListWords') or []]
    bl = [t for t in bl if t]
    eras = [t for t in trig if '纪元' in t.pattern]
    if not eras:
        # 没有纪元门的：只认文件夹写着这一纪的（迷宫纪的文件夹前传和 1001 年混着，不认）
        return key != 'maze' and E['ji'] in (e.get('folder') or '')
    for pr in probes:
        if any(t.search(pr) for t in eras) and not any(b.search(pr) for b in bl):
            return True
    return False


MAT_CAP = 16000
SEC_CAP = 5000
LINE_CAP = 2500


def material(key, p):
    names = [p['n'], p['full']] + p.get('keys', [])
    names = [n for n in dict.fromkeys(names) if len(n) >= 2]
    names.sort(key=len, reverse=True)
    src = [s.strip() for s in re.split(r'[、，]', p.get('src', '')) if len(s.strip()) >= 2]
    out, used, seen = [], 0, set()

    def add(title, body):
        nonlocal used
        if title in seen or used + len(body) > MAT_CAP:
            return
        seen.add(title)
        out.append(body)
        used += len(body)

    E = era_entries(key, p)
    # 一，地点谱出处那一栏点名的条目；二，标题带这一处名字的
    for s in src:
        for t, b, _ in E:
            if t == s or t.startswith(s):
                add(t, b[:SEC_CAP])
    for n in names:
        for t, b, _ in E:
            if n in t:
                add(t, b[:SEC_CAP])
    # 三，正文里提到它的（只取提到的那几行），提到得多的先
    hits = []
    for t, b, _ in E:
        if t in seen:
            continue
        c = sum(b.count(n) for n in names)
        if c:
            hits.append((c, t, b))
    hits.sort(key=lambda x: -x[0])
    for c, t, b in hits:
        lines = [ln for ln in b.split('\n') if any(n in ln for n in names)]
        add(t, ('# ' + t + '\n' + '\n'.join(lines))[:LINE_CAP])
    return out


def system(key):
    return RULES.replace('【纪】', ERA[key]['ji']) + '\n\n# 卡里正文的文风约束（照着写）\n\n' + AW.sec07()


def user(key, p):
    mats = material(key, p)
    head = ('纪：%s\n地名：%s\n种类：%s · %s\n在地图上挂着的年份：%s\n\n原稿（地点谱里这一处的位置，原样只有这一句）：\n%s\n\n'
            '地点谱记的这一处在这一纪的经历（只拿来对事实；后来才出的事不写）：\n%s\n') % (
        ERA[key]['ji'], p['n'], p['k'], '主要' if p['main'] else '次要', years_text(p, ERA[key]), p['d'], p.get('hist') or '（没记）')
    return head + '\n材料（卡里这一纪跟这一处相干的条目，只拿来对事实）：\n\n' + '\n\n---\n\n'.join(mats), len(mats)


EFFORT = os.environ.get('ERA_EFFORT', 'high')


def params(key, p):
    """系统那一段同一纪的几百处一模一样，挂上缓存（读缓存只收一成价）"""
    u, _ = user(key, p)
    return {'model': MODEL, 'max_tokens': 16000,
            'system': [{'type': 'text', 'text': system(key), 'cache_control': {'type': 'ephemeral'}}],
            'messages': [{'role': 'user', 'content': u}],
            'thinking': {'type': 'adaptive'}, 'output_config': {'effort': EFFORT}}


def cost_of(u, half=False):
    pr = AW.PRICE[MODEL]
    c = (u.get('input_tokens', 0) * pr[0] + u.get('cache_creation_input_tokens', 0) * pr[0] * 1.25
         + u.get('cache_read_input_tokens', 0) * pr[0] * 0.1 + u.get('output_tokens', 0) * pr[1]) / 1e6
    return c / 2 if half else c


def call(pa):
    import urllib.request
    from claude_api import key as api_key
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps(pa).encode('utf-8'), method='POST',
                                 headers={'x-api-key': api_key(), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=1800).read().decode('utf-8'))


def by_name(key, ns):
    L = {p['n']: p for p in pins(key)}
    out = []
    for n in ns:
        hit = [p for k, p in L.items() if n == k] or [p for k, p in L.items() if n in k]
        if not hit:
            raise SystemExit('%s 没有这一处：%s' % (key, n))
        out.append(hit[0])
    return out


def check_one(p, t, mats=None):
    """篇幅（一段八十起、合计至多二百六十）、标点禁字、段数一到二；添的数要在原稿、经历或材料里找得到"""
    src = p['d'] + p.get('hist', '') + ' %d %d ' % (p['a'], p['b']) + ('\n'.join(mats) if mats else '')
    l = {'d': src, 'lv': ''}
    probs = [x for x in MW.check_one(l, re.sub('姑娘|新娘', '', t)) if not x.startswith(('丢数', '字数', '段数'))]   # 姑娘、新娘照写作口径放行
    n = len(re.sub(r'\s', '', t))
    paras = [x for x in re.split(r'\n\s*\n', t.strip()) if x.strip()]
    if n < 80 or n > 300:
        probs.append('字数%d' % n)
    if len(paras) > 2 or any('\n' in x.strip() for x in paras):
        probs.append('段数%d' % len(paras))
    if re.search(r'^[#>\-*]|^“|”$', t.strip()):
        probs.append('格式')
    return probs


def main():
    sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
    a = sys.argv[1:]
    os.makedirs(TRY, exist_ok=True)
    key = a[1]
    if a[0] == 'show':
        for p in by_name(key, a[2:]):
            u, k = user(key, p)
            print(p['n'], '材料 %d 条｜系统 %d 字｜用户 %d 字' % (k, len(system(key)), len(u)))
    elif a[0] == 'try':
        cost = 0
        for p in by_name(key, a[2:]):
            r = call(params(key, p))
            u = r.get('usage', {})
            c = cost_of(u)
            cost += c
            t = ''.join(x.get('text', '') for x in r['content'] if x.get('type') == 'text').strip()
            io.open(os.path.join(TRY, '%s_%s_%s.md' % (key, p['n'], EFFORT)), 'w', encoding='utf-8').write(
                '# %s · %s\n\n## 原稿\n\n%s\n\n## 重写\n\n%s\n' % (ERA[key]['ji'], p['n'], p['d'].strip(), t))
            print('==', ERA[key]['ji'], p['n'], EFFORT, '入 %d 缓存写 %d 读 %d 出 %d token｜$%.3f' % (
                u.get('input_tokens', 0), u.get('cache_creation_input_tokens', 0), u.get('cache_read_input_tokens', 0),
                u.get('output_tokens', 0), c), check_one(p, t, material(key, p)))
            print(t)
        print('合计约 $%.2f（直发价，批处理减半）' % cost)
    elif a[0] == 'batch':
        # era_wash.py batch <all|main|minor> build|submit|wait    （key 那一格写 all 也行：四纪一起）
        import review_batch as rb
        sel, act = a[1], a[2]
        keys = list(ERA) if sel in ('all', 'main', 'minor') else [sel]
        flt = {'main': lambda p: p['main'], 'minor': lambda p: not p['main']}.get(sel, lambda p: True)
        bf = os.path.join(MW.LOG, 'batch_era_%s.json' % sel)
        if act in ('build', 'submit'):
            todo = []
            for k in keys:
                for p in pins(k):
                    if flt(p) and not os.path.exists(done_path(k, p)):
                        todo.append((k, p))
            chars = sum(len(user(k, p)[0]) for k, p in todo)
            print('要写 %d 处｜用户那一段合计 %d 字（约 %.1fM token）｜思考 %s' % (len(todo), chars, chars * 1.147 / 1e6, EFFORT))
            if act == 'submit' and todo:
                reqs = [{'custom_id': 'e_%d' % i, 'params': params(k, p)} for i, (k, p) in enumerate(todo)]
                d = json.loads(rb.call(rb.API, {'requests': reqs}))
                json.dump({'id': d['id'], 'todo': [[k, p['n']] for k, p in todo]}, io.open(bf, 'w', encoding='utf-8'), ensure_ascii=False)
                print('交上去了：', d['id'], d.get('processing_status'))
        elif act == 'wait':
            import time
            b = json.load(io.open(bf, encoding='utf-8'))
            for _ in range(1440):
                d = json.loads(rb.call(rb.API + '/' + b['id']))
                print(time.strftime('%H:%M'), d.get('processing_status'), d.get('request_counts'), flush=True)
                if d.get('processing_status') == 'ended':
                    break
                time.sleep(120)
            cost, n, hit = 0.0, 0, 0
            for line in rb.call(d['results_url']).splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                k, name = b['todo'][int(r['custom_id'].split('_')[1])]
                res = r['result']
                if res['type'] != 'succeeded':
                    print('！%s %s 没成：%s' % (k, name, json.dumps(res, ensure_ascii=False)[:200]))
                    continue
                msg = res['message']
                u = msg.get('usage', {})
                cost += cost_of(u, half=True)
                hit += bool(u.get('cache_read_input_tokens'))
                if msg.get('stop_reason') != 'end_turn':
                    print('！%s %s 停在 %s' % (k, name, msg.get('stop_reason')))
                    continue
                t = ''.join(c.get('text', '') for c in msg['content'] if c.get('type') == 'text').strip()
                p = by_name(k, [name])[0]
                os.makedirs(os.path.dirname(done_path(k, p)), exist_ok=True)
                io.open(done_path(k, p), 'w', encoding='utf-8').write(t + '\n')
                n += 1
            print('收了 %d 处｜读上缓存的 %d｜合计约 $%.2f（批处理价）' % (n, hit, cost))
    elif a[0] == 'check':
        # era_wash.py check <纪|all>：机器核，写 日志/核对_前四纪.tsv
        rows, bad = [], 0
        for k in (list(ERA) if key == 'all' else [key]):
            for p in pins(k):
                f = done_path(k, p)
                if not os.path.exists(f):
                    continue
                pr = check_one(p, rd(f).strip(), material(k, p))
                bad += bool(pr)
                rows.append([ERA[k]['ji'], p['n'], '主要' if p['main'] else '次要', '、'.join(pr)])
        io.open(os.path.join(MW.LOG, '核对_前四纪.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(r) for r in rows) + '\n')
        for r in rows:
            if r[3]:
                print('\t'.join(r))
        print('共 %d 处，有问题 %d' % (len(rows), bad))
    elif a[0] == 'apply':
        # era_wash.py apply <纪|all> [不换的地名…]：核过的（只差字数的也算）写 era_map/intro_<纪>.json，era_map.py 出样式时套上
        skip = set(a[2:])
        for k in (list(ERA) if key == 'all' else [key]):
            out, kept = {}, []
            for p in pins(k):
                f = done_path(k, p)
                if p['n'] in skip or not os.path.exists(f):
                    continue
                t = rd(f).strip()
                pr = [x for x in check_one(p, t, material(k, p)) if not x.startswith('字数')]
                if pr:
                    kept.append('%s %s' % (p['n'], '、'.join(pr)))
                    continue
                out[p['n']] = t
            json.dump(out, io.open(os.path.join(ERA_DIR, 'intro_%s.json' % k), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
            print('%s 换了 %d 处，留原句 %d 处' % (ERA[k]['ji'], len(out), len(kept)))
            for x in kept:
                print('   留原句：', x)


def done_path(k, p):
    return os.path.join(HERE, '成稿_前四纪', k, re.sub(r'[\\/:*?"<>|]', '_', p['n']) + '.md')


if __name__ == '__main__':
    main()
