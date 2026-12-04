# 只读：exec mk_tree.py 拿 SPECIALS、PASSIVES，连 stars.json 里的效果一起印成批次文件
import io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TREE_DIR = os.path.dirname(HERE)
sys.path.insert(0, TREE_DIR)
import tree
ns = tree.load()
SP, PA = ns['SPECIALS'], ns['PASSIVES']
stars = {str(s['id']): s for s in ns['STARS']['stars']}
rows = []
for typ, L in (('S', SP), ('P', PA)):
    for o in L:
        s = stars[str(o['id'])]
        rows.append(dict(id=str(o['id']), ty=typ, n=o['n'], t=o['t'], d=o['d'], miao=o['miao'], path=o['path'], name=s['name'],
                         brief=s.get('brief', ''), eff=s.get('effect') or s.get('desc') or s.get('fx') or '', keys=list(s.keys())))
json.dump(rows, io.open(os.path.join(HERE, 'all.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(SP), len(PA), len(rows))
print(rows[0]['keys'])
print(json.dumps(stars[rows[0]['id']], ensure_ascii=False)[:1500])
