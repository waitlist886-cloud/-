#!/usr/bin/env python3
# 1001 年十五位旅伴的档案补「饰品」「内层」两行（12-03，装备三层那一轮；用户：“两个都做吧，我一起发布”）。
# 字交 Gemini 写（给玩家看的字），主会话核：件数、部位、品阶、档案里有没有这样东西、禁字。
#   python -I -X utf8 底稿/档案重写/饰品_1203/acc.py cut            写 活.md（派活说明加十五位的档案摘要）
#   python -I -X utf8 底稿/档案重写/饰品_1203/acc.py run            交 agy，成稿 成稿_gemini.json
#   python -I -X utf8 底稿/档案重写/饰品_1203/acc.py recv           机器核
#   python -I -X utf8 底稿/档案重写/饰品_1203/acc.py apply [--write] 照 定稿.json（没有就照成稿）把两行插在各人档案「专武：」那一行后头
# 档案行的样子（卡面规矩：冒号只在行头的标签上，件与件用｜隔开，名字后头用逗号接效果）：
#   饰品：发饰 金星发饰〔Rare〕，咏唱时替她拢住乱飞的火星｜耳饰 细金耳坠〔Normal〕
#   内层：内衣 月银魔纹内衫〔Rare〕，魔力见底的时候替她回一口
# 占用和负担不写进档案（照饰品负担那一条按她眼下的位阶现算）。
import glob
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
NL = chr(10)
JOB = os.path.join(HERE, '活.md')
OUT = os.path.join(HERE, '成稿_gemini.json')
PICK = os.path.join(HERE, '定稿.json')
WHO = [(797, '艾莉娅'), (799, '希露菲'), (801, '菲奥娜'), (803, '卡麦莉加'), (805, '希德'), (807, '米娅'), (809, '萨薇尔'), (811, '埃莉诺'), (813, '凛'),
       (815, '菲伦'), (818, '路西艾拉'), (820, '莉安娜'), (825, '蒂法'), (827, '爱丽丝'), (829, '西斯内')]
PARTS = ['发饰', '额饰', '耳饰', '项链', '胸针', '戒指', '腕饰', '腰饰', '脚环', '挂饰']
INNER = ['内衣', '内裤', '袜']
GRADES = ['Normal', 'Rare', 'Epic', 'Legend']


def find(num):
    for p in sorted(glob.glob(os.path.join(ROOT, '底卡洗稿', '*.md'))):
        raw = io.open(p, encoding='utf-8', newline='').read()
        s = raw.replace(chr(13), '')
        m = re.search(r'(?m)^## #%d [^\n]*$' % num, s)
        if m:
            j = s.find(NL + '## #', m.end())
            return p, raw, s, m.start(), (j if j > 0 else len(s))
    raise SystemExit('找不到 #%d' % num)


def digest(num):
    p, raw, s, a, b = find(num)
    blk = s[a:b]
    keep = []
    on = False
    for l in blk.split(NL):
        if l.startswith(('固定锚定', '身份：', '外貌：', '体态数据', '专武：', '**性格底色')):
            keep.append(l)
        if l.startswith('能力｜'):
            on = True
            keep.append(l)
            continue
        if on:
            if l.startswith('- '):
                keep.append(l)
            else:
                on = False
    return NL.join(keep)


