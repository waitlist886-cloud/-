#!/usr/bin/env python3
# 前半生时间格的样张（12-03，方向稿在仓库根 前半生时间格_方向稿.md）：把牌的数据拼进 mock_src.html，出 mock.html，小画拷到 img/。
#   python -I -X utf8 底稿/门面/第二轮/建档/时间格/mk_mock.py
# 牌面的字：现成的十五张照 小样_外壳/data/life.json 此刻那一段（有阿卡迪亚说法的用阿卡迪亚那一句，样张把出生地固定在那里），
# 新添的六张牌、五桩邂逅、三套样板、界面字是 Gemini 写的（样张字_gemini.json，派活 样张字_活.md），主会话收稿改过的记在 样张字_定稿.json（有它就用它）。
# 格子编号 0 到 5：孩童三格（6–8、8–10、10–12 岁）、少年三格（12–14、14–16、16–18 岁）。from、to 是这张牌能从哪一格开始排。
# st 写的是启源档人类的点数（一格 4 点）；sk 一格的牌至多一门；give、need 是联动的记号；hidden 是没见到这个记号以前只露背面。
import io
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = os.path.normpath(os.path.join(HERE, '..', '..', '..', '小样_外壳'))
NL = chr(10)
life = json.load(io.open(os.path.join(SHELL, 'data', 'life.json'), encoding='utf-8'))['eras']['now'][0]
L = {(k, o['id']): o for k in ('child', 'youth', 'home') for o in life[k]}
gp = os.path.join(HERE, '样张字_定稿.json')
if not os.path.exists(gp):
    gp = os.path.join(HERE, '样张字_gemini.json')
G = json.load(io.open(gp, encoding='utf-8')) if os.path.exists(gp) else {'cards': {}, 'meets': {}, 'presets': {}, 'ui': {}}
me = lambda s: (s or '').replace('你', '我')

# (id, 段, 占几格, from, to, 点数, 本事, 另外的)
DEF = [
    ('guild_counter', 'child', 1, 0, 2, {'MIND': 4}, ['识字'], {}),
    ('ride_roof', 'child', 1, 0, 2, {'DEX': 4}, [], {}),
    ('tend_wounded', 'child', 1, 0, 2, {'VGR': 2, 'FTH': 2}, [], {}),
    ('stray_echo', 'child', 1, 0, 2, {'MANA': 2, 'MIND': 2}, ['冥想'], {}),
    ('alley_brawl', 'child', 1, 0, 2, {'STR': 2, 'VGR': 2}, [], {'give': ['martial'], 'tag': ['练过身手']}),
    ('hidden_coin', 'child', 1, 0, 2, {'DEX': 2, 'MIND': 2}, ['发现隐藏'], {}),
    ('choir_bell', 'child', 1, 0, 2, {'FTH': 4}, ['音乐'], {}),
    ('tutor_banquet', 'child', 1, 0, 2, {'MIND': 4}, ['交涉'], {}),
    ('odd_job', 'both', 1, 0, 5, {'DEX': 2, 'VGR': 2}, [], {'new': 1, 'pic': 'lifenow_home_dock_labor'}),
    ('sanctuary_novice', 'both', 2, 2, 4, {'MIND': 4, 'FTH': 4}, ['炼药', '信仰'], {'new': 1, 'give': ['sanct'], 'src': ('youth', 'sanctuary_novice')}),
    ('academy_enter', 'youth', 1, 3, 4, {'MANA': 2, 'MIND': 2}, ['施法'], {'new': 1, 'give': ['academy'], 'src': ('youth', 'academy_year'), 'pic': 'lifenow_youth_academy_year'}),
    ('academy_lab', 'youth', 1, 4, 5, {'MANA': 4}, ['施法'], {'new': 1, 'need': ['academy'], 'pic': 'lifenow_home_artificer_kin'}),
    ('academy_field', 'youth', 1, 5, 5, {'DEX': 2, 'VGR': 2}, ['发现隐藏'], {'new': 1, 'need': ['academy'], 'pic': 'lifenow_youth_porter_dive'}),
    ('back_alley', 'youth', 1, 3, 5, {'DEX': 4}, ['隐匿'], {}),
    ('outskirt_hunt', 'youth', 1, 3, 5, {'STR': 2, 'DEX': 2}, ['武器熟练度'], {'give': ['martial'], 'tag': ['练过身手']}),
    ('pilgrim_road', 'youth', 1, 3, 5, {'MIND': 2, 'FTH': 2}, ['旅行'], {}),
    ('forge_bench', 'youth', 2, 3, 4, {'STR': 6, 'VGR': 2}, ['锻造', '举重'], {}),
    ('knight_squire', 'youth', 2, 3, 4, {'STR': 4, 'VGR': 4}, ['武器熟练度', '骑术'], {'give': ['martial'], 'tag': ['练过身手']}),
    ('porter_dive', 'youth', 1, 5, 5, {'DEX': 2, 'VGR': 2}, ['旅行'], {}),
    ('grey_cloak', 'youth', 1, 5, 5, {'STR': 2, 'FTH': 2}, ['武器熟练度', '信仰'], {'new': 1, 'need': ['sanct', 'martial'], 'hidden': 'sanct', 'pic': 'lifenow_youth_knight_squire',
                                                                              'tag': ['命路偏断罪或悲悯'], 'contact': '同期的灰斗篷搭档，站位是两个人一起练出来的', 'hook': '圣堂记了我的名，离开圣堂去当冒险者得有个交代'}),
]
cards, pics = [], set()
for cid, stage, cost, a, b, st, sk, ex in DEF:
    src = ex.get('src') or (stage if stage != 'both' else 'child', cid)
    o = L.get(src) or {}
    g = (G['cards'].get(cid) or {}) if ex.get('new') else {}
    t = g.get('t') or o.get('t') or cid
    d = g.get('d') or (o.get('by') or {}).get('arcadia') or o.get('d') or '（字还没到）'
    pic = ex.get('pic') or 'lifenow_%s_%s' % src
    pics.add(pic)
    c = {'id': cid, 'stage': stage, 'cost': cost, 'from': a, 'to': b, 'st': st, 'sk': sk, 't': t, 'd': d, 'pic': pic}
    for k in ('give', 'need', 'hidden', 'tag'):
        if ex.get(k):
            c[k] = ex[k]
    c['contact'] = ex.get('contact') or me(o.get('contact')) or ''
    c['hook'] = ex.get('hook') or me(o.get('hook')) or ''
    if cid == 'grey_cloak':
        c['hint'] = '在圣堂待满两年，这张牌才翻得开'
    cards.append(c)
