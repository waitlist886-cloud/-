#!/usr/bin/env python3
# 七十二域第二版：交给 Gemini 写的那几栏（象、圣印、座印、许与收、坛日、祷词、讨词），切活、派活、收稿、拼条目。11-29。
# 用户 11-29：“关于神域，我觉得现在的方向不错，但是我觉得祷词之类的可以更加的有那种神性的感觉一些。我觉得可以根据这个方向，但是交给gemini去写，然后你来验收”
# 机械的几样（坛号、枝、同旬、两条律、称呼）脚本自己从卡里现成的字拼，Gemini 不碰。
#   python -I -X utf8 底稿/神域/第二版/dom2.py mech               印七十二域机械拼的几栏，拼不出来的列出来
#   python -I -X utf8 底稿/神域/第二版/dom2.py cut [域…]          切活：包/<坛号>_<域>.md（说明加这一域的材料）
#   python -I -X utf8 底稿/神域/第二版/dom2.py run [域…] [-j 4]   交 Gemini（agy，模型看 GEMINI_MODEL，默认 gemini-4-carbon-high），成稿 交稿/<坛号>_<域>.md，已有的跳过
#   python -I -X utf8 底稿/神域/第二版/dom2.py recv [域…]         机器核，一域一行，带△的是要人看的
#   python -I -X utf8 底稿/神域/第二版/dom2.py show <域>          把一域的成稿和它引的出处并排印出来，给人验收用
#   python -I -X utf8 底稿/神域/第二版/dom2.py entry <域>         照成稿拼出这一域的新条目（预览）
#   python -I -X utf8 底稿/神域/第二版/dom2.py preview [柱…]      一柱拼好的新条目写成 预览_<柱>.md
#   python -I -X utf8 底稿/神域/第二版/dom2.py fix                照 收稿改动.py 改成稿（FIX 里一条一处：域、改前、改后、缘故，改前在那一份里要正好一处；改过的跳过）
#   python -I -X utf8 底稿/神域/第二版/dom2.py apply [--apply]    验收过的成稿拼成新条目，写回 底稿/神域/交稿/ 各份的「## 域｜」，再跑 build_shenyu.py --apply 就进了 通用条目/
import concurrent.futures as cf
import glob
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '神域', 'tools'))
import tanlun as TL  # noqa: E402

NL = '\n'
PACK, OUT, LOG = os.path.join(HERE, '包'), os.path.join(HERE, '交稿'), os.path.join(HERE, '_日志')
BRIEF = os.path.join(HERE, '派活说明_Gemini_七十二域.md')
STRIFE = sorted(glob.glob(os.path.join(ROOT, '纷争纪', '补卷', '补卷_6[0-7]_神谱_*.md')))
MOON = sorted(glob.glob(os.path.join(ROOT, '月银纪补卷', '神谱_0[1-8]_*.md')))
CARD = os.path.join(ROOT, '通用条目', '神域_七十二域.md')
HALLS = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿', '星冠圣堂厅_七十二殿.md')
NAMES = os.path.join(ROOT, '底稿', '神名', '神名表.tsv')
# 卡里咏唱那一条「各系一个腔」的原话，给这一柱的祷词定腔
TONE = {'静光': '烛、针、线、床、不熄之夜。低，一句一口气。', '返青': '仓、种、麦、炉、岁轮。慢，转一个弯再落。',
        '翻页': '页、墨、七曜、真名、公理、序数。准，像念定理，末句才烧起来。', '不退': '刃、鞘、秤、旗。短，重，不解释。',
        '负山': '山、根、整岩、门闩。稳，一句很长。', '离弦': '弦、风、箭、退路。快，一句比一句短。',
        '立边': '硬币、边、钩、猫铃。带一点笑，末句悬着。'}
