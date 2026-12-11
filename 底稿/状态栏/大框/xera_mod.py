#!/usr/bin/env python3
# 12-05 模组「跨纪的人」：前纪的人（正史里早死了、玩家改了历史救下来的、复活的、跟着旧档从别的纪过来的）在往后的纪（或者往前的纪）登场，
# 看得到他原来那一纪的立绘，他原来那一纪的档案也叫得醒。用户 12-05：“做成模组，跨纪元条目也可以做进去”。
#
# 模组探针（out/探针_模组_12-05/测法.md）量过：模组的正则在本体那 490 条之后套，接手本体已经展开的 HTML；不跟本体一起算 500 条。
# 所以这里的正则认的是本体出的人物卡：§角色 写 `立绘:月银纪·哈孔` 时，本体「角色·立绘」那一条把“月银纪”当成了立绘名
# （<div class="sz-npc" data-portrait="月银纪" data-o=".." data-full="哈孔·焦须">），模组这一条把名字换回“哈孔”、纪记进 data-xe。
# 同一条回复里有这样的人，就插一条 link 去图床载那一纪的跨纪立绘表（一纪一份，只在用到时载）；表里照“这条回复里有没有 data-xe=那一纪、名字=他 的人物卡”
# 认人，对话框、同行卡、浮栏头像、检定面板一起换，这一纪的同名人不受影响。
# 档案：四纪 46 人物、47 旅伴、51 凡世至强 里的人，每人取最晚的旅伴条、凡世至强条（没有这两样的取最晚的人物条），各出一份副本，
# 触发改成“纪名·名字”或“纪名的名字”（模型写的立绘栏、玩家的话都认），不挡纪元。另一条常亮的说明教模型怎么写。
#
#   python -I -X utf8 底稿/状态栏/大框/xera_mod.py [--push] [--ver 12-05d]
#     不带 --push 只出本地文件（样式在 外链样式/out/，模组 json 的 link 地址先空着写 @XPOR_<纪>@）；带 --push 推图床、填好地址。
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '外链样式'))
import four_era_art as fa

CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_原介绍页.json')
FULL = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')   # 12-11 神谱在 DLC 里，从全本取
OUT = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
CSSOUT = os.path.join(HERE, '..', '外链样式', 'out')
MAN = os.path.join(HERE, 'xera_manifest.json')

# 纪 → 立绘栏里认的写法（头一个是正名，说明里教模型写它）
TOK = {'moon': ['月银纪'], 'strife': ['纷争纪'], 'bronze': ['山铜纪'], 'pre': ['前传', '迷宫纪前传'], 'maze': ['此刻', '迷宫纪']}
ERA_OF_FOLDER = {'月银纪': 'moon', '纷争纪': 'strife', '山铜纪': 'bronze', '迷宫纪': 'pre'}
ALL_TOK = [t for ts in TOK.values() for t in ts]
SEL = ':is(.sz-npc,.sz-say,.sz-pfc,.jg-w)'
G = '.custom-styles .rili-markdown-renderer'


def tok_re(era):
    """立绘栏、link 那一条认这一纪的写法。此刻 写成 迷宫纪 时别撞上 迷宫纪前传。"""
    alts = []
    for t in TOK[era]:
        alts.append(re.escape(t) + ('(?!前传)' if t == '迷宫纪' else ''))
    return '(?:%s)' % '|'.join(alts)


# ---------------- 立绘表 ----------------
def portrait_tables():
    groups = {}
    for era, nm, en, start, leg in fa.people():
        if 'por_%s.webp' % en not in fa.URL or '（' in nm or not 1 < len(nm) <= 8:
            continue
        groups.setdefault((era, nm), []).append((start, leg, en))
    css = {e: [] for e in TOK}
    count = {e: 0 for e in TOK}
    for (era, nm), vs in sorted(groups.items()):
        vs.sort()
        last = max(v[0] for v in vs)
        plain = [v for v in vs if not v[1] and v[0] == last] or [v for v in vs if not v[1]] or vs
        legend = [v for v in vs if v[1]]
        pv = plain[-1][2]
        lv = (legend[-1] if legend else plain[-1])[2]
        sel_x = ','.join('[data-xe="%s"]' % t for t in TOK[era])
        sel_l = ','.join('[data-xe="%s传奇"]' % t for t in TOK[era])
        imp = lambda en: ';'.join(x + '!important' for x in fa.por_vals(en).split(';'))
        if lv == pv:          # 没有传奇那一版的，两种写法并一条
            css[era].append('%s:has(.sz-npc:is(%s,%s)[data-portrait="%s"]) %s[data-portrait="%s"]{%s}' % (G, sel_x, sel_l, nm, SEL, nm, imp(pv)))
        else:
            css[era].append('%s:has(.sz-npc:is(%s)[data-portrait="%s"]) %s[data-portrait="%s"]{%s}' % (G, sel_x, nm, SEL, nm, imp(pv)))
            css[era].append('%s:has(.sz-npc:is(%s)[data-portrait="%s"]) %s[data-portrait="%s"]{%s}' % (G, sel_l, nm, SEL, nm, imp(lv)))
        count[era] += 1
    head = '/* 奥尔德兰·跨纪的人（模组）：%s 那一纪的人在别的纪登场时用的立绘，xera_mod.py 出的 */\n'
    return {e: head % e + '\n'.join(v) + '\n' for e, v in css.items()}, count


