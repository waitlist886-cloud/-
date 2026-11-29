#!/usr/bin/env python3
# 四纪各页的旅伴条交给 Gemini 洗（11-29，用户回“洗”）。旅伴条在各页的分段源稿里（纷争纪、山铜纪、前传是 partsN/*.md，
# 月银纪三卷是整页），不在底卡洗稿层，所以另起这一套，不走 tools/extract_dk.py、splice_dk.py。
#   python -I -X utf8 底稿/档案重写/四纪/pages.py cut                切活：输入/<活名>.md、单子.tsv（一份至多四位旅伴）
#   python -I -X utf8 底稿/档案重写/四纪/pages.py pack <活名>        拼一份喂给模型的包（说明、口径、输入稿）到 包/<活名>.md
#   python -I -X utf8 底稿/档案重写/四纪/pages.py recv [活名 …]      收稿：逐栏核，只报
#   python -I -X utf8 底稿/档案重写/四纪/pages.py recv --apply [活名 …]   核过的栏换回源稿，对照写到 收稿/<活名>.md
#   python -I -X utf8 底稿/档案重写/四纪/pages.py stat               各页洗了几位、换了几位
# 换回是照栏合并：只换说明里列的那几栏，别的行（调用、固定锚定、体态数据、底座、能力、兼修、走势、下场、好感、羁绊、锁、条目设置）
# 一律用源稿的，模型写了也不认。一栏核不过的那一栏留原样，别的栏照换。
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '命星重审第二轮', 'tools'))
sys.dont_write_bytecode = True
from splice_rare import sources  # noqa: E402

IDX = os.path.join(ROOT, '底稿', '命星重审第二轮', '材料', '索引.json')
IN, OUT, PACK, RECV = (os.path.join(HERE, d) for d in ('输入', '交稿', '包', '收稿'))
LIST = os.path.join(HERE, '单子.tsv')
DONE = os.path.join(HERE, '已换.json')
NL = '\n'
LINE = ['初见']          # 一行一栏的。头一回试水连身份、外貌、容貌评价、装束、关系、背景正文一起给了 Gemini，它把每一栏都写长一倍、还往里添事；
# 这几栏是给模型看的事实，原句不拗口，11-29 起不洗
VOICE = ['句式', '注意什么', '称谓', '情绪', '台词样例']              # 声口块里洗的；“不写”是规矩，留原样
PER = 4
BAD_ANY = ['——', '—', '；']
BAD_BARE = ['！', '…', '...']
SLANG = ['大婶', '大叔', '大伙儿', '老人家', '咱们', '好家伙', '头一回', '后头', '前头', '俺', '啥', '甭', '晌午', '压根', '敢情', '作数', '照旧', '认了', '记下了', '就够了', '立住了']


def split_entries(t):
    """按 ## 切（裁定锁那种小节不算），回 [(start, end, text)]"""
    pos = [m.start() for m in re.finditer(r'(?m)^## (?!裁定锁)', t)]
    return [(s, pos[i + 1] if i + 1 < len(pos) else len(t), t[s:(pos[i + 1] if i + 1 < len(pos) else len(t))]) for i, s in enumerate(pos)]


def title(e):
    return e.split(NL, 1)[0]


def jobs():
    """[(活名, 源稿相对路径, [旅伴条标题…])]，次序照页、照文件、照文件里的次序"""
    idx = json.load(open(IDX, encoding='utf-8'))
    out = []
    for key, v in idx.items():
        for src in sources(key, v['file']):
            t = open(src, encoding='utf-8').read().replace('\r\n', NL)
            cast = [title(e) for _, _, e in split_entries(t) if e.startswith('## 旅途同行：')]
            if not cast:
                continue
            stem = os.path.splitext(os.path.basename(src))[0]
            whole = os.path.normpath(src) == os.path.normpath(os.path.join(ROOT, v['file']))
            base = key if whole else '%s_%s' % (key, stem)
            n = (len(cast) + PER - 1) // PER
            size = (len(cast) + n - 1) // n
            for i in range(n):
                name = base if n == 1 else '%s_%d' % (base, i + 1)
                out.append((name, os.path.relpath(src, ROOT).replace(os.sep, '/'), cast[i * size:(i + 1) * size]))
    return out