# 祷词的九副骨架、讨词的四种走法，照坛号轮着派，免得七十二段长成一个样
SHAPES = [
    ('连祷', '称呼以后三行都从“你”起头，一行说祂的一样权能，一行比一行大。第四行才轮到人。再是圣言。'),
    ('对句', '四行，每行两半。前半是世上的一样事，后半是祂在这件事上定下的话。人的那一句夹在第三行的后半。再是圣言。'),
    ('问答', '领的人问一句，众人答一句，问两回或者三回。问的是谁立了这道界、谁定了这个期，答的只有几个字。末了领的人落圣言。不写“领”“众”这样的标签，一问一答各占一行。'),
    ('三叠', '同一个短句回来三遍，每一遍后头跟的东西大一层，第三遍落到这一域最大的那一样东西上。前头一两行铺垫，三叠本身就是圣言。'),
    ('宣律', '祭司替祂把律念出来。三行都是“凡……的，……”，每一行是这一域里一样逃不掉的事。人只说一句“我作见证”这样的话。再是圣言。'),
    ('献物', '一样一样把东西摆上坛，一行一样，三样，从小到大，第三样是念的人自己。摆完才颂祂一句。再是圣言。'),
    ('数序', '照这一域里现成的数往上数，每数一下，世上的一样东西退一步或者亮一层。数只许用材料里有的。数完就是圣言。'),
    ('否定', '先说三样祂不是、祂不做、祂不在的，再用一行翻过来说祂是什么，叫人停一下的那一句就放在翻的地方。再是圣言。'),
    ('时刻', '三个时刻各一行：这一域还没有主的时候，此刻，最后的那一天。三行里是同一样实物，实物不变，变的是天地。再是圣言。'),
]
ASKS = [
    ('报数', '角、血、名、年，一样一样点给祂，点一样说一句它值什么。'),
    ('立约', '像念一份约，一条一句：我给什么，你给什么，违了怎样。字是冷的。'),
    ('认账', '先用一行说清自己欠着什么、为什么走到这一步，再讨。不求饶。'),
    ('替人讨', '替身后的人讨，价钱出在念的人自己身上，或者出在身后那些人身上，说清是哪一头。'),
]
KEYS = ['域', '象', '圣印', '座印', '许', '收', '许收出处', '坛日昼', '坛日夜', '祷词', '讨词', '拿不准']
BADP = ['——', '—', '；', '…', '！', '...', '!', ';']
WENYAN = ['吾', '汝', '矣', '焉', '兮', '尔等', '之乎', '也哉']
REAL = ['阿们', '阿门', '哈利路亚', '上帝', '天主', '耶和华', '耶稣', '基督', '弥赛亚', '圣母', '撒旦', '路西法', '所罗门', '佛', '菩萨', '道祖', '梵',
        '诗篇', '弥撒', '安魂曲']
