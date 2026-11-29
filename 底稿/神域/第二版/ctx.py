# 验收时查词：成稿里一个词在这一域的材料里有没有、原话怎么说。
#   python -I -X utf8 底稿/神域/第二版/ctx.py <域> 词1 词2 …
# 在这一域的活包（包/<坛号>_<域>.md，dom2.py cut 切的，不进库）里找每个词，各印至多三处，前后各三十个字。
# 活包前头是派活说明，说明里举的例子也会被搜到，看的时候认一下是不是材料那一截。
import glob
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
dom = sys.argv[1]
hit = [p for p in glob.glob(os.path.join(HERE, '包', '*.md')) if os.path.basename(p)[3:-3] == dom]
assert hit, '没有这一域的活包（先 dom2.py cut）：' + dom
t = open(hit[0], encoding='utf-8').read().replace('\n', '⏎')
k = t.find('材料：' + dom)
body = t[k:] if k >= 0 else t
for w in sys.argv[2:]:
    out, i = [], 0
    while len(out) < 3:
        j = body.find(w, i)
        if j < 0:
            break
        out.append(body[max(0, j - 30):j + len(w) + 30])
        i = j + len(w)
    print('【%s】%s' % (w, ' ｜ '.join(out) if out else '（材料里没有）'))
