#!/usr/bin/env python3
# 月银纪主线扩写（11-30）：切活、拼包、收稿核对、换回源稿。在仓库根上跑：
#   python -I -X utf8 底稿/补写_11-30/月银纪主线/mains.py list                 列出 43 条主线和编号
#   python -I -X utf8 底稿/补写_11-30/月银纪主线/mains.py pack [编号…]         拼包到 包/<编号>.md（不写编号就全拼）
#   python -I -X utf8 底稿/补写_11-30/月银纪主线/mains.py recv [编号…] [--apply]  核成稿/<编号>.md，报告写 收稿/<编号>.txt；--apply 把核过的换进源稿
# 派活：bash 底稿/补写_11-30/月银纪主线/run_mains.sh <活名单> [并几路]
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
D = os.path.dirname(os.path.abspath(__file__))
NL = '\n'
CN_NUM = '一二三四五六七八九十'


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read().replace('\r\n', '\n')


def cn_order(name):
    m = re.match(r'第(.+?)歌', name)
    s = m.group(1)
    if s == '十':
        return 10
    if s.startswith('十'):
        return 10 + CN_NUM.index(s[1]) + 1
    return CN_NUM.index(s) + 1


def files():
    songs = sorted(glob.glob(os.path.join(ROOT, '月银纪史诗', '第*歌_*.md')), key=lambda f: cn_order(os.path.basename(f)))
    seg = lambda f: CN_NUM.index(re.search(r'时段_(.)_', os.path.basename(f)).group(1))
    zg = sorted(glob.glob(os.path.join(ROOT, '诸国期', '诸国期时段_*.md')), key=seg)
    sv = sorted(glob.glob(os.path.join(ROOT, '萨尔维斯', '萨尔维斯时段_*.md')), key=seg)
    return [os.path.relpath(f, ROOT).replace(os.sep, '/') for f in songs + zg + sv]


def sections(text):
    hs = list(re.finditer(r'(?m)^## [^\n]*$', text))
    out = []
    for i, m in enumerate(hs):
        end = hs[i + 1].start() if i + 1 < len(hs) else len(text)
        out.append((m.group(0), m.start(), end))
    return out


def all_mains():
    res = []
    for f in files():
        s = rd(f)
        for m in re.finditer(r'(?m)^## 月银纪·主线｜[^\n]*$', s):
            rest = s[m.start():]
            e = re.search(r'(?m)^> 条目设置：[^\n]*$', rest)
            title = m.group(0)
            seg = title.split('｜', 1)[1].split('·', 1)[1]
            res.append({'file': f, 'title': title, 'seg': seg, 'start': m.start(), 'end': m.start() + e.end(),
                        'body': rest[:e.end()]})
    for i, r in enumerate(res):
        r['id'] = 'M%02d' % (i + 1)
    return res


def by_ids(ids):
    ms = all_mains()
    return [m for m in ms if not ids or m['id'] in ids]


def nows(t):
    return len(re.sub(r'\s', '', t))


# ---------- 拼包 ----------

def owner_map(text):
    """每一节归哪一段主线：主线、它后头的裁定锁、旅伴、旅伴背景、旅伴之间归那一段，别的归公共（None）。"""
    secs = sections(text)
    res = []
    cur = None          # 上一个主线或旅伴的段
    last_main = False
    for h, a, b in secs:
        own = None
        kind = 'shared'
        m1 = re.match(r'## 月银纪·主线｜[^·]+·(.+)$', h)
        m2 = re.match(r'## 旅途同行：.+?（月银纪·(.+?)）', h)
        m3 = re.match(r'## 这一段旅伴之间｜(.+)$', h)
        if m1:
            own, kind, cur = m1.group(1).strip(), 'main', m1.group(1).strip()
        elif h.startswith('## 裁定锁') and last_main:
            own, kind = cur, 'mainlock'
        elif m2:
            own, kind, cur = m2.group(1).strip(), 'comp', m2.group(1).strip()
        elif h.startswith('## 旅途同行·背景'):
            own, kind = cur, 'comp'
        elif m3:
            own, kind = m3.group(1).strip(), 'comp'
        elif h.startswith('## 这一段旅伴之间'):
            own, kind = cur, 'comp'
        elif h.startswith('## 这一代的命星'):
            kind = 'stars'
        last_main = bool(m1)
        res.append((h, a, b, own, kind))
    return res


