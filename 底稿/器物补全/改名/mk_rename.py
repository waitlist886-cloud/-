#!/usr/bin/env python3
# 早期器物改名（12-03）：给 Gemini 备材料、收它的改名表、查撞名。
#   python -I -X utf8 底稿/器物补全/改名/mk_rename.py brief     写 派活说明.md（候选件的摘要、现有名字、原神的起名样子）
#   python -I -X utf8 底稿/器物补全/改名/mk_rename.py recv      读 改名表_Gemini.tsv，查格式、撞名、字数，印给人看的表 改名表_过目.md
# 候选：最早那张底卡（src/rili_v7.json）里就有的套装散件和单件遗物，Epic 和 Legend，名字四个字以上的。
# 不动的：Unique 七件、在世名器、各纪名器（用户 12-03 认的默认做法）。
import csv
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
NL = chr(10)
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_原介绍页_全本.json')


def items():
    rows = list(csv.reader(io.open(os.path.join(ROOT, '底稿', '图标', '器物清单.tsv'), encoding='utf-8'), delimiter=chr(9)))[1:]
    base = io.open(os.path.join(ROOT, 'src', 'rili_v7.json'), encoding='utf-8').read()
    cand, keep = [], []
    for n, f, r, j, src in rows:
        if n.startswith('遗物套装'):
            continue
        early = n in base
        kind = '套装散件' if src.startswith('遗物套装') else '单件遗物' if src.startswith('遗物·') else '名器'
        d = {'名': n, '形制': f, '品阶': r, '纪': j, '出处': src, '类': kind}
        if early and kind != '名器' and r in ('Epic', 'Legend') and len(n) >= 4:
            cand.append(d)
        else:
            keep.append(d)
    return cand, keep


def lore():
    return json.load(io.open(CARD, encoding='utf-8'))['prompt']['lorebook']


def digest(lb, d):
    """这一件在卡里的条目摘要：【名】那一行、形制那一段、故事的头几百字、效果名"""
    n = d['名']
    for e in lb:
        t = e.get('content') or ''
        if d['类'] == '单件遗物' and ('「%s」' % n) in t[:80]:
            name_line = re.search(r'(?m)^【名】.*$', t)
            look = re.search(r'(?m)^## [^\n]*%s[^\n]*\n+([^\n]+)' % re.escape(n), t)
            body = t[look.end():] if look else t
            body = re.sub(r'\n{2,}', NL, re.sub(r'(?m)^---$', '', body)).strip()
            eff = re.findall(r'(?m)^## 效果·([^\n]+)', t)
            return {'名行': name_line.group(0) if name_line else '', '样子': look.group(1) if look else '', '故事': body[:520], '效果': '、'.join(eff)}
        if d['类'] == '套装散件' and d['出处'] in t[:60] and n in t:
            i = t.find(n)
            m = re.search(r'(?m)^[^\n]*%s[^\n]*$' % re.escape(n), t)
            seg = t[max(0, i - 60): i + 520]
            return {'名行': '', '样子': m.group(0)[:160] if m else '', '故事': re.sub(r'\n{2,}', NL, seg).strip(), '效果': ''}
    return {'名行': '', '样子': '', '故事': '（卡里没对上条目）', '效果': ''}


