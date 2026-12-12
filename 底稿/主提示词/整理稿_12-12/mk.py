#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""整理稿：拼第 07 节、出十一条调子条目、核对、拼成一份给人读的全文。

用法（仓库根上，先跑 patch_0405.py）：python -X utf8 底稿/主提示词/整理稿_12-12/mk.py
（它要 import 同目录上一层 译本锚定_12-12/mk_draft.py，所以不加 -I。）
出：源稿/07_正文怎么写.md、世界书_调子.md、世界书_调子.json、整理稿_全文.md，末了印核对结果。
只写本目录，不动现行源稿，不动卡。
"""
import glob, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(HERE, '..', '..', '状态栏', '大框', '主提示词')
NEW = os.path.join(HERE, '源稿')
ANCHOR = os.path.join(HERE, '..', '译本锚定_12-12')
sys.path.insert(0, ANCHOR)
import mk_draft  # noqa: E402  TONE、slots()


def rd(p):
    return io.open(p, encoding='utf8').read().replace('\r\n', '\n')


def wr(p, s):
    io.open(p, 'w', encoding='utf8', newline='\n').write(s)


def between(t, a, b):
    i = t.index(a) + len(a)
    return t[i:t.index(b, i)].strip('\n')


# ---------------------------------------------------------------- 第 07 节
def build07():
    src = rd(os.path.join(ANCHOR, '07_正文怎么写_改写后.md'))
    tpl = rd(os.path.join(HERE, '07_模板.md'))
    demo = between(src, '也不照着它安排别的戏。\n', '\n## 开局的第一轮')
    assert demo.startswith('午后的日头') and demo.endswith('冒着白霜。'), (demo[:20], demo[-20:])
    for a, b in (('他头一回来悬帆港', '他第一次来悬帆港'), ('头一回随浮空船出海的学徒', '第一次随浮空船出海的学徒'), ('跟在后头。', '跟在后面。')):
        assert demo.count(a) == 1, a
        demo = demo.replace(a, b)
    bible = between(src, '典故都不带进这个世界：\n', '\n要学的是这几样')
    assert bible.count('\n') == 4 and bible.startswith('- 传奇出手'), bible[:30]
    words = between(src, '照同样的办法换。\n', '\n对生人的称呼用名字')
    assert words.count('\n') == 4 and words.startswith('- 称呼和自称'), words[:30]
    for a, b in (('本座、在下（自称）、老夫、', '本座、本尊、在下、小的、小人（自称）、老夫、老朽、老身、老奴、'),
                 ('心法、功法、罡气。', '心法、功法、罡气、剑气、欺身而上、虎口发麻。')):
        assert words.count(a) == 1, a
        words = words.replace(a, b)
    out = tpl
    for k, v in (('@@DEMO@@', demo), ('@@BIBLE@@', bible), ('@@WORDS@@', words)):
        assert out.count(k) == 1, k
        out = out.replace(k, v)
    wr(os.path.join(NEW, '07_正文怎么写.md'), out)
    return out


# ---------------------------------------------------------------- 调子条目
# 歌剧、荒诞只在玩家锁定时用，主提示词里没有它们的写法，条目里自己带。
HOW = {
    '歌剧': '铺陈，呼告，人物对着天、对着一个名字、对着一座城说话，情绪写满，场面往大里摆，一段一个高处。台词可以长，可以排比，专有名称和数目仍然落到实处。',
    '荒诞': '一本正经地讲歪理，人物认认真真地做可笑的事，这一地的规矩被推到头，叙述不笑，读的人笑。不打破第四面墙，不让人物知道自己在故事里。',
}
# 旧条目里还用得上的几句，接在“抓这几样”后面（旧条目里跟现在打架的拿掉了：日常的“常改口”，阴郁的“写账”“短句，少比喻”）
MORE = {
    '日常': '小事写足，严肃的事旁边也有人嫌汤凉了',
    '民谣': '一个意象反复出现，节奏慢；歌和老话按当地的风土起，不照搬别处的',
    '阴郁': '好事也带一层灰；不堆“绝望”这一类形容词，写事',
}
# 格式示范是我们自己那十一段（tone_demo.json，现行的卡也读它，这里不动它，只在整理稿里换）。
# 两处收尾正是「不要的写法」第二类里的冷笔，换掉；段落和 §话 之间照首轮模板空一行。
DEMO_FIX = {
    '阴郁': ('旅伴乙全名把自己那半块饼掰开，推过去一半，没说话。棚外的雨还在下。',
             '旅伴乙全名把自己那半块饼掰开，推过去一半。\n§话｜旅伴乙全名｜平常｜先吃。风一来我就叫你，不会让你多等。'),
    '悬疑': ('老太太没有回答。她把头绳解下来看了看，转身去数崖边剩下的花苞。',
             '老太太没有答话，把头绳解下来看了看，转身去数崖边剩下的花苞。'),
}
ORDER = ['史诗', '冒险', '热血', '权谋', '温情', '悬疑', '日常', '民谣', '阴郁', '歌剧', '荒诞']


def tones():
    demos = json.load(io.open(os.path.join(HERE, '..', '..', '状态栏', '大框', 'tone_demo.json'), encoding='utf8'))
    anch = mk_draft.slots()
    T = {n: (like, bad, grab) for n, like, bad, grab in mk_draft.TONE}
    out = {}
    for n in ORDER:
        like, bad, grab = T[n]
        L = ['# 调子·%s' % n]
        if n in HOW:
            L.append('这一轮的调子里有 %s，就按这一条写（只在玩家锁定时用）。规则、数值、人物和设定不变，只换口气和取材。' % n)
            L.append('怎么写：' + HOW[n])
        else:
            L.append('这一轮的调子里有 %s，就带着这一条。什么场面用、大致怎么写，在主提示词「调子」一节；这里是它落到字句上的做法。' % n)
        L.append('照哪一类文本：《原神》里%s。只学写法，不带进它的人名、地名和情节。' % like)
        if bad:
            L.append('别写成：“%s”' % bad)
        L.append('抓这几样：%s。' % (grab + ('；' + MORE[n] if n in MORE else '')))
        if anch.get(n):
            L.append('原句示范（给你看写法的，不照抄句子）：')
            for _, note, text in anch[n]:
                L.append('- %s%s' % ('（%s）' % note if note else '', text))
        L.append('格式示范（同一处现编的场面，各调子各写一遍。只示口气和记录的写法，地方、人、事不进剧情，也不照着它安排别的戏。人名是占位，按骨架写这一场真在场的人的全名）：')
        demo = demos[n]
        if n in DEMO_FIX:
            assert demo.count(DEMO_FIX[n][0]) == 1, n
            demo = demo.replace(*DEMO_FIX[n])
        L.append(demo.replace('\n', '\n\n'))
        out[n] = '\n'.join(L)
    return out, anch


# ---------------------------------------------------------------- 核对
def system(d):
    return ''.join(rd(p) for p in sorted(glob.glob(os.path.join(d, '[0-9][0-9]_*.md'))))


def fm(t):
    return re.findall(r'`(§[^`\n]*)`', t)


NEED = ['# 输出驱动·骨架', '每轮结算尺度', '# 正文输出档位', '好感十五级', '# 统一运行驱动', '## 玩家主权与防抢话', '# 单轮协议', '**同行**', '## 记忆区', '## 输出入口',
        '【名录与固定名词】', '一次呼吸', '【输出模板·完整版】', '【首轮入局驱动】', '【格式刷新】', '①推演底座', '③正文与行动分支', '④战斗栏', '⑤面板', '⑥成长与伟业', '⑦背包', '⑧角色', '⑨冒险见闻', '⑩记忆', '⑪预载',
        '## 反媚主协议', '## 迷雾协议', '## 世界硬锚', '## 固定名词', '## 检定与命运骰', '## 人怎么说话', '失败输出']
CLASH = ['多半落在叙述上', '路人七嘴八舌的照旧写在段落里', '段短、段多', '西幻长篇的译本', '不靠吐槽', '一场戏里至多一个人说一句具体的好话', '这类开场的话，都写在正文头一段', '短的一两句也成段', '整张表在骨架末尾', '质量闸',
         '必写项', '五种做法', '她看你的眼神',
         '落到新的选择', '可以行动的方向', '或者干脆等玩家定夺', '用的什么兵器或招式', '需要主角回话']
KEEP = ['内容的边界：', '不滥用如记账，账单，清点，认了等常见ai腔调与ai八股。', '（来源说明：这份主提示词有部分写法改自《命定之诗》的配套预设 Prime、Kemini，另参考了 Meowssiah 预设']
MINE = ['头一', '后头', '前头', '里头', '上头', '照旧', '拿掉', '作数', '那一', '照着', '往后']


def check(tone):
    osp, nsp = system(OLD), system(NEW)
    orp, nrp = rd(os.path.join(OLD, '后置词.md')).rstrip('\n'), rd(os.path.join(NEW, '后置词.md')).rstrip('\n')
    ohp, nhp = rd(os.path.join(OLD, '前置词.md')).rstrip('\n'), rd(os.path.join(NEW, '前置词.md')).rstrip('\n')
    R = []
    A = R.append
    A('| 哪一节 | 现行 | 整理稿 | 差 |')
    A('|---|---|---|---|')
    for p in sorted(glob.glob(os.path.join(OLD, '[0-9][0-9]_*.md'))):
        b = os.path.basename(p)
        o, n = len(rd(p)), len(rd(os.path.join(NEW, b)))
        if b.startswith('07'):
            o2 = len(rd(os.path.join(ANCHOR, '07_正文怎么写_改写后.md')))
            A('| %s | %d（加上第五版那四处是 %d） | %d | %+d |' % (b[:-3], o, o2, n, n - o2))
        else:
            A('| %s | %d | %d | %+d |' % (b[:-3], o, n, n - o))
    o5 = len(osp) - len(rd(os.path.join(OLD, '07_正文怎么写.md'))) + len(rd(os.path.join(ANCHOR, '07_正文怎么写_改写后.md')))
    A('| 主提示词合计 | %d（加上第五版那四处是 %d） | %d | %+d |' % (len(osp), o5, len(nsp), len(nsp) - o5))
    A('| 前置词 | %d | %d | %+d |' % (len(ohp), len(nhp), len(nhp) - len(ohp)))
    A('| 后置词 | %d | %d | %+d |' % (len(orp), len(nrp), len(nrp) - len(orp)))
    A('| 十一条调子条目 | %d | %d | %+d |' % (sum(len(v) for v in OLDTONE.values()), sum(len(v) for v in tone.values()), sum(len(v) for v in tone.values()) - sum(len(v) for v in OLDTONE.values())))
    table = '\n'.join(R)

    fo, fn = fm(osp), fm(nsp)
    lost = [f for f in dict.fromkeys(fo) if f not in fn and not any(g.startswith(f + '｜') for g in fn)]
    extra = [g for g in dict.fromkeys(fn) if g not in fo]
    miss = [n for n in NEED if n not in nsp]
    left = [c for c in CLASH if c in nsp + nrp]
    gone = [k for k in KEEP if k not in nsp]
    lines = lambda t: {l for l in t.split('\n') if l.startswith('内容的边界：')}
    same = lines(osp) == lines(nsp)
    heads_o = re.findall(r'^# .+$', osp, re.M)
    heads_n = re.findall(r'^# .+$', nsp, re.M)
    bare = re.sub(r'`[^`\n]*`', '', nsp + nrp + nhp)
    mine_o = {w: re.sub(r'`[^`\n]*`', '', osp + orp + ohp).count(w) for w in MINE}
    mine_n = {w: bare.count(w) for w in MINE}
    moon = [w for w in ('新月', '满月', '残月', '月牙', '弦月', '月亮', '月光') if w in nsp + nrp]
    msg = [
        '格式串：现行 %d 条，整理稿 %d 条，少了 %d 条，新添 %d 条' % (len(set(fo)), len(set(fn)), len(lost), len(extra)),
        '被条目点名的节名和圈号：缺 %s' % (miss or '无'),
        '八个大节的标题和次序：%s' % ('一样' if heads_o == heads_n else '不一样 %s' % heads_n),
        '「内容的边界」那一段：%s' % ('一字不差' if same else '不一样'),
        '用户手改的句子和来源说明：缺 %s' % (gone or '无'),
        '打架的旧句还在的：%s' % (left or '无'),
        '月相字：%s' % (moon or '无'),
        '口头词（反引号以外，现行→整理稿）：' + '、'.join('%s %d→%d' % (w, mine_o[w], mine_n[w]) for w in MINE),
    ]
    for f in lost:
        msg.append('  少：' + f[:120])
    for g in extra:
        msg.append('  添：' + g[:120])
    ok = not lost and not miss and heads_o == heads_n and same and not gone and not left and not moon
    return table, msg, ok


def old_tones():
    """成卡里现行的十一条（照 features_1110.switch_entries 的拼法：标题、一句说明、示范）。只为了算字数。"""
    p = os.path.join(HERE, '..', '..', '..', 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框.json')
    out = {}
    if os.path.exists(p):
        for e in json.load(io.open(p, encoding='utf8'))['prompt']['lorebook']:
            c = e.get('content') or ''
            m = re.match(r'# 调子·(\S+)\n', c)
            if m:
                out[m.group(1)] = c
    return out


OLDTONE = old_tones()


def main():
    build07()
    tone, anch = tones()
    wr(os.path.join(HERE, '世界书_调子.json'), json.dumps(tone, ensure_ascii=False, indent=1) + '\n')
    wr(os.path.join(HERE, '世界书_调子.md'), '\n\n'.join(tone[n] for n in ORDER) + '\n')
    table, msg, ok = check(tone)
    doc = ['# 整理稿：全文（12-12，先读，没进卡）', '',
           '先看同目录的 `说明_先看这一页.md`。这一份是整理以后的全文，次序是：前置词、主提示词八节、后置词、十一条调子条目。', '',
           '## 字数', '', table, '', '## 核对', ''] + ['- ' + m if not m.startswith('  ') else '  - ' + m.strip() for m in msg] + ['']
    doc += ['---', '', '## 前置词（贴在玩家每条消息前面）', '', rd(os.path.join(NEW, '前置词.md')).strip(), '', '---', '', '## 主提示词', '']
    for p in sorted(glob.glob(os.path.join(NEW, '[0-9][0-9]_*.md'))):
        # 全文里把各节的标题降两级，手机上读起来不乱
        t = re.sub(r'^(#{1,3}) ', lambda m: '#' * (len(m.group(1)) + 2) + ' ', rd(p).strip(), flags=re.M)
        doc += [t, '']
    doc += ['---', '', '## 后置词（贴在玩家每条消息后面）', '', rd(os.path.join(NEW, '后置词.md')).strip(), '', '---', '', '## 配套的世界书：十一条调子条目', '',
            '触发照旧：玩家锁定了这一种，或者上一轮 §推演｜0 的调子格里有它，就带这一条；头一轮带冒险。', '']
    for n in ORDER:
        doc += [re.sub(r'^# ', '### ', tone[n]), '']
    wr(os.path.join(HERE, '整理稿_全文.md'), '\n'.join(doc))
    # 说明页的数字从这里填
    note = rd(os.path.join(HERE, '说明_模板.md'))
    for k, v in (('@@SP@@', len(system(NEW))), ('@@RP@@', len(rd(os.path.join(NEW, '后置词.md')).rstrip('\n'))),
                 ('@@HP@@', len(rd(os.path.join(NEW, '前置词.md')).rstrip('\n'))), ('@@TONE@@', sum(len(v) for v in tone.values()))):
        assert note.count(k) == 1, k
        note = note.replace(k, str(v))
    wr(os.path.join(HERE, '说明_先看这一页.md'), note)
    print(table)
    print('\n'.join(msg))
    print('调子条目：', {n: len(tone[n]) for n in ORDER})
    print('都过了' if ok else '有没过的，看上面')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
