#!/usr/bin/env python3
# 大图书馆第五批洗稿（12-01，用户：“派给gemini给门面页都洗一遍鱼八股和ai腔……图书馆的书籍……现在角色的声口更新了，其他书籍也改一遍吧”）。
# 龙之廊十六本 11-30 刚写、审过，不在这一批。
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash5.py cut            一本一个书包：说明、作者现在的档案和台词、原书
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash5.py run [-j 6]     交 agy（Gemini 4 Carbon），成稿 成稿/<书>.md，改动单 成稿/<书>_改动单.md，有了的跳过
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash5.py recv [--list]  机器核（头几行、标题、图、注、剧透、数、篇幅、卡面、鱼味前后），写 收稿.tsv
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash5.py apply          核过的拷进书稿（原稿存 _原稿/）
import collections
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
NL = chr(10)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
SRC = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿')
PACK = os.path.join(HERE, '书包')
OUT = os.path.join(HERE, '成稿')
ORIG = os.path.join(HERE, '_原稿')
LOG = os.path.join(HERE, '_日志')
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def han(s):
    return len(re.findall(r'[一-鿿]', s))


def books():
    return sorted(f[:-3] for f in os.listdir(SRC) if f.endswith('.md') and not f.startswith('龙之廊_'))


# ---- 作者现在的档案 ----
VOICE_KEYS = re.compile(r'声口|句式|注意什么|称谓|情绪|台词样例|性格底色|口癖|初见|说话')
_VE = None


def voice_entries():
    global _VE
    if _VE is None:
        _VE = []
        for e in json.load(open(CARD, encoding='utf-8'))['prompt']['lorebook']:
            t = e.get('content') or ''
            if '台词样例' in t or '声口' in t:
                _VE.append((t.split(NL)[0], t))
    return _VE


def name_tokens(author):
    toks = []
    for seg in re.split(r'[，。、（）()；;：:“”《》\s]+', author):
        seg = seg.strip()
        if not seg:
            continue
        for m in re.finditer(r'[一-鿿]{1,6}(?:·[一-鿿]{1,6})?', seg):
            w = m.group(0)
            if len(w.replace('·', '')) >= 2:
                toks.append(w)
    return toks


STOP = set('迷宫纪 纷争纪 山铜纪 月银纪 研究院 协会 公会 圣堂 书记 编者 合编 口述 记录 写的 不署名 署名 初版 首任 院长 帝国 王国 学院'.split())