def pairs(t, titles):
    """这几位的 (旅伴条, 背景条或 None)，都是 (start, end, text)"""
    es = split_entries(t)
    got = []
    for ti in titles:
        k = [i for i, e in enumerate(es) if title(e[2]) == ti]
        assert len(k) == 1, (ti, len(k))
        i = k[0]
        bg = es[i + 1] if i + 1 < len(es) and es[i + 1][2].startswith('## 旅途同行·背景：') else None
        got.append((es[i], bg))
    return got


def cmd_cut():
    os.makedirs(IN, exist_ok=True)
    rows = []
    for name, src, titles in jobs():
        t = open(os.path.join(ROOT, src), encoding='utf-8').read().replace('\r\n', NL)
        parts = []
        for (_, _, e), bg in pairs(t, titles):
            parts.append(e.rstrip() + NL)
            if bg:
                parts.append(bg[2].rstrip() + NL)
        open(os.path.join(IN, name + '.md'), 'w', encoding='utf-8', newline=NL).write((NL).join(parts))
        rows.append('%s\t%s\t%s' % (name, src, '｜'.join(x[len('## 旅途同行：'):] for x in titles)))
    open(LIST, 'w', encoding='utf-8', newline=NL).write(NL.join(rows) + NL)
    print('切了', len(rows), '份，旅伴', sum(len(r.split('\t')[2].split('｜')) for r in rows), '位')


def read_list():
    return [l.split('\t') for l in open(LIST, encoding='utf-8').read().splitlines() if l.strip()]


def cmd_pack(name):
    os.makedirs(PACK, exist_ok=True)
    rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read().replace('\r\n', NL)
    p07 = rd('底稿/状态栏/大框/主提示词/07_正文怎么写.md')
    a, b = p07.index('## 人怎么说话'), p07.index('## 设定怎么用')
    c = p07.index('## 示范')
    seg = [('派活说明', rd('底稿/档案重写/四纪/派活说明_四纪旅伴.md')),
           ('冷笔口径', rd('底稿/洗稿_图书馆/冷笔_口径.md')),
           ('跑卡的模型被要求这样写台词（主提示词节选）', p07[a:b] + p07[c:]),
           ('输入稿（活名：%s）' % name, open(os.path.join(IN, name + '.md'), encoding='utf-8').read())]
    txt = ''.join('\n=================== %s ===================\n%s\n' % x for x in seg)
    open(os.path.join(PACK, name + '.md'), 'w', encoding='utf-8', newline=NL).write(txt)
    print(len(txt))


# ---------------- 收稿 ----------------
def nums(s):
    return sorted(re.findall(r'\d+', s))


def cn_names(s):
    return sorted(set(re.findall(r'【[^】]+】|「[^」]+」', s)))


def bare(s):
    return re.sub(r'“[^”\n]*”', '', s)


def han(s):
    return len(re.findall(r'[一-鿿]', s))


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


_NAMES = None


def names_all():
    """四纪所有旅伴的名字（全名按 · 拆开，两个字以上的），拿来核人名有没有丢、有没有添"""
    global _NAMES
    if _NAMES is None:
        s = set()
        for r in read_list():
            for w in r[2].split('｜'):
                for x in w.split('（')[0].split('·'):
                    if len(x.strip()) >= 2:
                        s.add(x.strip())
        _NAMES = s
    return _NAMES


def who_in(s):
    return {n for n in names_all() if n in s}


