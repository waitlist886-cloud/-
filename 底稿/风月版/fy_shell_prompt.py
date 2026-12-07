# 风月四张外壳的提示词（11-25）。照四纪大框主提示词的源稿（底稿/状态栏/大框/主提示词/，prompt_src.py 读的那一套）出风月的切法：
#   风月的提示词分在前置提示（pre_pt）、前置词（ptx）、后置词（posttxt）和几条常驻世界书里。照 11-04 的切法：
#   01 角色声明那一大节进 pre_pt；02 统一运行驱动、03 骨架、04 单轮协议、05 正文输出档位、06 固定名词各一条常驻世界书
#   （钥匙是一条怎么都中的正则，范围玩家加回复，文件夹 00·核心运行，次序和深度照线上那张卡原来那五条）。
#   这一纪的常驻（日里那边靠底座上的纪元叫醒的那一条）也在这里：
#     月银纪、纷争纪、山铜纪、迷宫纪前传、迷宫纪此刻五张各只有一纪（一局），常驻直接做成怎么都中的一条；
#     （迷宫纪原来是一张，前传和 1001 年两局，两份常驻各认各的年份，钥匙 KEY_PRE、KEY_1001 留着，11-25 夜拆成两张以后不用了，自验照跑。）
#   单纪的卡里说别纪的那几句照这一张改（EDITS），一处对不上就停。日里的源稿这里不改。
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BIG = os.path.join(ROOT, '底稿', '状态栏', '大框')
if BIG not in sys.path:
    sys.path.insert(0, BIG)
sys.dont_write_bytecode = True
import prompt_src as PSRC        # noqa: E402
import prompt_stage2 as S2       # noqa: E402

GROUP = '00·核心运行'
ALWAYS = ['[\\s\\S]+', '[\\s\\S]{1,}', '[\\s\\S]{2,}', '[\\s\\S]{2,}', '[\\s\\S]{5,}']      # 线上那张卡五条常驻原来的钥匙，照旧
# 五条常驻：（源稿文件名的头两位，标题开头，次序，深度）
CONST = [('02', '# 统一运行驱动', 18, 1), ('03', '# 输出驱动·骨架（常驻·内部规格）', 24, 1), ('04', '# 单轮协议（承接·口径）', 48, 2),
         ('05', '# 正文输出档位（常驻·三档）', 49, 2), ('06', '# 固定名词（常驻·四纪通用）', 66, 2)]
ERA_NAME = {'moon': '月银纪', 'strife': '纷争纪', 'bronze': '山铜纪', 'pre': '迷宫纪前传', 'maze': '迷宫纪1001年'}
# 这一张卡没给凭证、上文也没有底座的局照哪里开（照日里那张卡输入框菜单里的开局口令）
DEFAULT_OPEN = {'moon': '月银纪1690年、万兽·焚原那一段', 'strife': '纷争纪元年、执式者那一段', 'bronze': '山铜纪2年、雨城清查那一段', 'pre': '迷宫纪2年、寻人那一段'}

# ---- 迷宫纪那一张：两份常驻各认各的年份。风月的钥匙是一条 RE2 正则，没有黑名单、不认前后顾 ----
# 前传：凭证头一行或者回复的底座上，纪元是迷宫纪 2 到 1000 年；前传的凭证也有只写“纪元：迷宫纪｜开局时段：”不带年份的
KEY_PRE = '纪元：迷宫纪(?:[2-9]|[1-9]\\d|[1-9]\\d\\d|1000)年|纪元：迷宫纪｜开局时段：'
# 1001 年：回复的底座（新记法带「纪元：」，旧 HTML 状态栏是 hud-meta"> 和 <br> 后头）或者凭证头一行，纪元是迷宫纪 1001 年以后；
# 再加老建档页的凭证（头一行没有「纪元：」，认「命途已确认」）。日里那边拿黑名单挡掉同一条消息里带着别的纪元的凭证，
# 这里写成“从头到「命途已确认」中间没出现过「纪元：」”：三个状态的自动机展开成的式子，RE2 认。
_NO_ERA = '(?:[^纪]|纪+(?:元纪+)*(?:[^纪元]|元[^纪：]))*(?:纪+(?:元纪+)*元?)?'
KEY_1001 = '(?:<br>|hud-meta">|纪元：|§底座｜)迷宫纪(?:100[1-9]|10[1-9]\\d|1[1-9]\\d\\d)年|^' + _NO_ERA + '命途已确认'
HEAD_PRE, HEAD_1001 = PSRC.HEAD_PRE, PSRC.HEAD_1001
HEADS = dict(S2.HEADS, **{'迷宫纪1001年': HEAD_1001})


