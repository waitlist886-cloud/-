#!/usr/bin/env python3
# 模组「时刻」的世界书条目（sk_mod.py 调 entries()）。
#   一条常亮的核心规矩（下面 CORE）；五张小单子（月银纪、纷争纪、山铜纪、前传、此刻，局在那一纪就醒，只给模型）；
#   二十六条时刻条（带另一支年份窗的四条各多一条抄件）（年份窗和地方词同在一条消息里才醒，照 底稿/时刻/交稿/ 五份稿子末行的「条目设置」转）。
# 改时刻条改 底稿/时刻/交稿/<纪>.md，再跑 sk_mod.py。交稿里的（★）和 > 起头的行不进条目。
#   python -I -X utf8 底稿/时刻/sk_lore.py        列每一条醒在哪、多长
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['月银纪', '纷争纪', '山铜纪', '前传_上', '前传_下与此刻']

CORE = '''# 时刻（模组）
【调用】一直在。装了这一卷，这一局的历史分三层走。下面的规矩排在各纪常驻里“玩家插了手就顺着改动走，不回头硬凑正史”那一句前头，那一句照旧管大势和涟漪。

**时刻。** 少数几件事，世界早就记住了。它们到了时候就会来，谁在场都一样。各纪有哪几件，照那一纪的时刻条。
- 时刻的周围可以乱。经手的人不在了，世界换一个人。路断了，世界换一条路。早几年晚几年、换一处地方都行，那件事照样落下来。每一条时刻里写着哪些是定的，哪些是活的，周围乱了怎么补位。
- 你不替世界改时刻。没有主角动手，时刻照条目里定的那几样发生。世上的人改不了它，也没有人说得出为什么。
- 主角改得了。主角是桌上没有摆出来的那一张，不在册子上。要改一处时刻，三样都要齐。人在那一刻的现场，明说了或者明摆着是冲这件事来的，做成那一条改刻一栏里写的那件事。顺手做的、不知情做的、隔着几百里做的都不算，落到补位里。
- 改成了，是一件世界认了的伟业，照伟业结算。往后照那一条改了以后一栏走，别的时刻照旧。

**大势。** 一国的兴亡，一场仗的输赢，一个人的生死。主角花力气掰得动，照各条主线玩家能改那一栏走。掰动了的后果留在这一纪、这一片地方，后面的时刻不因为它挪动。

**涟漪。** 主角随手做的事，救一个路人、多杀一头兽、帮一家店、改一个人的主意这一类。这些都作数，救下的人照活着写，往后碰上还认得他。可它们不往上连，不拿一件小事当理由，把大势和时刻写歪。主角没有冲着去的事，不因为他路过就变了样。

**后世的人。** 后面几纪有名有姓的人照旧出生，照旧是那个人，带着那颗命星。主角搅动了他的祖上、他的故乡、他成名的那件事，世界换一条路把他送到，换一户人家，换一处地方，成名换一件分量一样的事。只有主角明着冲这个人去，才照大势算。

**兆头。** 一处时刻近了，同一片地方会有兆头，正文里写，不解释。影子比日头该投的地方偏一点，水声晚半拍，远处山头上站着一个看不清脸的人，有人说出一句预言，都是这一类。世上的人不知道什么是时刻，他们只觉得这一天不对。越近越重，一年以内是一两笔，一个月以内人人都觉出不对，到了跟前，整片地方像在屏着一口气。

**近了的三段。** 一处时刻从远到近分三段，每一段头一回到的那一轮写一行（写法在下面「记一笔」），正文跟着加重。
- 兆：主角所在的地方有一处时刻在一年以内。正文里写一两笔兆头。
- 近：离那一刻一个月以内，或者主角走进了它落下来的那一片的当中。兆头人人都看得见了。这一轮让一个人说出一句预言、一句老话或者一段梦，暗暗指着那一条改刻一栏里的路，不说破。
- 将临：它下一轮就要落下来，或者这一轮末尾它已经到了眼前。正文写到它落下来以前那一口气就停，风停在半空，钟摆停了一拍，火苗立住不动，远处有人翻过一张牌，照那一条的兆头写。把这一刻交给主角，分支里至少一条直冲它去。玩家点了别的，下一轮照常让它落下来。
这三段只给小单子上的时刻。主角不在那一片的，不写近和将临，它落下来的那一轮照旧写临，末一格写 主角 不在场。

**大势的岔口。** 主线写着玩家能改的那一拍就在眼前，或者一个有名有姓的人的生死、一场仗的输赢、一国的兴亡这一轮就要定下来，正文停在定下来以前，写一行分歧（写法在下面「记一笔」）。一轮至多一处。寻常的选择、买卖、赶路、一场小仗都不算。

**分支的记号。** 直冲一处时刻、照改刻那一栏去做的那一条分支，末尾带〔刻〕。掰得动眼下这一处大势的那一两条分支，末尾带〔势〕。记号写在那一条的最末，前头不空格，别的分支不带。分支的字照常写主角做什么，记号已经替它说了这一条冲着什么去，字里不写改刻、时刻、大势、分歧这几个词。

**记一笔。** 平时不写。有事的那一轮在 §记忆 前头写，照下面的样子，一轮至多三行。
- `§MOD｜时刻｜兆｜刻名｜兆头一句`：兆那一段头一回到的那一轮。
- `§MOD｜时刻｜近｜刻名｜还有多久｜兆头一句`：近那一段头一回到的那一轮。还有多久写 还有十二日、还有两个月 这样的话。
- `§MOD｜时刻｜将临｜刻名｜纪年｜就要落下来的是什么，一句`：将临的那一轮。
- `§MOD｜时刻｜临｜刻名｜纪年｜落下来的是什么，一句｜主角 在场`：它落下来的那一轮，末一格写 主角 在场 或者 主角 不在场。
- `§MOD｜时刻｜过｜刻名｜如常｜一句`：过了以后的那一轮，第三格写 如常、补位、改写 三样之一。
- `§MOD｜时刻｜分歧｜题｜这一下掰得动什么，一句`：大势的岔口到了眼前的那一轮。题八个字以内。
- `§MOD｜时刻｜世界线｜大势 一句｜改写 一句`：主角掰动了大势或者改了刻的那一轮。只掰动了大势的只写大势那一格，只有涟漪的那一轮不写这一行。
刻名照时刻条标题竖线后头那几个字写。这一轮你看得到哪一处时刻的条目（写着刻、定的、活的那几栏），就是它的年份到了、话里又说到了它那一片地方，照主角离那一刻多远、人在不在那一片，看该到哪一段。
改写那一格只给这一纪小单子上的时刻。名单以外的事，哪怕是歌里唱的、史书里记的大事，主角掰动了也只算大势，写在大势那一格。
写了世界线这一行的那一轮，记忆区里同一轮照下面「世界线的册子」添一行，掰动的是大势就添大势，改成了时刻就添改写。这张牌只在这一轮看得见，往后靠记忆区那一行记着。

**世界线的册子。** 主角留下的改动记在记忆区，一件一行，接在 核心 那一类后头、已完成 前头。装了这一卷，记忆区的次序就是 修正→短期→未结因果→长期→核心→世界线→已完成，世界线这一类有行的时候，跟别的类一样每一轮照抄，不漏写，不并进长期。
- `§记忆｜世界线｜改写｜刻名｜纪年，地点｜一句`：主角改成了一处时刻。
- `§记忆｜世界线｜补位｜刻名｜纪年，地点｜一句`：一处时刻的周围叫主角搅动了，世界换了人或者换了路。
- `§记忆｜世界线｜大势｜题｜纪年，地点｜一句`：主角掰动了一处大势。
- `§记忆｜世界线｜涟漪｜题｜纪年，地点｜一句`：主角随手做的事里，叫一个有名字的人或者一处叫得出名字的地方变了样的那一件。
题是你给这件事起的短名，八个字以内。一句写正史里本来怎样、这一局成了怎样，人名地名写全，四十字上下，不用箭头，不用竖线。
每一轮先把上一轮的这几行原样抄下来，这一轮新有的添在末尾，一轮至多添两行。改写、补位、大势一直留着，不合并，不删。涟漪至多留十行，满了再添，就把最早的一行并进题叫 早先 的那一行，那一行纪年地点写 更早，一句里只留各件事的人名和地名，用顿号隔开。买卖、赶路、寻常的打斗、没有留下名字的事不算涟漪。一行也没有的时候不写这一类。
往后的轮次照这几行写。记着活下来的人照活着写，再碰上还认得主角，改了样的地方照改了的样子写。

玩家的口令有两个。【世界线】这一轮是功能命令轮。`§功能｜世界线` 空一行以后，头一行写 `〔刻盘〕纪名｜刻 n｜过 n｜改写 n`，三个数照这一纪的小单子数，是这一纪一共几处时刻、到今天过了几处、主角改写了几处。接着把记忆区里世界线那几行一行一行列出来，写成 `〔改写〕刻名｜纪年，地点｜一句`，〔补位〕〔大势〕〔涟漪〕同样。一行也没有就写 `〔如常〕这一局还照正史走`。末尾给一个代码块，头一行 `〔世界线〕纪名｜今天的纪年`，下面把改写、补位、大势各抄一行，写成 `改写｜刻名｜纪年，地点｜一句`，行首不带〔〕，涟漪不抄。这个代码块是能贴进别的局的凭证。【时刻：关】这一局不用这一卷，照常驻原来的走，记忆区里世界线那几行照旧抄着，【时刻：开】接着用。

读进来的旧档、接续的旅印里带着〔世界线〕凭证的，照它改过的走，对着那几处时刻看改了以后一栏，并把凭证里的每一行抄成记忆区里世界线的行。旧档长期记忆里开头写着〔世界线〕的条，也挪成这样的行。没有带的照正史。
'''

