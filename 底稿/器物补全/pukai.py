#!/usr/bin/env python3
# 器物补全铺开（12-03，用户：“可以顺着新增dlc里的特性这些给这些器物补全一下”“原神圣遗物武器语料也发给她洗一下epic和legend”）。
#   python -I -X utf8 底稿/器物补全/pukai.py inv            清点：哪些件、在哪、什么档、印的六维、完整档怎么分
#   python -I -X utf8 底稿/器物补全/pukai.py cut            切活，写 活/<活名>.md（给 Gemini 的整份说明）和 参照/原神_器物故事.md
#   bash 底稿/器物补全/run_pukai.sh [并几路]                 交 agy（gemini-4-carbon-high），成稿 成稿/<活名>.md，写过的跳过
#   python -I -X utf8 底稿/器物补全/pukai.py recv [-v]      收稿：核数、特性的名字和段、故事里的数和专名、标点禁词
#   python -I -X utf8 底稿/器物补全/pukai.py apply [--write] 换进源稿（底卡洗稿、山铜纪补卷_45、底稿/宝物志/稿），不加 --write 只报
# 分工：字是 Gemini 写的。这里只管切活、算数、核对、拼回去。
# 三处源稿三种样式：
#   dk    底卡洗稿里的遗物、遗物套装、在世的名器。Epic 和 Legend 的遗物、套装另洗故事（wash）。两行接在那一件末一行“数值：”后头。
#   bold  山铜纪/补卷/补卷_45 的名器，加粗小标题的段落。两段接在“### 裁定锁”前头。
#   dash  底稿/宝物志/稿 的神器和残权，“- 栏名：”的条。两条接在“- 本事”那一块后头；同一件各年代的几条用同样的特性。
# 重跑：apply 先拿掉上一回接进去的两行再接，故事那一段照成稿整段换，可以重跑。
import collections
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
NL = chr(10)
TAB = chr(9)
TOTAL = {'Epic': 50, 'Legend': 170, 'Unique': 270}
CAP = {'Epic': (3, 3), 'Legend': (4, 4), 'Unique': (5, 5)}       # 特性至多几条、最高几段
RES = {'Epic': 2, 'Legend': 3, 'Unique': 5}                       # Res Lv 的完整档（用户 12-03 认的）
STAT = re.compile(r'(STR|DEX|MANA|MIND|VGR|FTH)\s*[+＋]\s*(\d+)')
DUAN = '一二三四五'
FEATS = ['坚', '锐', '韧', '轻', '导魔', '蓄魔', '耐火', '耐寒', '耐雷', '耐蚀', '绝渊', '共鸣', '记忆', '生长', '静', '温', '凉', '香', '安眠']
# Unique 里算饰品的（完整档取一半）：戴在手上、颈上、衣上的小件。看过名字和样子定的，拿不准的不算。
ACC = set('陷地之环 握手石戒 点金之戒 不降之环 锁地之环 孤还之徽 弃盾之铃 反面金币 偏手之签 失钥 回廊之钥 不速之钉 错骨之针'.split())
SKIP_NAMES = {'异界神国的残片'}                                    # 一条里四样小东西加一粒冰晶，各有各的档，这一轮不补
EXCL = {('握手石戒', '盟证'): {'VGR'}}                             # 那一处 VGR+1 是给守誓的旁人的，不算这枚戒指自己的六维
SPECIAL_FULL = {'天使的残羽': '一片残羽合计 +170，不坠和它带的那一样差事各占一半。不坠 DEX+43、VGR+42；带织的 MIND+85；带记的 DEX+43、VGR+42；带传的 MIND+43、FTH+42'}
PIECE = re.compile(r'(?m)^## ([^\n｜·#]+)·([^\n｜]+)｜(Epic|Legend|Unique)[ \t]*$')
BANNED = ['学宫', '客栈', '朝廷', '门客', '时辰', '掌柜', '百官', '丫头', '宗门', '长老', '功法', '镖局', '一丝', '一抹', '不禁', '威压', '修为', '军令',
          '条例', '晋升', '量子', '熵', '坐标', '频率', '能量', '系统', '师父', '徒弟', '江湖', '爹', '银子', '铜钱', '盘缠', '晌午', '月光', '月亮',
          '新月', '满月', '残月', '弦月', '月牙', '仿佛', '宛如', '犹如']
CRLF = {}
ACT = os.path.join(HERE, '活')
DONE = os.path.join(HERE, '成稿')
REF = os.path.join(HERE, '参照', '原神_器物故事.md')
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_原介绍页_全本.json')


def rd(p):
    """读成 LF 的；原来是 CRLF 的记下来，wr 写回去时照原样"""
    s = io.open(p, encoding='utf-8', newline='').read()
    CRLF[p] = chr(13) + NL in s
    return s.replace(chr(13) + NL, NL)


