# -*- coding: utf-8 -*-
"""月银纪人物条扩写（11-30）的流水线。在仓库根上跑：
  python -I -X utf8 底稿/补写_11-30/月银纪人物/pipe.py list            # 找出要扩写的条目，写 单.json
  python -I -X utf8 底稿/补写_11-30/月银纪人物/pipe.py cut             # 切活，写 包/<活>.md 和 活名.txt
  bash 底稿/补写_11-30/月银纪人物/run.sh 活名.txt [并几路]              # 交 Gemini
  python -I -X utf8 底稿/补写_11-30/月银纪人物/pipe.py recv            # 收稿逐条核，写 收稿/检查.md、收稿/状态.json、收稿/台词_<活>.txt
  python -I -X utf8 底稿/补写_11-30/月银纪人物/pipe.py apply [--write] # 核过的（状态 ok，或 收稿/放行.txt 里列了编号的）换进源稿
  python -I -X utf8 底稿/补写_11-30/月银纪人物/pipe.py fix <编号> <文件>  # 主会话手改过的一条（文件里只放 <<<条目>>> 那一块）放进 收稿/手改/
"""
import sys, os, re, json, glob, subprocess, tempfile, collections

ROOT = os.getcwd()
D = '底稿/补写_11-30/月银纪人物'
CARD = 'out/发布卡_四纪大框/奥尔德兰_四纪大框.json'
SRC_GLOBS = ['月银纪史诗/第*.md', '诸国期/诸国期时段_*.md', '萨尔维斯/萨尔维斯时段_*.md',
             'moon/batch3/r1_people_early.md', 'moon/batch3/r2_people_late.md', '月银纪补卷/人物_*.md']
MENTION_GLOBS = ['月银纪史诗/第*.md', '诸国期/诸国期时段_*.md', '萨尔维斯/萨尔维斯时段_*.md', 'moon/batch1/*.md',
                 'moon/batch2/*.md', 'moon/batch3/*.md', '月银纪补卷/*.md', '萨尔维斯/补卷/*.md']
CAST_DIRS = ['底稿/状态栏/comfy/cast/月银纪史诗', '底稿/状态栏/comfy/cast/诸国期', '底稿/状态栏/comfy/cast/萨尔维斯']
MAXJ = 4          # 一份活至多几条
LONG = 1200       # 卡里已经这么长的不扩


def rd(p):
    return open(p, encoding='utf-8').read().replace('\r', '')


def wr(p, s):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)


def card_entries():
    c = json.load(open(CARD, encoding='utf-8'))

    def get(o):
        if isinstance(o, dict):
            if 'lorebook' in o:
                return o['lorebook']
            for v in o.values():
                r = get(v)
                if r:
                    return r
    return [e for e in get(c) if str(e.get('folder', '')).startswith('46·月银纪')]


def parse_blocks(path):
    """返回 [(标题行, 起始字符位置, 结束字符位置, 块文字, 格式)]。块文字从标题行到条目设置行（含），或 === 块。"""
    s = rd(path)
    out = []
    if '/batch3/' in path.replace('\\', '/'):
        ms = list(re.finditer(r'(?m)^=== .+$', s))
        for i, m in enumerate(ms):
            end = ms[i + 1].start() if i + 1 < len(ms) else len(s)
            blk = s[m.start():end].rstrip('\n')
            out.append((m.group(0), m.start(), m.start() + len(blk), blk, 'eq'))
    else:
        for m in re.finditer(r'(?m)^## (.+（人物）|月银纪·人物｜.+)\s*$', s):
            k = s.find('\n> 条目设置', m.end())
            if k < 0:
                continue
            e = s.find('\n', k + 1)
            e = len(s) if e < 0 else e
            blk = s[m.start():e]
            if re.search(r'(?m)^## ', blk[3:]):
                nxt = re.search(r'(?m)^## (?!裁定锁)', blk[3:])
                if nxt:     # 中间撞到别的 ## 节，说明这一条没有条目设置
                    continue
            out.append((m.group(0), m.start(), e, blk, 'h2'))
    return out


