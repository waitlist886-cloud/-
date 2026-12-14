# 来客页的预览 artifact：整本 index.html 只留“别处来的人”这一节，数据写进页面（artifact 里 fetch 不到旁边的文件），图发在旁边。
import json, os, shutil, io
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); O = os.path.normpath(os.path.join(B, '..', '..', '..', 'out', '来客页_artifact'))
t = open(os.path.join(B, 'index.html'), encoding='utf-8').read()
J = lambda n: json.load(open(os.path.join(B, 'data', n), encoding='utf-8'))
a = J('atlas.json'); g = J('guests.json')
a = {'pa': a['pa'], 'people': []}
ks = [p['key'] for p in g['people']]; cs = [p['key'] for p in a['people']]
data = {'data/now.json': J('now.json'), 'data/atlas.json': a, 'data/guests.json': g, 'data/have.json': {'ps': cs}, 'data/cg.json': {}}
shim = '<script>(()=>{const D=%s;const f=window.fetch;window.fetch=(u,o)=>D[u]?Promise.resolve(new Response(JSON.stringify(D[u]))):f(u,o)})();</script>' % json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
hide = '<style>#hero,#people,#road,#map,#sites,#end,#atBtn,#wbBtn,[data-atlas]{display:none!important}#people{padding-top:80px}</style>'
html = '<!DOCTYPE html>\n<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>别处来的人 · 预览</title><meta name="claude:search" content="别处来的人：同人卡《奥尔德兰》1001 年那一本书里“异界来客”模组的角色页预览。十张艺术照大卡，深蓝紫底，点开看档案、四套衣着和九格表情。"></head><body>' + shim + t + hide + '</body></html>'
os.makedirs(O, exist_ok=True); open(os.path.join(O, 'index.html'), 'w', encoding='utf-8', newline='\n').write(html)
F = ['assets/%s/%s.webp' % (d, k) for d in ('art', 'ps') for k in ks + cs] + ['assets/ps/k_phainon_egg.webp']
fl = [{'as': 'index.html', 'path': O.replace('\\', '/') + '/index.html'}]; n = 0
for f in F:
    p = os.path.join(B, f)
    if os.path.exists(p): fl.append({'as': f, 'path': p.replace('\\', '/')}); n += os.path.getsize(p)
json.dump(fl, open(os.path.join(O, 'files.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(fl), '个', n // 1048576, 'MB', os.path.getsize(os.path.join(O, 'index.html')) // 1024, 'KB')
