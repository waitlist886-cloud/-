#!/usr/bin/env python3
# 12-03 规则之书·写稿：照条目单子切活，交 Gemini 照笔记和原文写成给玩家看的条目，收稿机器核。
#   python -I -X utf8 底稿/规则之书/write.py cut              切活，写 写稿包/<活名>.md 和 写稿包/_表.json
#   python -I -X utf8 底稿/规则之书/write.py run [-j 4] [活名…] 交 agy（gemini-4-carbon-high）写到 成稿/<活名>.md，写过的跳过
#   python -I -X utf8 底稿/规则之书/write.py recv [-v] [活名…]  核：漏条、缺栏、标点、禁字、出处里没有的数、相关指不到的条
#   python -I -X utf8 底稿/规则之书/write.py stat
# 改写稿的规矩改 BRIEF；改哪一条归哪一组、认哪几条出处改 条目单子.txt 再 cut（写过的活不会重写，要重写先删 成稿/ 里那一份）。
import collections
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import digest  # noqa: E402
import plan  # noqa: E402
import scan  # noqa: E402

NL = chr(10)
PACK = os.path.join(HERE, '写稿包')
OUT = os.path.join(HERE, '成稿')
CAP_N, CAP_C = 9, 70000      # 一份活至多几条、出处至多几字
RAW_CAP = 9000               # 一条的原文合计不过这个数才附原文，过了只给笔记