def body_len(blk, fmt):
    """跟卡里那一条大致等长：去掉标题、条目设置、=== 头。"""
    lines = blk.split('\n')
    if fmt == 'eq':
        k = lines.index('---') if '---' in lines else 0
        lines = lines[k + 1:]
    else:
        lines = [l for l in lines[1:] if not l.startswith('> 条目设置')]
    return len('\n'.join(lines).strip())


def keys_of(blk, title):
    keys = []
    t = re.sub(r'^(=== |## )', '', title).replace('（人物）', '')
    t = re.sub(r'^(月银纪·)?人物｜', '', t)
    first = re.split(r'[，（]', t)[0].strip()
    for x in re.split(r'[·与和]', first):
        if len(x) >= 2:
            keys.append(x)
    if len(first) >= 2:
        keys.insert(0, first)
    m = re.findall(r'/([^/\n]+)/', blk.split('\n')[-1] if '条目设置' in blk.split('\n')[-1] else blk)
    for rx in m:
        for tok in rx.split('|'):
            tok = tok.strip()
            if re.fullmatch(r'[一-鿿·]{2,}', tok):
                keys.append(tok)
    seen = []
    for k in keys:
        if k not in seen:
            seen.append(k)
    return first, seen


def do_list():
    card = card_entries()
    files = []
    for g in SRC_GLOBS:
        files += sorted(glob.glob(g))
    blocks = {f: parse_blocks(f) for f in files}
    items = []
    for e in card:
        lines = e['content'].split('\n')
        probe = next((l[:25] for l in lines[1:] if len(l) > 25), None)
        hit = [(f, b) for f in files for b in blocks[f] if probe and probe in b[3]]
        if len(hit) != 1:
            print('对不上：', lines[0], len(hit))
            continue
        f, b = hit[0]
        items.append({'file': f.replace('\\', '/'), 'head': b[0], 'fmt': b[4], 'card_title': lines[0],
                      'card_len': len(e['content']), 'src_len': body_len(b[3], b[4]), 'orig': b[3]})
    todo = [x for x in items if x['card_len'] < LONG]
    skip = [x for x in items if x['card_len'] >= LONG]
    # 照文件次序、文件里的次序编号
    order = {f.replace('\\', '/'): i for i, f in enumerate(files)}
    todo.sort(key=lambda x: (order[x['file']], rd(x['file']).find(x['orig'])))
    jobs = collections.OrderedDict()
    for x in todo:
        jobs.setdefault(x['file'], []).append(x)
    n = 0
    for f, xs in jobs.items():
        parts = [xs[i:i + MAXJ] for i in range(0, len(xs), MAXJ)]
        if len(parts) > 1 and len(parts[-1]) == 1 and len(parts[-2]) == MAXJ:   # 别剩一条单着
            parts[-1].insert(0, parts[-2].pop())
        for p in parts:
            n += 1
            job = 'J%02d' % n
            for i, x in enumerate(p, 1):
                x['job'] = job
                x['id'] = '%s-%d' % (job, i)
    wr(D + '/单.json', json.dumps({'todo': todo, 'skip': [{k: v for k, v in x.items() if k != 'orig'} for x in skip]},
                                ensure_ascii=False, indent=1))
    print('卡里 46·月银纪', len(card), '条，对上源稿', len(items), '条；要扩', len(todo), '条，已够长跳过', len(skip), '条；活', n, '份')
    for x in skip:
        print('  跳过', x['card_title'], x['card_len'])


def load_cast():
    out = []
    for d in CAST_DIRS:
        for f in sorted(glob.glob(d + '/*.json')):
            try:
                arr = json.load(open(f, encoding='utf-8'))
            except Exception:
                continue
            for r in arr if isinstance(arr, list) else []:
                if isinstance(r, dict) and r.get('name'):
                    out.append((f, r))
    return out