BRIEF = '''# 给十五位旅伴的档案补“饰品”和“内层”

《奥尔德兰年代记》是一张日式西幻、JRPG 的 AI 角色卡。这一版把装备栏分成了三层：外层（武器、衣甲）、饰品层（件数不限）、内层（贴身衣物，也可以是超凡装备）。同行者的面板上，饰品排在立绘两侧，一件一格，鼠标移上去出一句说明。

迷宫纪 1001 年的十五位旅伴档案里还没有饰品这一行，请你给每人补上。她们的档案摘要附在后头（身份、外貌、专武、能力）。

## 每人写什么

**饰品，两到五件。**
- 先用档案“外貌”里已经写到的首饰和小件（发饰、耳坠、扣针、戒指、项链、手环、徽章这类），名字照档案的写法缩成四到八个字的短名，样子不改。
- 档案里没写到首饰、或者只有一件的，可以添一到两件贴合她身世和性子的小东西（家里给的、朋友送的、自己做的、行当里人人有的），在“新”那一栏标 true。不添大来历的东西。
- 部位只从这几个里挑：发饰、额饰、耳饰、项链、胸针、戒指、腕饰、腰饰、脚环、挂饰。
- 品阶：没有超凡效果的纯装饰写 Normal，不写效果。有一处小魔法的写 Rare。Epic 一人至多一件，要档案里撑得住（家传的、师门给的、专武配套的）。Legend 不写。
- 效果一句话，十到二十个字，口气照明亮的日式奇幻、像游戏里装备说明旁边那句有人味的话。Rare 写一处看得见的小魔法，只在她自己那一行里管点用，不带数字。Epic 可以带一个小数（比如 MANA +2）。不写读心、预知、瞬移这类大本事。
- 她们都是刚起步的年轻人（位阶不高），一个人身上带超凡效果的饰品合起来别超过三件，其余用 Normal 的装饰补。

**内层，多数人不写。**
- 只有这个人真该有一件超凡的贴身装备时才写一件（十五人里至多四位，比如魔导世家的、圣堂的、家里特意给女儿备的），部位从 内衣、内裤、袜 里挑，写法跟饰品一样。
- 只写这件衣物本身是什么料子、什么纹样、管什么用，不写身体。

## 规矩

- 人名、家名、地名、器物名照档案，不改不添。专武、命星、技艺不要动，也不要把专武写成饰品。
- 不用破折号、分号、省略号、感叹号、冒号。不写月亮和月相。不用这些词：登记、条例、晋升、掌柜、客栈、时辰、丫头、一丝、一抹、不禁、能量、系统、频率、坐标、威压、修为。
- 效果里不出现“你”，主语省掉或者写“她”“他”。

## 交什么

只写一个文件 `底稿/档案重写/饰品_1203/成稿_gemini.json`，一个 JSON 数组，十五个对象，照下面的次序：

```json
{"名": "艾莉娅", "饰品": [{"部位": "发饰", "名": "金星发饰", "品阶": "Rare", "效果": "……", "新": false}, {"部位": "耳饰", "名": "细金耳坠", "品阶": "Normal", "效果": "", "新": false}], "内层": [{"部位": "内衣", "名": "……", "品阶": "Rare", "效果": "……"}]}
```

没有内层的写 `"内层": []`。不要改别的文件，不要跑终端命令。

'''


def cmd_cut():
    L = [BRIEF, '=================== 十五位旅伴的档案摘要 ===================', '']
    for num, name in WHO:
        L += ['### ' + name, '', digest(num), '']
    io.open(JOB, 'w', encoding='utf-8', newline=NL).write(NL.join(L))
    print(JOB, len(NL.join(L)), '字')