# ---------------- 两纪的神（12-11） ----------------
# 用户：“神谱或者跨纪元的人我觉得可以考虑加上月银纪和纷争纪的神明”。神谱那一包只在月银纪、纷争纪醒，别的纪叫不醒，另出一个模组「跨纪的神」（--god）。
# 头一回并在「跨纪的人」里（1091 条、8.28 MB），平台导入报“文件无效或格式不受支持”，所以拆开；「跨纪的人」照旧是 12-07 那一份，两个可以一起装。
# 一百四十四位一位一条（档案取纷争纪那一版，月银纪那七十二位全在里头），立绘接神明那一套（行走三格、魔神座、显像）。
# 叫醒：“月银纪·名”“纷争纪的名”，或者直接写神号全名。还在世的、正史里山铜纪还在场的几位和不点名的那一位，只认带纪名的（ONLY_ERA）。
ONLY_ERA = ('璐璐薇', '欧巴德斯', '伊兹帕鲁特', '库米罗妮', '艾赫卡托尔', '朱亚', '耶万',   # 七位柱神，今天还在，全名到处在写
            '阿斯维尔', '葛摩恩', '莫罗赫',                                                    # 山铜纪拆权的三尊，山铜纪正在场
            '薇瑟兰')                                                                          # 名字不许说破


def god_tables():
    """神明那一套立绘，月银纪、纷争纪各一张表：名字和神号全名都认；衣着写 正装、显像 换那一格"""
    css, count = {'moon': [], 'strife': []}, {'moon': 0, 'strife': 0}
    _, bares = fa.god_names()
    show = {}
    for f in ('gods_zheng.json', 'gods_mo.json'):
        for g in json.load(open(os.path.join(fa.COMFY, 'epic', 'prompts', f), encoding='utf-8')):
            show[g['name']] = fa.URL.get(g['key'] + '.webp')
    got = {}
    for f in ('行走_上.json', '行走_下.json', '神座.json'):
        for e in json.load(open(os.path.join(fa.CAST, '神明', f), encoding='utf-8')):
            if 'por_%s.webp' % e['en'] in fa.URL:
                got.setdefault(e['name'], []).append(e)
    imp = lambda v: ';'.join(x + '!important' for x in v.split(';'))
    for name, vs in sorted(got.items()):
        keys = sorted({name, fa.bare_of(name, bares)})
        for era, nm in (('moon', '月银纪'), ('strife', '纷争纪')):
            e = ([v for v in vs if v.get('era') == nm] or [v for v in vs if not v.get('era')] or vs)[-1]
            en = e['en']
            if en.startswith('gt_'):
                v = '--por:url("%s");--init:none;--ot:block;--face:url("%s");--fsz:100%% auto' % (fa.URL['por_%s.webp' % en], fa.URL['art_%s.webp' % en]) + fa.ONE
            else:
                v = fa.por_vals(en, fa.THREE)
            xe = ':is(%s)' % ','.join('[data-xe="%s"],[data-xe="%s传奇"]' % (t, t) for t in TOK[era])
            nms = ':is(%s)' % ','.join('[data-portrait="%s"]' % k for k in keys)
            pre = '%s:has(.sz-npc%s%s)' % (G, xe, nms)
            css[era].append('%s %s%s{%s}' % (pre, SEL, nms, imp(v)))
            if not en.startswith('gt_'):
                css[era].append('%s .sz-npc%s%s:is([data-o^="正"],[data-o*="礼"]){--oc:2!important}' % (pre, xe, nms))
            if show.get(name):
                css[era].append('%s .sz-npc%s%s:is([data-o^="显"],[data-o^="战"],[data-o^="冒"]){%s}' % (pre, xe, nms, imp('--por:url("%s")%s' % (show[name], fa.ONE))))
            count[era] += 1
    head = '/* 奥尔德兰·跨纪的神（模组）：%s 那一纪的神在别的纪登场时用的立绘，xera_mod.py --god 出的 */\n'
    return {e: head % e + '\n'.join(v) + '\n' for e, v in css.items()}, count