def cmd_brief():
    cand, keep = items()
    lb = lore()
    w = json.load(io.open(os.path.join(ROOT, '语料', 'weapons.json'), encoding='utf-8'))
    a = json.load(io.open(os.path.join(ROOT, '语料', 'artifacts.json'), encoding='utf-8'))
    wn = [x['名称'] for x in w if x.get('稀有度') in ('4', '5', 4, 5, '四星', '五星', '4星', '5星')] or [x['名称'] for x in w]
    an = []
    for s in a:
        an.append(s['套装'])
        for p in (s.get('部件') or []):
            nm = p.get('名称') if isinstance(p, dict) else p
            if nm:
                an.append(nm)
    out = ['# 给早期的器物改名', '',
           '《奥尔德兰年代记》是日式西幻、JRPG 的 AI 角色卡。卡里最早写的一批遗物（武器和小物件，Epic 和 Legend 两档），名字有不少起得平：',
           '“空环长剑、当铺重剑、同炉阔剑、立杆旧枪、外邦银杖”这种“一个形容加兵器的类别”，像仓库的登记，不像一件有故事的东西的名字。',
           '作者请你把这一批名字过一遍：好的留着，平的改。作者点名要参照《原神》武器和圣遗物的起名（名单附在后头，学起法，名字别照搬）。', '',
           '## 怎么判', '',
           '- 每一件先读它的摘要（样子、故事、效果名），想清楚这件东西最打动人的那一点是什么，名字从那一点长出来。',
           '- 已经好的名字留着不动（比如“盐里的信”“拂晓不至”“半拍长歌”“奶奶的银剑”这一类，名字里有一件事、有一个人）。别为了改而改。估计要改的在三成到一半之间，你自己判。',
           '- 要改的优先是这几种：只是“形容加类别”的；名字里看不出是哪一件事的；跟同一批里别的名字一个模子的（“某某之某”连着好几个）。',
           '- 这些东西在故事里多半有“世上怎么叫它”的来由（摘要里【名】那一行）。新名字要么也是世上的人叫得出口的，要么是主人自己的叫法，你在“名行”一栏用一句话写明新名字是谁叫开的、为什么这么叫。',
           '', '## 起名的规矩', '',
           '- 西幻、JRPG、轻小说的味道。可以借神话、圣经、骑士文学的意象，借样子不借名字。不用古风、武侠、修仙的字眼。',
           '- 名字是名词或名词短语，两到六个字为主，最长不过八个字。一个名字里难认的字至多一个。',
           '- 一批里样式要错开：某某之某、某某的某某、人名加物件、两三个字的短名、带一个时间或地点的，掺着来。同一种样式不过三成。',
           '- 不许跟下面“现有的名字”撞，也不许跟你这一批里别的新名字撞（同一个收尾的词，全批不过四个）。',
           '- 不许用《原神》里现成的武器、圣遗物、角色的名字，也别只改一个字。',
           '- 名字里不要出现摘要里没有的人名、地名、年份。',
           '', '## 交什么', '',
           '写一个文件 底稿/器物补全/改名/改名表_Gemini.tsv，用制表符分栏，头一行是表头，一件一行，候选的每一件都要有一行，次序照下面的单子：', '',
           '`旧名<TAB>判<TAB>新名<TAB>备选<TAB>名行<TAB>缘故`', '',
           '- 判：写“留”或者“改”。',
           '- 新名、备选：判“改”的才写，备选是走另一条路子的第二个名字；判“留”的这两栏空着。',
           '- 名行：判“改”的写一句，说新名字是谁叫开的、为什么这么叫（会接在条目里“【名】”后头）；判“留”的空着。',
           '- 缘故：一句话，为什么留或者为什么改。',
           '- 栏里不要出现制表符和换行。只写这一个文件，不要跑终端命令。',
           '', '## 现有的名字（不许撞）', '',
           '这一批候选自己的旧名：' + '、'.join(d['名'] for d in cand), '',
           '卡里别的器物名：' + '、'.join(d['名'] for d in keep), '',
           '## 《原神》的起名样子（只看起法）', '',
           '武器：' + '、'.join(wn[:140]), '',
           '圣遗物套装和部件：' + '、'.join(an[:260]), '',
           '## 候选的 %d 件' % len(cand), '']
    for i, d in enumerate(cand, 1):
        g = digest(lb, d)
        out += ['### %d. %s（%s，%s，%s，%s）' % (i, d['名'], d['形制'] or '形制见摘要', d['品阶'], d['纪'], d['类']),
                g['名行'], '样子：' + g['样子'], '效果名：' + (g['效果'] or '无'), '故事头几段：', g['故事'], '']
    p = os.path.join(HERE, '派活说明.md')
    io.open(p, 'w', encoding='utf-8', newline=NL).write(NL.join(out))
    miss = [d['名'] for d in cand if digest(lb, d)['故事'].startswith('（卡里没对上')]
    print(p, len(NL.join(out)), '字；候选', len(cand), '件；没对上条目的', miss)


def cmd_recv():
    cand, keep = items()
    p = os.path.join(HERE, '改名表_Gemini.tsv')
    rows = [l.rstrip(NL).split(chr(9)) for l in io.open(p, encoding='utf-8') if l.strip()]
    rows = [r for r in rows if r and r[0] != '旧名']
    old = {d['名']: d for d in cand}
    allnames = set(old) | set(d['名'] for d in keep)
    w = json.load(io.open(os.path.join(ROOT, '语料', 'weapons.json'), encoding='utf-8'))
    genshin = set(x['名称'] for x in w)
    probs, new_seen, md = [], {}, ['# 早期器物改名表（Gemini 出，等用户认）', '', '| 旧名 | 档 | 判 | 新名 | 备选 | 名字怎么来的 | 缘故 |', '|---|---|---|---|---|---|---|']
    got = set()
    for r in rows:
        r = (r + [''] * 6)[:6]
        o, v, n, alt, line, why = [x.strip() for x in r]
        if o not in old:
            probs.append('不在候选里：' + o)
            continue
        got.add(o)
        if v == '改':
            for x, lab in ((n, '新名'), (alt, '备选')):
                if not x:
                    if lab == '新名':
                        probs.append('%s 判改却没给新名' % o)
                    continue
                if x in allnames:
                    probs.append('%s 的%s“%s”撞现有的名字' % (o, lab, x))
                if x in genshin:
                    probs.append('%s 的%s“%s”是原神的武器名' % (o, lab, x))
                if len(x) > 8:
                    probs.append('%s 的%s“%s”过八个字' % (o, lab, x))
                if lab == '新名':
                    if x in new_seen:
                        probs.append('新名“%s”重了：%s 和 %s' % (x, new_seen[x], o))
                    new_seen[x] = o
        d = old[o]
        md.append('| %s | %s | %s | %s | %s | %s | %s |' % (o, d['品阶'], v, n, alt, line, why))
    for o in old:
        if o not in got:
            probs.append('漏了：' + o)
    tail = {}
    for x in new_seen:
        tail.setdefault(x[-1], []).append(x)
    for k, v in tail.items():
        if len(v) > 4:
            probs.append('收尾字“%s”有 %d 个：%s' % (k, len(v), '、'.join(v)))
    io.open(os.path.join(HERE, '改名表_过目.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(md) + NL)
    for x in probs:
        print('  ', x)
    print('候选', len(old), '收到', len(got), '改', len(new_seen), '问题', len(probs))


if __name__ == '__main__':
    {'brief': cmd_brief, 'recv': cmd_recv}[sys.argv[1] if len(sys.argv) > 1 else 'brief']()