def once(s, a, b, what=''):
    assert s.count(a) == 1, ('对不上', what, s.count(a), a[:60])
    return s.replace(a, b)


def edits(card_key):
    """主提示词里说别纪的那几句，照这一张卡改。返回 [(哪一节, 说明, 原句, 新句)]"""
    A = '下面每一行的样子照迷宫纪1001年写。别的纪里哪几行的栏写法不一样（日期、潮汐、地点、旅印和钱、职业、路、立绘、任务名、委托的档、日报），照那一纪的常驻，名目和栏序不变。'
    B = '凭证没写纪元、上文也没有底座的局，照迷宫纪1001年开）'
    C = '月银纪、纷争纪早年没有命路的局，几项里照那一纪的叫法写（法门、兵器加风格），栏不变。'
    D = '别处说的【名录与固定名词】指迷宫纪1001年常驻里的那一节，别的纪的局没有这张表。'
    E = '别的四纪的旅伴条、凡世至强条里写的专属羁绊只是章名'
    F = '玩家点一下就填进输入框，所以写成他会说的那句话'
    out = [('03', '分支点不了', F, '玩家照着说或者自己改，所以写成他会说的那句话')]
    if card_key == 'now':
        # 此刻那一张只有 1001 年那一局：骨架的例子本来就照它写，说别纪的半句拿掉；“没写纪元的局照 1001 年开”照旧
        out += [('03', '骨架开头', A, '下面每一行的样子照迷宫纪1001年写，这一张卡的局就在迷宫纪1001年以后。'),
                ('03', '没有命路的局', C, ''),
                ('06', '名录', D, '别处说的【名录与固定名词】指迷宫纪1001年常驻里的那一节。'),
                ('02', '羁绊章名', E, '这一纪的旅伴条、凡世至强条里写的专属羁绊只是章名')]
    elif card_key == 'maze':
        out += [('03', '骨架开头', A, '下面每一行的样子照迷宫纪1001年写。迷宫纪前传（迷宫纪2年到1000年）的局里哪几行的栏写法不一样（日期、潮汐、地点、旅印和钱、职业、路、立绘、任务名、委托的档、日报），照前传的常驻，名目和栏序不变。'),
                ('03', '没有命路的局', C, ''),
                ('06', '名录', D, '别处说的【名录与固定名词】指迷宫纪1001年常驻里的那一节，前传的局没有这张表。'),
                ('02', '羁绊章名', E, '前传的旅伴条、凡世至强条里写的专属羁绊只是章名')]
    else:
        n = ERA_NAME[card_key]
        out += [('03', '骨架开头', A, '下面每一行的样子是照迷宫纪1001年举的例。这一张卡的局在%s，哪几行的栏写法不一样（日期、潮汐、地点、旅印和钱、职业、路、立绘、任务名、委托的档、日报），照%s的常驻，名目和栏序不变。' % (n, n)),
                ('03', '没写纪元的局', B, '凭证没写纪元、上文也没有底座的局，照%s开）' % DEFAULT_OPEN[card_key]),
                ('03', '没有命路的局', C, {'moon': '这一纪没有命路，几项里照这一纪的叫法写（法门、兵器加风格），栏不变。',
                                         'strife': '纷争纪早年没有命路的局，几项里照这一纪的叫法写（法门、兵器加风格），栏不变。', 'bronze': '', 'pre': ''}[card_key]),
                ('06', '名录', D, '别处说的【名录与固定名词】是迷宫纪1001年那一局的表，这一张卡里没有。'),
                ('02', '羁绊章名', E, '这一纪的旅伴条、凡世至强条里写的专属羁绊只是章名')]
    return out