GOD_HEAD = ('【跨纪的神】下面是%s在月银纪、纷争纪的神谱（模组「跨纪的神」带来的）。这一局本来就在月银纪、纷争纪的，照那一纪自己的神谱和眼下的事，不看这一条。在别的纪，分两种：\n'
            '- 只是有人提起祂，读到祂的书，走进祂的旧殿、旧座，碰上祂留下的东西：照这一局的年份看。祂在这以前倒下的，照早已陨落的神写，凡人只知道传下来的那一点，不让祂开口、显灵，也不让祂平白聚回来；这个年份祂还在的，照这一纪自己的条目写，往后的事不提前说。\n'
            '- 祂真的来到这一局了（玩家改了历史、复活了祂，或者带着旧档一起过来）：样子、性子、权柄照这一条演，正史里后来怎么倒下的这一局不作数。神力还剩几成看祂怎么回来的；没有交代的照残缺的写，比原来低，权柄先用得动一份，要信众、神骸或者够分量的事才补得回去。祂看这一纪的人和事，照祂那一纪的眼光。\n'
            '标着只给 AI 的、写着 NPC 不知道的，只拿来裁定，不写进叙述，也不让旁人说破。\n\n')


def god_entries():
    L = [e for e in json.load(open(FULL, encoding='utf-8'))['prompt']['lorebook'] if e.get('content')]
    _, bares = fa.god_names()
    out = []
    for e in L:
        m = re.match(r'# 纷争纪·神谱｜(\S+)\n', e['content'])
        if not m:
            continue
        full = m.group(1)
        bare = fa.bare_of(full, bares)
        trig = ['/(?:月银纪|纷争纪)(?:传奇)?[·・的](?:%s)/' % '|'.join(re.escape(x) for x in dict.fromkeys([full, bare]))]
        if bare not in ONLY_ERA:
            trig.append('/%s/' % re.escape(full))
        body = e['content']
        if bare != '薇瑟兰':      # 【调用】写的是“纷争纪的局里怎么用”，到了别的纪不对；薇瑟兰那一条的【调用】带着不许说破的规矩，留着
            body = re.sub(r'\n【调用】[^\n]*', '', body, count=1)
        out.append({
            'enabled': True, 'triggerWords': trig, 'triggerWordsType': 'OR',
            'blackListWords': ['/纪元：(?:月银纪|纷争纪|山铜纪元年)/'], 'blackListWordsType': 'OR',
            'folder': '91·跨纪的神', 'priority': e.get('priority', 7000), 'probability': 100, 'scanDepth': 4,
            'triggerRange': ['user', 'assistant'], 'impactRange': e.get('impactRange') or ['system'], 'contentMethod': 'single',
            'content': GOD_HEAD % full + body,
        })
    assert len(out) == 144, len(out)
    return out


# ---------------- 档案 ----------------
def plain_alts(rx):
    """触发正则里不带元字符的那几个名字"""
    body = rx.strip('/').split('/')[0]
    return [a for a in re.split(r'\|', body) if re.fullmatch(r'[一-鿿]{2,8}', a)]


