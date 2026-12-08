# 核成卡：python -I -X utf8 verify_built.py <成卡.json> [<试验卡.json>] [--net 把卡里引的样式文件从镜像取一遍、跟本地比大小]
# 1 闸那一条在不在、排在哪、是不是只管显示；2 五条地图页添没添条件；3 跟试验卡比显示正则（差的只该是样式文件名）；4 样式文件镜像上取不取得到。
import io, json, os, re, sys, urllib.request
ROOT = os.environ.get('ALDRAN_ROOT', 'E:/aldran_art')
sys.path.insert(0, ROOT + '/底稿/状态栏/大框')
sys.dont_write_bytecode = True
import stream_gate as SG
args = [a for a in sys.argv[1:] if not a.startswith('--')]
card = json.load(io.open(args[0], encoding='utf-8'))
R = card['assistantRegexReplace']
print('显示正则', len(R), '条（上限 500）；只管显示的从第', next(i for i, r in enumerate(R) if r.get('applyMode') == 'front-end'), '条起')
g = [i for i, r in enumerate(R) if r['regex'] == SG.RX]
assert len(g) == 1, g
g = g[0]
assert R[g]['replaceString'] == SG.REP and R[g].get('applyMode') == 'front-end' and R[g].get('enabled', True) and R[g].get('messageRole') == 'assistant', R[g]
assert R[g + 1]['regex'] == r'/^§预载｜[^\n]*\n?/gm', R[g + 1]['regex']
late = [i for i, r in enumerate(R) if i > g and r.get('applyMode') != 'front-end']
print('闸在第', g, '条，只管显示（不进存库、不发回模型），后一条是预载藏起来；闸后头存库也过的规则', len(late), '条', late[:6], '（存库那一遍不过闸，照全文套，不受影响）')
maps = [r for r in R if 'class="sz-page sz-pane p-map' in r['replaceString']]
assert len(maps) == 5 and all(r['regex'].startswith('/^' + SG.DONE_AHEAD + '(') for r in maps), [r['regex'][:50] for r in maps]
print('地图页 5 条都添了“§记忆 冒头了才搭”')
assert sum(1 for r in R if r['regex'] in ('/ⓠ/', '/ⓨ/', '/ⓑ/')) == 0 and sum(1 for r in R if r['regex'] == '/[ⓠⓨⓑ]/g') == 1
print('清记号的三条并成了一条')
if len(args) > 1:
    T = json.load(io.open(args[1], encoding='utf-8'))['assistantRegexReplace']
    assert len(T) == len(R), (len(T), len(R))
    unlink = lambda s: re.sub(r'aldran_[A-Za-z0-9_]+\.css', 'X.css', re.sub(r'aldran-img@[0-9a-f]+', 'aldran-img@X', s))
    diff = [i for i, (a, b) in enumerate(zip(R, T)) if a['regex'] != b['regex'] or a['replaceString'] != b['replaceString']]
    hard = [i for i in diff if R[i]['regex'] != T[i]['regex'] or unlink(R[i]['replaceString']) != unlink(T[i]['replaceString'])]
    print('跟试验卡比：不一样的', len(diff), '条，抹掉样式文件名和提交号以后还不一样的', len(hard), '条', [(i, R[i].get('name')) for i in hard][:8])
links = []
for r in R:
    for m in re.finditer(r'<link\b[^>]*href="([^"]+)"[^>]*>', r['replaceString']):
        links.append((m.group(1), m.group(0)))
seen = []
for u, tag in links:
    if u not in [x[0] for x in seen]:
        seen.append((u, tag))
print('卡里引的样式文件', len(seen), '个；样式格', len(card.get('injectStyles') or ''), '字')
bad = 0
for u, tag in seen:
    name = u.split('/')[-1]
    loc = ROOT + '/底稿/状态栏/外链样式/out/' + name
    size = os.path.getsize(loc) if os.path.exists(loc) else -1
    media = re.search(r'media="([^"]*)"', tag)
    line = '  %-40s 本地 %8d 字节 %s' % (name, size, ('media=' + media.group(1)) if media else '')
    if '--net' in sys.argv:
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
            data = urllib.request.urlopen(req, timeout=60).read()
            ok = len(data) == size
            line += ' ｜镜像 %d 字节 %s' % (len(data), '对' if ok else '不对！')
            bad += 0 if ok else 1
        except Exception as e:
            line += ' ｜镜像取不到！%s' % str(e)[:80]
            bad += 1
    print(line)
print('镜像上不对的', bad, '；样式地址的提交号', sorted({re.search(r'@([0-9a-f]+)', u).group(1)[:10] for u, _ in seen if re.search(r'@([0-9a-f]+)', u)}))