MOONW = ['新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '月色', '明月', '圆月']
SRC = ('权柄一', '权柄二', '国律倒推', '别的栏')


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def sections(path, pat):
    """{标题里｜后头那一截: 这一条的全文（到条目设置那一行为止）}"""
    out = {}
    t = read(path)
    for m in re.finditer(r'^(#{2,3}) ' + pat + r'(.+?)[ \t]*\n([\s\S]*?)(?=^#{2,3} |\Z)', t, re.M):
        body = m.group(3)
        k = body.find('\n> 条目设置')
        out[m.group(2).strip()] = (body[:k] if k >= 0 else body).strip()
    return out


_C = {}


def data():
    if _C:
        return _C
    gods = {}
    for ln in read(NAMES).split(NL)[1:]:
        c = ln.split('\t')
        if len(c) >= 7 and c[2]:
            gods[c[2]] = {'柱': c[0], '类': c[1], '神': c[2], '倒影的': c[3], '神号': c[5], '尊号': c[6]}
    strife, moon = {}, {}
    for p in STRIFE:
        strife.update(sections(p, r'纷争纪·神谱｜'))
    for p in MOON:
        moon.update(sections(p, r'月银纪·神谱｜'))
    card = sections(CARD, r'奥尔德兰·神域｜')
    halls = sections(HALLS, r'')
    doms = []
    pillar = ''
    cur = None
    for ln in read(TL.TABLE).split(NL):
        m = re.match(r'## (\S+?)十二?域（', ln)
        if m:
            pillar = m.group(1)
        m = re.match(r'\*\*(\S+?)之域\*\*', ln)
        if m:
            cur = {'域': m.group(1), '柱': pillar}
            doms.append(cur)
        elif cur is not None and ln.startswith('- 正位｜'):
            cur['正全名'] = ln[len('- 正位｜'):].split('。', 1)[0]
        elif cur is not None and ln.startswith('- 逆位｜'):
            cur['逆全名'] = ln[len('- 逆位｜'):].split('。', 1)[0]
    slots = {s[4]: s for s in TL.slots()}

    def god_of(full):
        hit = [g for g in gods if full.endswith(g)]
        assert len(hit) >= 1, full
        return max(hit, key=len)

    def pick(dic, full, name):
        if full in dic:
            return dic[full]
        hit = [k for k in dic if k.endswith(name)]
        return dic[hit[0]] if len(hit) == 1 else ''

    for d in doms:
        no, m, x, half, _ = slots[d['域']]
        d['坛号'] = no
        d['日子'] = '%s月%s的%s' % (m, x, half)
        d['同旬'] = TL.mate(no)
        _, kind, pos = TL.where(d['域'])
        d['枝'], d['座次'] = kind, pos
        d['正'] = god_of(d['正全名'])
        d['逆'] = god_of(d['逆全名'])
        d['正尊号'], d['逆尊号'] = gods[d['正']]['尊号'], gods[d['逆']]['尊号']
        d['正条'] = pick(strife, d['正全名'], d['正'])
        d['逆条'] = pick(strife, d['逆全名'], d['逆'])
        d['正条月'] = pick(moon, d['正全名'], d['正'])
        d['域条'] = card.get(d['域'] + '之域', '')
        d['殿'] = pick(halls, d['正全名'], d['正'])
        m1 = re.search(r'^- 神国：([^。\n]+)。[^\n]*?(国律是[^。\n]+)。', d['正条'], re.M)
        d['神国'], d['正律'] = (m1.group(1), m1.group(2)) if m1 else ('', '')
        m2 = re.search(r'^- 国律：([^\n]+)', d['逆条'], re.M)
        d['逆律'] = ''
        if m2:
            ss = [s for s in m2.group(1).split('。') if s]
            # 三种写法：「某地方圆几里照祂的规矩走，在这片地上……。」「某地方圆几里照祂的规矩走。在这里……。」「某地方圆几里，……。」
            # 律在头一句里的只取头一句，头一句只报了地方的连第二句一起取
            key = '照祂的规矩走'
            rest = ss[0].split(key, 1)[1] if key in ss[0] else None
            one = rest is None or rest.startswith('，在这')
            d['逆律'] = (ss[0] if one else '。'.join(ss[:2])) + '。'
        d['称呼正'] = '%s的主人，%s' % (d['神国'], d['正尊号']) if d['神国'] else d['正尊号']
    _C.update({'doms': doms, 'by': {d['域']: d for d in doms}})
    return _C


def pick_doms(args):
    D = data()
    names = [a[:-2] if a.endswith('之域') else a for a in args if not a.startswith('-')]
    if not names:
        return sorted(D['doms'], key=lambda d: d['坛号'])
    out = []
    for n in names:
        if n in D['by']:
            out.append(D['by'][n])
        else:      # 柱名：这一柱的都来
            hit = [d for d in D['doms'] if d['柱'] == n]
            assert hit, '没有这一域或这一柱：' + n
            out += hit
    return out


def fname(d):
    return '%02d_%s.md' % (d['坛号'], d['域'])


def line_head(d):
    """「这一域」那一栏后半、「两条律」，脚本拼的"""
    p = d['柱']
    shape = {x[0]: x for x in TL.PILLARS}[p]
    HOME = {'离弦': '九根弦由它来拨', '负山': '九重都压在它背上', '翻页': '是书的头一页', '返青': '九辐都接在它这只轮毂上',
            '立边': '九枚悬着的币绕着它这一枚立着', '静光': '九支白烛由它拢着', '不退': '九面旗围着它这一把没出鞘的刃'}
    if d['枝'] == '本域':
        where = '%s一柱的本域，%s' % (p, HOME[p])
    elif d['枝'] == '大域':
        where = '%s一柱的大域，书里的%s' % (p, d['座次'])
    else:
        where = '%s一柱%s的%s' % (p, d['枝'], d['座次'])
    pos = '坛轮第%s坛，%s，同旬的是%s之域' % (TL.cn(d['坛号']), d['日子'], d['同旬'])
    law = '正位的神国%s，%s。逆位的高座，%s' % (d['神国'], d['正律'], d['逆律']) if d['神国'] and d['逆律'] else ''
    return where, pos, law


def cmd_mech(args):
    bad = 0
    for d in pick_doms(args):
        where, pos, law = line_head(d)
        miss = [k for k in ('正条', '逆条', '域条', '神国', '正律', '逆律', '正尊号', '逆尊号') if not d[k]]
        if miss:
            bad += 1
        print('%02d %s｜%s｜%s｜%s%s' % (d['坛号'], d['域'], where, d['称呼正'], law[:60], ('　✗缺 ' + '、'.join(miss)) if miss else ''))
    print('拼不全的', bad, '域')


def pack_text(d):
    where, pos, law = line_head(d)
    parts = [read(BRIEF), '', '=================== 材料：%s之域 ===================' % d['域'], '',
             '【这一域在柱里和轮上的位置】（脚本拼好的，不用你写，给你定意象用）',
             where + '。' + pos + '。',
             '【这一柱祷词的腔】' + d['柱'] + '一系：' + TONE[d['柱']],
             '【祷词头一行的称呼，一个字不许改】' + d['称呼正'] + '啊。',
             '【讨词头一行里必须原样带上的尊号】' + d['逆尊号'],
             '【术名的写法】祷词末一行写【%s·象】，象就是你在「象」那一栏定的那两到五个字。' % d['域'],
             '【这一域祷词的骨架】%s。%s' % SHAPES[d['坛号'] % len(SHAPES)],
             '【这一域讨词的走法】%s。%s' % ASKS[d['坛号'] % len(ASKS)],
             used_text(d),
             '', '【现行的域条目】', d['域条'], '',
             '【正位那一位在纷争纪的条目】' + d['正全名'], d['正条'], '']
    if d['正条月']:
        parts += ['【正位那一位在月银纪的条目】（那一纪还没有魔神）', d['正条月'], '']
    parts += ['【逆位那一尊在纷争纪的条目】' + d['逆全名'], d['逆条'], '']
    if d['殿']:
        parts += ['【迷宫纪星冠圣城万神阶上祂那一座殿今天的样子】（世界里一本书的话）', d['殿'], '']
    return NL.join(parts)


def used_text(d):
    """别的域已经交了的象、坛日、讨词术名，给后写的域避开"""
    rows = []
    for o in data()['doms']:
        p = os.path.join(OUT, fname(o))
        if o is d or not os.path.exists(p):
            continue
        g = parse(read(p))
        if all(k in g for k in ('象', '坛日昼', '坛日夜', '讨词')) and g['讨词']:
            rows.append('%s之域｜象 %s｜白天 %s｜夜里 %s｜讨词术名 %s' % (o['域'], g['象'], g['坛日昼'], g['坛日夜'], g['讨词'][-1]))
    if not rows:
        return '【别的域已经用了的】还没有。'
    return '【别的域已经用了的，象、白天的规矩、夜里的忌、讨词的术名都别跟它们撞，意思相近也算撞】' + NL + NL.join(rows)


def cmd_cut(args):
    os.makedirs(PACK, exist_ok=True)
    n = 0
    for d in pick_doms(args):
        t = pack_text(d)
        open(os.path.join(PACK, fname(d)), 'w', encoding='utf-8', newline=NL).write(t)
        n += 1
    print('切了', n, '份，最后一份', len(t), '字')


def run_one(d, model):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(LOG, exist_ok=True)
    out = os.path.join(OUT, fname(d))
    if os.path.exists(out) and os.path.getsize(out) > 200:
        return d['域'], '已有'
    rel = lambda x: os.path.relpath(x, ROOT).replace(os.sep, '/')
    msg = ('读 %s 这一个文件，说明和材料都在里面。照说明写这一域的成稿，写到 %s。'
           '不许运行任何终端命令，只读这一个文件，只写这一个文件，成稿里除了说明「交什么」要的那几栏一个字都不要多写。') % (rel(os.path.join(PACK, fname(d))), rel(out))
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '20m', '-p', msg], cwd=ROOT, shell=True, capture_output=True)
    open(os.path.join(LOG, fname(d) + '.log'), 'wb').write(r.stdout + b'\n----\n' + r.stderr)
    return d['域'], ('写了' if os.path.exists(out) and os.path.getsize(out) > 200 else '没写出来')