def check(old, new, what, loose=1.2, ctx=''):
    """一栏的核对。回 [问题]。ctx 是这个人两条的原文，新添的人名要在里头有"""
    bad = []
    wo, wn = who_in(old), who_in(new)
    lost = sorted(wo - wn)
    if lost and what != '台词样例':
        bad.append('人名少了 ' + '、'.join(lost))
    add = sorted(n for n in wn - wo if n not in ctx)
    if add:
        bad.append('添了这两条里没有的人名 ' + '、'.join(add))
    a, b = nums(old), list(nums(new))
    miss = []
    for v in a:
        if v in b:
            b.remove(v)
        else:
            miss.append(v)
    if miss:
        bad.append('少了数 ' + '、'.join(miss))
    if b:
        bad.append('多了数 ' + '、'.join(b))
    if cn_names(old) != cn_names(new):
        bad.append('【】「」对不上 %s' % sorted(set(cn_names(old)) ^ set(cn_names(new))))
    for p in BAD_ANY:
        if p in new:
            bad.append('有 ' + p)
    for p in BAD_BARE:
        if p in bare(new):
            bad.append('引号外头有 ' + p)
    for w in ban_words():
        if new.count(w) > old.count(w):
            bad.append('新添了禁词“%s”' % w)
    for w in SLANG:
        if w in new and w not in old:
            bad.append('新添了“%s”' % w)
    if new.count('“') != new.count('”'):
        bad.append('引号不成对')
    if han(new) > han(old) * loose + 12:
        bad.append('长了 %d→%d' % (han(old), han(new)))
    if han(new) < han(old) * 0.6 - 10:
        bad.append('短了 %d→%d' % (han(old), han(new)))
    if what == '台词样例':
        n1, n2 = old.count('／') + 1, new.count('／') + 1
        if n1 != n2:
            bad.append('样例条数 %d→%d' % (n1, n2))
    return bad


def line_of(e, lab):
    if lab == '性格底色':
        m = re.search(r'^\*\*性格底色：.*\*\*[ \t]*$', e, re.M)
    else:
        m = re.search(r'^' + re.escape(lab) + r'：.*$', e, re.M)
    return m


def voice_of(e):
    m = re.search(r'^【独立声口｜[^】\n]*】[ \t]*\n((?:- .*\n?)+)', e, re.M)
    return m


def living_of(e):
    """手写活人层：标题行以后到下一个 ### 、【好感增减、专属羁绊、条目设置以前"""
    m = re.search(r'^### 手写活人层[^\n]*\n', e, re.M)
    if not m:
        return None
    rest = e[m.end():]
    n = re.search(r'^(?:### |## |【好感增减|专属羁绊：|> 条目设置)', rest, re.M)
    end = m.end() + (n.start() if n else len(rest))
    return m.end(), end


def bg_body(e):
    """背景条：调用那一行以后到条目设置以前"""
    m = re.search(r'^【调用】.*\n', e, re.M)
    s = m.end() if m else len(title(e)) + 1
    n = re.search(r'^> 条目设置', e[s:], re.M)
    return s, s + (n.start() if n else len(e) - s)