def segs_of(text, seg):
    """这一段主线认哪几个旅伴的段名。一页只有一条主线的（十五歌），页上的旅伴都归它（第一歌、第七歌主线标题带“第二稿”，跟旅伴的段名对不上）。"""
    om = owner_map(text)
    if sum(1 for x in om if x[4] == 'main') == 1:
        return set(x[3] for x in om if x[3]) | {seg}
    return {seg}


def comp_names(text, seg):
    names = []
    ss = segs_of(text, seg)
    for h, a, b, own, kind in owner_map(text):
        m = re.match(r'## 旅途同行：(.+?)（月银纪·', h)
        if m and own in ss:
            names.append(m.group(1).strip())
    return names


def stars_for(text, names):
    om = owner_map(text)
    st = [text[a:b] for h, a, b, own, kind in om if kind == 'stars']
    if not st:
        return ''
    body = st[0]
    parts = re.split(r'(?m)^(?=### )', body)
    keep = []
    short = set()
    for n in names:
        short.add(n)
        short.add(n.split('·')[0])
    for p in parts[1:]:
        if any(n and n in p for n in short):
            keep.append(p.strip())
    return (NL + NL).join(keep)


def gods_in(text):
    rows = [l.split('\t') for l in rd('底稿/神名/神名表.tsv').split(NL)[1:] if l.strip()]
    hit = []
    for r in rows:
        name = r[2].strip()
        if len(name) >= 2 and name in text:
            hit.append(r)
    return hit


def god_entries(rows):
    if not rows:
        return '', ''
    tsv = NL.join('｜'.join(r) for r in rows)
    ents = []
    for f in sorted(glob.glob(os.path.join(ROOT, '月银纪补卷', '神谱_*.md'))):
        s = open(f, encoding='utf-8').read().replace('\r\n', '\n')
        for h, a, b in sections(s):
            if h.startswith('## 月银纪·神谱｜') and any(h.endswith(r[2].strip()) for r in rows):
                ents.append(s[a:b].strip())
    return tsv, (NL + NL).join(ents[:14])


def lore_block(s, start_pat):
    m = re.search(start_pat, s, re.M)
    if not m:
        return ''
    nx = re.search(r'(?m)^=== ', s[m.end():])
    return s[m.start(): m.end() + (nx.start() if nx else len(s))].strip()


def page_material(m):
    text = rd(m['file'])
    keep = []
    ss = segs_of(text, m['seg'])
    for h, a, b, own, kind in owner_map(text):
        if kind == 'stars':
            continue
        if kind in ('main', 'mainlock'):
            continue
        if kind == 'comp' and own not in ss:
            continue
        keep.append(text[a:b].strip())
    partner = {'诸国期/诸国期时段_三_午祷下.md': '诸国期/诸国期时段_二_午祷上.md',
               '诸国期/诸国期时段_五_晚祷下.md': '诸国期/诸国期时段_四_晚祷上.md',
               '萨尔维斯/萨尔维斯时段_二_崛起下.md': '萨尔维斯/萨尔维斯时段_一_崛起上.md',
               '萨尔维斯/萨尔维斯时段_六_末年下.md': '萨尔维斯/萨尔维斯时段_五_末年上.md'}.get(m['file'])
    if partner and '## 月银纪·时段｜' not in text:
        pt = rd(partner)
        secs = sections(pt)
        for i, (h, a, b) in enumerate(secs):
            if h.startswith('## 月银纪·时段｜'):
                blk = pt[a:b]
                if i + 1 < len(secs) and secs[i + 1][0].startswith('## 裁定锁'):
                    blk += pt[secs[i + 1][1]:secs[i + 1][2]]
                keep.insert(0, '（这一时段的总纲在上一页）' + NL + NL + blk.strip())
    return text, (NL + NL).join(keep)