def cmd_run(args):
    j = 4
    if '-j' in args:
        j = int(args[args.index('-j') + 1])
        args = [a for k, a in enumerate(args) if a != '-j' and (k == 0 or args[k - 1] != '-j')]
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    ds = pick_doms(args)
    cmd_cut([d['域'] for d in ds])
    with cf.ThreadPoolExecutor(j) as ex:
        for name, st in ex.map(lambda d: run_one(d, model), ds):
            print(name, st, flush=True)


def parse(text):
    """成稿 → {栏: 字}，祷词、讨词是行的列表"""
    t = text.replace('\r\n', NL).strip()
    t = re.sub(r'^```[a-z]*\n|\n```$', '', t)
    got, cur = {}, None
    for ln in t.split(NL):
        m = re.match(r'^(域|象|圣印|座印|许|收|许收出处|坛日昼|坛日夜|祷词|讨词|拿不准)[：:][ \t]*(.*)$', ln.strip())
        if m:
            cur = m.group(1)
            got[cur] = [m.group(2).strip()] if m.group(2).strip() else []
        elif cur and ln.strip():
            got[cur].append(ln.strip())
    for k in list(got):
        if k not in ('祷词', '讨词', '拿不准'):
            got[k] = ' '.join(got[k])
    return got


def han(s):
    return len(re.findall(r'[一-鿿]', s))