def cmd_run():
    msg = '读 %s 这一个文件，照里头的要求写，成稿写到 %s 。不许运行任何终端命令，只读这一个文件，只写这一个文件。写完只回一句“写好了”。' % (
        JOB.replace(os.sep, '/'), OUT.replace(os.sep, '/'))
    r = subprocess.run(['agy', '--model', 'gemini-4-carbon-high', '--mode', 'accept-edits', '--print-timeout', '30m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or '')[-200:])
    print('写了' if os.path.exists(OUT) else '没写出来')


BAN = ['——', '—', '；', '…', '！', '：', '月亮', '月光', '满月', '新月', '登记', '条例', '晋升', '掌柜', '客栈', '时辰', '丫头', '一丝', '一抹', '不禁', '能量', '系统', '频率', '坐标', '威压', '修为', '你']


def load():
    src = PICK if os.path.exists(PICK) else OUT
    return {x['名']: x for x in json.load(io.open(src, encoding='utf-8'))}


def cmd_recv():
    D = load()
    bad = 0
    for num, name in WHO:
        x = D.get(name)
        if not x:
            print('!! 缺', name); bad += 1; continue
        dg = digest(num)
        errs = []
        acc = x.get('饰品') or []
        if not (2 <= len(acc) <= 5):
            errs.append('饰品 %d 件' % len(acc))
        magic = 0
        for kind, items, parts in (('饰品', acc, PARTS), ('内层', x.get('内层') or [], INNER)):
            for it in items:
                if it.get('部位') not in parts:
                    errs.append('%s部位 %s' % (kind, it.get('部位')))
                if it.get('品阶') not in GRADES[:3]:
                    errs.append('品阶 %s' % it.get('品阶'))
                if it.get('品阶') != 'Normal':
                    magic += kind == '饰品'
                    if not it.get('效果'):
                        errs.append('%s 没写效果' % it.get('名'))
                    elif not (6 <= len(it['效果']) <= 28):
                        errs.append('%s 效果 %d 字' % (it.get('名'), len(it['效果'])))
                elif it.get('效果'):
                    errs.append('%s 是 Normal 却写了效果' % it.get('名'))
                t = it.get('名', '') + it.get('效果', '')
                for w in BAN:
                    if w in t:
                        errs.append('禁 %s（%s）' % (w, it.get('名')))
                if not (2 <= len(it.get('名', '')) <= 10):
                    errs.append('名字长短 %s' % it.get('名'))
        if magic > 3:
            errs.append('带效果的饰品 %d 件' % magic)
        if sum(1 for it in acc if it.get('品阶') == 'Epic') > 1:
            errs.append('Epic 不止一件')
        if len(x.get('内层') or []) > 1:
            errs.append('内层不止一件')
        print('%s %s｜饰品 %s｜内层 %s%s' % ('!!' if errs else '  ', name, '、'.join('%s%s(%s%s)' % (i['部位'], i['名'], i['品阶'][0], '新' if i.get('新') else '') for i in acc),
                                          '、'.join(i['名'] for i in x.get('内层') or []) or '无', '｜' + '；'.join(errs) if errs else ''))
        bad += bool(errs)
    print('内层写了的', sum(1 for _, n in WHO if (D.get(n) or {}).get('内层')), '位；有问题的', bad)


def line(label, items):
    return label + '：' + '｜'.join('%s %s〔%s〕%s' % (i['部位'], i['名'], i['品阶'], '，' + i['效果'].rstrip('。') if i.get('效果') else '') for i in items)


def cmd_apply():
    write = '--write' in sys.argv
    D = load()
    for num, name in WHO:
        x = D[name]
        p, raw, s, a, b = find(num)
        blk = s[a:b]
        old = [l for l in blk.split(NL) if l.startswith(('饰品：', '内层：'))]
        for l in old:           # 重跑先拿掉上一回插的
            blk = blk.replace(l + NL, '')
        m = re.search(r'(?m)^专武：[^\n]*$', blk) or re.search(r'(?m)^体态数据[^\n]*$', blk)      # 没有专武那一行的（双子）插在体态数据后头
        assert m, name
        add = line('饰品', x['饰品']) + NL + (line('内层', x['内层']) + NL if x.get('内层') else '')
        blk2 = blk[:m.end()] + NL + add.rstrip(NL) + blk[m.end():]
        s2 = s[:a] + blk2 + s[b:]
        print(name, '｜', add.strip().replace(NL, ' ／ ')[:150])
        if write:
            io.open(p, 'w', encoding='utf-8', newline='').write(s2.replace(NL, chr(13) + NL) if chr(13) + NL in raw else s2)
    print('写了' if write else '（没写，加 --write）')


if __name__ == '__main__':
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'apply': cmd_apply}[sys.argv[1]]()