BRIEF = '''# 派活说明：写《规则之书》的条目

你在给一张日式西幻 JRPG 角色卡（奥尔德兰）写一本给玩家看的“规则之书”，相当于桌游的玩家手册加半本城主指南。读的人是头一回来的玩家：没读过设定，没耐心，想查一样东西是什么、怎么用。下面“要写的条目”里每一条都附了出处（笔记，有的还附了卡里的原文）。请照出处一条一条写。

## 一条的样子（规矩、世界观、纪元、真相这几层都用这个）

```
## 条名
- 别名：玩家可能拿来搜它的别的叫法，用｜隔开，三到八个（英文缩写、简称、口语叫法都算），没有写“无”
- 一句话：它是什么。一句，四十字以内，不用术语解释术语。
- 怎么用：正文。玩的时候会在哪里碰到它，它怎么算，要做什么、要付什么。一百五十到四百五十字；出处里有成套的数（几档、几级、几种）就列成表或者分行列出来，带表的条连表可以到九百字。
- 例子：只举一个，一两句、八十字以内，用出处里真有的人、地方、事。出处里没有合适的就写“无”。
- 剧透：出处里“剧透点”那几句值得让开了剧透的人看到的，挑最要紧的写一两句、一百二十字以内，不列一串人名和年份；没有写“无”。
- 名词：这一条里出现、玩家多半不认识的专有名词，写成 词＝一句话解释，用｜隔开，至多六个；没有写“无”。
- 相关：指到别的条目，只能从文末“全书条目名单”里挑，用｜隔开，两到五个。
- 出处：这一条用到的笔记和原文的序号，写成 #12 #345。
```

“## 条名”照给你的条名原样抄。每个“- 栏名：”顶格写，一栏一行起头；“怎么用”可以分几段、可以带表，接着往下写就行，下一栏另起一行。

器物那一层另用这个样子：

```
## 条名
- 别名：
- 品阶：出处里写的那一档（Normal／Rare／Epic／Legend／Unique），带上它是剑、弓、禁物还是神器；出处没写品阶的写“未标”
- 纪元：在哪几纪碰得到，照出处的年份
- 一句话：它是什么。四十字以内。
- 做得到什么：效果、限制、代价，照出处的数。八十到三百字。
- 来历：谁的、怎么来的。明面上人们知道的那一层，五十到二百字。
- 剧透：它后来落在谁手里、原主的下场、底下的实情；没有写“无”。
- 名词：
- 相关：
- 出处：
```

## 口气

1. 平常的现代白话，像一个老玩家坐在旁边给新人讲。句子短，先说结论。不写寓言、不咏唱、不卖关子，不用“这意味着”“值得注意的是”“总而言之”，不用破折号、分号、省略号。
2. 对读的人说“你”。讲规矩用“会”“可以”“要”，不许诺结果（不写“这样做一定成”）。
3. 专有名词一个不换：命星、金血、曜、渊染、旅印、凝名、位阶和各档的名字、命路的名字、地名人名、Special／Passive／Art、Normal 到 Unique，都照出处原样。头一回出现时顺手解释半句。
4. 数字、年份、价钱、等级照出处抄，出处里没有的数不许写。拿不准的不写。
5. 只写出处里有的东西。不补设定，不发挥，不评价好坏。
6. 挑着写，不求全。出处多的条，先把这一条自己的那件事讲清楚，别的挑三四样最要紧的。出处里别的纪的细节、一年一年的流水账、一位一位神各管什么、一档一档术各多少步这种长清单，别的条有专门讲的，这里一句带过或者不写。宁可少写一样，不要把十样压进一段。
7. 一句只讲一件事。顿号连着的并列至多四样，再多就列成表或者分行。不许写成电报体：“共鸣止一人一处血，灵格唱两息合五步内伤，极境……”这种把笔记原样串起来的句子不要，要么列表，要么挑一两档写成完整的话。
8. 固定的叫法：六维是 STR 力量、DEX 敏捷、MANA 魔力、MIND 精神、VGR 体魄、FTH 感应，中文名不许换（不写“心智”“信仰”）。位阶七档是启源、共鸣、灵格、极境、英雄、传奇、凡极。稀有度五档是 Normal、Rare、Epic、Legend、Unique。
9. 时间和长度不用“息”“丈”当单位。出处里的“几息”写成“几次呼吸的工夫”，“几丈”照一丈三米多换成“十来米”这样的约数。

## 不许写的

- 写给主持游戏的 AI 的话：怎么裁定、怎么输出、什么时候醒、“锁”“使用规则”“只给 AI”那些句子，一句不进书。原文里这类行已经尽量拿掉了，漏网的你自己跳过。
- 那一位不能点名的恶神的名字。要说到祂，写“井底下的那一位”或者“终渊之饥”。
- 档是“明面”的条：正文里不写结局、谁怎么死的、世界底下的实情，这些只能放进“剧透”那一栏。档是“剧透”“真相”的条，整条都可以写，开头不用再提醒。
- 人物的生平、主线的经过。书里不收人和任务，举例时点到名字就够。
- 真相层的东西不进明面和剧透的条。笔记“剧透点”里句首标了（真相）的句子，还有讲世界的底的话（原初、四位执政的真面目、井底下那一位在做什么、双王是谁安排的、十兆背后是什么），只有档是“真相”的条才写；别的条连“剧透”那一栏也不写。
- 入门那一层的条，“剧透”一律写“无”。

## 标着扩展包的条

条名后头标了{某某}的，那一条的规矩要装了那个扩展包才在游戏里生效。正文照常写，不用提扩展包，页面会自己标。

## 两条样稿（口气和详略照这个）

```
## 命星
- 别名：天赋｜星｜Special｜Passive｜Art｜技能树
- 一句话：命星是一个人生来带着的天赋，也是这张卡里“技能树”的根。
- 怎么用：命星分三类。Special 是一个人的招牌本事，多半带一手要你开口才用的主动，用过要等冷却。Passive 是一直生效的体质。Art 是一门后天学来的技艺，能跟着你一路练上去。每一类按稀罕程度分五档：Normal、Rare、Epic、Legend、Unique。建档时你会各抽或者各挑一颗，状态栏“伟业”那一页看得到它们现在的样子。
- 例子：Unique 是古往今来只此一人的那种。圣君索恩薇娅的【万夜一晓】就是一颗。
- 剧透：无
- 名词：Unique＝五档里最高的一档，从古至今只有一个人有
- 相关：稀有度五档｜技艺怎么学｜命路是什么
- 出处：#474
```

```
## 凝名
- 别名：名字凝住｜凝名纪年｜传奇之名
- 一句话：一个人做成了一件世界认账的大事，名字就被世界记住，这叫凝名。
- 怎么用：凝名那一刻，人的样子停住，往后不再变老。它是踏进传奇的两个条件之一，另一个是走到凡人的顶（等级两百）。两样可以不同时到：有人十五岁就凝了名，几十年后才成传奇。认账的是世界，不是人间的传唱，所以也有一辈子没人知道的传奇。
- 例子：希尔妲十五岁那年名字凝住，往后脸一直是十五岁。
- 剧透：无
- 名词：伟业＝世界认账的那件大事
- 相关：传奇｜伟业｜位阶延寿｜什么杀得死传奇
- 出处：#116 #118
```

## 别的

- 给你的条一条不能漏、不能并、不能调次序。
- 有的条附了“提示”，那是编者要你侧重的地方，照它写。
- 出处写“文件：某路径”的，去读那个文件里相关的段落（只读，不改）。除此以外不读别的文件，不许运行任何终端命令，只写指定的那一个成稿文件。

'''


