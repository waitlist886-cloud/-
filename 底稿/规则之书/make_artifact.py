#!/usr/bin/env python3
# 规则之书单独成页（12-03）：给作者在手机上看的 artifact。不带牌桌，一开就是书。
#   python -I -X utf8 底稿/规则之书/make_artifact.py     写 out/规则之书_artifact/规则之书.html 和 files.json（发布时要带的文件表）
# 样式和脚本（rulebook、quickref）直接写进这一页；数据和图照页面里的相对地址放在旁边（common/data/rule/、common/assets/rule/）。
# 成稿、界面字、图改了：先 build_book.py（或 界面字/apply_ui.py apply），再跑这一支，再重新发布同一个文件。
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
COMMON = os.path.join(ROOT, '底稿', '门面', '共用')
OUT = os.path.join(ROOT, 'out', '规则之书_artifact')
NL = chr(10)
rd = lambda p: io.open(os.path.join(COMMON, p), encoding='utf-8').read()

css = rd('quickref.css') + NL + rd('rulebook.css')
js = rd('quickref.js') + NL + rd('rulebook.js')
assert '</script' not in js.lower() and '</style' not in css.lower()

page = '''<title>规则之书</title>
<style>
:root{color-scheme:dark}
html,body{height:100%}
body{margin:0;background:#070914;color:#ece5d6}
''' + css + '''
/* 单独成页：没有牌桌可回，合上那一枚不要 */
#rb .rb-x{display:none}
</style>
<script>
''' + js + '''
</script>
<script>
(function () {
  var spoil = false;
  RuleBook.init({
    spoil: function () { return spoil; },
    setSpoil: function (v) { spoil = !!v; },
    onClose: function () { setTimeout(function () { RuleBook.open(); }, 0); }
  });
  RuleBook.open();
})();
</script>
'''
os.makedirs(OUT, exist_ok=True)
hp = os.path.join(OUT, '规则之书.html')
io.open(hp, 'w', encoding='utf-8', newline=NL).write(page)

files = {}
for sub in ('data/rule', 'assets/rule'):
    d = os.path.join(COMMON, sub)
    for f in sorted(os.listdir(d)):
        if f.endswith(('.json', '.webp')) and f != 'meds.json':
            files['common/%s/%s' % (sub, f)] = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')
json.dump(files, io.open(os.path.join(OUT, 'files.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
size = sum(os.path.getsize(os.path.join(ROOT, v)) for v in files.values())
print(hp, os.path.getsize(hp) // 1024, 'KB；旁边的文件', len(files), '个', size // 1024, 'KB')