def cast_for(x, first, cast):
    res = []
    head = x['head']
    for f, r in cast:
        nm = r['name']
        src = (r.get('src') or '').split(':')[0]
        if nm == first or (len(nm) >= 2 and nm in head) or (src and src == x['file'] and first and first in nm):
            res.append((f, r))
    return res[:3]


def mentions(x, keys, texts):
    got, seen, size = [], set(), 0
    own = x['orig']
    for k in keys:
        for f, t in texts.items():
            for ln in t.split('\n'):
                if k in ln and ln.strip() and ln not in own and ln not in seen and not ln.startswith('> 条目设置'):
                    seen.add(ln)
                    s = ln if len(ln) <= 500 else ln[:500] + '……（截断）'
                    got.append('【%s】%s' % (f, s))
                    size += len(s)
                    if len(got) >= 30 or size > 7000:
                        return got
    return got


def gods_for(text, rows):
    out = []
    for r in rows:
        if len(r) < 7:
            continue
        names = [r[2], r[5]]
        if any(n and len(n) >= 2 and n in text for n in names):
            out.append('｜'.join(r))
    return out


def do_cut():
    J = json.load(open(D + '/单.json', encoding='utf-8'))
    todo = J['todo']
    brief = rd(D + '/派活说明.md')
    st = rd('山铜纪/山铜纪时段_三_白鸦的年月.md')
    def sect(s, head):
        i = s.find(head)
        j = s.find('\n## ', i + 3)
        return s[i:j]
    samples = sect(st, '## 坟原那一座黑山的座前祭司') + '\n\n' + sect(st, '## 管上城九道门的旧派祭司')
    hil = rd('月银纪史诗/第一歌_灰桥初火.md')
    i = hil.find('【独立声口｜希尔妲】')
    voice = hil[i:hil.find('### 手写活人层', i)].strip()
    core = rd('moon/batch1/g1_core.md')
    core = core[:core.find('=== 月银纪·示范')]
    texts = {}
    for g in MENTION_GLOBS:
        for f in sorted(glob.glob(g)):
            texts[f.replace('\\', '/')] = rd(f)
    cast = load_cast()
    gods = [l.split('\t') for l in rd('底稿/神名/神名表.tsv').split('\n')[1:] if l.strip()]
    jobs = collections.OrderedDict()
    for x in todo:
        jobs.setdefault(x['job'], []).append(x)
    names = []
    for job, xs in jobs.items():
        f = xs[0]['file']
        src = rd(f)
        mat = src
        for x in xs:
            mat = mat.replace(x['orig'], '%s\n（这一条见输入稿 编号=%s）' % (x['head'], x['id']))
        per = []
        for x in xs:
            first, keys = keys_of(x['orig'], x['head'])
            texts_o = {k: v for k, v in texts.items() if k != f}
            ms = mentions(x, keys, texts_o)
            cs = cast_for(x, first, cast)
            gd = gods_for(x['orig'] + '\n'.join(ms), gods)
            p = ['### 编号=%s　%s' % (x['id'], x['head']), '', '这一条在卡里约 %d 字。' % x['card_len'], '']
            p.append('#### 立绘资料（有就照它补样子；英文的，照意思写成中文）')
            if cs:
                for cf, r in cs:
                    p.append('- 出自 %s，名字 %s：' % (cf, r['name']))
                    for k in ('who', 'face', 'build', 'palette', 'casual', 'battle', 'gear'):
                        if r.get(k):
                            p.append('  - %s｜%s' % (k, r[k]))
            else:
                p.append('（没有这一位的立绘资料，样子你照材料自己定）')
            p += ['', '#### 这个人在别处的记载（检索关键词：%s）' % '、'.join(keys[:8])]
            p += ms if ms else ['（别的文件里没有查到）']
            p += ['', '#### 神名表（这一条和它的记载里提到的神，名字和尊号照这里）']
            p += gd if gd else ['（没有提到神）']
            per.append('\n'.join(p))
        inp = '\n\n'.join('<<<条目 编号=%s>>>\n%s\n<<<完>>>' % (x['id'], x['orig']) for x in xs)
        out = D + '/成稿/%s.md' % job
        pk = ['# 包 %s（%s 里的 %d 条人物）' % (job, f, len(xs)), '',
              '**成稿写到：`%s`。只写这一个文件。**' % out, '',
              '# 一、派活说明', '', brief, '',
              '# 二、范本：别纪写得好的两条人物条（只学写法，人名地名事一样不搬）', '', samples, '',
              '# 三、声口块的格式范本（月银纪一位旅伴的，只学格式）', '', voice, '',
              '# 四、月银纪常驻与纪元钟（这一纪有什么、没什么、哪一年出了什么事，照这个）', '', core, '',
              '# 五、这几条各自的对照材料', '', '\n\n'.join(per), '',
              '# 六、同一个文件的材料（%s；输入稿那几条在这里换成了占位）' % f, '', mat, '',
              '# 七、输入稿（要你扩写的，照说明“交什么”那一节写回）', '', inp, '']
        wr(D + '/包/%s.md' % job, '\n'.join(pk))
        names.append(job)
        print(job, f, len(xs), '条，包 %d 字' % len('\n'.join(pk)))
    wr(D + '/活名.txt', '\n'.join(names) + '\n')