def wr(p, s):
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(NL, chr(13) + NL) if CRLF.get(p) else s)


def split_total(total, pairs):
    """pairs: [(组, 属性, 印的数)]，照比例把 total 分下去，凑整以后合计正好是 total"""
    s = sum(v for _, _, v in pairs)
    if not s:
        return []
    raw = [total * v / s for _, _, v in pairs]
    out = [int(x) for x in raw]
    rest = total - sum(out)
    for i in sorted(range(len(raw)), key=lambda i: -(raw[i] - out[i]))[:rest]:
        out[i] += 1
    return [(g, k, n) for (g, k, _), n in zip(pairs, out)]


# ---------- 清点 ----------
def dk_blocks():
    for p in sorted(glob.glob(os.path.join(ROOT, '底卡洗稿', '*.md'))):
        s = rd(p)
        for m in re.finditer(r'(?m)^## #(\d+) (遗物·|遗物套装·|在世的名器·)[^\n]*$', s):
            j = s.find(NL + '## #', m.end())
            blk = s[m.start(): j if j > 0 else len(s)]
            f = re.search(r'````\n([\s\S]*?)\n````', blk)
            yield p, int(m.group(1)), m.group(2), m.start() + f.start(1), f.group(1)


def dk_pieces():
    out = []
    for p, num, kind, a, body in dk_blocks():
        hs = list(PIECE.finditer(body))
        rules = re.search(r'(?m)^## 使用规则[\s\S]*$', body)
        for i, h in enumerate(hs):
            end = hs[i + 1].start() if i + 1 < len(hs) else len(body)
            for stop in (r'(?m)^## 使用规则', r'(?m)^### 前传的局', r'(?m)^## 附'):
                mm = re.search(stop, body[h.end():end])
                if mm:
                    end = h.end() + mm.start()
            seg = body[h.end():end]
            eff = re.search(r'(?m)^(?:## )?效果·', seg)
            lines = [m for m in re.finditer(r'(?m)^数值[：:][^\n]*$', seg)]
            if not lines or not eff:
                continue
            groups = []
            for ln in lines:
                nm = re.findall(r'(?m)^(?:## )?效果·([^\n：:｜]+)', seg[:ln.start()])
                groups.append((nm[-1].strip() if nm else '', ln.group(0)))
            tier = h.group(3)
            # 接两行的地方：末一行“数值”后头；上一回接过的（完整档、特性两行）算进要换掉的那一段
            ins_a = h.end() + lines[-1].end()
            old = re.match(r'(?:\n完整档：[^\n]*)?(?:\n特性：[^\n]*)?', body[ins_a:])
            out.append({'id': 'dk%d_%s' % (num, h.group(2)), 'style': 'dk', 'file': p, 'num': num, 'name': h.group(2), 'form': h.group(1), 'tier': tier,
                        'kind': kind, 'wash': kind != '在世的名器·' and tier in ('Epic', 'Legend'), 'single': len(hs) == 1,
                        'story': (a + h.end(), a + h.end() + eff.start()), 'ins': (a + ins_a, a + ins_a + old.end()),
                        'groups': groups, 'text': body[h.start():end], 'body': body,
                        'head': body[:hs[0].start()], 'rules': rules.group(0) if rules else ''})
    return out


def bold_pieces():
    p = os.path.join(ROOT, '山铜纪', '补卷', '补卷_45_装备与名器.md')
    s = rd(p)
    out = []
    for h in re.finditer(r'(?m)^## 山铜纪·名器｜([^\n（]+)[^\n]*$', s):
        end = s.find(NL + '> 条目设置', h.end())
        seg = s[h.end():end]
        t = re.search(r'(Epic|Legend|Unique)', seg)
        lock = re.search(r'(?:\*\*完整档。\*\*[^\n]*\n\n)?(?:\*\*特性。\*\*[^\n]*\n\n)?(?m:^### 裁定锁)', seg)
        if not t or not STAT.search(seg) or not lock:
            continue
        groups = []
        for para in seg.split(NL + NL):
            mm = re.match(r'\*\*([^*。]+)。\*\*', para.strip())
            if mm and STAT.search(para) and mm.group(1) not in ('完整档', '特性'):
                groups.append((mm.group(1), para[para.find('数值'):] if '数值' in para else para))
        out.append({'id': 'bd_%s' % h.group(1).strip(), 'style': 'bold', 'file': p, 'name': h.group(1).strip(), 'form': '', 'tier': t.group(1), 'wash': False,
                    'ins': (h.end() + lock.start(), h.end() + lock.end() - len('### 裁定锁')), 'groups': groups, 'text': s[h.start():end]})
    return out


