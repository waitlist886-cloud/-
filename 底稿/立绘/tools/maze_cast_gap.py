# 四纪里有立绘、1001 年那一套（roster.json）里没有的人，哪些在 1001 年那一局的条目里露面
# 用法：python -I -X utf8 maze_cast_gap.py <成卡.json>
import json, re, sys, collections
sys.path.insert(0, '底稿/状态栏/大框')
import four_era_art as FA

card = json.load(open(sys.argv[1], encoding='utf-8'))
L = card['prompt']['lorebook']
body = lambda e: (e.get('content') or '') + ''.join(x.get('content', '') for x in (e.get('contents') or []))


def is_1001(i, e):
    if i < 1397:
        return True                      # 底卡那一千三百九十七条，写的就是 1001 年
    ws = ' '.join(e.get('triggerWords') or [])
    return '迷宫纪(?:100[1-9]' in ws or '命途已确认' in ws


maze = [(i, body(e)) for i, e in enumerate(L) if is_1001(i, e)]
print('1001 年那一局的条目', len(maze), '条')
roster = json.load(open('底稿/状态栏/大框/roster.json', encoding='utf-8'))
have = collections.defaultdict(list)
for era, nm, en, start, leg in FA.people():
    if era != 'maze' and 'por_%s.webp' % en in FA.URL:
        have[nm].append((era, start, leg, en))
cands = []
for nm, vs in have.items():
    if nm in roster or len(nm) < 2:
        continue
    hits = [(i, t) for i, t in maze if nm in t]
    if not hits:
        continue
    # 标题里就是这个人的条目（他在 1001 年有自己的一条）
    own = [i for i, t in hits if nm in t.strip().split('\n')[0]]
    cands.append((len(own), len(hits), nm, vs, own, hits))
cands.sort(key=lambda x: (-x[0], -x[1]))
print('有图、不在 1001 那一套里、在 1001 的条目里露面的', len(cands), '人；其中在 1001 有自己条目的', sum(1 for c in cands if c[0]), '人\n')
for n_own, n_hit, nm, vs, own, hits in cands:
    if n_own == 0 and n_hit < 3:
        continue
    eras = '、'.join('%s%s:%s' % (e, '★' if leg else '', en) for e, s, leg, en in sorted(vs, key=lambda v: (FA.ORDER.index(v[0]), v[1])))
    t0 = ''
    if own:
        t0 = L[own[0]]['content'].strip().split('\n')[0][:44]
    print(f'{nm}｜自己的条目 {n_own}｜露面 {n_hit} 条｜{eras}｜{t0}')
