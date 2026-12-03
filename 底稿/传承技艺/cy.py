#!/usr/bin/env python3
# 传承技艺改写（12-03，用户看建档页截图：通文书、读字缝、认路人、场面话、熬得住、读条款，“传承技艺这些也改写一下”）。
# 底卡 #496 到 #512 十七条（人类六个文化圈、精灵十一支）各带一门「传承技艺 · 名 (传承技艺 | Rare)」。
# 名字和效果交 Gemini 写，主会话核设定、格式、撞名。
#   python -I -X utf8 底稿/传承技艺/cy.py cut            写 活.md（派活说明加十七条原文）
#   python -I -X utf8 底稿/传承技艺/cy.py run            交 agy，成稿 成稿_gemini.json
#   python -I -X utf8 底稿/传承技艺/cy.py recv           机器核（条数、栏、篇幅、标点禁词、加成那几样在不在、撞名）
#   python -I -X utf8 底稿/传承技艺/cy.py apply [--write] 照 定名.json（没有就照成稿的判）换进底卡洗稿、建档 build.json、规则之书成稿
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
NL = chr(10)
DK = os.path.join(ROOT, '底卡洗稿', '批次_06命路_08种族_八.md')
JOB = os.path.join(HERE, '活.md')
OUT = os.path.join(HERE, '成稿_gemini.json')
PICK = os.path.join(HERE, '定名.json')
IDS = list(range(496, 513))
HUMAN = set(range(496, 502))
HEAD = re.compile(r'(?m)^传承技艺 · (.+?) \(传承技艺 \| Rare\)$')


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def blocks():
    s = rd(DK).replace(chr(13), '')
    out = {}
    for n in IDS:
        i = s.index('## #%d ' % n)
        j = s.find(NL + '## #', i + 5)
        b = s[i: j if j > 0 else len(s)]
        body = re.search(r'````\n([\s\S]*?)\n````', b).group(1)
        m = HEAD.search(body)
        lines = body[m.start():].split(NL)
        out[n] = dict(title=body.split(NL, 1)[0][3:], old=m.group(1), body=body, head=lines[0], text=lines[1],
                      xingzhi=[l for l in lines if l.startswith('性质：')][0], guize=[l for l in lines if l.startswith('规则：')][0])
    return out