NUM = r'[0-9]'


def _same_len(a, b):
    """a、b 位数一样的两个数，回一组不带括号的写法，合起来正好认 a 到 b"""
    if a == b:
        return [a]
    if len(a) == 1:
        return ['[%s-%s]' % (a, b)]
    if a[0] == b[0]:
        return [a[0] + x for x in _same_len(a[1:], b[1:])]
    n = len(a) - 1
    out = []
    lo, hi = int(a[0]), int(b[0])
    if a[1:] != '0' * n:
        out += [a[0] + x for x in _same_len(a[1:], '9' * n)]
        lo += 1
    tail = None
    if b[1:] != '9' * n:
        tail = [b[0] + x for x in _same_len('0' * n, b[1:])]
        hi -= 1
    if lo <= hi:
        out.append(('%d' % lo if lo == hi else '[%d-%d]' % (lo, hi)) + r'\d' * n)
    return out + (tail or [])


def range_alts(lo, hi):
    out = []
    for n in range(len(str(lo)), len(str(hi)) + 1):
        a, b = max(lo, 10 ** (n - 1)), min(hi, 10 ** n - 1)
        if a <= b:
            out += _same_len(str(a), str(b))
    return out


def year_rx(era, lo, hi, tail=True):
    """底座上「纪元：某纪 n 年」落在 lo 到 hi 的正则（不带两头的斜线）。元年那一个月照本体的规矩归前一纪：山铜纪元年算纷争纪，迷宫纪元年算山铜纪"""
    alts = (['元'] if lo <= 1 and era in ('月银纪', '纷争纪') else []) + range_alts(max(lo, 1 if era in ('月银纪', '纷争纪') else 2 if era == '迷宫纪' else 1), hi)
    body = '%s(?:%s)年' % (era, '|'.join(alts))
    if era == '纷争纪' and hi >= 11034 and tail:
        return '纪元：(?:%s|山铜纪元年)' % body
    if era == '山铜纪' and hi >= 947 and tail:
        return '纪元：(?:%s|迷宫纪元年)' % body
    return '纪元：' + body


