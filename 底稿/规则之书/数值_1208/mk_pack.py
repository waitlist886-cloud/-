"""12-08 数值第三版进卡以后，规则之书里跟着改的四条（三条重写、一条新添）交 Gemini 写的活。
  python -I -X utf8 底稿/规则之书/数值_1208/mk_pack.py          出 派活.md
  python -I -X utf8 底稿/规则之书/数值_1208/mk_pack.py splice   把 成稿_定稿.md（没有就 成稿_gemini.md）里的四条换进 成稿/b04_规矩_做事.md
口气和栏目照 write.py 的 BRIEF。材料是底卡洗稿层里改过的那几条原文，裁定锁和给主持的话拿掉。
"""
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.normpath(os.path.join(HERE, '..'))
ROOT = os.path.normpath(os.path.join(BOOK, '..', '..'))
sys.path.insert(0, BOOK)
sys.dont_write_bytecode = True
NL = chr(10)
B04 = os.path.join(BOOK, '成稿', 'b04_规矩_做事.md')
NAMES = ['血、蓝、体力和架势', '攻击和防御怎么算', '一招出几成力']


def wash(num):
    for p in glob.glob(os.path.join(ROOT, '底卡洗稿', '批次_*.md')):
        s = io.open(p, encoding='utf-8').read()
        m = re.search('^## #%d ' % num, s, re.M)
        if m:
            a = s.index('````' + NL, m.end()) + 5
            b = s.index(NL + '````', a)
            t = s[a:b]
            i = t.find('## 裁定锁')
            if i < 0:
                i = t.find('**裁定锁')
            return t[:i].rstrip() if i > 0 else t
    raise SystemExit('找不到 #%d' % num)


def cut(t, a, b=None):
    i = t.index(a)
    j = t.index(b, i) if b else len(t)
    return t[i:j].rstrip()


def sections(path):
    s = io.open(path, encoding='utf-8').read()
    out, cur = [], None
    for ln in s.split(NL):
        if ln.startswith('## '):
            cur = [ln[3:].strip(), []]
            out.append(cur)
        if cur is not None:
            cur[1].append(ln)
    return [(n, NL.join(b).rstrip() + NL) for n, b in out]


