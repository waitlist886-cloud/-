# 门面建档的测试页（12-05，用户：“照着现有的门面，把种树替换沉浸并修正补全。不过不推先，而是做成artifact我测测”）
# 只带此刻那一本（迷宫纪1001年）的建档：外壳的样式和脚本整段写进一页，牌桌和四本书不带，换成一块挑起点的小牌；
# 文件照原路径发在页面旁边（data/、assets/、tree/、common/ 那几样），图床、指针一概不动。
#   python -I -X utf8 mk_test.py      出 page.html 和 files_1.txt、files_2.txt（两回发布，一回至多 255 个文件）
import io, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
SH = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '小样_外壳'))
css = io.open(os.path.join(SH, 'shell.css'), encoding='utf-8').read()
js = io.open(os.path.join(SH, 'shell.js'), encoding='utf-8').read()
assert '</script' not in js and '</style' not in css
Q = json.load(io.open(os.path.join(SH, 'data', 'quick.json'), encoding='utf-8'))
sites = [dict(n=s['n'], t=s.get('t', '')) for s in Q['books']['now']['sites']]
LAU_CSS = '''
html,body{background:#05060a;color:#efe9dc;margin:0}
body{min-height:100vh;font-family:"Noto Serif SC","Songti SC","SimSun",serif}
#lau{position:fixed;inset:0;z-index:5;overflow:auto;padding-block:max(28px,env(safe-area-inset-top,0px)) 40px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));
  background:radial-gradient(90% 70% at 50% 0%,rgba(214,176,112,.12),transparent 60%),#05060a}
#lau .in{max-width:880px;margin:0 auto}
#lau small{display:block;letter-spacing:.4em;color:#b89a62;font-size:12px}
#lau h1{margin:6px 0 10px;font-size:30px;letter-spacing:.3em;font-weight:600;color:#f3e6c4}
#lau p{margin:0 0 8px;line-height:1.85;color:#cfc6b2;font-size:14.5px;max-width:65ch}
#lau .sites{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;margin:22px 0 14px}
#lau button{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;gap:4px;padding:14px 16px;border-radius:12px;background:rgba(20,22,34,.92);
  box-shadow:inset 0 0 0 1px rgba(214,176,112,.45);transition:box-shadow .2s,transform .2s}
#lau button:hover,#lau button:focus-visible{box-shadow:inset 0 0 0 1.5px rgba(255,206,130,.95),0 0 22px rgba(255,190,90,.18);transform:translateY(-2px)}
#lau button b{font-size:16px;letter-spacing:.12em;color:#f3e6c4;font-weight:600}
#lau button span{font-size:12.5px;color:#a9a08c}
#lau .ft{font-size:12.5px;color:#8f8775}
#wbBtn,#liteBtn,#nowCard,#nowTip{display:none!important}
'''
# 12-05 用户在手机上的 artifact 里点沉浸人生，回“那一棵树没有载下来”，卡牌上的图也都没出：外壳自己 fetch 的资料（data/*.json、tree/index.html）在 artifact 的查看器里取不到。
#   测试页把这几份资料和树那一页整段写进页面（INL），外壳 fetch 之前先找这里；图照旧发在页面旁边，地址一律写相对的（__REL，外壳 artUrl、absA 认它）。
INL = {}
for f in sorted(os.listdir(os.path.join(SH, 'data'))):
    if f.endswith('.json'):
        INL['data/' + f] = io.open(os.path.join(SH, 'data', f), encoding='utf-8').read()
INL['common/data/map_maze.json'] = io.open(os.path.join(SH, 'common', 'data', 'map_maze.json'), encoding='utf-8').read()
INL['tree/index.html'] = io.open(os.path.join(SH, 'tree', 'index.html'), encoding='utf-8').read()
SHIM = ('window.__REL=1;(function(){var INL=' + json.dumps(INL, ensure_ascii=False).replace('</', '<\\/') + ';'
        'var f0=window.fetch.bind(window);window.fetch=function(u,o){var s=String(u&&u.url||u).split(/[?#]/)[0];'
        'for(var k in INL){if(s===k||s.slice(-k.length-1)==="/"+k){return Promise.resolve(new Response(INL[k],{status:200,headers:{"content-type":/\\.json$/.test(k)?"application/json":"text/html"}}));}}'
        'return f0(u,o);};})();')