ERA_ON = {      # 局在这一纪就醒（小单子用），照本体各纪常驻的门
    '月银纪': '/纪元：月银纪/', '纷争纪': '/纪元：(?:纷争纪|山铜纪元年)/', '山铜纪': '/纪元：(?:山铜纪(?!元年)|迷宫纪元年)/',
    '前传': r'/纪元：迷宫纪(?:[2-9]|[1-9]\d|[1-9]\d\d|1000)年|纪元：迷宫纪｜开局时段：/', '此刻': r'/纪元：迷宫纪(?:100[1-9]|10[1-9]\d)年/',
}
LISTS = {'这一纪的刻': None, '前传这一千年的刻': '前传', '此刻这一局的刻': '此刻'}       # 小单子的标题


def words_rx(ws):
    return '/' + '|'.join(re.escape(w).replace('\\·', '·') for w in ws) + '/'


def parse(name):
    s = io.open(os.path.join(HERE, '交稿', name + '.md'), encoding='utf-8').read().replace('\r\n', '\n')
    out = []
    for blk in re.split(r'^## ', s, flags=re.M)[1:]:
        head, _, rest = blk.partition('\n')
        m = re.match(r'(月银纪|纷争纪|山铜纪|迷宫纪)·时刻｜(.+)$', head.strip())
        assert m, head
        st = re.search(r'^> 条目设置：(.*)$', rest, re.M)
        assert st, head
        body = '\n'.join(l for l in rest.split('\n') if not l.startswith('>')).replace('（★）', '').strip()
        body = re.sub(r'\n{3,}', '\n\n', body)
        out.append({'era': m.group(1), 'name': m.group(2), 'title': head.strip(), 'body': body, 'set': st.group(1)})
    return out