def writing_rules():
    cl = rd('CLAUDE.md')
    a = cl.find('## 写作口径（必须守）')
    b = cl.find('## 换账号接手')
    return cl[a:b].strip()


def period(m):
    if m['file'].startswith('萨尔维斯'):
        return 'salvis'
    if m['file'].startswith('诸国期'):
        return 'zhuguo'
    return 'wanshou'


def pack(m):
    text, mat = page_material(m)
    names = comp_names(text, m['seg'])
    stars = stars_for(text, names)
    core = rd('moon/batch1/g1_core.md')
    resident = lore_block(core, r'^=== 月银纪·常驻')
    clock = lore_block(core, r'^=== 月银纪·纪元钟｜萨尔维斯以后' if period(m) == 'salvis' else r'^=== 月银纪·纪元钟｜前六千年')
    folk = {'wanshou': '风土_04_聚落与人口_祭火与万兽.md', 'zhuguo': '风土_05_聚落与人口_诸国期.md',
            'salvis': '风土_06_聚落与人口_萨尔维斯.md'}[period(m)]
    gods_tsv, gods = god_entries(gods_in(m['body'] + mat))
    o = nows(m['body'])
    task = (
        '# 你的活' + NL + NL
        + '扩写月银纪主线「%s」（编号 %s，源稿 %s）。' % (m['title'][3:], m['id'], m['file']) + NL + NL
        + '原稿（下面「原稿」一节，从 ## 标题到条目设置）不算空白 %d 字。成稿同样算法要写到 %d 到 %d 字（加三千到四千字），'
          '少于 %d 字或多于 %d 字整份退回。' % (o, o + 3000, o + 4000, o + 2000, o + 5000) + NL + NL
        + '成稿写到 `底稿/补写_11-30/月银纪主线/成稿/%s.md`，只写这一个文件，不运行任何终端命令，不读别的文件。'
          '这一段的旅伴是：%s。' % (m['id'], '、'.join(names) or '（原稿碰得上的人里那几位）')
    )
    parts = [
        task,
        rd('底稿/补写_11-30/月银纪主线/派活说明.md'),
        '# 原稿' + NL + NL + m['body'],
        '# 材料一　这一段所在那一页（史诗、时段总纲、这一段的旅伴和背景、人物、兽、凡世至强、设计备注；别的主线和它们的旅伴拿掉了）'
        + NL + NL + mat,
        '# 材料二　这一段旅伴的命星和技艺（这一页「这一代的命星」里跟他们有关的星条）' + NL + NL + (stars or '（没有抽到）'),
        '# 材料三　月银纪常驻和纪元钟' + NL + NL + resident + NL + NL + clock,
        '# 材料四　月银纪·规则｜史诗战与生死' + NL + NL + rd('月银纪补卷/规则_史诗战与生死.md'),
        '# 材料五　这一时期的聚落与人口、钱与兑' + NL + NL + rd('月银纪补卷/' + folk) + NL + NL + rd('月银纪补卷/规则_钱与兑.md'),
        '# 材料六　材料里提到的神（神名表那几行，柱｜正魔｜神｜倒影｜旧名号｜神号｜尊号；和两纪神谱里祂们的条目）'
        + NL + NL + (gods_tsv or '（没有提到神名表里的神）') + NL + NL + gods,
        '# 材料七　主提示词「世界与知情」（主持的规矩，你写的不跟它打架）' + NL + NL + rd('底稿/状态栏/大框/主提示词/02_世界与知情.md'),
        '# 附　写作口径（CLAUDE.md 整节）' + NL + NL + writing_rules(),
    ]
    os.makedirs(os.path.join(D, '包'), exist_ok=True)
    out = os.path.join(D, '包', m['id'] + '.md')
    open(out, 'w', encoding='utf-8').write((NL + NL + '---' + NL + NL).join(parts) + NL)
    return out, len(open(out, encoding='utf-8').read())