def entries(card):
    L = card['prompt']['lorebook']
    names_by_era = {}
    for era, nm, en, start, leg in fa.people():
        names_by_era.setdefault(era, set()).add(nm)
    pick = {}          # (纪, 名) → {'comp': e, 'leg': e, 'per': e}
    for e in L:
        m = re.match(r'(46|47|51)·(月银纪|纷争纪|山铜纪|迷宫纪)｜', e.get('folder', ''))
        if not m:
            continue
        era = ERA_OF_FOLDER[m.group(2)]
        t = e['content'].split('\n')[0].lstrip('#').strip()
        kind, names = None, []
        if m.group(1) == '47':
            mm = re.match(r'旅途同行：([^（(\s]{1,16})', t)
            if mm:
                kind, names = 'comp', [mm.group(1)]
        elif m.group(1) == '51':
            mm = re.match(r'凡世至强：.*?·\s*([^（(\s]{1,16})', t)
            if mm:
                kind, names = 'leg', [mm.group(1)]
        else:
            alts = []
            for tw in e['triggerWords'][1:]:
                alts += plain_alts(tw)
            known = names_by_era.get(era, set())
            hit = [a for a in alts if a in known]
            if hit:
                kind, names = 'per', hit
        if not kind:
            continue
        for full in names:
            short = full.split('·')[0]
            pick.setdefault((era, short), {})[kind] = (e, full)   # 照卡里的先后，后头的盖前头的（最晚那一条）
    # 同一条原文（几位写在一条里的人物条）只出一份，触发把这几位的名字并起来
    by_entry = {}
    for (era, short), d in sorted(pick.items()):
        chosen = [d[k] for k in ('comp', 'leg') if k in d] or [d['per']]
        for e, full in chosen:
            slot = by_entry.setdefault(id(e), {'e': e, 'era': era, 'names': set(), 'shorts': []})
            slot['names'] |= {full, short}
            if short not in slot['shorts']:
                slot['shorts'].append(short)
    out = []
    for slot in by_entry.values():
        e, era = slot['e'], slot['era']
        trig = '/%s(?:传奇)?[·・的](?:%s)/' % (tok_re(era), '|'.join(re.escape(f) for f in sorted(slot['names'], key=len, reverse=True)))
        who = '、'.join(slot['shorts'])
        if True:
            head = ('【跨纪的人】下面是%s原来在%s的档案（模组「跨纪的人」带来的）。出现在这一局，是玩家改了历史、复活，或者带着旧档从那一纪过来；'
                    '性子、声口、本事照档案，档案里写到的后来的下场和死因是正史，这一局不作数，照这一局发生过的事走。\n\n' % (who, TOK[era][0]))
            out.append({
                'enabled': True, 'triggerWords': [trig], 'triggerWordsType': 'OR', 'blackListWords': [], 'blackListWordsType': 'OR',
                'folder': '90·跨纪的人｜%s' % TOK[era][0], 'priority': e.get('priority', 7000), 'probability': 100, 'scanDepth': 4,
                'triggerRange': ['user', 'assistant'], 'impactRange': e.get('impactRange') or ['system'], 'contentMethod': 'single',
                'content': head + e['content'],
            })
    return out


GUIDE = '''# 跨纪的人（模组）
【调用】一直在。管前几纪、别的纪的人在这一局登场时立绘栏怎么写。
前几纪的人（正史里早已死了的、玩家改了历史救下来的、复活的、跟着旧档从别的纪一路过来的）在这一局登场时，§角色 那一行的立绘栏写 `立绘:原来那一纪·短名`，纪名写月银纪、纷争纪、山铜纪、前传、此刻其中一个，例如 `立绘:纷争纪·塔妮丝`。他在原来那一纪名字已经凝住、成了传奇，要露那一版的，写 `立绘:纷争纪传奇·塔妮丝`。只给真是从别的纪过来的那一个人这样写，这一纪本来就有的人照旧写 `立绘:短名`。他出场的每一轮都这样写，§话 里照旧只写他的短名。
写了以后，下一轮起他原来那一纪的档案会醒：性子、声口、本事照档案。档案里写到的他后来的下场是正史，这一局他在，照这一局发生过的事走。他看这一纪的人和事，照他那一纪的眼光去认，隔了几百上千年，国、钱、规矩、他认得的人都变了。
'''


GOD_GUIDE = '''# 跨纪的神（模组）
【调用】一直在。管月银纪、纷争纪的神和魔神在别的纪怎么写。
只是有人提起祂、读到祂的书、走进祂的旧殿旧座、碰上祂留下的东西，祂不在场：不立 §角色，正文里写出神号全名（例如城门的脊梁贝奥尔），下一轮祂的档案就到。
祂真的来到这一局、站在场上（玩家改了历史、复活了祂，或者带着旧档一路过来）：§角色 那一行照旧写祂的名字，立绘栏写 `立绘:纷争纪·贝奥尔`（神号不写，只写名字，月银纪的神写 `立绘:月银纪·名字`），平常走动写 `衣着:常服`，露出神的本相写 `衣着:显像`，祂出场的每一轮都这样写，§话 里只写名字。写了以后，下一轮起祂的档案会醒，样子、性子、权柄照档案。
'''


