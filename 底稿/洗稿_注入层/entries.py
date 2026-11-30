#!/usr/bin/env python3
# 注入层洗稿（11-29，用户：“一些会注入给ai的条目也可以洗一下，比如像是场景，剧情，一些基本的描写相关条目，战斗规则之类的。
# ai每轮都会收到的那些条目也会导致模型的输出文风偏移”）。洗的是各纪分段源稿、补卷里「## 标题 … > 条目设置」这样的条目。
# 底卡洗稿层（底卡洗稿/批次_*.md 里 #号 的那些）不走这一支，走 底稿/档案重写/tools/extract_dk.py、splice_dk.py 那一套。
#   python -I -X utf8 底稿/洗稿_注入层/entries.py cut <单子.tsv>          照单子切活：输入/<活名>.md
#   python -I -X utf8 底稿/洗稿_注入层/entries.py cutlines <活名前缀> <源稿> [一块几个字=2400]   没有条目设置的文件（主提示词各节）照空行切块
#   python -I -X utf8 底稿/洗稿_注入层/entries.py pack <活名>            拼包（说明、输入稿）到 包/<活名>.md
#   python -I -X utf8 底稿/洗稿_注入层/entries.py recv [--apply] [活名 …]  收稿：一条一条核，核过的换回源稿，对照写 收稿/<活名>.md
# 单子一行：活名<TAB>源稿（相对仓库根）<TAB>条目标题用｜隔开（空着就是这个文件里所有带条目设置的条目；标题只写“## ”后头那一截的开头几个字也行）。
# 换回的规矩：标题行、【调用】行、条目设置行一律用源稿的；正文整块换，行数要跟原来一样（一行对一行，好对照）。
# 一条核不过就整条留原样。
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
IN, OUT, PACK, RECV = (os.path.join(HERE, d) for d in ('输入', '交稿', '包', '收稿'))
DONE = os.path.join(HERE, '已换.json')
JOBS = os.path.join(HERE, '活.json')
NL = '\n'
BAD_ANY = ['——', '—', '；']
BAD_BARE = ['！', '…']
SLANG = ['头一回', '头一个', '头一件', '头一条', '后头', '前头', '里头', '外头', '上头', '底下那', '咱们', '好家伙', '俺', '啥', '压根', '大伙儿',
         '照旧', '作数', '认了', '记下了', '就够了', '立住了']
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框.json')


def split_entries(t):
    pos = [m.start() for m in re.finditer(r'(?m)^(?:## |=== )', t)]
    return [(s, pos[i + 1] if i + 1 < len(pos) else len(t)) for i, s in enumerate(pos)]


def title(e):
    return e.split(NL, 1)[0].strip()


def key(e):
    """标题去掉行头的记号，两种格式（## 和 ===）对得上"""
    return re.sub(r'^(?:## |=== )', '', title(e))


def body_span(e):
    """正文：标题行（和紧跟着的【调用】行）以后，到条目设置以前。
    月银纪三批旧稿是另一种格式：=== 标题、几行设置、--- 、正文一直到下一条，没有条目设置那一行。"""
    if e.startswith('=== '):
        m = re.match(r'=== [^\n]*\n(?:(?!---)[^\n]*\n)*---[ \t]*\n(?:\s*\n)*(?:【调用】[^\n]*\n)?', e)
        return (m.end(), len(e)) if m else (0, None)
    m = re.match(r'## [^\n]*\n(?:\s*\n)*(?:【调用】[^\n]*\n)?', e)
    s = m.end()
    n = re.search(r'^> 条目设置', e[s:], re.M)
    return s, (s + n.start()) if n else None


def new_body(e):
    """交稿里一条的正文：去掉标题行、照抄回来的设置行和【调用】行、条目设置行"""
    b = e.split(NL, 1)[1] if NL in e else ''
    if re.match(r'\s*(?:文件夹|触发)[：:]', b):
        m = re.search(r'^---[ \t]*\n', b, re.M)
        if m:
            b = b[m.end():]
    b = re.sub(r'\A(?:\s*\n)*【调用】[^\n]*\n', '', b)
    n = re.search(r'^> 条目设置', b, re.M)
    return b[:n.start()] if n else b


def load_jobs():
    return json.load(open(JOBS, encoding='utf-8')) if os.path.exists(JOBS) else {}


