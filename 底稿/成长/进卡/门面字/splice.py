# 12-05 把 Gemini 改好的九条规则之书条目换回成稿，速览两句和建档按钮换上新字。可重跑。
import io, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
B = os.path.join(ROOT, '底稿', '规则之书', '成稿')
src = io.open(os.path.join(HERE, '成稿.md'), encoding='utf-8').read()
parts = re.split(r'^<!-- 出自 ([^ ]+) -->\n', src, flags=re.M)
n = 0
for i in range(1, len(parts), 2):
    f, body = parts[i], parts[i + 1].strip() + '\n'
    t = re.match(r'^## (.+)$', body, re.M).group(1)
    p = os.path.join(B, f)
    s = io.open(p, encoding='utf-8').read()
    m = re.search(r'^## ' + re.escape(t) + r'\n.*?(?=^## |\Z)', s, re.S | re.M)
    assert m, (f, t)
    old = m.group(0)
    tail = '\n' if old.endswith('\n\n') else ''
    new = body + tail
    if old != new:
        s = s[:m.start()] + new + s[m.end():]
        io.open(p, 'w', encoding='utf-8', newline='').write(s); n += 1
print('规则之书换了 %d 条' % n)
S = json.load(io.open(os.path.join(HERE, '短句.json'), encoding='utf-8'))
QR = os.path.join(ROOT, '底稿', '门面', '共用', 'quickref.js')
SH = os.path.join(ROOT, '底稿', '门面', '小样_外壳', 'shell.js')
reps = [
    (QR, '等级靠做事攒经验涨。跨一个位阶要过一道坎，不是攒够了数就自己过去。', S['su_1']),
    (QR, '<p>用哪一样，哪一样涨。</p>', '<p>' + S['su_2'] + '</p>'),
    (SH, "['魂游', '魂游 · 难而公平']", "['魂游', '%s']" % S['op_1']),
    (SH, "['清爽', '清爽 · 路人只在正文里']", "['清爽', '%s']" % S['op_2']),
    (SH, "['热闹', '热闹 · 打过交道的也立一栏']", "['热闹', '%s']" % S['op_3']),
    (SH, "['慢', '慢 · 慢慢养']", "['慢', '%s']" % S['op_4']),
    (SH, "['快', '快 · 升得快']", "['快', '%s']" % S['op_5']),
    (SH, "'进了局也能改，打出【难度：魂游】【路人：热闹】【成长：慢】这样的字就切。防抢话开着，她不替你说话、不替你拿主意。关着，你定下的事她替你写完。'", "'%s'" % S['op_6']),
]
m = 0
for f, a, b in reps:
    s = io.open(f, encoding='utf-8').read()
    if b in s:
        continue
    assert s.count(a) == 1, (os.path.basename(f), a[:20])
    io.open(f, 'w', encoding='utf-8', newline='').write(s.replace(a, b)); m += 1
print('短句换了 %d 处' % m)