def mod_regex(urls, eras=None):
    eras = list(eras or TOK)
    toks = '|'.join(sorted([t for e in eras for t in TOK[e]], key=len, reverse=True))
    rx = [{'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant',
           'regex': '/<div class="sz-npc" data-portrait="(%s)(传奇)?" data-o="([^"]*)" data-full="([^"·・（(]{1,16})([^"]*)"/g' % toks,
           'replaceString': '<div class="sz-npc" data-portrait="$4" data-xe="$1$2" data-o="$3" data-full="$4$5"'}]
    # 队友浮栏那一格也是照立绘栏取名字的（拿到的是纪名），名字在后头的 data-n 里
    rx.append({'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant',
               'regex': '/<label class="sz-pfc" data-portrait="(%s)(传奇)?"([^>]*)><input type="checkbox"><i class="sz-pfa" data-n="([^"·・（(]{1,16})/g' % toks,
               'replaceString': '<label class="sz-pfc" data-portrait="$4" data-xe="$1$2"$3><input type="checkbox"><i class="sz-pfa" data-n="$4'})
    for era in eras:
        rx.append({'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant',
                   'regex': '/^(?=[\\s\\S]*?data-xe="%s)/' % tok_re(era),
                   'replaceString': '<link rel="stylesheet" data-aldran-xera href="%s">' % urls[era]})
    return rx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--ver', default='12-10e')
    ap.add_argument('--god', action='store_true', help='出「跨纪的神」，不带这个出「跨纪的人」')
    a = ap.parse_args()
    card = json.load(open(CARD, encoding='utf-8'))
    kind, name = ('xgod', '跨纪的神') if a.god else ('xpor', '跨纪的人')
    tables, count = god_tables() if a.god else portrait_tables()
    os.makedirs(CSSOUT, exist_ok=True)
    man = json.load(open(MAN, encoding='utf-8')) if os.path.exists(MAN) else {}
    files, urls = {}, {}
    for era, css in tables.items():
        sha = hashlib.sha256(css.encode('utf-8')).hexdigest()[:12]
        fn = 'aldran_%s_%s_%s.css' % (kind, era, sha)
        open(os.path.join(CSSOUT, fn), 'w', encoding='utf-8', newline='').write(css)
        if fn in man:
            urls[era] = man[fn]
        else:
            files[fn] = css.encode('utf-8')
            urls[era] = '@XPOR_%s@' % era
        print('立绘表 %-6s %4d 人  %5d KB  %s' % (era, count[era], len(css.encode('utf-8')) // 1024, fn))
    if files and a.push:
        import css_cdn
        commit = css_cdn.push(files)
        for fn in files:
            url = 'https://cdn.jsdelivr.net/gh/%s@%s/%s' % (css_cdn.REPO, commit, fn)
            css_cdn.fetch_check(url, len(files[fn]))
            man[fn] = url
            urls[re.match(r'aldran_x[a-z]+_([a-z]+)_', fn).group(1)] = url
        json.dump(man, open(MAN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ents = god_entries() if a.god else entries(card)
    by = {}
    for e in ents:
        by[e['folder']] = by.get(e['folder'], 0) + 1
    guide = {'enabled': True, 'triggerWords': ['/^/'], 'triggerWordsType': 'OR', 'blackListWords': [], 'blackListWordsType': 'OR',
             'folder': '91·跨纪的神' if a.god else '90·跨纪的人｜说明', 'priority': 7900, 'probability': 100, 'scanDepth': 1, 'triggerRange': ['user', 'assistant'],
             'impactRange': ['system'], 'contentMethod': 'single', 'content': (GOD_GUIDE if a.god else GUIDE).strip()}
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': [guide] + ents},
           'assistantRegexReplace': mod_regex(urls, tables), 'injectStyles': '', 'voices': []}
    import safe_regex_py  # 平台的 safe-regex 检查，过不了的整条不用，这里拦住
    safe_regex_py.check_card(mod)
    os.makedirs(OUT, exist_ok=True)
    fn = os.path.join(OUT, '奥尔德兰模组_%s_%s.json' % (name, a.ver))
    json.dump(mod, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('档案副本', len(ents), '条', by)
    print('模组', fn, os.path.getsize(fn) // 1024, 'KB', '｜还没推图床的立绘表：%s' % '、'.join(files) if files and not a.push else '')


if __name__ == '__main__':
    main()