def branches(e):
    """回 [(年份正则或 None, 地方词表或 None)]。None 的年份正则是「局在这一纪就醒」"""
    if e['name'] in LISTS:
        return [(ERA_ON[LISTS[e['name']] or e['era']], None)]
    st = e['set']
    m = re.match(r'年份窗 (\d+) 到 (\d+)', st)
    assert m, (e['title'], st)
    w = re.search(r'地方词：([^；。]+)', st)
    assert w, (e['title'], st)
    NEXT = {'纷争纪': '山铜纪', '山铜纪': '迷宫纪'}
    more = list(re.finditer(r'另一支：(月银纪|纷争纪|山铜纪|迷宫纪) ?(元年|\d+)(?: ?年| ?到 ?(\d+) ?年|)，词：([^；。]+)', st))
    # 另一支单认下一纪元年的：主支不再顺带认那一个月，免得同一条醒两份
    own = any(b.group(1) == NEXT.get(e['era']) and b.group(2) == '元年' and not b.group(3) for b in more)
    lo, hi = int(m.group(1)), int(m.group(2))
    out = [('/' + year_rx(e['era'], lo, hi, tail=not own) + '/', [x.strip() for x in w.group(1).split('、') if x.strip()])]
    covered = not own and ((e['era'] == '纷争纪' and hi >= 11034) or (e['era'] == '山铜纪' and hi >= 947))       # 主支已经认了下一纪元年
    for b in more:
        era, a, bhi, ws = b.groups()
        ws = [x.strip() for x in ws.split('、') if x.strip()]
        first = 1 if era in ('月银纪', '纷争纪') else 2
        if a == '元年' and not bhi:
            yr = '/纪元：%s元年/' % era
        elif a == '元年':
            skip = covered and era == NEXT.get(e['era'])
            yr = '/纪元：%s(?:%s)年/' % (era, '|'.join(([] if skip else ['元']) + range_alts(first, int(bhi))))
        else:
            yr = '/' + year_rx(era, int(a), int(bhi)) + '/'
        out.append((yr, ws))
    return out


def entry(content, trig, ttype='OR', depth=2, prio=7830):
    return {'enabled': True, 'triggerWords': trig, 'triggerWordsType': ttype, 'blackListWords': [], 'blackListWordsType': 'OR',
            'folder': '94·时刻', 'priority': prio, 'probability': 100, 'scanDepth': depth, 'triggerRange': ['user', 'assistant'],
            'impactRange': ['system'], 'contentMethod': 'single', 'content': content.strip()}


def all_parsed():
    return [e for n in FILES for e in parse(n)]


def list_counts(es):
    """每张小单子管几处时刻：它后头、下一张小单子前头的时刻条数。回 {小单子的标题: 几处}"""
    out, cur = {}, None
    for e in es:
        if e['name'] in LISTS:
            cur = e['title']
            out[cur] = 0
        elif cur:
            out[cur] += 1
    return out


def entries():
    out = [entry(CORE, ['/^/'], depth=1, prio=7850)]
    es = all_parsed()
    cnt = list_counts(es)
    for e in es:
        text = '# ' + e['title'] + '\n' + e['body']
        if e['title'] in cnt:      # 【世界线】那一轮的刻盘要这个数
            text += '\n- 这张单子上一共 %d 处时刻，【世界线】那一轮的刻盘照这个数写。' % cnt[e['title']]
        for yr, ws in branches(e):
            if ws is None:
                out.append(entry(text, [yr], 'OR', 2, 7840))
            else:
                out.append(entry(text, [yr, words_rx(ws)], 'AND', 2, 7830))
    return out


def names():
    """时刻条的刻名（显示那一头认它）"""
    return [e['name'] for e in all_parsed() if e['name'] not in LISTS]


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tot = 0
    for x in entries():
        t = x['content'].split('\n')[0]
        tot += len(x['content'])
        print('%-4s %5d字｜%s｜%s' % (x['triggerWordsType'], len(x['content']), t, '  且  '.join(w[:110] for w in x['triggerWords'])))
        for w in x['triggerWords']:
            re.compile(w.strip('/'))
    print(len(entries()), '条，合计', tot, '字')