def pack():
    import write as W
    brief = W.BRIEF
    brief = brief[:brief.index('器物那一层另用这个样子')].rstrip() + NL + NL + cut(brief, '## 口气', '## 标着扩展包的条') + NL + NL + cut(brief, '## 两条样稿', '## 别的')
    old = dict(sections(B04))
    t140, t147, t148, t149 = wash(140), wash(147), wash(148), wash(149)
    t566 = wash(566)
    names = W.all_names() if hasattr(W, 'all_names') else []
    doc = [brief, '', '# 这一回的活（12-08）', '',
           '卡里的数值规矩 12-08 改了一轮，书里有两条要照新规矩重写，另添一条新的。一共三条，照上面“一条的样子”写，写进指定的那一个文件，次序照下面。',
           '每一条都附了卡里现行的原文（就是出处）。原文是写给主持游戏的 AI 看的，你要把它讲成给玩家看的话：这东西是什么、玩的时候怎么算、对你有什么用。数一个不许改，原文里没有的数不许写。',
           '重写的两条另附了书里现在的旧稿。旧稿里没变的部分（表、讲法、例子的写法）可以照留，变了的地方照新原文改。旧稿跟新原文打架的，以新原文为准。',
           '', '这一轮改了什么，先看一遍：',
           '- HP 和架势的上限，照公式算完以后再乘“位阶容器”和“职业底子”。位阶越高、职业越好的人越厚。SP、MP 不乘。',
           '- 护甲从“直接减”改成“按比例挡”，挡多少看出手的人是哪一阶。法术另过“术防”。',
           '- 身上写着“受到的伤害减少百分之几”的能力，几条加在一起算（原来只取最高的一条），叫“守”。',
           '- 出手不再乘“位阶差”那个系数。位阶的差距都落在两边的面板上：对面的条更厚、甲挡得更多、高品阶的兵器在位阶不够的人手里只亮一截。',
           '- 一招可以只出几成力，也可以超限。一招用足要花的资源照位阶涨（印的数乘 1 到 6），可资源上限涨得更快，位阶越高一条资源放得出越多下。',
           '']
    doc += ['## 要写的条目', '']
    doc += ['### 第一条：血、蓝、体力和架势（重写）', '',
            '提示：公式那张表照留，后头添“容器”这一层，位阶容器和职业底子各列一张小表。讲清楚转职、突破的时候这两条会整条变厚。架势、破防、处决那两段旧稿的讲法可以照留，处决那一句添上“对方的守照算”。例子用原文里英雄 LVL 160 的那一个，或者留启源那一个再补一句英雄的。',
            '', '出处 #140（原文）：', '', '```', cut(t140, '### 2. 资源上限', '### 4. 输出纪律'), '```', '',
            '出处 #148（原文）：', '', '```', cut(t148, '## 一、每个能打的东西都有三条槽', '## 七、写法纪律'), '```', '',
            '书里现在的旧稿：', '', '```', old['血、蓝、体力和架势'].rstrip(), '```', '']
    doc += ['### 第二条：攻击和防御怎么算（重写）', '',
            '提示：先讲出手那一边六样相乘（末一样从“位阶差”换成“出力”，出力怎么用指到“一招出几成力”那一条，这里一句带过），再讲落到对方身上的次序：闪避、护甲或术防、守、架势。护甲按比例挡的那个 K 列成一行。兵器和甲“认人”那一张表要有。例子用原文里“算例一”那一个，数照抄。旧稿里的格挡、要害、偷袭、激战那几句照留。',
            '', '出处 #147（原文）：', '', '```', t147, '```', '',
            '出处 #149（原文，节选）：', '', '```', cut(t149, '## 一、一次攻击怎么算', '## 三、“激战”怎么推'), '```', '',
            '书里现在的旧稿：', '', '```', old['攻击和防御怎么算'].rstrip(), '```', '']
    doc += ['### 第三条：一招出几成力（新添）', '',
            '提示：这是新规矩，玩家头一回见。讲四样：一招“用足”要花多少（印的消耗乘位阶档数，面板上写的已经是用足的数）；收着打（出几成力花几成，法术看控制魔法、战技看武器熟练度，五档各能收到多细列成表）；超限（打几倍花几倍的平方，两倍起要攒，安全线看魔力极限列成表，过线没有顶、落反噬）；资源不够拿命垫。别名给上 出力｜用足｜收着打｜超限｜蓄力｜垫命｜燃尽｜控制魔法｜魔力极限 里合适的几个。末了用一两句说这对玩家意味着什么：位阶越高打得越久，放完大招不会马上没力气，可超限落了空资源就真没了。不要评价好坏。',
            '', '出处 #149 ⑥（原文）：', '', '```', cut(t149, '⑥ 出力', '### 对方那一侧'), '```', '',
            '出处 #566（原文，节选）：', '', '```', t566[-900:], '```', '',
            '出处 #140、#115（一招花得轻不轻）：一招用足的消耗只照位阶档数涨（启源 1、共鸣 2、灵格 3、极境 4、英雄 5、传奇 6），资源上限跟着六维和等级涨得快得多，所以位阶越高，同一招占资源的比例越小。', '']
    if names:
        doc += ['## 全书条目名单（“相关”只能从这里挑，另可以写 一招出几成力）', '', '｜'.join(names), '']
    doc += ['## 交稿', '', '写进 底稿/规则之书/数值_1208/成稿_gemini.md 这一个文件，三条，次序照上面，每条以“## 条名”起头，八栏齐全。别的文件不读、不改，不许运行任何终端命令。写完只回一句“写好了”。', '']
    io.open(os.path.join(HERE, '派活.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(doc))
    print('写了 派活.md', sum(len(x) for x in doc), '字')


def splice():
    src = os.path.join(HERE, '成稿_定稿.md')
    if not os.path.exists(src):
        src = os.path.join(HERE, '成稿_gemini.md')
    new = dict(sections(src))
    miss = [n for n in NAMES if n not in new]
    assert not miss, miss
    secs = sections(B04)
    head = io.open(B04, encoding='utf-8').read()
    head = head[:head.index('## ')]
    out, done = [head], set()
    for n, body in secs:
        if n in new:
            out.append(new[n].rstrip() + NL + NL)
            done.add(n)
            if n == '攻击和防御怎么算' and '一招出几成力' not in dict(secs):
                out.append(new['一招出几成力'].rstrip() + NL + NL)
                done.add('一招出几成力')
        else:
            out.append(body.rstrip() + NL + NL)
    assert done == set(NAMES), done
    io.open(B04, 'w', encoding='utf-8', newline=NL).write(''.join(out).rstrip() + NL)
    print('换进了', os.path.basename(src), '→ b04：', '、'.join(sorted(done)))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    (splice if 'splice' in sys.argv else pack)()