def dash_pieces():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, '底稿', '宝物志', '稿', '*.md'))):
        s = rd(p)
        hs = list(re.finditer(r'(?m)^## ([^\n·]+)·(残权|神器)｜([^\n（]+)(（[^\n]*）)?[ \t]*$', s))
        for i, h in enumerate(hs):
            end = s.find(NL + '> 条目设置', h.end())
            nxt = hs[i + 1].start() if i + 1 < len(hs) else len(s)
            name = h.group(3).strip()
            if end < 0 or end > nxt or name in SKIP_NAMES:
                continue
            seg = s[h.end():end]
            bens = list(re.finditer(r'(?m)^- 本事｜(?:([^，\n]{1,6})，)?(Epic|Legend|Unique)[^\n]*\n((?:[ ]{2,}[^\n]*\n?)+)', seg))
            for ben in bens:
                groups = []
                for ln in ben.group(3).split(NL):
                    mm = re.match(r'  - ([^：:，]+)[：:，]', ln)
                    if mm:
                        groups.append([re.sub(r'^[一二三四五六]｜', '', mm.group(1).strip()), ln])
                    elif groups and ln.strip():
                        groups[-1][1] += NL + ln
                groups = [(g, t[t.find('数值'):] if '数值' in t else '') for g, t in groups]
                sub = ben.group(1)
                nm = name if len(bens) == 1 else {'弓': '风之弓', '羽衣': '风之羽衣'}.get(sub, name + '·' + (sub or ''))
                ins_a = h.end() + ben.end()
                tail = s[ins_a:]
                old = re.match(r'(?:- 完整档：[^\n]*\n)?(?:- 特性：[^\n]*\n)?', tail)
                out.append({'id': 'ds_%s' % nm, 'style': 'dash', 'file': p, 'name': nm, 'form': h.group(2), 'tier': ben.group(2),
                            'era': h.group(1) + (h.group(4) or ''), 'wash': False, 'ins': (ins_a, ins_a + old.end()), 'groups': groups, 'text': s[h.start():end]})
    return out


def full_of(d):
    """完整档：合计、[(效果名, 属性, 数)]、印的六维合计"""
    pairs = []
    for g, ln in d['groups']:
        for k, v in STAT.findall(ln):
            if k in EXCL.get((d['name'], g), ()):
                continue
            pairs.append((g, k, int(v)))
    tot = TOTAL[d['tier']] // (2 if d['tier'] == 'Unique' and d['name'] in ACC else 1)
    return tot, split_total(tot, pairs), sum(v for _, _, v in pairs)


def full_text(d):
    if d['name'] in SPECIAL_FULL:
        return SPECIAL_FULL[d['name']]
    tot, sp, printed = full_of(d)
    if not sp:
        return ''
    gs = []
    for g, k, n in sp:
        if gs and gs[-1][0] == g:
            gs[-1][1].append('%s+%d' % (k, n))
        else:
            gs.append([g, ['%s+%d' % (k, n)]])
    if len(gs) == 1:
        t = '、'.join(gs[0][1])
    else:
        t = '；'.join('%s %s' % (g or '这一条', '、'.join(v)) for g, v in gs)
    has_res = any('Res' in ln for _, ln in d['groups'])
    return '合计 +%d。%s' % (tot, t) + ('。Res Lv 的完整档 +%d' % RES[d['tier']] if has_res else '')


def pieces():
    ps = dk_pieces() + bold_pieces() + dash_pieces()
    for d in ps:
        d['full'] = full_text(d)
    return ps


def units(ps=None):
    """Gemini 写的单位：同名并一件（各年代的几条共用特性），完整档的数不一样的另算一件（只写完整档）"""
    ps = ps or pieces()
    by = collections.OrderedDict()
    for d in ps:
        by.setdefault((d['style'], d['name']), []).append(d)
    out = []
    for (st, name), ds in by.items():
        seen = collections.OrderedDict()
        for d in ds:
            seen.setdefault(d['full'], []).append(d)
        for k, (full, dd) in enumerate(seen.items()):
            out.append({'uid': dd[0]['id'] + ('' if k == 0 else '#%d' % (k + 1)), 'first': dd[0], 'all': dd, 'full': full,
                        'only_full': k > 0, 'wash': dd[0]['wash'] and k == 0, 'same_name': ds})
    return out