def resident_from_card(rili_card, era):
    head = HEADS[{'moon': '月银纪', 'strife': '纷争纪', 'bronze': '山铜纪', 'pre': '迷宫纪前传'}[era]]
    hit = [e for e in rili_card['prompt']['lorebook'] if (e.get('content') or '').startswith(head + '\n')]
    assert len(hit) == 1, (era, len(hit))
    return hit[0]['content']


CALL = {   # 单纪的卡：常驻头上【调用】那一行说“凭证里写着……就是这一局”的话换掉（这一张卡每一轮都用）。认不出原句就不动，记一笔
    'moon': (r'^【调用】局在月银纪的每一轮都用。[^\n]*?就是这一局。', '【调用】这一张卡只有月银纪，每一轮都用。'),
    'strife': (r'^【调用】局在纷争纪的每一轮都用。[^\n]*?就是这一局。', '【调用】这一张卡只有纷争纪，每一轮都用。'),
    'bronze': (r'^【调用】局在山铜纪的每一轮都用。[^\n]*$', '【调用】这一张卡只有山铜纪，每一轮都用。山铜纪从2年萌芽月起，元年那一个月是纷争纪的最后一个月，在纷争纪那一张卡里。'),
    'pre': (r'^【调用】局在迷宫纪前传的每一轮都用。[^\n]*$', '【调用】这一张卡只有迷宫纪前传，每一轮都用。前传从迷宫纪2年萌芽月起，元年那一个月是山铜纪的最后一个月，在山铜纪那一张卡里；'
            '前传写到1000年为止，§底座 的纪元到了迷宫纪1001年以后是底卡写的那一局，在迷宫纪1001年那一张卡里。'),
}


def entry(key, value, sort, depth):
    return {'group': GROUP, 'match_type': 3, 'key': key, 'key_region': 6, 'value_type': 0, 'value': value, 'value_configs': [],
            'value_region': 1, 'sort': sort, 'depth': depth, 'probability': 100, 'enable': True}