def pick(t, want):
    es = [(s, e, t[s:e]) for s, e in split_entries(t)]
    es = [x for x in es if body_span(x[2])[1] is not None]      # 没有条目设置的（设计备注）不洗
    if not want:
        return es
    got = []
    for w in want:
        k = [x for x in es if key(x[2]).startswith(w)]
        assert len(k) == 1, (w, len(k))
        got.append(k[0])
    return got


def cmd_cut(listfile):
    os.makedirs(IN, exist_ok=True)
    jobs = load_jobs()
    for line in open(listfile, encoding='utf-8').read().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        p = line.split('\t') + ['', '']
        name, src, want = p[0], p[1], [x for x in p[2].split('｜') if x]
        t = open(os.path.join(ROOT, src), encoding='utf-8').read().replace('\r\n', NL)
        es = pick(t, want)
        if not want:
            es = [x for x in es if '示范' not in title(x[2])]     # 示范条是文风的样子，另起一份说明重写，不走洗规矩这一路
        # 没点名的一条一份活（常驻、纪元钟一条就上万字，放一起太长）；点了名的几条放一份
        groups = [(name, es)] if want else [('%s_%d' % (name, i + 1), [x]) for i, x in enumerate(es)]
        for jn, g in groups:
            open(os.path.join(IN, jn + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(x[2].rstrip() + NL for x in g))
            jobs[jn] = {'src': src, 'titles': [key(x[2]) for x in g]}
            print(jn, len(g), '条', sum(han(x[2]) for x in g), '字', '｜'.join(key(x[2])[:16] for x in g))
    json.dump(jobs, open(JOBS, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)


def cmd_cutlines(prefix, src, maxhan=2400, upto=0):
    """没有条目设置的文件（主提示词各节、1001 年常驻）：照空行切成几块，一块一份活，收稿时一行对一行并回去"""
    os.makedirs(IN, exist_ok=True)
    jobs = load_jobs()
    L = open(os.path.join(ROOT, src), encoding='utf-8').read().replace('\r\n', NL).split(NL)
    chunks, a, n = [], 0, 0
    for i, l in enumerate(L):
        n += han(l)
        if n >= maxhan and not l.strip() and i + 1 < len(L):
            chunks.append((a, i + 1))
            a, n = i + 1, 0
    if a < len(L):
        chunks.append((a, len(L)))
    chunks = [(x, y) for x, y in chunks if han(NL.join(L[x:y]))]      # 末尾只剩空行的那一块不算
    if upto:                                  # 只洗前 upto 行（07 后半是词表和示范，不洗）
        chunks = [(x, min(y, upto)) for x, y in chunks if x < upto]
    for k, (a, b) in enumerate(chunks):
        name = prefix if len(chunks) == 1 else '%s_%d' % (prefix, k + 1)
        txt = NL.join(L[a:b])
        open(os.path.join(IN, name + '.md'), 'w', encoding='utf-8', newline=NL).write(txt.rstrip(NL) + NL)
        jobs[name] = {'src': src, 'lines': [a, b]}
        print(name, '行 %d-%d' % (a + 1, b), han(txt), '字')
    json.dump(jobs, open(JOBS, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)


def recv_lines(name, job, apply, done):
    f = os.path.join(OUT, name + '.md')
    new = open(f, encoding='utf-8').read().replace('\r\n', NL)
    note = ''
    m = re.search(r'^## 备注[^\n]*\n', new, re.M)
    if m and '备注' not in open(os.path.join(IN, name + '.md'), encoding='utf-8').read():
        note, new = new[m.end():].strip(), new[:m.start()]
    p = os.path.join(ROOT, job['src'])
    raw = open(p, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    L = raw.replace('\r\n', NL).split(NL)
    a, b = job['lines']
    src_in = open(os.path.join(IN, name + '.md'), encoding='utf-8').read().rstrip(NL).split(NL)
    cur_in = [x for x in L[a:b] if x.strip()]
    cut_in = [x for x in src_in if x.strip()]
    if len(cur_in) != len(cut_in):
        print(name, '✗ 源稿这几行的行数跟切活的时候不一样了，不动'); return
    stale = {i for i, (x, y) in zip([i for i in range(a, b) if L[i].strip()], zip(cur_in, cut_in)) if x != y}      # 已经换过的行（再收一回的时候跳过）
    idx = [i for i in range(a, b) if L[i].strip()]
    nl = [l for l in new.split(NL) if l.strip()]
    md = ['# %s（%s 第 %d 到 %d 行）' % (name, job['src'], a + 1, b), '']
    if len(idx) != len(nl):
        print('%s　✗ 行数 %d→%d，整块留原样' % (name, len(idx), len(nl))); return
    kept = changed = 0
    s0 = sum(L[i].count(w) for i in idx for w in SLANG)
    for i, y in zip(idx, nl):
        x = L[i]
        if x.strip() == y.strip() or i in stale:
            continue
        y = fix_colon(x, y)
        bad = check_line(x, y, main=True)
        warn = [k for k in bad if k.startswith('△')]
        bad = [k for k in bad if not k.startswith('△')]
        if bad:
            kept += 1
            md += ['✗ 这一行留原样：' + '；'.join(bad), '- 原：' + x.strip(), '- 洗：' + y.strip(), '']
        else:
            changed += 1
            md += warn + ['- 原：' + x.strip(), '- 洗：' + y.strip(), '']
            L[i] = x[:len(x) - len(x.lstrip())] + y.strip()
    s1 = sum(L[i].count(w) for i in idx for w in SLANG)
    if note:
        md += ['## 模型的备注', '', note, '']
    print('%s　换 %d 行，留原样 %d 行；方言腔的词 %d→%d' % (name, changed, kept, s0, s1))
    open(os.path.join(RECV, name + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(md))
    if apply:
        out = NL.join(L)
        open(p, 'w', encoding='utf-8', newline='').write(out.replace(NL, '\r\n') if crlf else out)
        done[name] = {'换行': changed, '留原样': kept}
        json.dump(done, open(DONE, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)


def cmd_pack(name):
    os.makedirs(PACK, exist_ok=True)
    demo = name.startswith('示范')          # 示范条是重写，另一份说明，带上主提示词里现行的写法
    brief = open(os.path.join(HERE, '派活说明_示范.md' if demo else '派活说明_照命定之诗.md' if name.startswith(('主二', '条二', '条三')) else '派活说明_主提示词.md' if 'lines' in load_jobs().get(name, {}) else '派活说明_注入层.md'), encoding='utf-8').read()
    if demo:
        p07 = open(os.path.join(ROOT, '底稿/状态栏/大框/主提示词/07_正文怎么写.md'), encoding='utf-8').read().replace('\r\n', NL)
        a, b, c, d = p07.index('## 旁白怎么写'), p07.index('## 设定怎么用'), p07.index('## 示范'), len(p07)
        brief += '\n\n=================== 主提示词里现行的写法（节选） ===================\n' + p07[a:b] + p07[c:d]
    txt = '\n=================== 派活说明 ===================\n%s\n\n=================== 输入稿（活名：%s） ===================\n%s\n' % (
        brief, name, open(os.path.join(IN, name + '.md'), encoding='utf-8').read())
    open(os.path.join(PACK, name + '.md'), 'w', encoding='utf-8', newline=NL).write(txt)
    print(len(txt))


# ---------------- 核 ----------------
def han(s):
    return len(re.findall(r'[一-鿿]', s))


def nums(s):
    return sorted(re.findall(r'\d+', s))


def spans(s):
    """【】「」《》和反引号里的东西"""
    return sorted(re.findall(r'【[^】\n]+】|「[^」\n]+」|《[^》\n]+》|`[^`\n]+`', s))


def bare(s):
    return re.sub(r'“[^”\n]*”', '', s)


_LEX = None


def lex():
    """卡里条目标题上的专名（竖线、冒号、间隔号隔出来的两到八个字），拿来核专名有没有丢、有没有添"""
    global _LEX
    if _LEX is None:
        s = set()
        try:
            want = ('人物', '旅伴', '地点', '城邦', '势力', '传奇', '至强', '神谱', '魔兽', '魔物', '国家', '城区', '遗迹', '迷宫')
            for e in json.load(open(CARD, encoding='utf-8'))['prompt']['lorebook']:
                if not any(w in (e.get('folder') or '') for w in want):
                    continue
                first = (e.get('content') or '').split('\n', 1)[0]
                for x in re.split(r'[^一-鿿]+', first):
                    # 只要像名字的：两到六个字，不带虚字和年月方位这类字
                    if 2 <= len(x) <= 6 and not re.search(r'[的这那一年以后前在是与和里上下中时段期纪局条节幕章页人城国家族]', x):
                        s.add(x)
        except Exception as ex:      # 没有打好的卡就不核专名
            print('（专名表没建成：%s）' % ex)
        _LEX = s
    return _LEX


def names(s):
    toks = set()
    for n in (2, 3, 4, 5, 6, 7, 8):
        for i in range(len(s) - n + 1):
            w = s[i:i + n]
            if w in lex():
                toks.add(w)
    return toks


def check(old, new):
    bad = []
    a, b = nums(old), list(nums(new))
    miss = []
    for v in a:
        if v in b:
            b.remove(v)
        else:
            miss.append(v)
    if miss:
        bad.append('少了数 ' + '、'.join(miss[:8]))
    if b:
        bad.append('多了数 ' + '、'.join(b[:8]))
    if spans(old) != spans(new):
        d = sorted(set(spans(old)) ^ set(spans(new)))
        bad.append('【】「」《》反引号对不上 %s' % (d[:6] or '（次数不一样）'))
    ol = [l for l in old.split(NL) if l.strip()]
    nl = [l for l in new.split(NL) if l.strip()]
    if len(ol) != len(nl):
        bad.append('行数 %d→%d' % (len(ol), len(nl)))
    else:
        for x, y in zip(ol, nl):
            if ('§' in x or '｜' in x and re.match(r'^[-\s]*[^，。]{0,12}[：｜]', x) and '§' in x) and x.strip() != y.strip():
                bad.append('带 § 的行变了：' + x.strip()[:30])
            hx = re.match(r'^(\s*(?:[-*]|\d+[.、])\s+|\*\*[^*]+\*\*|#+ )', x)
            hy = re.match(r'^(\s*(?:[-*]|\d+[.、])\s+|\*\*[^*]+\*\*|#+ )', y)
            if (hx.group(1) if hx else '') != (hy.group(1) if hy else ''):
                bad.append('行头变了：' + x.strip()[:20])
    lost, add = sorted(names(old) - names(new)), sorted(names(new) - names(old))
    # 专名表是从条目标题上粗抠的，常用词也混在里头，所以对不上只当提醒（△ 起头），照换，收稿的人逐处看
    def ctx(s, w):
        i = s.find(w)
        return s[max(0, i - 14):i + len(w) + 14].replace(NL, ' ')
    for w in lost[:8]:
        bad.append('△专名少了「%s」：原…%s…' % (w, ctx(old, w)))
    for w in add[:8]:
        bad.append('△专名多了「%s」：洗…%s…' % (w, ctx(new, w)))
    for p in BAD_ANY:
        if p in new and p not in old:
            bad.append('有 ' + p)
    for p in BAD_BARE:
        if p in bare(new) and p not in bare(old):
            bad.append('引号外头有 ' + p)
    for w in SLANG:
        if new.count(w) > old.count(w):
            bad.append('新添了“%s”' % w)
    if han(new) > han(old) * 1.1 + 30:
        bad.append('长了 %d→%d' % (han(old), han(new)))
    if han(new) < han(old) * 0.82 - 20:
        bad.append('短了 %d→%d' % (han(old), han(new)))
    return bad


LOCK = ['内容的边界', '性描写', '十八岁', '裸露', '圣文经卷', '不滥用如记账']      # 主提示词里用户在平台上手改过的句子，带这些字的行不洗


def fix_colon(old, new):
    """卡面的冒号只跟在栏名后头。洗稿里新添的冒号（“三种力量：……”）换成逗号，原来有的（靠左的那几个）留着"""
    keep = old.count('：')
    out, n = [], 0
    for ch in new:
        if ch == '：':
            n += 1
            out.append('：' if n <= keep else '，')
        else:
            out.append(ch)
    return ''.join(out)


def ban_words():
    """卡面检查那两支脚本的禁词表（tools/check_people_v7.py 的 BAN_W、MOON、TECH，tools/cardscan.py 的 CN）"""
    global _BAN
    if _BAN is None:
        import importlib.util
        s = set()
        for f in ('check_people_v7.py', 'cardscan.py'):
            src = open(os.path.join(ROOT, 'tools', f), encoding='utf-8').read()
            for name in ('BAN_W', 'MOON', 'TECH'):
                m = re.search(r'^' + name + r' = (\[[^\]]*\])', src, re.M)
                if m:
                    s.update(eval(m.group(1)))
            m = re.search(r"^CN = r'([^']*)'", src, re.M)
            if m:
                s.update(x for x in m.group(1).split('|') if x)
        _BAN = sorted(x for x in s if len(x) >= 2)
    return _BAN


_BAN = None


_GUARD = None


def guard():
    """打卡时按原句替换的旧串（edit_guard.py list 出的），带这些串的行不洗"""
    global _GUARD
    if _GUARD is None:
        p = os.path.join(HERE, '护栏_旧串.json')
        _GUARD = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    return _GUARD


def check_line(old, new, main=False):
    """一行的核对。带 △ 的是提醒，不拦。main=True 是主提示词那一档：带 § 的行可以洗反引号外头的字，
    可 § 记号、圈号、引号里的示范句、标题行一个字不许动"""
    bad = []
    a, b = nums(old), list(nums(new))
    miss = []
    for v in a:
        if v in b:
            b.remove(v)
        else:
            miss.append(v)
    if miss:
        bad.append('少了数 ' + '、'.join(miss[:6]))
    if b:
        bad.append('多了数 ' + '、'.join(b[:6]))
    if spans(old) != spans(new):
        bad.append('【】「」《》反引号对不上')
    if main:
        sec = lambda s: sorted(re.findall(r'§[^\s，。、；（）`“”]*', s))
        if sec(old) != sec(new):
            bad.append('§ 记号对不上')
        circ = lambda s: sorted(re.findall(r'[\u2460-\u2473]|【\d+】', s))
        if circ(old) != circ(new):
            bad.append('圈号对不上')
        quo = lambda s: sorted(re.findall(r'“[^”\n]*”', s))
        if quo(old) != quo(new):
            bad.append('引号里的字动了')
        if old.lstrip().startswith('#') and old.strip() != new.strip():
            bad.append('标题行变了')
        if any(k in old for k in LOCK) and old.strip() != new.strip():
            bad.append('锁住的行（用户手改过的）')
    elif '§' in old and old.strip() != new.strip():
        bad.append('带 § 的行变了')
    if any(s in old.replace('（★）', '') for s in guard()) and old.strip() != new.strip():
        bad.append('打卡脚本按原句替换的行（edit_guard.py）')
    lab = lambda l: re.sub('[*]{2}|（[^）]*）|[ 	]', '', l.split('：', 1)[0]) if '：' in l else ''
    if not main and lab(new) != lab(old) and len(lab(new)) > 8:      # 主提示词不是卡面条目，不受八个字的限
        bad.append('冒号前头的标签洗长了（洗稿层的检查只许八个字）')
    if sum(new.count(w) for w in ('新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '月相')) > sum(old.count(w) for w in ('新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '月相')):
        bad.append('新添了月相字')
    if old.count('账') != new.count('账'):
        bad.append('带“账”字的词动了 %d→%d' % (old.count('账'), new.count('账')))
    if old.count('★') != new.count('★'):
        bad.append('★ 少了')
    hd = r'^(\s*(?:[-*]|\d+[.、])\s+|\*\*[^*]+\*\*|#+ )'
    hx, hy = re.match(hd, old), re.match(hd, new)
    if (hx.group(1) if hx else '') != (hy.group(1) if hy else ''):
        bad.append('行头变了')
    for p in BAD_ANY:
        if new.count(p) > old.count(p):
            bad.append('有 ' + p)
    for p in BAD_BARE:
        if bare(new).count(p) > bare(old).count(p):
            bad.append('引号外头有 ' + p)
    for w in ban_words():
        if new.count(w) > old.count(w):
            bad.append('新添了禁词“%s”' % w)
    for w in SLANG:
        if new.count(w) > old.count(w):
            bad.append('新添了“%s”' % w)
    if new.count('“') != new.count('”'):
        bad.append('引号不成对')
    if han(new) > han(old) * 1.25 + 15:
        bad.append('长了 %d→%d' % (han(old), han(new)))
    if han(new) < han(old) * 0.75 - 10:
        bad.append('短了 %d→%d' % (han(old), han(new)))

    def ctx(s, w):
        i = s.find(w)
        return s[max(0, i - 14):i + len(w) + 14]
    lost, add = sorted(names(old) - names(new)), sorted(names(new) - names(old))
    for w in lost[:6]:
        bad.append('△专名少了「%s」：原…%s…' % (w, ctx(old, w)))
    for w in add[:6]:
        bad.append('△专名多了「%s」：洗…%s…' % (w, ctx(new, w)))
    return bad


def protected(t):
    return [l for l in t.split(NL) if l.startswith(('## ', '=== ', '> 条目设置', '【调用】', '文件夹：', '触发：', '黑名单：', '优先级：'))]


def cmd_recv(namesel, apply):
    os.makedirs(RECV, exist_ok=True)
    jobs = load_jobs()
    done = json.load(open(DONE, encoding='utf-8')) if os.path.exists(DONE) else {}
    if not namesel:
        namesel = [n for n in jobs if os.path.exists(os.path.join(OUT, n + '.md')) and n not in done]
    for name in namesel:
        job = jobs[name]
        if 'lines' in job:
            if os.path.exists(os.path.join(OUT, name + '.md')):
                recv_lines(name, job, apply, done)
            else:
                print(name, '没有交稿')
            continue
        f = os.path.join(OUT, name + '.md')
        if not os.path.exists(f):
            print(name, '没有交稿'); continue
        new = open(f, encoding='utf-8').read().replace('\r\n', NL)
        note = ''
        m = re.search(r'^## 备注[^\n]*\n', new, re.M)
        if m:
            note, new = new[m.end():].strip(), new[:m.start()]
        ne = {key(new[s:e]): new[s:e] for s, e in split_entries(new)}
        p = os.path.join(ROOT, job['src'])
        raw = open(p, encoding='utf-8', newline='').read()
        crlf = '\r\n' in raw
        t = raw.replace('\r\n', NL)
        before = protected(t)
        md = ['# %s（%s）' % (name, job['src']), '']
        nok = nbad = nkept = 0
        slang0 = slang1 = 0
        for s, e in sorted(split_entries(t), key=lambda x: -x[0]):
            ent = t[s:e]
            ti = key(ent)
            if ti not in job['titles']:
                continue
            if ti not in ne:
                md += ['## ' + ti, '', '缺　交稿里没有这一条', '']
                nbad += 1
                continue
            bs, be = body_span(ent)
            old = ent[bs:be]
            nb = new_body(ne[ti])
            lead = old[:len(old) - len(old.lstrip(NL))]
            tail = old[len(old.rstrip()):]
            nb = lead + nb.strip(NL).rstrip() + tail
            # 11-29 改成逐行核：行数对得上就一行一行并，哪一行核不过那一行留原样（头一回整条核，一处不对整条白洗）
            ol, nl = old.split(NL), [l for l in nb.split(NL) if l.strip()]
            idx = [i for i, l in enumerate(ol) if l.strip()]
            slang0 += sum(old.count(w) for w in SLANG)
            if len(idx) != len(nl):
                md += ['## ' + ti, '', '✗ 行数 %d→%d，整条留原样' % (len(idx), len(nl)), '']
                slang1 += sum(old.count(w) for w in SLANG)
                nbad += 1
                continue
            kept = 0
            md += ['## ' + ti, '']
            for i, y in zip(idx, nl):
                x = ol[i]
                if x.strip() == y.strip():
                    continue
                y = fix_colon(x, y)
                bad = check_line(x, y)
                warn = [b for b in bad if b.startswith('△')]
                bad = [b for b in bad if not b.startswith('△')]
                if bad:
                    kept += 1
                    md += ['✗ 这一行留原样：' + '；'.join(bad), '- 原：' + x.strip(), '- 洗：' + y.strip(), '']
                else:
                    md += warn + ['- 原：' + x.strip(), '- 洗：' + y.strip(), '']
                    for w in warn:
                        print('   ', name, w)
                    ol[i] = x[:len(x) - len(x.lstrip())] + y.strip()
            nb = NL.join(ol)
            slang1 += sum(nb.count(w) for w in SLANG)
            nok += 1
            nkept += kept
            md.insert(len(md) - 0, '（这一条有 %d 行留了原样）' % kept if kept else '')
            t = t[:s] + ent[:bs] + nb + ent[be:] + t[e:]
        if protected(t) != before:
            print(name, '✗ 受保护的行变了，不写'); continue
        if note:
            md += ['## 模型的备注', '', note, '']
        print('%s　换 %d 条（里头 %d 行留原样），没过 %d 条；方言腔的词 %d→%d' % (name, nok, nkept, nbad, slang0, slang1))
        open(os.path.join(RECV, name + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(md))
        if apply:
            open(p, 'w', encoding='utf-8', newline='').write(t.replace(NL, '\r\n') if crlf else t)
            done[name] = {'换': nok, '没过': nbad}
            json.dump(done, open(DONE, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    os.chdir(ROOT)
    a = sys.argv[1:]
    if not a:
        print('用法见文件头')
    elif a[0] == 'cut':
        cmd_cut(a[1])
    elif a[0] == 'pack':
        cmd_pack(a[1])
    elif a[0] == 'cutlines':
        cmd_cutlines(a[1], a[2], int(a[3]) if len(a) > 3 else 2400, int(a[4]) if len(a) > 4 else 0)
    elif a[0] == 'recv':
        cmd_recv([x for x in a[1:] if not x.startswith('--')], '--apply' in a)