def ban_words():
    try:
        sys.path.insert(0, os.path.join(ROOT, '底稿', '洗稿_注入层'))
        import entries as E
        return list(E.ban_words())
    except Exception:
        return []


def check(d, g):
    """返回 (硬伤, 要人看的)"""
    bad, warn = [], []
    for k in KEYS:
        if k not in g or (k != '拿不准' and not g[k]):
            bad.append('缺「%s」' % k)
    if bad:
        return bad, warn
    if g['域'].replace('之域', '') != d['域']:
        bad.append('域名不对')
    if not 2 <= han(g['象']) <= 5:
        bad.append('象 %d 个字' % han(g['象']))
    pack = pack_text(d)
    mat = pack[pack.index('=================== 材料'):]
    if g['象'] not in mat:
        warn.append('象「%s」材料里没有这个词' % g['象'])
    pr, tr = g['祷词'], g['讨词']
    if pr[0] != d['称呼正'] + '啊。':
        bad.append('祷词头一行不是给的称呼')
    if pr[-1] != '【%s·%s】' % (d['域'], g['象']):
        bad.append('祷词末行不是【%s·%s】：%s' % (d['域'], g['象'], pr[-1]))
    if not 6 <= len(pr) <= 8:
        bad.append('祷词 %d 行' % len(pr))
    if d['逆尊号'] not in tr[0]:
        bad.append('讨词头一行没带尊号')
    if not re.match(r'^【[一-鿿]{2,4}】$', tr[-1]):
        bad.append('讨词末行不是术名：' + tr[-1])
    if not 4 <= len(tr) <= 9:       # 讨词第二稿（tao2.py）放到六到八行
        bad.append('讨词 %d 行' % len(tr))
    for ln in tr[1:-1]:          # 讨词第三稿放开到一行三十来个字
        if han(ln) > 32:
            bad.append('讨词一行 %d 字：%s' % (han(ln), ln[:14]))
    for ln in pr[1:-1]:
        if han(ln) > 26:
            bad.append('一行 %d 字：%s' % (han(ln), ln[:14]))
    if han(''.join(pr[1:])) > 120:
        bad.append('祷词称呼以后 %d 字' % han(''.join(pr[1:])))
    if han(''.join(tr)) > 220:
        bad.append('讨词 %d 字' % han(''.join(tr)))
    soft = sum(''.join(pr + tr).count(w) for w in ('皆', '唯', '乃', '亦', '今将', '便'))
    if soft > 5:
        warn.append('皆、唯、乃、亦、便这类字 %d 处' % soft)
    for k, lim in (('圣印', 26), ('座印', 26), ('许', 38), ('收', 38), ('坛日昼', 34), ('坛日夜', 34)):
        if han(g[k]) > lim:
            warn.append('%s %d 字' % (k, han(g[k])))
        if g[k].count('。') > 2:
            warn.append('%s 不止两句' % k)
    if g['许收出处'] not in SRC:
        bad.append('许收出处写的是「%s」' % g['许收出处'])
    whole = NL.join([g[k] if isinstance(g[k], str) else NL.join(g[k]) for k in KEYS if k != '拿不准'])
    for p in BADP:
        if p in whole:
            bad.append('有 ' + p)
    for w in WENYAN + REAL + MOONW:
        if w in whole:
            bad.append('有「%s」' % w)
    for w in ban_words():
        if w and w in whole and w not in mat:
            warn.append('禁词表里的「%s」' % w)
    for k in ('圣印', '座印', '许', '收', '坛日昼', '坛日夜'):
        if '你' in g[k] or '我' in g[k]:
            warn.append('%s 里有你、我' % k)
    if '祂' in NL.join(pr) and '你' not in NL.join(pr):
        warn.append('祷词里对神没有用“你”')
    # 材料里没有的数
    for m in re.finditer(r'[一二三四五六七八九十百千万两]{1,5}(?:日|夜|年|里|声|位|座|步|遍|回|个|支|枚|道|重|页|弦)', whole):
        if m.group(0) not in mat and m.group(0)[:-1] not in ('一', '两', '三'):
            warn.append('材料里没有的数：' + m.group(0))
    # 像名字的词
    for m in re.finditer(r'[一-鿿]{2,6}(?:娜|缇|亚|斯|尔|兰|诺|莉|恩|姆|特|德|伦|克)(?![一-鿿]?之域)', whole):
        w = m.group(0)
        if w not in mat and not any(w.endswith(x) for x in ('诺', '尔')):
            warn.append('像名字、材料里没有：' + w)
    return bad, warn