def build(card_key, eras, rili_card):
    """返回 {pre_pt, ptx, posttxt, wb: [常驻条目], heads: [各条的标题], acct}"""
    names = PSRC.parts()
    sec = {n[:2]: PSRC._read(n) for n in names}
    assert sorted(sec) == ['01', '02', '03', '04', '05', '06'], sorted(sec)
    assert ''.join(sec[k] for k in sorted(sec)) == PSRC.system()
    for k, head, _, _ in CONST:
        assert sec[k].startswith(head + '\n'), (k, sec[k][:30])
    acct = {'改': [], '提醒': []}
    for k, what, a, b in edits(card_key):
        sec[k] = once(sec[k], a, b, what)
        acct['改'].append(what)
    rear = PSRC.rear()
    if card_key in ('maze', 'now'):
        # 线上老档里还有带标签的旧回复，发给模型的历史里是原样的 HTML（风月改不了库里的旧回复）
        rear = once(rear, '面板、角色、见闻、记忆也一样。', '面板、角色、见闻、记忆也一样，历史里带标签的旧回复不要照抄。', '后置词')
    wb, heads = [], []
    for (k, head, sort, depth), key in zip(CONST, ALWAYS):
        wb.append(entry(key, sec[k].strip(), sort, depth))
        heads.append(head)
    if card_key == 'maze':
        pre = resident_from_card(rili_card, 'pre')
        r1001 = PSRC.resident_1001()
        r1001 = once(r1001, '月银纪、纷争纪、山铜纪、迷宫纪前传的局不用这一条。', '迷宫纪前传（迷宫纪2年到1000年）的局不用这一条。', '1001 常驻')
        wb.append(entry(KEY_PRE, pre.strip(), 67, 2))
        wb.append(entry(KEY_1001, r1001.strip(), 68, 4))      # 深度 4：哪一轮回复没写底座，往回再看一条回复，常驻不掉
        heads += [HEAD_PRE, HEAD_1001]
    elif card_key == 'now':
        r1001 = once(PSRC.resident_1001(), '月银纪、纷争纪、山铜纪、迷宫纪前传的局不用这一条。', '这一张卡只有这一局，每一轮都用。', '1001 常驻')
        wb.append(entry('[\\s\\S]{3,}', r1001.strip(), 67, 2))
        heads.append(HEAD_1001)
    else:
        res = resident_from_card(rili_card, card_key)
        rx, new = CALL[card_key]
        res2, n = re.subn(rx, new, res, count=1, flags=re.M)
        if n != 1:
            acct['提醒'].append('常驻头上【调用】那一行认不出原句，没改')
        wb.append(entry('[\\s\\S]{3,}', res2.strip(), 67, 2))
        heads.append(res.split('\n', 1)[0])
    pre_pt = sec['01'].strip()
    # 核一遍：记录行的格式串（反引号里以 § 起头的）一个不少；没有旧 HTML 状态栏的写法；单纪的卡里不再有“别的纪”“那一纪”
    allt = pre_pt + '\n' + '\n'.join(e['value'] for e in wb)
    lost = [f for f in PSRC.formats(PSRC.system()) if f not in allt]
    assert not lost, ('格式串少了', lost[:3])
    tags = re.compile(r'<div|<details|<span|class=|data-arc|arc-(?:hud|prose|panel|boss|npc|memory|daily|bag|deed)|hud-meta')
    for nm, t in [('pre_pt', pre_pt), ('posttxt', rear)] + [(h, e['value']) for h, e in zip(heads, wb)]:
        assert not tags.search(t), ('提示词里有旧写法', nm, tags.search(t).group(0))
    if card_key != 'maze':
        ok = ('不拿别的纪的东西来填', '落在更早的纪就写那一纪')      # 这两句单纪的卡里照样说得通
        for k in ('01', '02', '03', '04', '05', '06'):
            t = sec[k]
            for x in ok:
                t = t.replace(x, '')
            for w in ('别的纪', '那一纪', '别的四纪'):
                if w in t:
                    acct['提醒'].append('%s 节里还有「%s」' % (k, w))
    core = len(pre_pt) + len(rili_card['prompt']['headPrompt']) + len(rear) + sum(len(e['value']) for e in wb[:5])
    acct.update({'pre_pt': len(pre_pt), '常驻': [len(e['value']) for e in wb], '后置词': len(rear),
                 '每轮常驻合计': ({'前传的局': core + len(wb[5]['value']), '1001年的局': core + len(wb[6]['value'])} if card_key == 'maze' else core + len(wb[5]['value']))})
    return {'pre_pt': pre_pt, 'ptx': rili_card['prompt']['headPrompt'], 'posttxt': rear, 'wb': wb, 'heads': heads, 'acct': acct}


# ---- 12-07 单卡（五纪都认的那一张，键 all） ----
# 主提示词的源稿 11-28 重写成八节（01 角色声明 到 08 单轮协议），本来就是五纪通用的写法：01 进 pre_pt，02 到 08 各一条常驻世界书（钥匙怎么都中）。
# 各纪的常驻不放进外壳：切卷那一头（fy_uni.py）把文件夹「40·X纪｜常驻与时钟」里的条目照纪带进来，纪元的锚在它们的钥匙里。
# 只做风月这个平台的改动，不做“单纪的卡里说别纪”的那一类改写。
CONST_ALL = [('02', '# 世界与知情', 9912, 1, '[\\s\\S]+'), ('03', '# 统一运行驱动', 9918, 1, '[\\s\\S]{1,}'), ('04', '# 检定、结算与记忆', 9920, 1, '[\\s\\S]{2,}'),
             ('05', '# 输出驱动·骨架（常驻·内部规格）', 9924, 1, '[\\s\\S]{1,2}'), ('06', '# 正文输出档位（常驻·三档）', 9948, 2, '[\\s\\S]{3,}'),
             ('07', '# 正文怎么写', 9949, 2, '[\\s\\S]{4,}'), ('08', '# 单轮协议（承接·口径）', 9966, 2, '[\\s\\S]{5,}')]