def cmd_inv():
    ps = pieces()
    c = collections.Counter((d['style'], d['tier'], d['wash']) for d in ps)
    for k, v in sorted(c.items()):
        print(v, k)
    us = units(ps)
    print('条', len(ps), '要写的', len(us), '其中洗故事的', sum(u['wash'] for u in us))
    for u in us:
        d = u['first']
        tot, sp, printed = full_of(d)
        flag = '' if u['full'] else '  【没印六维】'
        if sp and not (1 <= printed <= {'Epic': 4, 'Legend': 6, 'Unique': 8}[d['tier']]):
            flag += '  【印的合计 %d】' % printed
        print(TAB.join([d['style'], d['tier'], u['uid'] + ('×%d' % len(u['all']) if len(u['all']) > 1 else '') + ('（饰）' if d['name'] in ACC else ''), u['full'] + flag]))


# ---------- 切活 ----------
def story_of(d):
    """故事那一段：标题后头到头一个“效果·”前头。回（前头的空白，正文，后头的分隔和空白）"""
    a, b = d['story'][0] - d['_a'], d['story'][1] - d['_a']
    raw = d['body'][a:b]
    lead = raw[:len(raw) - len(raw.lstrip())]
    core = raw.strip()
    tail = raw[len(raw.rstrip()):]
    m = re.search(r'\s*---$', core)
    if m:
        core, tail = core[:m.start()], core[m.start():] + tail
    return lead, core, tail


def with_a(ps):
    """dk 的件记下它那一条正文在文件里从哪起（story、ins 是文件里的位置，body 是那一条的正文）"""
    starts = {}
    for p, num, kind, a, body in dk_blocks():
        starts[(p, num)] = a
    for d in ps:
        if d['style'] == 'dk':
            d['_a'] = starts[(d['file'], d['num'])]
    return ps


def keep_quotes(d):
    """【调用】和使用规则里引到的原话，故事里有的，要原样留着"""
    _, core, _ = story_of(d)
    out = []
    for q in re.findall(r'“([^”]{3,40})”', d['head'] + d['rules']):
        q = q.rstrip('。，？！')
        if q in core and q not in out:
            out.append(q)
    return out


def strip_ai(t):
    return re.sub(r'（★[^）]*）', '', re.sub(r'只给 AI，[^。\n]*。', '', t))


def ctx_dash(d):
    keep = []
    for ln in d['text'].split(NL):
        if re.match(r'- (是什么|样子|谁的|本事)', ln) or (keep and ln.startswith('  ') and re.match(r'- 本事', keep[-1][:4] + '本事' if False else keep[-1]) is None and False):
            keep.append(ln)
        elif ln.startswith('  ') and keep and keep[-1].startswith(('- 本事', '  ')):
            keep.append(ln)
    return strip_ai(NL.join(keep))


def feats_text():
    lb = json.load(io.open(CARD, encoding='utf-8'))['prompt']['lorebook']
    for e in lb:
        t = e.get('content') or ''
        if '生活｜器物的特性与材质' in t[:40]:
            i = t.find('### 器物的特性')
            j = t.find('###', i + 5)
            return t[i:j if j > 0 else len(t)].strip()
    raise SystemExit('卡里没有 生活｜器物的特性与材质')