# ---------- 收稿 ----------

LABELS = ['开局', '世道', '默认收束', '玩家能改', '碰得上的人']
ACT = re.compile(r'^(?:[一二三四五六七八九十]幕|幕间|收束)[｜：]')
LABEL_LINE = re.compile(r'^(- )?([^，。：“”\s]{1,8})：')


def split_out(raw):
    raw = raw.replace('\r\n', '\n').strip()
    raw = re.sub(r'^```[a-z]*\n|\n```$', '', raw)
    k = raw.find('## 月银纪·主线｜')
    if k < 0:
        return None, raw
    rest = raw[k:]
    e = re.search(r'(?m)^> 条目设置：[^\n]*$', rest)
    if not e:
        return None, raw
    return rest[:e.end()], rest[e.end():].strip()


def lines(t):
    return [l.rstrip() for l in t.split(NL)]


def sec_after(t, label):
    """标签行起到下一个标签行（或幕头、## ）为止。"""
    ls = lines(t)
    out, on = [], False
    for l in ls:
        if l.startswith(label + '：'):
            on = True
            out.append(l)
            continue
        if on:
            if l.startswith('## ') or l.startswith('> ') or ACT.match(l) or (LABEL_LINE.match(l) and not l.startswith('- ')):
                break
            out.append(l)
    return NL.join(out)


def lock_part(t):
    k = t.find('\n## 裁定锁')
    if k < 0:
        return ''
    e = t.find('\n> 条目设置', k)
    return t[k:e]


def sentences(t):
    t = re.sub(r'（★）', '', t)
    out = []
    for s in re.split(r'[。？\n]', t):
        s = s.strip(' -')
        if len(re.findall(r'[一-鿿]', s)) >= 6 and not s.startswith('## ') and not s.startswith('> '):
            out.append(s)
    return out


def name_set(m, text):
    names = set()
    for h, a, b in sections(text):
        x = re.match(r'## 旅途同行：(.+?)（', h)
        if x:
            names.add(x.group(1).strip())
        x = re.match(r'## 凡世至强：.+? · (.+?)（', h)
        if x:
            names.add(x.group(1).strip())
        x = re.match(r'## ([^，（｜·]{2,6})，.*（人物）', h)
        if x:
            names.add(x.group(1).strip())
        x = re.match(r'## (?:灾祸之兽|大兽)｜.+，(.+)$', h)
        if x:
            names.add(x.group(1).strip())
    names |= set(re.findall(r'[一-鿿]{1,6}·[一-鿿]{1,6}', m['body']))
    names |= set(re.findall(r'《([^》]+)》', m['body']))
    return sorted(n for n in names if n in m['body'])


def run_tool(script, path):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(ROOT, 'tools', script), path] + (['.'] if script == 'check_people_v7.py' else []),
                       cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    out = r.stdout
    if script == 'check_people_v7.py':
        mm = re.search(r'硬问题合计 (\d+)', out)
    else:
        mm = re.search(r'合计 (\d+)', out)
    n = int(mm.group(1)) if mm else -1
    return n, out


def tool_checks(body, tag):
    tmp = os.path.join(D, '收稿', '_tmp_%s.md' % tag)
    open(tmp, 'w', encoding='utf-8').write(body + NL)
    res = {}
    for sc in ('cardscan.py', 'check_people_v7.py', 'authormark.py'):
        res[sc] = run_tool(sc, tmp)
    os.remove(tmp)
    return res