def strip_ai(text):
    """原文里写给 AI 的行尽量拿掉"""
    out = []
    for l in text.split(NL):
        s = l.strip()
        if s.startswith('【调用】') or re.match(r'-? ?(裁定)?锁[：｜]', s) or '只给 AI' in s or '只给AI' in s or s.startswith('使用规则'):
            continue
        out.append(l)
    return NL.join(out).strip()


def load():
    ns = digest.notes()
    src = {e['i']: e for e in scan.entries()}
    for d in ns:
        d['folder'] = src[d['i']]['folder'] if d['i'] in src else '?'
        d['block'] = d['pack'][0]
    es = plan.spec()
    plan.resolve(es, ns, src)
    es = [e for e in es if e['层'] != '不收']
    used = set(i for e in es for i in e['notes'])
    by = {d['i']: d for d in ns}
    for g in plan.relics(ns, used):
        f = re.sub(r'^\d+·', '', g['夹']).split('｜')[0]
        nm = re.sub(r'^遗物·[^｜]*｜', '', g['名'])
        es.append({'层': '器物', '组': f, '名': nm, '档': g['档'], '扩展': '宝物志' if '宝物志' in g['夹'] else '',
                   'src': [], '提示': '', 'notes': g['notes'], 'raws': [], 'files': []})
    return es, by, src


def entry_block(e, by, src):
    a = ['### 条名：' + e['名'], '- 层：%s｜%s' % (e['层'], e['组']), '- 档：' + e['档']]
    if e['扩展']:
        a.append('- 扩展包：{%s}' % e['扩展'])
    if e['提示']:
        a.append('- 提示：' + e['提示'])
    for p in e['files']:
        a.append('- 出处｜文件：' + p)
    ids = list(e['notes']) + [i for i in e['raws'] if i not in e['notes']]
    tot = sum(len(src[i]['text']) for i in ids if i in src)
    a.append('')
    for i in e['notes']:
        a.append('#### 笔记 ' + by[i]['raw'].lstrip('#').strip())
        a.append('')
    if tot <= RAW_CAP or e['raws']:
        for i in ids:
            if i in e['notes'] and tot > RAW_CAP:
                continue
            a.append('#### 原文 #%d｜%s' % (i, src[i]['title']))
            a.append(strip_ai(src[i]['text']))
            a.append('')
    return NL.join(a)


