# 快速建档界面字的洗稿（11-30，Gemini 过的，主会话收）：照 回复.json 里不是 TPL 的那几条换 shell.js 快速建档那一段。
#   python -X utf8 底稿/门面/第二轮/建档/快速建档_洗稿/apply_ui.py [--write]
# 不收的：地标那一行（land）照图写死了，图跟着起点换，留原样，只把此刻那一张改成“到站的风景”。
# 同一个旧串在几纪里都有的（本事和命星、为什么上路……），照 where 里写的那一纪那一行换，月银纪那一行另有说法。
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
P = '底稿/门面/小样_外壳/shell.js'
R = json.load(open('底稿/门面/第二轮/建档/快速建档_洗稿/回复.json', encoding='utf-8'))
s = open(P, encoding='utf-8').read()
a = s.index('/* ---------- 快速建档（11-30')
b = s.index('/* ---------- 点和填 ---------- */', a)
seg = s[a:b]
lines = seg.split('\n')
SKIP_LAND = True
done, miss = 0, []
for o in R:
    w, old, new = o['where'], o['old'], o['new']
    if w.startswith('TPL') or w.startswith('门口'):
        continue
    if '.land' in w:
        if w.startswith('QK_LAB.now'):
            new = '到站的风景'
        else:
            continue
    m = re.match(r'QK_LAB\.(\w+)\.', w)
    if m:
        era = m.group(1)
        k = [i for i, l in enumerate(lines) if re.match(r'\s+%s: \{' % re.escape(era), l)]
        if not k:
            miss.append(w); continue
        i = k[0]
        # 这一纪的对象可能占两行（rows 那一行接在下一行）
        for j in (i, i + 1):
            if "'%s'" % old in lines[j]:
                lines[j] = lines[j].replace("'%s'" % old, "'%s'" % new, 1)
                done += 1
                break
        else:
            miss.append(w)
        continue
    t = '\n'.join(lines)
    c = t.count(old)
    if c == 0:
        miss.append(w); continue
    t = t.replace(old, new)
    lines = t.split('\n')
    done += 1
seg2 = '\n'.join(lines)
# 门口那张快速建档的牌在 gate() 里，不在这一段
g = [o for o in R if o['where'].startswith('门口')]
s2 = s[:a] + seg2 + s[b:]
for o in g:
    new = o['new'].replace('由 AI 自动补全', '她替你补全').replace('跳过神殿开场剧情', '跳过殿里那一轮序幕')
    if s2.count(o['old']) == 1:
        s2 = s2.replace(o['old'], new); done += 1
    else:
        miss.append(o['where'])
print('换了', done, '没找到', miss)
if '--write' in sys.argv:
    open(P, 'w', encoding='utf-8', newline='\n').write(s2)
    print('写了')