def merge_cast(old, new, log, ctx=''):
    """照栏把 new 里的字换进 old，回新的 old"""
    out = old
    for lab in LINE + ['性格底色']:
        mo, mn = line_of(out, lab), line_of(new, lab)
        if not mo:
            continue
        if not mn:
            log.append(('缺', lab, '', '', ['交稿里没有这一栏']))
            continue
        a, b = mo.group(0).rstrip(), mn.group(0).rstrip()
        if a == b:
            continue
        bad = check(a, b, lab, loose=1.75 if lab == '性格底色' else 1.2, ctx=ctx)
        if lab == '性格底色' and not (b.startswith('**性格底色：') and b.endswith('**')):
            bad.append('加粗掉了')
        log.append(('✗' if bad else '✓', lab, a, b, bad))
        if not bad:
            out = out[:mo.start()] + b + out[mo.start() + len(mo.group(0).rstrip()):]
    vo, vn = voice_of(out), voice_of(new)
    if vo and vn:
        ol = vo.group(1).rstrip(NL).split(NL)
        nd = {}
        for l in vn.group(1).rstrip(NL).split(NL):
            m = re.match(r'- ([^：]{1,8})：', l)
            if m:
                nd[m.group(1)] = l.rstrip()
        res = []
        for l in ol:
            m = re.match(r'- ([^：]{1,8})：', l)
            k = m.group(1) if m else None
            if k in VOICE and k in nd and nd[k] != l.rstrip():
                bad = check(l, nd[k], k, loose=1.3 if k == '台词样例' else 1.75, ctx=ctx)
                log.append(('✗' if bad else '✓', '声口·' + k, l, nd[k], bad))
                res.append(l if bad else nd[k])
            else:
                if k in VOICE and k not in nd:
                    log.append(('缺', '声口·' + k, '', '', ['交稿里没有这一行']))
                res.append(l)
        out = out[:vo.start(1)] + NL.join(res) + NL + out[vo.end(1):]
    elif vo:
        log.append(('缺', '声口', '', '', ['交稿里没有声口块']))
    lo, ln = living_of(out), living_of(new)
    if lo and ln:
        a, b = out[lo[0]:lo[1]], new[ln[0]:ln[1]]
        tail = a[len(a.rstrip()):]
        b = b.strip(NL).rstrip() + tail
        if a.strip() != b.strip():
            bad = check(a, b, '活人层', ctx=ctx)
            if len([l for l in a.strip().split(NL) if l.strip()]) != len([l for l in b.strip().split(NL) if l.strip()]):
                bad.append('行数变了')
            if re.search(r'^(?:固定锚定|底座|能力|体态数据)[：｜]', b, re.M):
                bad.append('混进了别的栏')
            log.append(('✗' if bad else '✓', '手写活人层', a.strip(), b.strip(), bad))
            if not bad:
                out = out[:lo[0]] + b + out[lo[1]:]
    elif lo:
        log.append(('缺', '手写活人层', '', '', ['交稿里没有这一节']))
    return out


def merge_bg(old, new, log, ctx=''):
    """背景条只换“最深恐惧”“关系推进”两条，正文几段不动"""
    out = old
    for lab in ('最深恐惧', '关系推进'):
        mo = re.search(r'^- ' + lab + r'：.*$', out, re.M)
        mn = re.search(r'^- ' + lab + r'：.*$', new, re.M)
        if not mo:
            continue
        if not mn:
            log.append(('缺', '背景·' + lab, '', '', ['交稿里没有这一行']))
            continue
        a, b = mo.group(0).rstrip(), mn.group(0).rstrip()
        if a == b:
            continue
        bad = check(a, b, lab, ctx=ctx)
        log.append(('✗' if bad else '✓', '背景·' + lab, a, b, bad))
        if not bad:
            out = out[:mo.start()] + b + out[mo.start() + len(a):]
    return out


def protected(t):
    keep = ('## ', '### ', '固定锚定', '体态数据', '底座', '> 条目设置', '【调用】', '能力：', '兼修：', '技艺走势', '位阶走势', '类别：', '专属羁绊', '底线：', '- 加', '- 减', '- 坎', '- 破裂', '- 不写')
    return [l for l in t.split(NL) if l.startswith(keep)]