def cmd_recv(args):
    ok = nbad = nmiss = 0
    for d in pick_doms(args):
        p = os.path.join(OUT, fname(d))
        if not os.path.exists(p):
            nmiss += 1
            continue
        g = parse(read(p))
        bad, warn = check(d, g)
        if bad:
            nbad += 1
            print('✗ %02d %s｜%s' % (d['坛号'], d['域'], '；'.join(bad)))
        else:
            ok += 1
            print('%s %02d %s｜象 %s｜出处 %s%s' % ('△' if warn else '○', d['坛号'], d['域'], g['象'], g['许收出处'], ('｜' + '；'.join(warn)) if warn else ''))
    print('过了 %d，有硬伤 %d，还没交 %d' % (ok, nbad, nmiss))


TRI_FIX = {     # 真撞的两处：三迹那一行换一句，名字不动（方向稿 5.6、第十节）
    '盲暗': ('代目，借旁人或者鸟兽的眼睛看一刻钟。', '代目，一个人把自己的眼、耳、舌借给另一个人一刻钟，借出去的那一刻钟他自己没有。'),
    '兽乳': ('安产，母兽和母亲难产的时候顺下来。', '安产，母兽难产的时候顺下来，一夜接得了一整圈的羔。'),
}


def entry_text(d, g):
    """照成稿拼这一域的新条目（栏目照样稿）"""
    where, pos, law = line_head(d)
    old = d['域条']
    if d['域'] in TRI_FIX:
        a, b = TRI_FIX[d['域']]
        assert old.count(a) == 1 or b in old, (d['域'], '三迹原句对不上')
        old = old.replace(a, b)
    get = lambda k: re.search(r'^- %s：([^\n]+)' % k, old, re.M).group(1)
    parts = [x for x in get('这一域').split('。') if x]
    first = re.sub(r'，(?:在%s一柱底下|%s一柱的本域).*$' % (d['柱'], d['柱']), '', parts[0])
    rest = ''.join(re.sub(r'^这是柱神的本域，', '', x) + '。' for x in parts[1:])      # 原来头一行第一句以后的话照留（长眠的亡魂归谁、盾和渊垒同源）
    share = re.search(r'占([两三一])份', get('这一域')).group(1)
    L = ['- 这一域：%s，%s，占%s份。%s。%s' % (first, where, share, pos, rest),
         '- 象：%s。正位的圣印上，%s逆位的座印上，%s术名写【%s·%s】。' % (g['象'], g['圣印'].rstrip('。') + '。', g['座印'].rstrip('。') + '。', d['域'], g['象']),
         '- 正位：' + get('正位'), '- 逆位：' + get('逆位'), '- 两条律：' + law,
         '- 许与收：%s%s' % (g['许'].rstrip('。') + '。', g['收'].rstrip('。') + '。'),
         '- 三迹：' + get('三迹'),
         '- 坛日：%s%s' % (('' if g['坛日昼'].startswith(('白天', '白日', '这五天')) else '白天') + g['坛日昼'].rstrip('。') + '。',
                         ('' if g['坛日夜'].startswith(('夜里', '入夜', '天黑', '夜间')) else '夜里') + g['坛日夜'].rstrip('。') + '。'),
         '- 祷词：' + '／'.join(g['祷词']), '- 讨词：' + '／'.join(g['讨词']),
         '- 相克：' + get('相克'), '- 归属：' + get('归属')]
    return NL.join(L)