def make_ref():
    w = json.load(io.open(os.path.join(ROOT, '语料', 'weapons.json'), encoding='utf-8'))
    a = json.load(io.open(os.path.join(ROOT, '语料', 'artifacts.json'), encoding='utf-8'))
    ws = [x for x in w if str(x.get('稀有度')) in ('4', '5') and 350 <= len(x.get('故事') or '') <= 1300 and not x.get('已移除')]
    ws = ws[::max(1, len(ws) // 16)][:16]
    sets = [s for s in a if str(s.get('稀有度', '')).startswith('5') or '5' in str(s.get('稀有度', ''))]
    sets = [s for s in sets if all(len(p.get('故事') or '') > 150 for p in (s.get('部件') or []))]
    sets = sets[::max(1, len(sets) // 6)][:6]
    out = ['# 《原神》武器与圣遗物故事（只当写法的参照，不搬句子、不借名字，版权归米哈游）', '']
    for x in ws:
        out += ['## 武器｜%s' % x['名称'], '', (x.get('介绍') or '').strip(), '', x['故事'].strip(), '']
    for s in sets:
        out += ['## 圣遗物｜%s' % s['套装'], '']
        for p in s['部件']:
            out += ['### %s·%s' % (p.get('部位', ''), p.get('名称', '')), (p.get('描述') or '').strip(), '', (p.get('故事') or '').strip(), '']
    os.makedirs(os.path.dirname(REF), exist_ok=True)
    io.open(REF, 'w', encoding='utf-8', newline=NL).write(NL.join(out))
    return len(NL.join(out)), len(ws), len(sets)


BRIEF_HEAD = '''# 器物的故事重写与补全（@JOB@）

《奥尔德兰年代记》是日式西幻、JRPG 的 AI 角色卡。卡里有近两百件有名有姓的器物（遗物、名器、神器、魔神留下的残权）。作者请你做的事写在下面，这一份活里一共 @N@ 件。
你只写字。数由 Claude 算好了，照抄。设定、人名、年份照条目，不添新的。
'''

BRIEF_WASH = '''
## 一、重写故事（只对标了“要重写故事”的件）

这一批是卡里最早写的遗物，故事是 Claude 写的。玩家反馈这张卡的字有一股 AI 腔：句子短而冷，爱拿一句判断收尾，同一个句架子连着用，人物说话像在对暗号。你上回读这张卡的提示词时也指出过同样的毛病。
作者点名要你参照《原神》武器和圣遗物故事的写法，把这些故事重写一遍。参照的原文在 `底稿/器物补全/参照/原神_器物故事.md`，请先读它：看它怎么起头，怎么让一件东西带出一个人的一生，怎么收尾，句子怎么有长有短。只学写法，不搬句子，不借名字。

怎么重写：
- 讲的还是这件事。人物、先后、年份和数目、谁说了哪句要紧的话、结局，一样不改。不添条目里没有的人名、地名、年份和设定，也不把没说破的事说破。
- 每一件底下列了“原话要留”的几句，是这张卡认这件东西的记号，故事里要一个字不改地留着。别的对白可以重写。
- 条目末尾的“使用规则”是给主持的模型立的规矩（哪些事不许改、哪些事不许说破），故事不能跟它打架。
- 头一段照旧先写这件东西的样子：形制、材质、看得见的痕迹。材质不改。
- 排版照原来的：对白写成以“> ”起头的引文行，用中文弯引号“”；大段之间可以用单独一行“---”隔开，小标题用“### ”起头。别的标记不用，不用加粗。
- 篇幅跟原来差不多，不用硬凑，也别缩成梗概。
- 西幻的味道。不用古风、武侠、修仙的字眼（爹娘、客栈、掌柜、师父徒弟、江湖、银子这一类），不写月亮和月相，不用“仿佛、宛如、一丝、一抹”。神用“祂”。
- 叙述里不用破折号、分号、省略号、感叹号。引号里的对白可以用省略号和感叹号。
'''

BRIEF_FILL = '''
## @K@、补两行（每一件都要）

作者发现两样东西各条都没写：

**完整档。** 条目上印的数值（比如 STR+2）只是启源位阶的人拿着它能用出来的那一点。完整的数照品阶算，六维合计 Epic +50、Legend +170、Unique +270（Unique 的饰品取一半）。每一件的完整档 Claude 算好了，写在那一件底下，你用一句到两句话把这些数写进去，一个不漏、一个不改，再用半句话让人明白“条目上印的是启源手里的数，位阶越高用得出越多”。别写成公式，别列表。给了“Res Lv 的完整档”的，把那个数也写进去。

**特性。** 后来出的“生活技能”扩展包里有一套“器物的特性”（见下面的表，一条分五段）。给每一件写一行：先说材质（它是什么做的，照条目里写的，不添条目里没有的材料），再列它带的特性，每条写成“特性名几段”（比如“记忆三段”），后头用半句话说这一条在它身上是什么样子，样子从条目里它的形制、来历、本事里取。
- 特性只许从表里挑，名字一个字不改，段写成 一段、二段、三段、四段、五段。
- “记忆”是名器的根，每一件都带，而且是它段数最高的一条（别的可以跟它一样高，不能比它高）。
- 条数和段数的顶：Epic 至多三条、最高三段；Legend 至多四条、最高四段；Unique 至多五条、最高五段。别条条顶格，高低错开，条数不用凑满。
- 条目的锁里写了不许动的（比如“凡铁外观与材质照旧”），照守。
- 这一行只写拿在手里看得见、摸得着的样子。不写它出自哪一位神或魔神这类藏着的来历，不写“多少年以后”才发生的事。
- 不用破折号、分号、省略号、感叹号。

### 器物的特性（扩展包原文）

@FEATS@
'''

BRIEF_OUT = '''
## 交什么

只写一个文件 `底稿/器物补全/成稿/@JOB@.md`，不要跑终端命令，不要改别的文件。文件里一件一节，次序照下面的单子，每节照这个样子（记号行原样照抄，记号后头不写别的）：

```
@@ 件的编号（照抄下面每一件标题里 @@ 后头那一串）
【故事】
（只有标了“要重写故事”的件才有这一栏：重写好的整段故事，从头一段写样子起，到故事收尾止。不要带那一件的标题行，不要带“效果”“数值”和“使用规则”）
【完整档】
（一句到两句话，不带栏名）
【特性】
（一行，不带栏名）
【给作者】
（可以不写。有拿不准的、觉得条目自己对不上的，在这里说一句）
```

标了“只写完整档”的件，只写【完整档】一栏。
'''


def piece_md(u):
    d = u['first']
    out = ['---', '', '### @@ %s' % u['uid'], '',
           '名字：%s｜品阶：%s%s%s' % (d['name'], d['tier'], '（饰品）' if d['tier'] == 'Unique' and d['name'] in ACC else '', '｜要重写故事' if u['wash'] else ''),
           '完整档（照抄这些数）：%s' % (u['full'] or '这一件没有印六维，【完整档】写一句“这一件不加六维，本事照位阶开”就行')]
    if u['only_full']:
        out += ['只写完整档。这是上面同一件东西在另一个年代的条目，印的数不一样。', '', '那一条的本事：', '', ctx_dash(d)]
        return out
    if u['wash']:
        qs = keep_quotes(d)
        out.append('原话要留：' + ('、'.join('“%s”' % q for q in qs) if qs else '没有'))
        _, core, _ = story_of(d)
        out += ['', '条目全文（要重写的是“故事开始”到“故事结束”之间那一段）：', '']
        if d['single']:
            out += [d['head'].strip(), '']
        out += ['## %s·%s｜%s' % (d['form'], d['name'], d['tier']), '', '〔故事开始〕', core, '〔故事结束〕', '']
        a = d['story'][1] - d['_a']
        rest = d['body'][a: d['ins'][0] - d['_a']]
        out += [rest.strip(), '']
        if d['single'] and d['rules']:
            out += [d['rules'].strip(), '']
    elif d['style'] == 'dk':
        out += ['', '条目：', '', (d['body'] if d['single'] else d['text']).strip(), '']
    elif d['style'] == 'bold':
        out += ['', '条目：', '', re.sub(r'（★[^）]*）', '', d['text']).strip(), '']
    else:
        if len(u['same_name']) > 1:
            out.append('这一件在卡里有几个年代的条目，特性几条共用，所以只写它一直不变的样子：不写年数（“沉了八千来年”这种算到某一年的数，换一个年代的条目就不对了），不写哪一年以后才发生的事。')
        out += ['', '条目里跟这两行有关的几栏：', '', ctx_dash(d), '']
    return out


def cmd_cut():
    ps = with_a(pieces())
    us = units(ps)
    n, nw, ns = make_ref()
    print('参照', n, '字，武器', nw, '把，圣遗物', ns, '套')
    feats = feats_text()
    jobs = collections.OrderedDict()
    # 洗故事的：套装一套一份，单件六件一份
    singles = [u for u in us if u['wash'] and u['first']['single']]
    sets = collections.OrderedDict()
    for u in us:
        if u['wash'] and not u['first']['single']:
            sets.setdefault(u['first']['num'], []).append(u)
    for k, (num, lst) in enumerate(sets.items(), 1):
        jobs['T%02d' % k] = lst
    for k in range(0, len(singles), 6):
        jobs['W%02d' % (k // 6 + 1)] = singles[k:k + 6]
    rest = [u for u in us if not u['wash']]
    k = 0
    cur = []
    for u in rest:
        cur.append(u)
        if sum(1 for x in cur if not x['only_full']) >= 10:
            k += 1
            jobs['B%02d' % k] = cur
            cur = []
    if cur:
        jobs['B%02d' % (k + 1)] = cur
    os.makedirs(ACT, exist_ok=True)
    os.makedirs(DONE, exist_ok=True)
    idx = {}
    for job, lst in jobs.items():
        wash = any(u['wash'] for u in lst)
        t = BRIEF_HEAD + (BRIEF_WASH if wash else '') + BRIEF_FILL.replace('@K@', '二' if wash else '一').replace('@FEATS@', feats) + BRIEF_OUT
        t = t.replace('@JOB@', job).replace('@N@', str(len(lst)))
        out = [t, '', '## 这一份的 %d 件' % len(lst), '']
        if wash and not lst[0]['first']['single']:
            d = lst[0]['first']
            out += ['这一份是一套遗物（几件同出一段故事）。先看全套开头的说明和末尾的使用规则，再一件一件写：', '', d['head'].strip(), '', d['rules'].strip(), '']
        for u in lst:
            out += piece_md(u)
            idx[u['uid']] = job
        io.open(os.path.join(ACT, job + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(out) + NL)
        print(job, len(lst), '件', len(NL.join(out)), '字', '洗' if wash else '')
    json.dump(idx, io.open(os.path.join(ACT, '_件到活.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('活', len(jobs), '份，件', len(idx))


# ---------- 收稿 ----------
def parse_done(job):
    p = os.path.join(DONE, job + '.md')
    if not os.path.exists(p):
        return None
    s = io.open(p, encoding='utf-8').read().replace(chr(13), '')
    out = collections.OrderedDict()
    for blk in re.split(r'(?m)^(?:#+ )?@@ ', s)[1:]:
        uid, _, body = blk.partition(NL)
        uid = uid.strip().strip('`').strip()
        secs = {}
        cur = None
        for ln in body.split(NL):
            m = re.match(r'【(故事|完整档|特性|给作者)】\s*(.*)$', ln)
            if m:
                cur = m.group(1)
                secs[cur] = [m.group(2)] if m.group(2) else []
            elif cur:
                secs[cur].append(ln)
        out[uid] = {k: NL.join(v).strip().rstrip('`').strip() for k, v in secs.items()}
    return out


NUMS = re.compile(r'\d+|[零一二两三四五六七八九十百千万]{2,}|[一二两三四五六七八九十百千](?=[个位任回场道遍座夜年岁步人块名条城天月里尺寸枚支把件次趟层声句根张匹头只代])')
NOTNUM = {'一一', '万一', '千万', '一二', '十万', '万万', '三两', '一两'}


def nums(t):
    return set(x for x in NUMS.findall(t) if x not in NOTNUM)


def names(t):
    return set(re.findall(r'[一-鿿]{1,6}·[一-鿿]{1,6}', t)) | set(re.findall(r'[「《【]([^」》】\n]{1,16})[」》】]', t))


def outside_quotes(t):
    return re.sub(r'“[^”]*”', '', t)


def check_unit(u, r):
    d = u['first']
    bad, note = [], []
    full = r.get('完整档', '')
    if not full:
        bad.append('没写完整档')
    elif u['full']:
        want = set(m.group(0).replace(' ', '') for m in STAT.finditer(u['full']))
        got = set(m.group(0).replace(' ', '').replace('＋', '+') for m in STAT.finditer(full))
        printed = set(m.group(0).replace(' ', '') for g, ln in d['groups'] for m in STAT.finditer(ln))
        if want - got:
            bad.append('完整档少了数：' + '、'.join(sorted(want - got)))
        if got - want - printed:
            bad.append('完整档多出数：' + '、'.join(sorted(got - want - printed)))
        if 'Res Lv 的完整档' in u['full'] and 'Res' not in full:
            bad.append('完整档没写 Res Lv')
    for ch in '—；…！':
        if ch in outside_quotes(full + r.get('特性', '')):
            bad.append('两行里有「%s」' % ch)
    if u['only_full']:
        return bad, note
    ft = r.get('特性', '')
    if not ft:
        bad.append('没写特性')
    else:
        fs = re.findall(r'(%s)([一二三四五六七])段' % '|'.join(sorted(FEATS, key=len, reverse=True)), ft)
        cap_n, cap_d = CAP[d['tier']]
        lv = {}
        for f, k in fs:
            lv[f] = max(lv.get(f, 0), '一二三四五六七'.index(k) + 1)
        other = [x for x in re.findall(r'(?:^|[，。、；：])([一-鿿]{1,3})[一二三四五六七]段(?=[，。])', ft) if not any(x.endswith(f) for f in FEATS)]
        if other:
            bad.append('特性表里没有的：' + '、'.join(other))
        if not lv:
            bad.append('特性一条也没认出来')
        else:
            if len(lv) > cap_n:
                bad.append('特性 %d 条，过了 %d 条' % (len(lv), cap_n))
            if max(lv.values()) > cap_d:
                bad.append('特性最高 %d 段，过了 %d 段' % (max(lv.values()), cap_d))
            if '记忆' not in lv:
                bad.append('没有记忆')
            elif lv['记忆'] < max(lv.values()):
                bad.append('记忆不是最高的一条')
        if '只给' in ft or 'AI' in ft:
            bad.append('特性里带了只给 AI 的话')
        for w in BANNED:
            if w in ft:
                note.append('特性里有「%s」' % w)
    if u['wash']:
        st = r.get('故事', '')
        _, core, _ = story_of(d)
        if not st:
            bad.append('没写故事')
        else:
            for q in keep_quotes(d):
                if q not in st:
                    bad.append('原话没留：“%s”' % q)
            a, b = nums(core), nums(st)
            if a - b:
                note.append('少了的数：' + '、'.join(sorted(a - b)))
            if b - a:
                note.append('多出的数：' + '、'.join(sorted(b - a)))
            na, nb = names(core), names(st)
            lost = [x for x in na if x not in st]
            if lost:
                bad.append('少了的专名：' + '、'.join(sorted(lost)))
            ctx_all = core + d['head'] + d['rules']
            more = [x for x in nb if x not in ctx_all and not any(y in x for y in na)]
            if more:
                bad.append('多出的专名：' + '、'.join(sorted(more)))
            for ch in '—；…！':
                if ch in outside_quotes(st):
                    bad.append('故事的叙述里有「%s」%d 处' % (ch, outside_quotes(st).count(ch)))
            for ch in '—；':
                if ch in st and ch not in outside_quotes(st):
                    bad.append('对白里有「%s」' % ch)
            for w in BANNED:
                if w in st and w not in core:
                    note.append('故事里有「%s」' % w)
            if '：' in st:
                bad.append('故事里有冒号 %d 处（卡面只许标签行用）' % st.count('：'))
            if re.search(r'(?m)^(## |【|\*\*|数值|效果·)', st):
                bad.append('故事里带了标题、栏名或加粗')
            ratio = len(st) / max(1, len(core))
            if not 0.7 <= ratio <= 1.45:
                note.append('篇幅是原来的 %d%%' % (ratio * 100))
            if '「' in st or '『' in st:
                note.append('用了直角引号')
    return [x for x in bad if x], note


def results():
    """回 {uid: 成稿各栏}，连同哪一份活"""
    idx = json.load(io.open(os.path.join(ACT, '_件到活.json'), encoding='utf-8'))
    cache, out = {}, {}
    for uid, job in idx.items():
        if job not in cache:
            cache[job] = parse_done(job)
        r = (cache[job] or {}).get(uid)
        out[uid] = (job, r)
    return out


def cmd_recv(verbose):
    ps = with_a(pieces())
    us = units(ps)
    res = results()
    nb = nn = ok = miss = 0
    waiting = collections.Counter()
    for u in us:
        job, r = res.get(u['uid'], ('?', None))
        if r is None:
            miss += 1
            waiting[job] += 1
            continue
        bad, note = check_unit(u, r)
        u['bad'], u['note'], u['res'] = bad, note, r
        if bad:
            nb += 1
            print('✗ %s %s｜%s' % (job, u['uid'], '；'.join(bad)))
        if note and (verbose or bad):
            print('  · %s %s｜%s' % (job, u['uid'], '；'.join(note)))
        if note:
            nn += 1
        if not bad:
            ok += 1
    print('件 %d：过了 %d，不过 %d，有提醒的 %d，还没交的 %d（%s）' % (len(us), ok, nb, nn, miss, '、'.join('%s×%d' % kv for kv in sorted(waiting.items()))))
    return us


# ---------- 换进源稿 ----------
def cmd_apply(write):
    ps = with_a(pieces())
    us = units(ps)
    res = results()
    feat = {}
    edits = collections.defaultdict(list)
    skipped = []
    for u in us:
        job, r = res.get(u['uid'], ('?', None))
        if r is None:
            skipped.append(u['uid'] + '（没交）')
            continue
        bad, _ = check_unit(u, r)
        if bad:
            skipped.append(u['uid'] + '（不过）')
            continue
        if not u['only_full']:
            feat[(u['first']['style'], u['first']['name'])] = r['特性']
        u['res'] = r
    nstory = nline = 0
    for u in us:
        if 'res' not in u:
            continue
        r = u['res']
        ft = feat.get((u['first']['style'], u['first']['name']))
        if not ft:
            continue
        full = re.sub(r'\s*\n\s*', '', r['完整档'])
        ft = re.sub(r'\s*\n\s*', '', ft)
        for d in u['all']:
            if d['style'] == 'dk':
                txt = NL + '完整档：' + full + NL + '特性：' + ft
            elif d['style'] == 'bold':
                txt = '**完整档。** ' + full + NL + NL + '**特性。** ' + ft + NL + NL
            else:
                txt = '- 完整档：' + full + NL + '- 特性：' + ft + NL
            edits[d['file']].append((d['ins'][0], d['ins'][1], txt))
            nline += 1
        if u['wash']:
            d = u['first']
            lead, core, tail = story_of(d)
            edits[d['file']].append((d['story'][0], d['story'][1], lead + r['故事'].strip() + tail))
            nstory += 1
    for p, es in edits.items():
        s = rd(p)
        for a, b, t in sorted(es, key=lambda e: -e[0]):
            s = s[:a] + t + s[b:]
        if write:
            wr(p, s)
    print('换故事 %d 段，接两行 %d 处，动 %d 个文件%s' % (nstory, nline, len(edits), '' if write else '（没写盘，加 --write）'))
    if skipped:
        print('没换的 %d 件：%s' % (len(skipped), '、'.join(skipped[:40])))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'inv'
    if c == 'inv':
        cmd_inv()
    elif c == 'cut':
        cmd_cut()
    elif c == 'recv':
        cmd_recv('-v' in sys.argv)
    elif c == 'apply':
        cmd_apply('--write' in sys.argv)