def cmd_cut(a):
    es, by, src = load()
    os.makedirs(PACK, exist_ok=True)
    for fn in os.listdir(PACK):
        os.remove(os.path.join(PACK, fn))
    names = collections.OrderedDict()
    for e in es:
        names.setdefault(e['层'], []).append(e['名'])
    roster = '## 全书条目名单（“相关”只能从这里挑）' + NL + NL + NL.join(
        '- %s：%s' % (k, '｜'.join(v)) for k, v in names.items() if k != '器物') + NL + '- 器物：一件一条，条名就是器物的名字，这里不列。' + NL
    groups = collections.OrderedDict()
    for e in es:
        groups.setdefault((e['层'], e['组']), []).append(e)
    tab = collections.OrderedDict()
    letter = {'入门': 'a', '规矩': 'b', '深处': 'c', '世界': 'd', '纪元': 'e', '真相': 'g', '器物': 'q'}
    cnt = collections.Counter()
    for (L, G), v in groups.items():
        chunk, size = [], 0
        blocks = [(e, entry_block(e, by, src)) for e in v]

        def flush():
            if not chunk:
                return
            cnt[L] += 1
            key = '%s%02d_%s_%s' % (letter[L], cnt[L], L, re.sub(r'[\\/:*?"<>|、，]', '', G))
            body = BRIEF + '## 要写的条目（%d 条，层：%s，组：%s）' % (len(chunk), L, G) + NL + NL + (NL + NL).join(b for _, b in chunk) + NL + NL + roster
            open(os.path.join(PACK, key + '.md'), 'w', encoding='utf-8', newline=NL).write(body)
            tab[key] = [{'名': e['名'], '层': e['层'], '组': e['组'], '档': e['档'], '扩展': e['扩展'],
                         'ids': sorted(set(e['notes']) | set(e['raws'])), 'files': e['files']} for e, _ in chunk]
        for e, b in blocks:
            if chunk and (len(chunk) >= CAP_N or size + len(b) > CAP_C):
                flush()
                chunk, size = [], 0
            chunk.append((e, b))
            size += len(b)
        flush()
    json.dump(tab, open(os.path.join(PACK, '_表.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    c = collections.Counter(k[0] for k in tab)
    big = sorted(((os.path.getsize(os.path.join(PACK, k + '.md')), k) for k in tab), reverse=True)[:5]
    print('切了 %d 份活、%d 条：%s' % (len(tab), sum(len(v) for v in tab.values()), dict(c)))
    print('最大的：' + '、'.join('%s %dKB' % (k, s // 1024) for s, k in big))


def table():
    return json.load(open(os.path.join(PACK, '_表.json'), encoding='utf-8'))


KEYS = ('别名', '一句话', '怎么用', '例子', '剧透', '名词', '相关', '出处')
KEYS_Q = ('别名', '品阶', '纪元', '一句话', '做得到什么', '来历', '剧透', '名词', '相关', '出处')
BAN = ['——', '……', '；', '...', '厄洛伽', '值得注意', '这意味着', '总而言之', '综上', '不禁', '一丝', '一抹']
AI_WORDS = ['裁定锁', '只给 AI', '只给AI', '主持的 AI', 'GM', '模型', '本轮', '输出格式', '【调用】']


def parse(s):
    """成稿 → {条名: {栏: 文}}（保持次序）"""
    out = collections.OrderedDict()
    for blk in re.split(r'(?m)^(?=## )', s):
        m = re.match(r'## (.+)', blk)
        if not m:
            continue
        d, cur = collections.OrderedDict(), None
        for l in blk.split(NL)[1:]:
            mm = re.match(r'- ([^：\s]{2,6})：(.*)', l)
            if mm and mm.group(1) in KEYS + KEYS_Q:
                cur = mm.group(1)
                d[cur] = mm.group(2).strip()
            elif cur:
                d[cur] += NL + l
        out[m.group(1).strip()] = {k: v.strip() for k, v in d.items()}
    return out


def all_names():
    return set(x['名'] for v in table().values() for x in v)


def check(key, rows=None, verbose=False):
    """→ (写了几条, [问题])"""
    rows = rows or table()[key]
    f = os.path.join(OUT, key + '.md')
    if not os.path.exists(f):
        return 0, ['没写']
    got = parse(open(f, encoding='utf-8').read())
    src = {e['i']: e for e in scan.entries()} if verbose is not None else {}
    notes = {d['i']: d for d in digest.notes()}
    names = all_names()
    probs = []
    for r in rows:
        nm = r['名']
        if nm not in got:
            probs.append('漏｜' + nm)
            continue
        d = got[nm]
        need = KEYS_Q if r['层'] == '器物' else KEYS
        lack = [k for k in need if k not in d]
        if lack:
            probs.append('缺栏｜%s｜%s' % (nm, '、'.join(lack)))
        body = NL.join(v for k, v in d.items() if k not in ('出处',))
        for w in BAN:
            if w in body:
                probs.append('禁字｜%s｜%s' % (nm, w))
        for w in AI_WORDS:
            if w in body:
                probs.append('给AI的话｜%s｜%s' % (nm, w))
        if len(d.get('一句话', '')) > 48:
            probs.append('一句话太长｜%s｜%d 字' % (nm, len(d['一句话'])))
        main = d.get('做得到什么' if r['层'] == '器物' else '怎么用', '')
        if len(main) < (60 if r['层'] == '器物' else 100):
            probs.append('正文太短｜%s｜%d 字' % (nm, len(main)))
        if len(main) > 1100:
            probs.append('正文太长｜%s｜%d 字' % (nm, len(main)))
        # 数：成稿里两位以上的数要在出处里找得到
        if not r['files']:
            hay = ''.join(notes[i]['raw'] for i in r['ids'] if i in notes) + ''.join(src[i]['text'] for i in r['ids'] if i in src)
            nums = set(re.findall(r'\d[\d,.]*\d', body)) - set(re.findall(r'\d[\d,.]*\d', hay))
            nums = [n for n in nums if n.replace(',', '') not in hay.replace(',', '')]
            if nums:
                probs.append('出处里没有的数｜%s｜%s' % (nm, ' '.join(sorted(nums)[:8])))
        if r['档'] == '明面' and re.search(r'陨落于|死于|战死在|被.{0,6}所杀|真相是|其实是', '｜'.join(d.get(k, '') for k in ('一句话', '怎么用', '例子', '做得到什么', '来历'))):
            probs.append('明面里像剧透｜' + nm)
        rel = [x.strip() for x in re.split('[｜|]', d.get('相关', '')) if x.strip() and x.strip() != '无']
        off = [x for x in rel if x not in names]
        if off:
            probs.append('相关指不到｜%s｜%s' % (nm, '、'.join(off)))
    extra = [n for n in got if n not in set(r['名'] for r in rows)]
    if extra:
        probs.append('多出来的条｜' + '、'.join(extra[:6]))
    return len([r for r in rows if r['名'] in got]), probs


def done(key):
    f = os.path.join(OUT, key + '.md')
    if not os.path.exists(f):
        return False
    rows = table()[key]
    got = parse(open(f, encoding='utf-8').read())
    return sum(1 for r in rows if r['名'] in got) >= len(rows)


def one(key):
    if done(key):
        return key, '已有'
    os.makedirs(OUT, exist_ok=True)
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    srcf = os.path.join(PACK, key + '.md').replace(os.sep, '/')
    dst = os.path.join(OUT, key + '.md').replace(os.sep, '/')
    rows = table()[key]
    msg = ('读 %s 这一个文件，照开头的派活说明把“要写的条目”里的 %d 条全部写出来，写进 %s 这一个文件，一条不能漏。'
           '出处标了“文件：”的可以去读那个文件，别的文件不读。不许运行任何终端命令。写完只回一句“写好了”。') % (srcf, len(rows), dst)
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(HERE, '_日志'), exist_ok=True)
    open(os.path.join(HERE, '_日志', 'w_' + key + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    n, probs = check(key, rows)
    return key, '写了 %d／%d 条，问题 %d' % (n, len(rows), len(probs))


def cmd_run(a):
    j = int(a[a.index('-j') + 1]) if '-j' in a else 4
    t = table()
    keys = [k for k in a if k in t] or sorted(t)
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, keys):
            print(k, r, flush=True)


def cmd_recv(a):
    t = table()
    v = '-v' in a
    keys = [k for k in a if k in t] or sorted(t)
    tot = collections.Counter()
    for k in keys:
        if not os.path.exists(os.path.join(OUT, k + '.md')):
            continue
        n, probs = check(k, t[k])
        tot['条'] += n
        tot['活'] += 1
        for p in probs:
            tot[p.split('｜')[0]] += 1
        print('%-28s %d／%d 条，问题 %d' % (k, n, len(t[k]), len(probs)))
        if v or len(keys) <= 3:
            for p in probs:
                print('     ' + p)
    print('合计：' + '、'.join('%s %d' % kv for kv in tot.items()))


def cmd_stat(a):
    t = table()
    by = collections.OrderedDict()
    for k in sorted(t):
        d = by.setdefault(k.split('_')[1], [0, 0, 0])
        d[0] += 1
        d[1] += bool(done(k))
        d[2] += len(t[k])
    for k, d in by.items():
        print('%-4s %2d 份，写完 %2d，%4d 条' % (k, d[0], d[1], d[2]))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'stat'
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'stat': cmd_stat}[cmd](sys.argv[2:])