T = {c['id']: c['t'] for c in cards}
NEED = {'academy': T['academy_enter'], 'sanct': T['sanctuary_novice'], 'martial': '练过身手（打过架、驱过兽、当过侍从都算）'}
MEET = [('ariya', 'academy_enter', '艾莉娅·罗森塔尔'), ('sylphy', 'academy_enter', '希露菲'), ('fiona', 'sanctuary_novice', '菲奥娜'), ('mia', 'back_alley', '米娅'), ('alice', 'tend_wounded', '爱丽丝')]
meets = [dict(k=k, on=on, name=nm, t=(G['meets'].get(k) or {}).get('t') or nm, d=(G['meets'].get(k) or {}).get('d') or '（字还没到）', line=(G['meets'].get(k) or {}).get('line') or '') for k, on, nm in MEET]
PRE = [('p_academy', [('guild_counter', 0), ('ride_roof', 1), ('stray_echo', 2), ('academy_enter', 3), ('academy_lab', 4), ('academy_field', 5)], ['ariya']),
       ('p_alley', [('odd_job', 0), ('hidden_coin', 1), ('alley_brawl', 2), ('back_alley', 3), ('outskirt_hunt', 4), ('porter_dive', 5)], ['mia']),
       ('p_sanct', [('tend_wounded', 0), ('choir_bell', 1), ('sanctuary_novice', 2), ('outskirt_hunt', 4), ('grey_cloak', 5)], ['fiona'])]
presets = [dict(t=(G['presets'].get(k) or {}).get('t') or k, d=(G['presets'].get(k) or {}).get('d') or '', put=put, met=met) for k, put, met in PRE]
UI0 = {'railChild': '孩童 · 六到十二岁', 'railYouth': '少年 · 十二到十八岁', 'slotEmpty': '这两年还空着', 'poolHd': '这几年，你在做什么', 'poolTip': '点一张牌放进下一个空格，再点一下收回来',
       'costN': '占 {n} 格', 'lockNeed': '要先{事}', 'lockAge': '{n} 岁以后才排得上', 'meetHd': '那两年，你还遇见过谁', 'meetTip': '至多记两位，也可以谁都不记', 'presetHd': '不想自己排，就挑一套现成的', 'hiddenCard': '还有一条路没露面'}
ui = dict(UI0)
ui.update({k: v for k, v in (G.get('ui') or {}).items() if v and k in UI0})
assert '{n}' in ui['costN'] and '{事}' in ui['lockNeed']
HEAD = '一格两年。有的牌要到了年纪才排得上，有的要先做过别的事。排一张，六维跟着变一回。'
js = lambda x: json.dumps(x, ensure_ascii=False)
data = 'const CARDS = %s;%sconst MEETS = %s;%sconst PRESETS = %s;%sconst UI = %s;%sconst NEED = %s;%sconst HEAD = %s;' % (js(cards), NL, js(meets), NL, js(presets), NL, js(ui), NL, js(NEED), NL, js(HEAD))
src = io.open(os.path.join(HERE, 'mock_src.html'), encoding='utf-8').read()
assert src.count('/*DATA*/') == 1
io.open(os.path.join(HERE, 'mock.html'), 'w', encoding='utf-8', newline=NL).write(src.replace('/*DATA*/', data))
# 发布成 artifact 用的那一份：发布时外头会套一层壳，页面里不带 doctype、html、head、body 这几个标签
import re
page = src.replace('/*DATA*/', data)
style = re.search(r'<style>.*?</style>', page, re.S).group(0)
body = re.search(r'<body>(.*)</body>', page, re.S).group(1)
io.open(os.path.join(HERE, 'artifact.html'), 'w', encoding='utf-8', newline=NL).write('<title>前半生时间格样张</title>' + NL + '<meta name="claude:viewport-fit-sides" content="cover">' + NL + style + NL + body.strip() + NL)
os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)
tot = 0
for p in sorted(pics):
    a = os.path.join(SHELL, 'assets', 'bx', p + '.webp')
    assert os.path.exists(a), p
    shutil.copyfile(a, os.path.join(HERE, 'img', p + '.webp'))
    tot += os.path.getsize(a)
print('牌', len(cards), '邂逅', len(meets), '样板', len(presets), '｜小画', len(pics), '张', tot // 1024, 'KB', '｜字用的是', os.path.basename(gp) if os.path.exists(gp) else '占位')