# ---------------- 收稿 ----------------
TOOLS = {'cardscan': 'tools/cardscan.py', 'people': 'tools/check_people_v7.py', 'author': 'tools/authormark.py'}


def as_h2(x, blk):
    """把一条写成工具认得的样子：## 月银纪·人物｜标题 + 正文 + 条目设置行。"""
    lines = blk.split('\n')
    if x['fmt'] == 'eq':
        k = lines.index('---')
        title = lines[0][4:]
        body = lines[k + 1:]
        setting = '> 条目设置：文件夹 46·月银纪｜人物，深度 2。'
    else:
        title = lines[0][3:]
        body = [l for l in lines[1:] if not l.startswith('> 条目设置')]
        setting = next(l for l in lines if l.startswith('> 条目设置'))
    title = re.sub(r'^(月银纪·)?人物｜', '', title)
    return '## 月银纪·人物｜%s\n%s\n\n%s\n' % (title, '\n'.join(body).rstrip(), setting)


def run_tools(entries):
    """entries: [(编号, h2 文字)]。返回 {编号: {工具: [问题…]}}。"""
    tmp = tempfile.mkdtemp(prefix='mx_')
    p = os.path.join(tmp, 'all.md')
    wr(p, '\n'.join(t for _, t in entries))
    titles = [t.split('\n', 1)[0][3:] for _, t in entries]
    ids = [i for i, _ in entries]
    res = {i: {'cardscan': [], 'people': [], 'author': []} for i in ids}

    def who(title_part):
        for i, t in zip(ids, titles):
            if t.startswith(title_part.strip()) or title_part.strip().startswith(t[:20]):
                return i
        return None
    for tool, path in TOOLS.items():
        args = [sys.executable, '-I', '-X', 'utf8', path, p] + (['.'] if tool == 'people' else [])
        o = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
        cur = None
        for ln in o.split('\n'):
            if ln.startswith('== '):
                if tool == 'people':
                    parts = ln[3:].split(' | ')
                    cur = who(parts[0])
                    if cur and len(parts) >= 4 and parts[3].strip():
                        res[cur]['people'] += [y for y in parts[3].split('；') if y.strip()]
                else:
                    cur = who(ln.split('｜', 1)[1] if '｜' in ln else ln[3:])
            elif ln.startswith('    ') and cur and tool != 'people':
                res[cur][tool].append(ln.strip())
    return res