def check(m):
    p = os.path.join(D, '成稿', m['id'] + '.md')
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        return None
    new, notes = split_out(open(p, encoding='utf-8').read())
    errs, warns, info = [], [], []
    if new is None:
        return {'ok': False, 'errs': ['成稿里找不到主线标题或条目设置行'], 'warns': [], 'info': [], 'notes': '', 'new': None}
    old = m['body']
    ol, nl = lines(old), lines(new)
    if nl[0] != ol[0]:
        errs.append('标题行变了')
    if nl[-1] != ol[-1]:
        errs.append('条目设置行变了')
    # 开局以前的行（【调用】、题、篇、引语）逐字一样
    def head(ls):
        out = []
        for l in ls[1:]:
            if l.startswith('开局'):
                break
            if l.strip():
                out.append(l)
        return out
    if head(ol) != head(nl):
        errs.append('开局以前的行（【调用】、题、篇、引语）变了')
    # 幕头
    oa = [l for l in ol if ACT.match(l)]
    na = [l for l in nl if ACT.match(l)]
    if oa != na:
        errs.append('幕头行变了：' + '｜'.join(x[:16] for x in set(oa) ^ set(na)))
    # 标签的次序
    def order(ls):
        seq = []
        for l in ls:
            for lb in LABELS:
                if (l.startswith(lb + '：') or (lb == '世道' and l.startswith('世道'))) and lb not in seq:
                    seq.append(lb)
        if any(l.startswith('## 裁定锁') for l in ls):
            seq.append('裁定锁')
        return seq
    if order(ol) != order(nl):
        errs.append('栏目次序变了：%s → %s' % (order(ol), order(nl)))
    # 新起的标签
    olabs = set(x.group(2) for x in map(LABEL_LINE.match, ol) if x) | {'幕终'}
    for l in nl:
        x = LABEL_LINE.match(l)
        if x and x.group(2) not in olabs and not ACT.match(l):
            errs.append('新起的标签行：' + l[:30])
    # 默认收束原句
    od, nd = sec_after(old, '默认收束'), sec_after(new, '默认收束')
    nd0 = re.sub(r'（★）', '', nd)
    for s in sentences(od):
        if s not in nd0:
            errs.append('默认收束原句不见了：' + s[:30])
    # 裁定锁原条
    nlk = lock_part(new)
    for l in lines(lock_part(old)):
        if l.strip() and l not in nlk:
            errs.append('裁定锁原条变了：' + l[:30])
    # 数字
    newtxt = new
    for n in sorted(set(re.findall(r'\d+', old))):
        if newtxt.count(n) < 1:
            errs.append('原稿的数不见了：' + n)
    # 人名
    text = rd(m['file'])
    for n in name_set(m, text):
        if n not in new:
            errs.append('原稿的名字不见了：' + n)
    # 原句保留
    os_ = sentences(old)
    n0 = re.sub(r'（★）', '', new)
    kept = sum(1 for s in os_ if s in n0)
    ratio = kept / max(1, len(os_))
    info.append('原句保留 %d/%d（%.0f%%）' % (kept, len(os_), ratio * 100))
    if ratio < 0.8:
        errs.append('原句保留不到八成（%.0f%%）' % (ratio * 100))
    elif ratio < 0.92:
        warns.append('原句保留 %.0f%%，改了的原句要看' % (ratio * 100))
    # 篇幅
    d = nows(new) - nows(old)
    info.append('原 %d 字，成稿 %d 字，加 %d' % (nows(old), nows(new), d))
    if d < 2000 or d > 5000:
        errs.append('篇幅不在加两千到五千字以内（加 %d）' % d)
    # 缩写和别的
    for w in ('这纪', '那纪', '哪步', '这年', '那年头'):
        if w in new and w not in old:
            if w == '这年' and new.count('这年') == old.count('这年'):
                continue
            warns.append('缩写：' + w)
    for w in ('面板', '传送', '公会', '委托', '列车', '空艇', '魔导炮', '渊垒', '摧锋', '惊弦', '断罪', '无形', '命路',
              'Unique', 'Legend', 'Epic', 'Rare', 'Normal', 'LVL', '灵力', '境界', '瓶颈', '丹田', '厄洛伽', '四执政'):
        c = new.count(w) - old.count(w)
        if c > 0:
            warns.append('新出现的时代词，要看：%s×%d' % (w, c))
    info.append('新添★ %d 处' % (new.count('★') - old.count('★')))
    # 卡面脚本
    tn = tool_checks(new, m['id'] + '_n')
    to = tool_checks(old, m['id'] + '_o')
    for sc in tn:
        a, b = to[sc][0], tn[sc][0]
        info.append('%s 原%d 新%d' % (sc, a, b))
        if b > a:
            errs.append('%s 比原稿多报 %d' % (sc, b - a))
            for l in tn[sc][1].split(NL):
                if l.startswith('    ') or (sc == 'check_people_v7.py' and '| ' in l and ('词' in l or '标点' in l or '冒号' in l or '引' in l)):
                    errs.append('　' + l.strip()[:90])
    return {'ok': not errs, 'errs': errs, 'warns': warns, 'info': info, 'notes': notes, 'new': new}