PT_LIMIT = 30000      # 平台：卡的提示词（pre_pt）至多三万字
# 12-07c：骨架（05）跟 01 一起进 pre_pt。月银纪开着《月银纪卷》的局里，12-07、12-07b 两版模型都没照骨架写（同行页没开出来、检定和面板是普通的行），
# 12-07b 把骨架切成两条也没用，所以不是一条太长。本地照卡和卷的钥匙模拟，月银纪一轮叫醒一百条上下、十五万八千字，
# 常驻这几条的插入顺序原来是 12 到 66，排在最末尾。眼下的判断（没在平台上证实）：一轮装不下的时候平台从插入顺序小的砍起。
# 所以：骨架进 pre_pt（每轮必送，不走世界书）；别的常驻的插入顺序挪到最大的一段（平台的范围是 0 到 9999）。
# pre_pt 放不下骨架的那一天（留 PT_ROOM 字的余量），骨架照旧切成常驻条目。
PRE_ALSO = ('05',)
PT_ROOM = 1500
WB_LIMIT = 40000      # 世界书一条内容至多四万字
# 12-07b 起常驻条目一条不过 ENTRY_SAFE 字，过了的照节切成几条，次序接着排，钥匙各不一样。
# （起因是当时推断“骨架 23265 字太长没送到”，12-07b 切开以后照样没送到，那个推断不对；这一道留着当骨架放不进 pre_pt 时的退路。）
ENTRY_SAFE = 14000
SPLIT_AT = re.compile(r'(?m)^(?=[①-⑳]|家业（|MOD 面板)')
SPLIT_KEYS = ['[\\s\\S]{1,%d}' % n for n in range(3, 9)]