def author_voice(author):
    out, seen = [], set()
    for tok in name_tokens(author):
        if tok in STOP or len(tok) < 2:
            continue
        cands = [tok]
        if '·' in tok:
            cands.append(tok.split('·')[0])
        for c in cands:
            if len(c) < 2 or c in STOP:
                continue
            hits = [(ti, t) for ti, t in voice_entries() if c in ti]
            for ti, t in hits[:3]:
                if ti in seen:
                    continue
                seen.add(ti)
                lines = [l for l in t.split(NL) if VOICE_KEYS.search(l[:14]) and '只给 AI' not in l[:12]]
                if lines:
                    out.append('### ' + ti.lstrip('# ').strip() + NL + NL.join(lines)[:1800])
            if hits:
                break
        if len(out) >= 3:
            break
    return NL + NL.join(out) if out else ''


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    brief = read(os.path.join(HERE, '派活说明.md'))
    nv = 0
    for b in books():
        t = read(os.path.join(SRC, b + '.md'))
        m = re.search(r'(?m)^> 作者｜(.*)$', t)
        voice = author_voice(m.group(1)) if m else ''
        nv += bool(voice)
        L = [brief, '', '=================== 作者现在的档案（卡里的声口和台词样例） ===================',
             voice or '（卡里没有这位作者的声口条，照书头的身份写）', '',
             '=================== 原书（照这一本洗，全书写出来） ===================', '', t, '',
             '=================== 写到这两个路径 ===================',
             '洗好的全书：' + os.path.join(OUT, b + '.md').replace(os.sep, '/'),
             '改动单：' + os.path.join(OUT, b + '_改动单.md').replace(os.sep, '/')]
        open(os.path.join(PACK, b + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
    print('书包', len(books()), '本，带作者档案的', nv)


def done(b):
    p = os.path.join(OUT, b + '.md')
    return os.path.exists(p) and os.path.getsize(p) > 1500 and os.path.exists(os.path.join(OUT, b + '_改动单.md'))


def one(b):
    if done(b):
        return b, '已有'
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(LOG, exist_ok=True)
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    msg = ('读 %s 这一个文件，照里头的派活说明把这本书洗一遍，写到书包末尾给的两个路径。不许运行任何终端命令，只读这一个文件，只写这两个文件。写完只回一句“写好了”。'
           % os.path.join(PACK, b + '.md').replace(os.sep, '/'))
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    open(os.path.join(LOG, b + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    return b, '写了' if done(b) else '没写成'


def cmd_run(a):
    j = int(a[a.index('-j') + 1]) if '-j' in a else 6
    todo = [b for b in books() if not done(b)]
    print('要写', len(todo), '本', flush=True)
    n = 0
    with cf.ThreadPoolExecutor(j) as ex:
        for b, r in ex.map(one, todo):
            n += 1
            print('%d/%d %s %s' % (n, len(todo), b, r), flush=True)


# ---- 收稿 ----
BAD_P = ('——', '—', '；', '...', ';', '…', '！')
BAD_W = ['一丝', '一抹', '威压', '修为', '登记', '晋升', '时辰', '掌柜', '朝廷', '客栈', '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '磕头', '咱们', '好家伙']
FISH = [r'不是[^。，“”\n]{1,16}[，,]?而是', r'看似[^。]{1,20}实则', r'本质上|某种程度上|值得一提|总的来说|说到底|由此可见|不难看出',
        r'这就够了|那就够了', r'我?记下了|这条我认|我一直都在', r'喉结|眨了眨眼|嘴角|瞳孔一缩|心头一[震凛]|深吸一口气', r'沉声道|淡淡地说|冷冷[道地]|缓缓开口',
        r'一笔账|算清|记在账上|交账|对账|这笔账']


def fish_n(t):
    return sum(len(re.findall(p, t)) for p in FISH)


def body_of(t):
    return t.split('## 设计备注')[0]


def nums(t):
    return collections.Counter(re.findall(r'\d{2,}|[〇一二三四五六七八九十百千万两]{3,}', t))


def check(b):
    o = read(os.path.join(SRC, b + '.md')) if not os.path.exists(os.path.join(ORIG, b + '.md')) else read(os.path.join(ORIG, b + '.md'))
    p = os.path.join(OUT, b + '.md')
    if not os.path.exists(p):
        return None
    n = read(p).strip() + NL
    bad = []
    head = lambda t: [l for l in t.split(NL)[:12] if l.startswith('# ') or l.startswith('> ')]
    if head(o) != head(n):
        bad.append('头几行')
    hs = lambda t: [l.strip() for l in t.split(NL) if re.match(r'#{2,3} ', l)]
    if hs(o) != hs(n):
        bad.append('标题')
    fig = lambda t: re.findall(r'〔图[^〕]*〕', t)
    if fig(o) != fig(n):
        bad.append('图')
    ref = lambda t: collections.Counter(re.findall(r'〔注[^〕]*〕', body_of(t).split('## 注')[0]))
    if ref(o) != ref(n):
        bad.append('引注')
    mk = lambda t: collections.Counter(re.findall(r'〔[^〕注图]{1,12}〕', t))
    if mk(o) != mk(n):
        bad.append('记号')
    if o.count('〔剧透〕') != n.count('〔剧透〕'):
        bad.append('剧透')
    if '## 设计备注' in o and ('## 设计备注' not in n or o.split('## 设计备注', 1)[1].strip() != n.split('## 设计备注', 1)[1].strip()):
        bad.append('设计备注')
    lost = [k for k, v in (nums(body_of(o)) - nums(body_of(n))).items()]
    if lost:
        bad.append('少了数 ' + ' '.join(lost[:6]))
    ho, hn = han(body_of(o)), han(body_of(n))
    r = hn / max(ho, 1)
    if not 0.8 <= r <= 1.22:
        bad.append('篇幅 %.2f' % r)
    q = re.sub(r'“[^”\n]*”', '', body_of(n))
    bad += ['标点' + x for x in BAD_P if x in q]
    bad += ['词' + w for w in BAD_W if w in body_of(n) and w not in body_of(o)]
    return dict(b=b, bad=bad, r=r, fo=fish_n(body_of(o)), fn=fish_n(body_of(n)))


def cmd_recv(a):
    rows = []
    for b in books():
        c = check(b)
        if c is None:
            continue
        rows.append(c)
        if '--list' in a or c['bad']:
            print(('✗ ' if c['bad'] else '✓ ') + '%s｜%.2f｜鱼 %d→%d｜%s' % (b, c['r'], c['fo'], c['fn'], '；'.join(c['bad']) or '过'))
    ok = sum(1 for c in rows if not c['bad'])
    print('交了 %d 本，过 %d，没过 %d；鱼味合计 %d → %d' % (len(rows), ok, len(rows) - ok, sum(c['fo'] for c in rows), sum(c['fn'] for c in rows)))
    with open(os.path.join(HERE, '收稿.tsv'), 'w', encoding='utf-8') as f:
        for c in rows:
            f.write('%s\t%.2f\t%d\t%d\t%s\n' % (c['b'], c['r'], c['fo'], c['fn'], '；'.join(c['bad'])))


def cmd_apply(a):
    os.makedirs(ORIG, exist_ok=True)
    n = 0
    for b in books():
        c = check(b)
        if not c or c['bad']:
            continue
        if not os.path.exists(os.path.join(ORIG, b + '.md')):
            shutil.copy(os.path.join(SRC, b + '.md'), os.path.join(ORIG, b + '.md'))
        shutil.copy(os.path.join(OUT, b + '.md'), os.path.join(SRC, b + '.md'))
        n += 1
    print('换进书稿', n, '本')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'apply': cmd_apply}[cmd](sys.argv[2:])
