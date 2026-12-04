# 把一棵树的 JSON 印成给人读的 md：一格一节，每张写接在哪几张、牌面、两面、旧识、背着的事、给什么。
#   python -I -X utf8 树/三写/to_md.py <树.json> <输出.md> <标题>
import io, json, re, sys
src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
T = json.loads(re.sub(r'^```(?:json)?\s*|\s*```$', '', io.open(src, encoding='utf-8').read().strip()))
AGE = ['六到八岁', '八到十岁', '十到十二岁', '十二到十四岁', '十四到十六岁', '十六到十八岁']
STN = {'STR': '力量', 'DEX': '敏捷', 'MANA': '魔力', 'MIND': '精神', 'VGR': '体魄', 'FTH': '感应'}
ORG = {'list_wall': '名单墙下的孩子', 'bk_cat_street': '一条街养大的', 'tiefling_o_wellborn': '父母不是魔族的有角孩子', 'orphanage': '孤儿院', 'halfling_ladle': '掌锅人家', 'guild_counter': '公会柜台底下长大的', 'dwarf_noforge': '报不出炉的孩子', 'crew': '冒险团的团宠', 'plain': '寻常人家', 'legend': '传奇的孩子', 'legend_pupil': '老传奇捡回去的', 'dolan': '第一百二十九个学徒', 'merchant': '商号的少东家', 'twin': '双生的另一半', 'sickly': '治疗院的小药罐子', 'hearer': '听得见残响的', 'nothing': '什么也没亮的'}
by = {n['id']: n for n in T['nodes']}
L = ['# ' + title, '', '出生地：' + T.get('d', ''), '', '每张牌前头的“接在”是它从上一格哪几张长出来；第 0 格写“出生地”的谁都长得出，写“人家”的只给那一家养大的孩子。', '']
for s in range(6):
    L += ['## ' + AGE[s], '']
    for n in [x for x in T['nodes'] if x['slot'] == s]:
        fr = []
        for f in n['from']:
            if f.startswith('p_'): fr.append('出生地')
            elif f.startswith('o_'): fr.append('人家：' + ORG.get(f[2:], f[2:]))
            elif f in by: fr.append(by[f]['t'])
        cond = ''
        if n.get('need'):
            fl = (n['need'].get('fl') or [''])[0]
            cond = '（只给带着另一个世界记忆的孩子）' if fl == 'earth' else '（之前跟米娅照过面才长）' if fl == 'bd_mia' else '（带条件：%s）' % fl
        g = ' '.join('%s+%d' % (STN.get(k, k), v) for k, v in (n.get('st') or {}).items())
        g += ('｜会 ' + '、'.join(n['sk'])) if n.get('sk') else ''
        g += '｜痕 ' + '、'.join(n.get('mk') or {})
        L.append('**【%s】**%s　　接在：%s' % (n['t'], cond, '、'.join(fr)))
        L.append('')
        L.append(n.get('d', ''))
        if n.get('b'):
            L.append('')
            L.append('> 两面：〔%s〕／〔%s〕→【%s】%s' % (n.get('pick', ''), n['b'].get('pick', ''), n['b'].get('t', ''), n['b'].get('d', '')))
        if n.get('bond'):
            b = n['bond']
            L.append('')
            L.append('> 旧识·%s：%s%s%s' % (b.get('n', ''), b.get('how', ''), ('｜我对她：' + b['me']) if b.get('me') else '', ('｜她对我：' + b['her']) if b.get('her') else ''))
        hk = n.get('hook') or (n.get('b') or {}).get('hook')
        if hk:
            L.append('')
            L.append('> 背着的事：' + hk)
        L.append('')
        L.append('<small>' + g + '</small>')
        L.append('')
io.open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('写了', out)
