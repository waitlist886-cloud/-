"""把纷争纪那一页（tree_strife.html）打成 artifact 用的一包：index.html、img/、art/。
图床上的地标原画在 artifact 里取不到（只许本包的文件），先下到 art/ 再改成相对地址；
artifact 不传查询串，页头添一条挑开局年份的小条。用法 python -I -X utf8 底稿/门面/第二轮/建档/转生模拟/铺开四纪/纷争纪/mk_artifact.py（12-13 照山铜纪那一份改的）。只出文件，不发布"""
import os, re, shutil, urllib.request

ROOT = 'E:/aldran_art'
SRC = ROOT + '/底稿/门面/第二轮/建档/转生模拟/样张_树/tree_strife.html'
IMG = ROOT + '/底稿/门面/第二轮/建档/转生模拟/样张_树/img'
OUT = ROOT + '/out/命之种_纷争纪_artifact'
os.makedirs(OUT + '/img', exist_ok=True); os.makedirs(OUT + '/art', exist_ok=True)

s = open(SRC, encoding='utf-8').read()

# 一、地标原画：下到 art/，地址改相对
urls = sorted(set(re.findall(r'https://cdn\.jsdelivr\.net/gh/waitlist886-cloud/aldran-img@[0-9a-f]+/art/[A-Za-z0-9_]+\.webp', s)))
for u in urls:
    fn = u.rsplit('/', 1)[1]
    p = OUT + '/art/' + fn
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        urllib.request.urlretrieve(u, p)
    s = s.replace(u, 'art/' + fn)

# 二、本地小画：页面里点到名字的都拷过去
names = [f[:-5] for f in os.listdir(IMG) if f.endswith('.webp')]
used = [n for n in names if ('"' + n + '"' in s) or ("'" + n + "'" in s) or ('img/' + n) in s]
for n in used:
    shutil.copyfile(IMG + '/' + n + '.webp', OUT + '/img/' + n + '.webp')
for n in ('map_strife_mid', 'map_strife_futa'):          # 底图照开局年份换，页面里写的是带 .webp 的名字
    shutil.copyfile(IMG + '/' + n + '.webp', OUT + '/img/' + n + '.webp')

# 三、挑开局年份的小条
BAR = '''<div id="yrbar" style="position:sticky;top:0;z-index:50;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;padding:8px 14px;background:rgba(12,14,24,.92);border-bottom:1px solid rgba(214,180,110,.45);font:14px/1.4 'Noto Serif SC',serif;color:#e8dcc0">
<span style="color:#d6b46e">开局那一年（满十八岁那一年）</span>
<span id="yrnow" style="font-weight:600"></span>
<span style="display:flex;flex-wrap:wrap;gap:6px">
<button data-y="20">灰 20</button><button data-y="150">白石 150</button><button data-y="250">白石 250</button><button data-y="600">灯 600</button><button data-y="2000">炮 2000</button><button data-y="6000">浮塔 6000</button><button data-y="9500">铁狼 9500</button><button data-y="10850">号角 10850</button><button data-y="11020">号角 11020</button>
</span>
<span style="display:flex;gap:6px;align-items:center"><input id="yrin" type="number" min="2" max="11034" placeholder="2 到 11034" style="width:7.5em;font-size:16px;padding:4px 6px;background:#1c1f2e;color:#e8dcc0;border:1px solid #6b5a36;border-radius:6px"><button id="yrgo">换这一年，从头长</button></span>
</div>
<style>#yrbar button{font:inherit;font-size:13px;padding:5px 10px;min-height:32px;border-radius:999px;border:1px solid #6b5a36;background:#22263a;color:#e8dcc0;cursor:pointer}#yrbar button.on{background:#d6b46e;color:#1b1608;border-color:#d6b46e}</style>
<script>{
const bar=document.getElementById('yrbar');
function show(){const y=window.__YR?window.__YR():'';document.getElementById('yrnow').textContent='纷争纪 '+y+' 年';for(const b of bar.querySelectorAll('button[data-y]'))b.classList.toggle('on',+b.dataset.y===y);}
function go(y){if(!window.__setYR)return;window.__setYR(y);const r=document.querySelector('button[data-a="reset"]');if(r)r.click();show();}
bar.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.y)go(+b.dataset.y);if(b.id==='yrgo'){const v=+document.getElementById('yrin').value;if(v>=2&&v<=11034)go(v);}});
window.addEventListener('load',()=>{go(2000);});
}</script>
'''
s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + BAR, s, count=1)
if '<meta name="claude:search"' not in s:
    s = s.replace('</title>', '</title>\n<meta name="claude:search" content="奥尔德兰建档里的前半生沉浸人生，纷争纪那一段：挑一粒魂，种进一处出生地，一层一层长出童年的枝叶，十八岁那天结出命路。页头挑开局年份，2 到 11034 年。">', 1)
open(OUT + '/index.html', 'w', encoding='utf-8').write(s)
print('原画', len(urls), '小画', len(used), 'index', round(len(s.encode()) / 1e6, 2), 'MB')