STOP = set('的了在是和与也都就着把被从向往给让叫得地这那一不有没人上下里外前后头手中个只再又还才要会能可以之其此于以所而及或者皆便已未将乃亦')


def novel(text, mat):
    """这一栏里材料没有的两个字（两头都不是虚字的），给人盯新添的意象"""
    out = []
    s = re.sub(r'[^一-鿿]', ' ', text)
    for seg in s.split():
        for i in range(len(seg) - 1):
            w = seg[i:i + 2]
            if w in mat or w[0] in STOP or w[1] in STOP or w in out:
                continue
            out.append(w)
    return out


def cmd_show(args):
    for d in pick_doms(args):
        g = parse(read(os.path.join(OUT, fname(d))))
        bad, warn = check(d, g)
        print('=' * 20, '%02d %s之域（%s）' % (d['坛号'], d['域'], d['柱']), '｜硬伤', bad or '无', '｜要看', warn or '无')
        pk = pack_text(d)
        mat = pk[pk.index('=================== 材料'):]
        for k in KEYS:
            v = g.get(k, '')
            nv = novel(v if isinstance(v, str) else ' '.join(v[1:-1]), mat) if k in ('圣印', '座印', '许', '收', '坛日昼', '坛日夜') else []
            print('【%s】' % k, v if isinstance(v, str) else NL + NL.join('    ' + x for x in v), ('　〔材料里没有的字：' + ' '.join(nv) + '〕') if nv else '')
        src = g.get('许收出处', '')
        m = re.search(r'^- %s｜[^\n]+' % src, d['逆条'], re.M) if src.startswith('权柄') else re.search(r'^- 国律：[^\n]+', d['逆条'], re.M)
        print('  〔出处原文〕', m.group(0)[:260] if m else '没找到')
        print('  〔尊号〕正', d['正尊号'], '｜逆', d['逆尊号'])


def cmd_entry(args):
    for d in pick_doms(args):
        g = parse(read(os.path.join(OUT, fname(d))))
        t = entry_text(d, g)
        print('## 奥尔德兰·神域｜%s之域（%d 个汉字，现行 %d）' % (d['域'], han(t), han(d['域条'])))
        print(t)
        print()