BRIEF = '''# 传承技艺改写

《奥尔德兰年代记》是一张日式西幻、JRPG 的 AI 角色卡。卡里人类六个文化圈、精灵十一支各带一门“传承技艺”（Rare 档）：在那一方水土长大的人从小学到手的一门本事，后天学得会，外族也学得会，离乡久了会生疏。玩家建档挑了出身，这一门就写在他的面板上。

作者看了建档页上人类那六门的名字（通文书、读字缝、认路人、场面话、熬得住、读条款），要改写。毛病有两样：

1. **名字是大白话的土话**，像随口一句，不像面板上的一门技艺。
2. **效果是凡俗的**（“办文书有加成”），看不出这是一个高魔奇幻世界。这张卡的规矩是 Rare 起就算踏进超凡：一门行当做久了会沾上一点灵，要有一处看得见的小魔法。

请你把十七门都过一遍，名字和效果照日式奇幻轻小说、JRPG 状态栏的口径重写。

## 名字怎么起

- Rare 档的技艺，名字是 **出处或身份 加 手法 加 门类字**，四到七个字，像一门有人教、有人传的本事。卡里同档的例子：皇家宫廷剑术、见习骑士冲锋阵、深井听音按锥法、露玫城挑腕剑技、封石匠鼓风谣、白烛缝伤针法。
- 出处用这一方水土自己的东西（下面每条原文里有：城、官署、书堡、商路、圣堂、契约……），不要添龙、曜、天象、神这类大东西，Rare 撑不起。
- 门类字换着用（术、法、技、式、礼、谣、手、眼这些都行），十七门里同一个收尾字不超过三门。不用“之”字结构凑意象，不用四字成语，不用修仙武侠的字（诀、功、心法、秘籍、宗、门派）。
- 人类六门 **都要改名**。精灵十一门里，已经像一门技艺、读着顺的可以留（判“留”），像土话或者只是一个状态的（读水色、两面通这类）改。留的也要照下面重写效果。
- 旧名不丢：正文头一句里交代一句当地人嘴里管它叫什么（就是旧名），老存档的面板上写的是旧名，得对得上。

## 效果怎么写

每门三样：

- **正文**：两到三句，六十到一百一十个字。头一句说它是哪里人从小练的什么、当地人嘴里叫什么（旧名）。接着写 **一处看得见的小魔法**（文书上的假印在他指尖下发凉、字缝里没写出来的那一句会浮一下淡墨、踩过的路在脚底留一线温……这一类，小、具体、看得见，只在这一行当里管用）。末了写清哪几样判定有加成，**原文列的那几样一样不能少，也不添新的**，不写数字。
- **规则**：一句，写哪里不管用、有什么毛病。照原文那一条的意思写，可以换说法，不能把限制写没了。
- 魔法要小：Rare 不随位阶长，世界不为它起反应，不许写成读心、预知、瞬移、无视规则这种大本事。它只让这个人在自己那一行里比旁人灵一截。
- 口气：现代白话，完整的句子，像游戏里技能说明旁边那几句有人味的话。主语用“你”。不用破折号、分号、省略号、感叹号，冒号不用。不写月亮和月相。不用这些词：登记、条例、晋升、掌柜、客栈、时辰、丫头、一丝、一抹、不禁、能量、系统、频率、坐标、威压、修为。

## 不能动的

- 每条原文里文化圈的介绍（住在哪、信什么、性情……）不归这一轮管，只当材料读。
- “性质”那一行不用写，脚本照原样留。
- 银月高等精灵那一条提到“两轮月”，你写的正文里不要出现月亮。

## 交什么

只写一个文件 `底稿/传承技艺/成稿_gemini.json`，一个 JSON 数组，十七个对象，照编号排：

```json
{"id": 496, "旧名": "通文书", "判": "改", "新名": "……", "候选": ["……", "……"], "正文": "……", "规则": "……", "为什么": "一句话，这个名字的出处取的是原文里的哪一样"}
```

判“留”的，新名写旧名，候选可以空着，正文头一句不用再交代旧名。不要改别的文件，不要跑终端命令。

'''


def cmd_cut():
    B = blocks()
    L = [BRIEF, '=================== 十七条原文 ===================', '']
    for n in IDS:
        b = B[n]
        L += ['### 编号 %d｜%s｜旧名：%s%s' % (n, b['title'], b['old'], '（人类，必须改名）' if n in HUMAN else ''), '', b['body'], '']
    io.open(JOB, 'w', encoding='utf-8', newline=NL).write(NL.join(L))
    print(JOB, len(NL.join(L)), '字')