def cmd_recv(names, apply):
    os.makedirs(RECV, exist_ok=True)
    done = json.load(open(DONE, encoding='utf-8')) if os.path.exists(DONE) else {}
    rows = read_list()
    if not names:
        names = [r[0] for r in rows if os.path.exists(os.path.join(OUT, r[0] + '.md')) and r[0] not in done]
    by = {r[0]: r for r in rows}
    tot = [0, 0, 0]
    for name in names:
        _, src, who = by[name]
        f = os.path.join(OUT, name + '.md')
        if not os.path.exists(f):
            print(name, '没有交稿'); continue
        new = open(f, encoding='utf-8').read().replace('\r\n', NL)
        new = re.sub(r'^````.*\n', '', new, flags=re.M)
        note = ''
        m = re.search(r'^## 备注[^\n]*\n', new, re.M)
        if m:
            note, new = new[m.end():].strip(), new[:m.start()]
        ne = {title(e).strip(): e for _, _, e in split_entries(new)}
        p = os.path.join(ROOT, src)
        raw = open(p, encoding='utf-8', newline='').read()
        crlf = '\r\n' in raw
        t = raw.replace('\r\n', NL)
        before = protected(t)
        titles = ['## 旅途同行：' + w for w in who.split('｜')]
        md = ['# %s（%s）' % (name, src), '']
        nok = nbad = nmiss = 0
        # 从后往前换，位置才不乱
        for (cs, ce, ctext), bg in sorted(pairs(t, titles), key=lambda x: -x[0][0]):
            ti = title(ctext)
            seg = []
            ctx = ctext + (bg[2] if bg else '')
            if bg:
                bt = title(bg[2]).strip()
                log = []
                if bt in ne:
                    nb = merge_bg(bg[2], ne[bt], log, ctx)
                    t = t[:bg[0]] + nb + t[bg[1]:]
                else:
                    log.append(('缺', '背景', '', '', ['交稿里没有这一条']))
                seg.append((bt, log))
            log = []
            if ti.strip() in ne:
                nc = merge_cast(ctext, ne[ti.strip()], log, ctx)
                t = t[:cs] + nc + t[ce:]
            else:
                log.append(('缺', '整条', '', '', ['交稿里没有这一条']))
            seg.append((ti, log))
            for tt, log in reversed(seg):
                md.append(tt)
                md.append('')
                for mark, lab, a, b, bad in log:
                    nok += mark == '✓'; nbad += mark == '✗'; nmiss += mark == '缺'
                    md.append('%s %s%s' % (mark, lab, ('　' + '；'.join(bad)) if bad else ''))
                    if a or b:
                        md.append('- 原：' + a.replace(NL, NL + '  '))
                        md.append('- 洗：' + b.replace(NL, NL + '  '))
                    md.append('')
        if protected(t) != before:
            print(name, '✗ 受保护的行变了，不写'); continue
        if note:
            md += ['## 模型的备注', '', note, '']
        print('%s　换 %d 栏，没过 %d 栏，缺 %d' % (name, nok, nbad, nmiss))
        tot[0] += nok; tot[1] += nbad; tot[2] += nmiss
        open(os.path.join(RECV, name + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(md))
        if apply:
            open(p, 'w', encoding='utf-8', newline='').write(t.replace(NL, '\r\n') if crlf else t)
            done[name] = {'换': nok, '没过': nbad, '缺': nmiss}
            json.dump(done, open(DONE, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)
    print('合计 换 %d 栏，没过 %d 栏，缺 %d%s' % (tot[0], tot[1], tot[2], '（已写）' if apply else '（没写，加 --apply）'))


def cmd_stat():
    done = json.load(open(DONE, encoding='utf-8')) if os.path.exists(DONE) else {}
    rows = read_list()
    page = {}
    for name, src, who in rows:
        k = '_'.join(name.split('_')[:2])
        d = page.setdefault(k, [0, 0, 0, 0])
        n = len(who.split('｜'))
        d[0] += n
        d[1] += n if os.path.exists(os.path.join(OUT, name + '.md')) else 0
        d[2] += n if name in done else 0
        d[3] += done.get(name, {}).get('没过', 0)
    for k, d in page.items():
        print('%s　旅伴 %d，交稿 %d，换进 %d，没过的栏 %d' % (k, *d))
    print('合计 旅伴 %d，交稿 %d，换进 %d' % tuple(sum(d[i] for d in page.values()) for i in range(3)))


if __name__ == '__main__':
    os.chdir(ROOT)
    a = sys.argv[1:]
    if not a:
        print('用法见文件头')
    elif a[0] == 'cut':
        cmd_cut()
    elif a[0] == 'pack':
        cmd_pack(a[1])
    elif a[0] == 'recv':
        cmd_recv([x for x in a[1:] if not x.startswith('--')], '--apply' in a)
    elif a[0] == 'stat':
        cmd_stat()