def parse_reply(path):
    s = rd(path)
    got = {}
    for m in re.finditer(r'<<<条目 编号=([^>\s]+)>>>\n(.*?)\n<<<完>>>', s, re.S):
        got[m.group(1)] = m.group(2).strip('\n')
    note = s[s.find('## 备注'):] if '## 备注' in s else ''
    return got, note


def lock_index(lines):
    for i, l in enumerate(lines):
        if re.match(r'^#{2,3} 裁定锁', l):
            return i
    return None


def numbers(t):
    return set(re.findall(r'\d+', t))


def check_one(x, new):
    o_lines = x['orig'].split('\n')
    n_lines = new.split('\n')
    bad, warn = [], []
    # 标题、头、条目设置
    if n_lines[0] != o_lines[0]:
        bad.append('标题行变了')
    if x['fmt'] == 'eq':
        k = o_lines.index('---')
        if n_lines[:k + 1] != o_lines[:k + 1]:
            bad.append('=== 头那几行变了')
    else:
        if n_lines[-1] != o_lines[-1]:
            bad.append('条目设置行变了或不在末行')
    # 原行原样、次序不变
    j = 0
    missing = []
    for ol in o_lines:
        if not ol.strip():
            continue
        while j < len(n_lines) and n_lines[j] != ol:
            j += 1
        if j >= len(n_lines):
            missing.append(ol[:40])
            j = 0
            # 从头再找一回，看是不是只是次序乱了
            continue
        j += 1
    if missing:
        bad.append('原行不见或次序变了 %d 行：%s' % (len(missing), '｜'.join(missing[:3])))
    # 【调用】后头才添
    oi = next((i for i, l in enumerate(o_lines) if l.startswith('【调用】')), None)
    ni = next((i for i, l in enumerate(n_lines) if l.startswith('【调用】')), None)
    if oi is not None and ni is not None:
        if [l for l in n_lines[:ni] if l.strip()] != [l for l in o_lines[:oi] if l.strip()]:
            bad.append('【调用】前头添了行')
    # 裁定锁以后一行不许添
    ol_i, nl_i = lock_index(o_lines), lock_index(n_lines)
    if ol_i is not None:
        if nl_i is None or [l for l in n_lines[nl_i:] if l.strip()] != [l for l in o_lines[ol_i:] if l.strip()]:
            bad.append('裁定锁那一段变了')
    added = [l for l in n_lines if l.strip() and l not in set(o_lines)]
    prot = [l for l in added if re.match(r'^(#{1,3} |=== |---|> |固定锚定|体态数据|底座|<<<)', l) or '体态数据｜' in l]
    if prot:
        bad.append('新添了受保护的行或标题：' + '｜'.join(p[:30] for p in prot[:3]))
    # 篇幅
    ln = body_len(new, x['fmt'])
    group = bool(re.search(r'[几些们]|十位|七个|六个|十一|诸王|父子|首领|十狼|和|与', x['head']))
    lo, hi = (1000, 2000) if group else (1000, 1800)
    if ln < lo or ln > hi:
        bad.append('篇幅 %d 字（要 %d 到 %d）' % (ln, lo, hi))
    elif not (1200 <= ln <= (1800 if group else 1600)):
        warn.append('篇幅 %d 字' % ln)
    # 新添行里的东西
    at = '\n'.join(added)
    if not re.search(r'【独立声口｜', at) and not re.search(r'【独立声口｜', x['orig']):
        warn.append('没有声口块')
    newnum = numbers(at) - numbers(x['orig'])
    if newnum:
        warn.append('新出现的数：' + '、'.join(sorted(newnum, key=lambda s: (len(s), s))[:12]))
    srct = rd(x['file'])
    ghost = sorted(n for n in set(re.findall(r'\d{3,}', at)) if n not in srct)
    if ghost:
        warn.append('源文件里没有的年份：' + '、'.join(ghost))
    acc = re.findall(r'.{0,8}(?:账|清点|算盘).{0,8}', at)
    if acc:
        warn.append('带账字 %d 处：%s' % (len(acc), '｜'.join(acc[:3])))
    for w in ['传送', '面板', 'LVL', '稀有度', 'Unique', 'Legend', 'Epic', '渊垒', '摧锋', '惊弦', '命路', '厄洛伽', '四执政']:
        if w in at:
            warn.append('新添里有“%s”' % w)
    if '：' in ''.join(re.findall(r'“[^”]*”', at)):
        bad.append('台词里有冒号')
    stars = at.count('★')
    return bad, warn, added, ln, stars