def cmd_preview(args):
    """一柱十域（翻页十二域）拼好的新条目写成 预览_<柱>.md，给用户看"""
    for pillar in (args or [x[0] for x in TL.PILLARS]):
        ds = [d for d in data()['doms'] if d['柱'] == pillar]
        ds.sort(key=lambda d: (0 if d['枝'] == '本域' else 1 if d['枝'] == '大域' else 2, d['坛号']))
        L = ['# 七十二域第二版｜%s一柱（Gemini 4 Carbon 写，主会话验收过）' % pillar, '',
             '正位、逆位、三迹、相克、归属是卡里原来的字，两条律是脚本从各位神的条目里提的。象、圣印、座印、许与收、坛日、祷词、讨词是 Gemini 写的，主会话改过的地方记在 收稿改动.py。', '']
        n = 0
        for d in ds:
            op = os.path.join(OUT, fname(d))
            if not os.path.exists(op):
                continue
            tx = entry_text(d, parse(read(op)))
            L += ['## 奥尔德兰·神域｜%s之域（%d 个汉字，现行 %d）' % (d['域'], han(tx), han(d['域条'])), tx, '']
            n += 1
        open(os.path.join(HERE, '预览_%s.md' % pillar), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
        print('预览_%s.md %d 域' % (pillar, n))


FIXES = os.path.join(HERE, '收稿改动.py')
ORIG = '88e35ec4'      # 域条目第一版的样子从这个提交里取，重跑 apply 不会叠着添
SHARE = {'离弦': ['离弦'], '负山': ['负山'], '翻页': ['翻页甲', '翻页乙'], '返青': ['返青'], '立边': ['立边'], '静光': ['静光'], '不退': ['不退']}
TAB = chr(9)


def cmd_fix(args):
    """收稿改动.py 里 FIX = [(域, 改前, 改后, 缘故), …]，改前在那一份成稿里要正好一处；改过的跳过"""
    D = data()
    ns = {}
    exec(compile(read(FIXES), FIXES, 'exec'), ns)
    n = skip = 0
    for k, c in enumerate(ns['FIX']):
        d = D['by'][c[0]]
        p = os.path.join(OUT, fname(d))
        t = read(p)
        if c[2] in t:      # 改后已经在了就算改过（改前是改后的一截的，原来会回回再添一遍）
            skip += 1
            continue
        assert t.count(c[1]) == 1, ('第 %d 条，改前在 %s 里有 %d 处' % (k + 1, c[0], t.count(c[1])), c[1][:30])
        open(p, 'w', encoding='utf-8', newline=NL).write(t.replace(c[1], c[2]))
        n += 1
    print('改了 %d 处，已经改过的 %d 处' % (n, skip))


def blocks_of(text, head):
    """按「## 」切块，返回 [(标题行里 head 后头的字 或 None, 这一块的原文)]"""
    out, cur = [], []
    for ln in text.split(NL):
        if ln.startswith('## ') and cur:
            out.append(cur)
            cur = []
        cur.append(ln)
    if cur:
        out.append(cur)
    res = []
    for b in out:
        t0 = b[0].strip()
        res.append((t0[len(head):].strip() if t0.startswith(head) else None, NL.join(b)))
    return res


def orig_card():
    raw = subprocess.run(['git', 'show', ORIG + ':通用条目/神域_七十二域.md'], capture_output=True, cwd=ROOT).stdout.decode('utf-8')
    raw = raw.replace(chr(13), '')
    out = {}
    for name, blk in blocks_of(raw, '## 奥尔德兰·神域｜'):
        if name:
            body = [l for l in blk.split(NL)[1:] if l.startswith('- ')]
            out[name] = NL.join(body)
    return out


def cmd_apply(args):
    write = '--apply' in args
    oc = orig_card()
    ok = 0
    for pillar, shares in SHARE.items():
        for sh in shares:
            p = os.path.join(ROOT, '底稿', '神域', '交稿', sh + '.md')
            parts = blocks_of(read(p), '## 域｜')
            new = []
            for name, blk in parts:
                if not name:
                    new.append(blk)
                    continue
                d = data()['by'][name[:-2] if name.endswith('之域') else name]
                op = os.path.join(OUT, fname(d))
                if not os.path.exists(op):
                    new.append(blk)
                    continue
                g = parse(read(op))
                bad, _ = check(d, g)
                if bad:
                    print('✗ 有硬伤，不拼：', d['域'], bad)
                    new.append(blk)
                    continue
                d2 = dict(d, 域条=oc[d['域'] + '之域'])
                trig = [l for l in blk.split(NL) if l.startswith('触发词')]
                new.append('## 域｜%s之域' % d['域'] + NL + entry_text(d2, g) + NL + (trig[0] if trig else '') + NL)
                ok += 1
            if write:
                open(p, 'w', encoding='utf-8', newline=NL).write(NL.join(new))
    print('拼了 %d 域' % ok, '（写盘了）' if write else '（没写盘，加 --apply）')


if __name__ == '__main__':
    os.chdir(ROOT)
    a = sys.argv[1:]
    cmd = a[0] if a else 'mech'
    {'mech': cmd_mech, 'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'show': cmd_show, 'entry': cmd_entry, 'fix': cmd_fix, 'apply': cmd_apply, 'preview': cmd_preview}[cmd](a[1:])