page = '\n'.join([
    '<title>前半生·一棵树（建档测试）</title>',
    '<meta name="claude:viewport-fit-sides" content="cover">',
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;900&display=swap">',
    '<style>' + css + LAU_CSS + '</style>',
    '<div id="lau"><div class="in"><small>此刻 · 迷宫纪一千零一年</small><h1>建档测试</h1>',
    '<p>这一页只带了此刻那一本的建档。挑一处起点进去，门口那三张牌里的“沉浸人生”换成了一棵树：魂、生在哪、种族、血、生月、谁养大、两枚芽、六岁到十八岁每两年一枝，最后定下命路，带回建档，从名字那一步接着走到铸印。</p>',
    '<p>魂挑“连人带身落进来”的（身穿），落脚就是这一处起点，剪下来的那一截接在这里的老树上，接口系她给的一件赐物。</p>',
    '<div class="sites">' + ''.join('<button type="button" data-n="%s"><b>%s</b><span>%s</span></button>' % (s['n'], s['n'], s['t']) for s in sites) + '</div>',
    '<p class="ft">测试页没带牌桌、四本书和大图书馆；预设立绘取自外头的图床，这一页里可能显示不出来。铸印以后出的凭证可以复制，不会发到哪里去。</p></div></div>',
    '<script>' + SHIM + '</script>',
    '<script>' + js + '</script>',
    '<script>(function(){var L=document.getElementById("lau");L.addEventListener("click",function(e){var b=e.target.closest("button[data-n]");if(!b||!window.Shell)return;var n=b.dataset.n;'
    'window.Shell.startBuild({aldran:1,t:"enter",book:"maze",era:"迷宫纪",at:"1001",now:1,title:"此刻",site:n,ti:b.querySelector("span").textContent,line:"迷宫纪1001年·"+n,year:"1001"});});})();</script>',
])
io.open(os.path.join(HERE, 'page.html'), 'w', encoding='utf-8', newline='\n').write(page)
import sys
if '--local' in sys.argv:          # 本地走查用：套上文档头放进外壳目录（_tree_test.html，走查完删掉）
    io.open(os.path.join(SH, '_tree_test.html'), 'w', encoding='utf-8', newline='\n').write('<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>' + page + '</body></html>')
# 页面旁边要发的文件
B = json.load(io.open(os.path.join(SH, 'data', 'bx_art.json'), encoding='utf-8'))
want = set('assets/bx/%s.webp' % n for n in B['have'])
tree = io.open(os.path.join(SH, 'tree', 'index.html'), encoding='utf-8').read()
want |= set('assets/bx/%s.webp' % n for n in re.findall(r'@@BX@@([A-Za-z0-9_]+)\.webp', tree))
for n in re.findall(r'"img":"([A-Za-z0-9_]+)"', tree):
    want.add('assets/bx/%s.webp' % n)
for p in ('path', 'race', 'soul', 'star', 'tplace', 'torg', 'life_birth'):
    for f in os.listdir(os.path.join(SH, 'assets', 'bx')):
        if f.startswith(p):
            want.add('assets/bx/' + f)
want = {w for w in want if os.path.exists(os.path.join(SH, w))}
other = ['data/' + f for f in sorted(os.listdir(os.path.join(SH, 'data'))) if f.endswith('.json')]
other += ['assets/qk/' + f for f in sorted(os.listdir(os.path.join(SH, 'assets', 'qk')))]
other += ['tree/index.html', 'tree/map_now.webp', 'common/data/map_maze.json', 'common/assets/ui/emblem_maze.webp', 'common/assets/ui/wb_cover.webp',
          'assets/back_3.webp', 'assets/bb_3.webp', 'assets/era_3.webp', 'assets/now_card.webp', 'assets/ronova.webp']
other = [o for o in other if os.path.exists(os.path.join(SH, o))]
allf = other + sorted(want)
size = sum(os.path.getsize(os.path.join(SH, f)) for f in allf)
f1, f2 = allf[:240], allf[240:]
io.open(os.path.join(HERE, 'files_1.txt'), 'w', encoding='utf-8').write(json.dumps(f1, ensure_ascii=False))
io.open(os.path.join(HERE, 'files_2.txt'), 'w', encoding='utf-8').write(json.dumps(f2, ensure_ascii=False))
print('页面', len(page) // 1024, 'KB；文件', len(allf), '个', size // 1024 // 1024, 'MB；分两回', len(f1), len(f2))