def split_entry(head, text):
    """一条过了 ENTRY_SAFE 的常驻照节切成几块，尽量一般长。返回 [(标题, 正文)]，头一块是原来的开头，后面几块各添一行说明。"""
    if len(text) <= ENTRY_SAFE:
        return [(head, text)]
    n = -(-len(text) // ENTRY_SAFE)
    marks = [m.start() for m in SPLIT_AT.finditer(text) if m.start() > 0]
    cuts = []
    for i in range(1, n):
        want = len(text) * i // n
        c = min((x for x in marks if x not in cuts), key=lambda x: abs(x - want))
        cuts.append(c)
    cuts = sorted(cuts)
    out, a = [], 0
    for j, b in enumerate(cuts + [len(text)]):
        part = text[a:b].strip()
        if j:
            first = part.split('\n', 1)[0]
            name = head.lstrip('# ').split('（')[0]
            part = '# %s（续%d）\n这一条接着「%s」上一条往下写，是同一份规格的后一截，从「%s」起。\n\n%s' % (name, j, name, re.split('[（：，。 ]', first, maxsplit=1)[0][:14], part)
        out.append((head if not j else '# %s（续%d）' % (head.lstrip('# ').split('（')[0], j), part))
        a = b
    assert all(len(t) <= ENTRY_SAFE for _, t in out), ('切完还是过线', [len(t) for _, t in out])
    return out
# 平台的改动：（哪一节, 说明, 原句, 新句）
EDITS_ALL = [('05', '分支点不了（这个平台回复里的东西点不动）', '玩家点击后就会直接填入输入框，因此要写成主角自己会说出口的那句话', '玩家会照着说或者自己改，因此要写成主角自己会说出口的那句话')]
# --no-dice：世界书那一头不带加权的骰条目（平台的概率模式不管用的时候）。源稿里本来就有“提示里没有命运骰的回合不写 §骰、直接按实力判定”那一句，
# 11-28 那五张就是靠它（没改过提示词）；这里把头一句“每一轮都会附上”改实，免得模型等骰
EDITS_NODICE = [('04', '这一张不掷命运骰', '每一轮的提示里都会附上六颗命运骰（d20，写成 本轮第一颗命运骰：n）。',
                 '这一张卡的提示里平时不附命运骰，照下面“提示里没有命运骰的回合”那一句办：不写 §骰 那一行，直接按实力判定，不自行编造点数。哪一轮的提示里真带着六颗命运骰（d20，写成 本轮第一颗命运骰：n），才照下面抄骰的规矩办。')]
REAR_OLD = ('面板、角色、见闻和记忆也是这样。', '面板、角色、见闻和记忆也是这样，历史里带标签的旧回复不要照抄。')      # 线上老档里还有带标签的旧回复，发给模型的历史里是原样的 HTML


def build_all(rili_card, dice=True):
    """单卡的提示词。返回 {pre_pt, ptx, posttxt, wb, heads, acct}，跟 build() 一个样子"""
    names = PSRC.parts()
    sec = {n[:2]: PSRC._read(n) for n in names}
    assert sorted(sec) == ['01', '02', '03', '04', '05', '06', '07', '08'], sorted(sec)
    assert ''.join(sec[k] for k in sorted(sec)) == PSRC.system()
    assert sec['01'].startswith('# 角色声明\n'), sec['01'][:20]
    for k, head, _, _, _ in CONST_ALL:
        assert sec[k].startswith(head + '\n'), (k, sec[k][:30])
    acct = {'改': [], '提醒': []}
    for k, what, a, b in EDITS_ALL + ([] if dice else EDITS_NODICE):
        sec[k] = once(sec[k], a, b, what)
        acct['改'].append(what)
    rear = PSRC.rear()
    if rear.count(REAR_OLD[0]) == 1:
        rear = rear.replace(*REAR_OLD)
        acct['改'].append('后置词：历史里带标签的旧回复不要照抄')
    else:
        acct['提醒'].append('后置词里那一句认不出了，“旧回复不要照抄”没添上')
    ptx = PSRC.head()
    if ptx.strip() != (rili_card['prompt'].get('headPrompt') or '').strip():
        acct['提醒'].append('前置词照源稿，跟日里全本那张卡里的不一样（源稿在打卡以后改过）')
    wb, heads = [], []
    spare = list(SPLIT_KEYS)
    pre_pt = sec['01'].strip()
    in_pre = []
    for k in PRE_ALSO:
        t = sec[k].strip()
        if len(pre_pt) + 2 + len(t) <= PT_LIMIT - PT_ROOM:
            pre_pt += chr(10) * 2 + t
            in_pre.append(k)
            acct['改'].append('%s 节进了提示词（pre_pt %d 字），不占世界书' % (k, len(pre_pt)))
        else:
            acct['提醒'].append('%s 节放不进提示词了（放进去 %d 字，上限 %d 留 %d），照旧切成常驻条目' % (k, len(pre_pt) + 2 + len(t), PT_LIMIT, PT_ROOM))
    for k, head, sort, depth, key in CONST_ALL:
        if k in in_pre:
            continue
        parts = split_entry(head, sec[k].strip())
        for j, (h, t) in enumerate(parts):
            wb.append(entry(key if not j else spare.pop(0), t, sort + j, depth))
            heads.append(h)
        if len(parts) > 1:
            acct['改'].append('%s 切成 %d 条（%s 字）' % (head.lstrip('# '), len(parts), '、'.join(str(len(t)) for _, t in parts)))
    assert len(set(e['key'] for e in wb)) == len(wb), '常驻条目的钥匙重了'
    assert len(set(e['sort'] for e in wb)) == len(wb), '常驻条目的次序重了'
    allt = pre_pt + '\n' + '\n'.join(e['value'] for e in wb)
    lost = [f for f in PSRC.formats(PSRC.system()) if f not in allt]
    assert not lost, ('格式串少了', lost[:3])
    tags = re.compile(r'<div|<details|<span|class=|data-arc|arc-(?:hud|prose|panel|boss|npc|memory|daily|bag|deed)|hud-meta')
    for nm, t in [('pre_pt', pre_pt), ('posttxt', rear), ('ptx', ptx)] + [(h, e['value']) for h, e in zip(heads, wb)]:
        assert not tags.search(t), ('提示词里有旧写法', nm, tags.search(t).group(0))
    assert len(pre_pt) <= PT_LIMIT, ('pre_pt 过了平台的上限', len(pre_pt))
    over = [(h, len(e['value'])) for h, e in zip(heads, wb) if len(e['value']) > WB_LIMIT]
    assert not over, ('常驻条目过了一条四万字', over)
    for w in ('点击', '点一下', '填入输入框', '填进输入框'):
        for k in sorted(sec):
            if w in sec[k]:
                acct['提醒'].append('%s 节里还有「%s」（这个平台回复里的东西点不动）' % (k, w))
    core = len(pre_pt) + len(ptx) + len(rear) + sum(len(e['value']) for e in wb)
    acct.update({'pre_pt': len(pre_pt), 'pre_pt上限': PT_LIMIT, '常驻': [len(e['value']) for e in wb], '前置词': len(ptx), '后置词': len(rear),
                 '每轮常驻合计': core, '每轮常驻合计说明': '外壳这几样加起来（pre_pt、前后置词、常驻那几条）；这一局那一纪的常驻（切卷那一头带的）另算',
                 '命运骰': ('真掷：提示词照日里原样（骰是平台掷的，模型只抄）。六颗骰和骰表那几条加权条目由切卷那一头写成概率模式带进卡' if dice
                           else '不掷（--no-dice）：04 头一句改成平时不附骰点、照“没有命运骰的回合”直接判；世界书那一头别带加权的骰条目')})
    return {'pre_pt': pre_pt, 'ptx': ptx, 'posttxt': rear, 'wb': wb, 'heads': heads, 'acct': acct}


# ---- 钥匙自己验一遍（Python 的 re 跟 RE2 在这几条用到的写法上是一个意思；RE2 不认的前后顾、反向引用这里没有） ----
def selftest():
    import random
    pre, k1001 = re.compile(KEY_PRE), re.compile(KEY_1001)
    for k in (KEY_PRE, KEY_1001):
        assert not re.search(r'\(\?[=!<]|\\[1-9]', k), 'RE2 不认的写法'
    base = lambda y: '§底座｜纪元：迷宫纪%s年·春·萌芽月·上旬三日 · 09:20 上午 · 阿卡迪亚·公会总部 · 平潮 · 防抢话 开 · 档位 很长\n正文。' % y
    cred_new = '纪元：迷宫纪1001年｜开局时段：阿卡迪亚\n\n【角色建档】\n命途已确认。'
    cred_old = '【角色建档】\n姓名：阿尔\n命途已确认。\n自定义设定：纪元：无'
    cred_pre = '纪元：迷宫纪2年｜开局时段：寻人\n\n【角色建档】\n命途已确认。'
    cred_pre2 = '纪元：迷宫纪｜开局时段：空白委托｜年份：350\n命途已确认。'
    J = '\n'.join
    cases = [   # (说明, 扫到的字, 前传该不该醒, 1001 该不该醒)
        ('1001 新凭证', cred_new, False, True), ('1001 老凭证', cred_old, False, True),
        ('前传凭证', cred_pre, True, False), ('前传凭证不带年份', cred_pre2, True, False),
        ('前传第二轮', J([cred_pre, base(2), '我去号墙']), True, False), ('前传往后', J([base(999), '走', base(1000), '走']), True, False),
        ('1001 第二轮', J([cred_old, base(1001), '我去柜台']), False, True), ('1001 往后', J(['走', base(1019), '走', base(1104)]), False, True),
        ('旧 HTML 状态栏', '<span class="hud-meta">迷宫纪1001年·春</span>', False, True), ('前传走到 1001 年', J([base(1000), '过年', base(1001)]), True, True),
        ('别的话', '我往东走。纪元是什么？', False, False),
    ]
    bad = [(w, bool(pre.search(t)), bool(k1001.search(t))) for w, t, a, b in cases if bool(pre.search(t)) != a or bool(k1001.search(t)) != b]
    assert not bad, bad
    # “从头到「命途已确认」中间没出现过「纪元：」”那一段拿随机串对一遍
    rx = re.compile('^' + _NO_ERA + '命途已确认')
    rnd = random.Random(7)
    for _ in range(20000):
        s = ''.join(rnd.choice('纪元：纪元命途已确认甲\n') for _ in range(rnd.randint(0, 14))) + rnd.choice(['命途已确认', '', '纪元：命途已确认', '纪命途已确认', '纪元命途已确认'])
        i = s.find('命途已确认')
        want = i >= 0 and '纪元：' not in s[:i]
        assert bool(rx.search(s)) == want, (s, want)
    return len(cases)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print('钥匙自验', selftest(), '种')