def cmd_run():
    msg = '读 %s 这一个文件，照里头的要求写，成稿写到 %s 。不许运行任何终端命令，只读这一个文件，只写这一个文件。写完只回一句“写好了”。' % (
        JOB.replace(os.sep, '/'), OUT.replace(os.sep, '/'))
    r = subprocess.run(['agy', '--model', 'gemini-4-carbon-high', '--mode', 'accept-edits', '--print-timeout', '30m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or '')[-200:])
    print('写了' if os.path.exists(OUT) else '没写出来')


BAN = ['——', '—', '；', '…', '！', '：', '月亮', '月光', '满月', '新月', '登记', '条例', '晋升', '掌柜', '客栈', '时辰', '丫头', '一丝', '一抹', '不禁', '能量', '系统', '频率', '坐标', '威压', '修为',
       '诀', '心法', '秘籍', '读心', '预知', '瞬移']
# 原文里“有加成”的那几样，各取一个认得出的词
KEEP = {496: ['文书', '假', '官署'], 497: ['契约', '话里', '记载'], 498: None, 499: None, 500: None, 501: None}


def load():
    d = json.load(io.open(OUT, encoding='utf-8'))
    return {int(x['id']): x for x in d}


def cmd_recv():
    B = blocks()
    D = load()
    bad = 0
    names = []
    for n in IDS:
        x = D.get(n)
        if not x:
            print('!! 缺', n); bad += 1; continue
        errs = []
        for k in ('旧名', '判', '新名', '正文', '规则'):
            if not x.get(k):
                errs.append('缺栏 ' + k)
        if x.get('旧名') != B[n]['old']:
            errs.append('旧名对不上')
        if n in HUMAN and x.get('判') != '改':
            errs.append('人类的没改名')
        t = x.get('正文', '')
        if not (55 <= len(t) <= 130):
            errs.append('正文 %d 字' % len(t))
        if x.get('判') == '改' and B[n]['old'] not in t:
            errs.append('正文没交代旧名')
        for w in BAN:
            if w in t + x.get('规则', '') + x.get('新名', ''):
                errs.append('禁 ' + w)
        if '加成' not in t and '优势' not in t:
            errs.append('没写加成')
        nm = x.get('新名', '')
        if x.get('判') == '改' and not (4 <= len(nm) <= 7):
            errs.append('名字 %d 字' % len(nm))
        names.append(nm)
        print('%s %d %s → %s（%s）%s' % ('!!' if errs else '  ', n, B[n]['old'], nm, x.get('判'), '｜' + '、'.join(errs) if errs else ''))
        bad += bool(errs)
    tails = {}
    for nm in names:
        tails.setdefault(nm[-1], []).append(nm)
    for k, v in tails.items():
        if len(v) > 3:
            print('!! 收尾字「%s」%d 门：%s' % (k, len(v), '、'.join(v))); bad += 1
    if len(set(names)) != len(names):
        print('!! 名字有重的'); bad += 1
    print('有问题的', bad)


def picks():
    D = load()
    P = json.load(io.open(PICK, encoding='utf-8')) if os.path.exists(PICK) else {}
    out = {}
    for n in IDS:
        x = dict(D[n])
        p = P.get(str(n), {})
        x.update(p)          # 定名.json 里写了哪一栏就盖哪一栏（新名、正文、规则、判）
        if x.get('判') == '留':
            x['新名'] = x['旧名']
        out[n] = x
    return out


def cmd_apply():
    write = '--write' in sys.argv
    B = blocks()
    X = picks()
    raw = rd(DK)
    crlf = chr(13) + NL in raw
    s = raw.replace(chr(13), '')
    for n in IDS:
        b, x = B[n], X[n]
        old3 = b['head'] + NL + b['text']
        new3 = '传承技艺 · %s (传承技艺 | Rare)' % x['新名'] + NL + x['正文']
        assert s.count(old3) == 1, (n, old3[:30])
        s = s.replace(old3, new3)
        assert s.count(b['guize']) >= 1
        i = s.index(new3)
        j = s.index(b['guize'], i)
        s = s[:j] + '规则：' + x['规则'] + s[j + len(b['guize']):]
        print('%d %s → %s' % (n, b['old'], x['新名']))
    ren = {B[n]['old']: X[n]['新名'] for n in IDS if X[n]['新名'] != B[n]['old']}
    io.open(os.path.join(HERE, '别名.json'), 'w', encoding='utf-8', newline=NL).write(json.dumps({v: k for k, v in ren.items()}, ensure_ascii=False, indent=1))
    if write:
        io.open(DK, 'w', encoding='utf-8', newline='').write(s.replace(NL, chr(13) + NL) if crlf else s)
    # 建档页：build.json 的 "art": "旧名"
    bp = os.path.join(ROOT, '底稿', '门面', '小样_外壳', 'data', 'build.json')
    t = rd(bp)
    k = 0
    for a, b in ren.items():
        c = t.count('"art": "%s"' % a)
        k += c
        t = t.replace('"art": "%s"' % a, '"art": "%s"' % b)
    print('build.json 换了', k, '处')
    if write:
        io.open(bp, 'w', encoding='utf-8', newline='').write(t)
    print('写了' if write else '（没写，加 --write）', '改名', len(ren), '门')


if __name__ == '__main__':
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'apply': cmd_apply}[sys.argv[1]]()