def splice(m, new):
    f = os.path.join(ROOT, m['file'])
    raw = open(f, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    k = s.find(m['title'] + NL)
    assert k >= 0 and s.count(m['title'] + NL) == 1, m['title']
    e = re.search(r'(?m)^> 条目设置：[^\n]*$', s[k:])
    s2 = s[:k] + new + s[k + e.end():]
    open(f, 'w', encoding='utf-8', newline='').write(s2.replace('\n', '\r\n') if crlf else s2)


def recv(ids, apply):
    os.makedirs(os.path.join(D, '收稿'), exist_ok=True)
    done_p = os.path.join(D, '收稿', '已换.json')
    done = json.load(open(done_p, encoding='utf-8')) if os.path.exists(done_p) else {}
    summary = []
    for m in by_ids(ids):
        if m['id'] in done:
            summary.append('%s 已换过 %s' % (m['id'], m['title'][12:]))
            continue
        r = check(m)
        if r is None:
            summary.append('%s 没有成稿' % m['id'])
            continue
        rep = [m['id'] + ' ' + m['title'], '结论：' + ('过' if r['ok'] else '不过')] + ['信息：' + x for x in r['info']] \
            + ['要看：' + x for x in r['warns']] + ['问题：' + x for x in r['errs']] + ['', '备注：', r['notes']]
        open(os.path.join(D, '收稿', m['id'] + '.txt'), 'w', encoding='utf-8').write(NL.join(rep) + NL)
        summary.append('%s %s %s｜%s%s' % (m['id'], '过' if r['ok'] else '不过', m['title'][12:], '；'.join(r['info'][:2]),
                                          ('｜' + '；'.join(r['errs'][:3])) if r['errs'] else ''))
        if apply and r['ok']:
            splice(m, r['new'])
            done[m['id']] = {'title': m['title'], 'file': m['file'], 'add': nows(r['new']) - nows(m['body'])}
    if apply:
        json.dump(done, open(done_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(NL.join(summary))


def note_sec(notes, name):
    m = re.search(r'(?ms)^### ' + name + r'[^\n]*\n(.*?)(?=^### |\Z)', notes or '')
    return [l.strip(' -') for l in (m.group(1).split(NL) if m else []) if l.strip(' -')]


def record():
    """照 已换.json、成稿的备注、收稿报告、退回.json 写 收稿记录.md。主会话手添的话放在 收稿记录_手记.md，一并拼进去。"""
    done_p = os.path.join(D, '收稿', '已换.json')
    done = json.load(open(done_p, encoding='utf-8')) if os.path.exists(done_p) else {}
    back_p = os.path.join(D, '收稿', '退回.json')
    back = json.load(open(back_p, encoding='utf-8')) if os.path.exists(back_p) else {}
    hand_p = os.path.join(D, '收稿记录_手记.md')
    hand = open(hand_p, encoding='utf-8').read() if os.path.exists(hand_p) else ''
    out = ['# 月银纪主线扩写　收稿记录（11-30）', '',
           '流水线在本目录：派活说明.md、mains.py（list、pack、recv、record）、run_mains.sh。包/ 是给 Gemini 的材料，成稿/ 是它交的，收稿/ 是逐条的机械核对报告。',
           '机械核对每条都查了：标题和条目设置行、开局以前的行（【调用】、题、篇、引语）、幕头行、栏目次序、没有新起的标签行、默认收束原句、裁定锁原条、原稿的数和人名、原句保留八成以上、篇幅加两千到五千字、cardscan、check_people_v7、authormark 不比原稿多报、新出现的时代词（面板、传送、公会、命路名、品级词这一类）。',
           '']
    tot = 0
    for m in all_mains():
        i = m['id']
        out.append('## %s　%s' % (i, m['title'][3:]))
        out.append('')
        out.append('- 源稿：' + m['file'])
        if i in done:
            tot += done[i]['add']
            out.append('- 加了 %d 字（不算空白）' % done[i]['add'])
        else:
            out.append('- 没换进源稿')
        rp = os.path.join(D, '收稿', i + '.txt')
        rep = open(rp, encoding='utf-8').read() if os.path.exists(rp) else ''
        cp = os.path.join(D, '成稿', i + '.md')
        notes = split_out(open(cp, encoding='utf-8').read())[1] if os.path.exists(cp) else ''
        if i in back:
            out.append('- 退回过：' + '；'.join(back[i]))
        warns = [l[3:] for l in rep.split(NL) if l.startswith('要看：')]
        info = [l[3:] for l in rep.split(NL) if l.startswith('信息：原句保留') or l.startswith('信息：cardscan')]
        if info:
            out.append('- 核对：' + '；'.join(info))
        if warns:
            out.append('- 要看：' + '；'.join(warns))
        foe = note_sec(notes, '对手')
        if foe:
            out.append('- 对手：' + ' '.join(foe))
        st = note_sec(notes, '新添的设定')
        out.append('- 新添的★设定：')
        out += ['  - ' + x for x in st] or ['  - （备注里没列）']
        chk = note_sec(notes, '对过的设定')
        out.append('- 对过的设定：')
        out += ['  - ' + x for x in chk] or ['  - （备注里没列）']
        unsure = [x for x in note_sec(notes, '拿不准的') if x != '无']
        if unsure:
            out.append('- 写手拿不准的：')
            out += ['  - ' + x for x in unsure]
        out.append('')
    out.insert(4, '一共加了 %d 字（不算空白），换进源稿 %d 条。' % (tot, len(done)))
    out.insert(5, '')
    if hand:
        out += ['', hand.strip()]
    open(os.path.join(D, '收稿记录.md'), 'w', encoding='utf-8').write(NL.join(out) + NL)
    print('写了 收稿记录.md，合计加 %d 字，%d 条' % (tot, len(done)))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    cmd = a[0]
    apply = '--apply' in a
    ids = [x for x in a[1:] if x.startswith('M')]
    if cmd == 'list':
        for m in all_mains():
            print(m['id'], m['file'], m['title'][12:], nows(m['body']))
    elif cmd == 'pack':
        for m in by_ids(ids):
            out, n = pack(m)
            print(m['id'], n, os.path.relpath(out, ROOT))
    elif cmd == 'recv':
        recv(ids, apply)
    elif cmd == 'record':
        record()
    elif cmd == 'verify':
        # 换进去的成稿还在不在源稿里（同一批源稿别的子任务也在改，防被盖掉）
        done = json.load(open(os.path.join(D, '收稿', '已换.json'), encoding='utf-8'))
        bad = 0
        for i, v in sorted(done.items()):
            new, _ = split_out(open(os.path.join(D, '成稿', i + '.md'), encoding='utf-8').read())
            if new not in rd(v['file']):
                bad += 1
                print('不在了：', i, v['title'])
        print('核了 %d 条，不在的 %d 条' % (len(done), bad))


if __name__ == '__main__':
    main()