def samples_of(x, new):
    """抽台词样例：说话人取声口块名。"""
    out = []
    spk = None
    for l in new.split('\n'):
        m = re.match(r'^【独立声口｜(.+?)】', l)
        if m:
            spk = m.group(1)
        if '台词样例' in l:
            name = spk or re.split(r'[，（]', re.sub(r'^(=== |## )(月银纪·)?(人物｜)?', '', x['head']))[0]
            for q in re.findall(r'“([^”]+)”', l):
                out.append('%s：%s' % (name[:12], q))
    return out


def do_recv():
    J = json.load(open(D + '/单.json', encoding='utf-8'))
    todo = J['todo']
    byjob = collections.OrderedDict()
    for x in todo:
        byjob.setdefault(x['job'], []).append(x)
    state = {}
    rep = ['# 收稿检查（pipe.py recv 出的，不手改）', '']
    tool_new, tool_old = [], []
    replies = {}
    notes = {}
    for job, xs in byjob.items():
        p = D + '/成稿/%s.md' % job
        if not os.path.exists(p) or not os.path.getsize(p):
            for x in xs:
                state[x['id']] = {'status': 'missing'}
            continue
        got, note = parse_reply(p)
        notes[job] = note
        for x in xs:
            hand = D + '/收稿/手改/%s.md' % x['id']
            if os.path.exists(hand):
                g2, _ = parse_reply(hand)
                if x['id'] in g2:
                    got[x['id']] = g2[x['id']]
            if x['id'] not in got:
                state[x['id']] = {'status': 'missing'}
                continue
            replies[x['id']] = got[x['id']]
            tool_new.append((x['id'], as_h2(x, got[x['id']])))
            tool_old.append((x['id'], as_h2(x, x['orig'])))
    tn = run_tools(tool_new) if tool_new else {}
    to = run_tools(tool_old) if tool_old else {}
    for job, xs in byjob.items():
        rep.append('## %s　%s' % (job, xs[0]['file']))
        voice = []
        for x in xs:
            if x['id'] not in replies:
                rep.append('- %s %s：**没交回来**' % (x['id'], x['head'].strip()))
                continue
            new = replies[x['id']]
            bad, warn, added, ln, stars = check_one(x, new)
            for tool in ('cardscan', 'people', 'author'):
                a = collections.Counter(tn.get(x['id'], {}).get(tool, []))
                b = collections.Counter(to.get(x['id'], {}).get(tool, []))
                extra = list((a - b).elements())
                if extra:
                    bad.append('%s 新问题：%s' % (tool, '｜'.join(extra[:5])))
            voice += samples_of(x, new)
            st = 'ok' if not bad else 'bad'
            state[x['id']] = {'status': st, 'bad': bad, 'warn': warn, 'len': ln, 'orig_len': x['src_len'],
                              'add': ln - x['src_len'], 'stars': stars, 'head': x['head'], 'file': x['file']}
            rep.append('- %s %s：%s，%d → %d 字（+%d），★%d%s%s' % (
                x['id'], x['head'].strip(), '过' if st == 'ok' else '**不过**', x['src_len'], ln, ln - x['src_len'], stars,
                ('；不过：' + '；'.join(bad)) if bad else '', ('；提醒：' + '；'.join(warn)) if warn else ''))
        if voice:
            vp = D + '/收稿/台词_%s.txt' % job
            wr(vp, '\n'.join(voice) + '\n')
            vo = subprocess.run([sys.executable, '-I', '-X', 'utf8', VOICE, vp, '--ban', '…！—；'],
                                capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
            wr(D + '/收稿/台词_%s.检查.txt' % job, vo)
            w = [l for l in vo.split('\n') if '警告' in l or '⚠' in l or l.startswith('!')]
            rep.append('  - 台词 %d 句，voice_check 提示 %d 行（收稿/台词_%s.检查.txt）' % (len(voice), len(w), job))
        if notes.get(job):
            rep.append('  - Gemini 备注：')
            rep += ['    ' + l for l in notes[job].split('\n')[1:] if l.strip()]
        rep.append('')
    c = collections.Counter(v['status'] for v in state.values())
    rep.insert(1, '合计：%s' % dict(c))
    wr(D + '/收稿/检查.md', '\n'.join(rep) + '\n')
    wr(D + '/收稿/状态.json', json.dumps(state, ensure_ascii=False, indent=1))
    print(dict(c))


VOICE = os.environ.get('VOICE_CHECK', '')


def do_apply(write):
    J = json.load(open(D + '/单.json', encoding='utf-8'))
    state = json.load(open(D + '/收稿/状态.json', encoding='utf-8'))
    allow = set()
    ap = D + '/收稿/放行.txt'
    if os.path.exists(ap):
        allow = {l.split()[0] for l in rd(ap).split('\n') if l.strip() and not l.startswith('#')}
    byfile = collections.OrderedDict()
    for x in J['todo']:
        st = state.get(x['id'], {}).get('status')
        if st == 'ok' or (x['id'] in allow and st in ('ok', 'bad')):
            byfile.setdefault(x['file'], []).append(x)
    done = []
    for f, xs in byfile.items():
        s = rd(f)
        for x in xs:
            new = None
            for p in [D + '/收稿/手改/%s.md' % x['id'], D + '/成稿/%s.md' % x['job']]:
                if os.path.exists(p):
                    g, _ = parse_reply(p)
                    if x['id'] in g:
                        new = g[x['id']]
                        break
            if s.count(x['orig']) != 1:
                print('源稿里找不到或不止一处：', x['id'], x['head'], s.count(x['orig']), '（已经换过？）')
                continue
            s = s.replace(x['orig'], new)
            done.append(x['id'])
        if write:
            wr(f, s)
    print('换进', len(done), '条', '' if write else '（没加 --write，只预演）')
    if write:
        old = set()
        p = D + '/已换.json'
        if os.path.exists(p):
            old = set(json.load(open(p, encoding='utf-8')))
        wr(p, json.dumps(sorted(old | set(done)), ensure_ascii=False))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'list':
        do_list()
    elif cmd == 'cut':
        do_cut()
    elif cmd == 'recv':
        do_recv()
    elif cmd == 'apply':
        do_apply('--write' in sys.argv)
    elif cmd == 'fix':
        wr(D + '/收稿/手改/%s.md' % sys.argv[2], rd(sys.argv[3]))


def do_record():
    """写 收稿记录.md：每条加了多少字、新添★、对过的设定（Gemini 备注 + 机器核对）、退回过的、拿不准的。"""
    J = json.load(open(D + '/单.json', encoding='utf-8'))
    state = json.load(open(D + '/收稿/状态.json', encoding='utf-8'))
    applied = set(json.load(open(D + '/已换.json', encoding='utf-8'))) if os.path.exists(D + '/已换.json') else set()
    extra = {}
    ep = D + '/收稿/主会话看.json'          # 收稿时手记的：{编号: {"退回": "...", "拿不准": "...", "改了": "..."}}
    if os.path.exists(ep):
        extra = json.load(open(ep, encoding='utf-8'))
    out = ['# 月银纪人物条扩写 收稿记录（11-30）', '',
           '派活说明 `派活说明.md`，流水线 `pipe.py`、`run.sh`，Gemini 4 Carbon（高档）写，一个源文件里的人物至多四条一份活。',
           '机器核对（每条都过）：标题行、条目设置（或 === 头）一字不变；原稿每一行原样在、次序不变；【调用】前、裁定锁那一段没添字；'
           '没新添标题、体态数据、固定锚定、底座这类受保护的行；cardscan、check_people_v7、authormark 跟原稿比没有新问题；台词里没有冒号；'
           '台词抽出来跑 genshin-dialogue-voice 的 voice_check（收稿/台词_<活>.检查.txt）。', '']
    tot_add = 0
    byfile = collections.OrderedDict()
    for x in J['todo']:
        byfile.setdefault(x['file'], []).append(x)
    for f, xs in byfile.items():
        out += ['## ' + f, '']
        notes = {}
        for job in sorted({x['job'] for x in xs}):
            p = D + '/成稿/%s.md' % job
            if os.path.exists(p):
                _, note = parse_reply(p)
                for l in note.split('\n'):
                    m = re.match(r'^\s*[-*]?\s*(J\d+-\d+)\s*[｜|]\s*(.*)$', l)
                    if m:
                        notes[m.group(1)] = m.group(2)
        for x in xs:
            st = state.get(x['id'], {})
            head = x['head'].strip()
            if st.get('status') not in ('ok', 'bad'):
                out += ['### %s %s' % (x['id'], head), '- 没交回来，没换。', '']
                continue
            new = None
            for p in [D + '/收稿/手改/%s.md' % x['id'], D + '/成稿/%s.md' % x['job']]:
                if os.path.exists(p):
                    g, _ = parse_reply(p)
                    if x['id'] in g:
                        new = g[x['id']]
                        break
            added = [l for l in new.split('\n') if l.strip() and l not in set(x['orig'].split('\n'))]
            stars = []
            for l in added:
                for seg in re.split(r'(?<=[。）])', l):
                    if '★' in seg:
                        stars.append(re.sub(r'^-\s*[^：]{1,8}：', '', seg).strip())
            done = x['id'] in applied
            if done:
                tot_add += st['add']
            parts = notes.get(x['id'], '').split('｜')
            e = extra.get(x['id'], {})
            out.append('### %s %s' % (x['id'], head))
            out.append('- 字数：%d → %d（+%d）%s' % (st['orig_len'], st['len'], st['add'], '，已换进源稿' if done else '，**没换**'))
            out.append('- 新添★：' + ('；'.join(stars) if stars else '（没有标★的句子）'))
            out.append('- 对过的设定：' + (parts[1] if len(parts) > 2 else (parts[0] if parts and parts[0] else '（Gemini 没写）')))
            if e.get('改了'):
                out.append('- 收稿时改了：' + e['改了'])
            if st.get('bad') or e.get('退回'):
                out.append('- 退回过：' + '；'.join(([e['退回']] if e.get('退回') else []) + st.get('bad', [])))
            un = [p for p in [parts[2] if len(parts) > 2 else '', e.get('拿不准', '')] + st.get('warn', []) if p and not re.match(r'^(无|没有)', p)]
            out.append('- 拿不准、要看的：' + ('；'.join(un) if un else '无'))
            out.append('')
    out.insert(3, '换进源稿的合计加了 %d 字（%d 条）。' % (tot_add, len(applied)))
    wr(D + '/收稿记录.md', '\n'.join(out) + '\n')
    print('收稿记录写好，换进', len(applied), '条，加', tot_add, '字')


if __name__ == '__main__' and sys.argv[1] == 'record':
    do_record()
