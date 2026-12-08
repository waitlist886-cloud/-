# 把别家三张卡、阿兹加尔两条、我们那一局的正文按原来的先后抽成能直接读的文本
import re, sys, os, html
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(os.path.dirname(D), 'play')
today = open(os.path.join(D, 'today.txt'), encoding='utf-8').read()
az = open(os.path.join(D, 'az_paste1.txt'), encoding='utf-8').read()


def h2t(s):
    s = re.sub(r'<(style|script)[^>]*>.*?</\1>', '', s, flags=re.S)
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</(p|div|li|h\d|section|details|summary|dd|dt)>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    return '\n'.join(l.strip() for l in s.split('\n') if l.strip())


out = []
# 甲
i = today.index('--><div>') + len('--><div>')
j = today.index('</div><ai>')
out.append('######## 甲 塞拉菲斯学院（开局）\n' + h2t(today[i:j]))
k = today.index('命运抉择')
k2 = today.index('</details>', k)
out.append('〔选项〕\n' + '\n'.join('▸ ' + h2t(x) for x in re.findall(r'<li>(.*?)</li>', today[k:k2], re.S)))
# 乙
bi = today.index('<details class="cot">')
bj = today.index('</details>', today.index('〔步骤10', bi)) + len('</details>')
bk = today.index('<div class="ith-book">', bj)
out.append('######## 乙 伊索恩·白金圣都（快速开局）\n' + h2t(today[bj:bk]))
c1 = today.index('CHOICES', bk)
c2 = today.index('推演 · 内含剧透', c1)
out.append('〔选项〕\n' + h2t(today[c1:c2]))
# 丙
ci = today.index('<div class="hy-tx">')
cj = today.index('<div class="hyb-pg hyb-st">', ci)
out.append('######## 丙 维伦斯学院·卢娜镇（开局）\n' + h2t(today[ci:cj]))
acts = re.findall(r'<b>([^<]*)</b><span class="hy-act-s">(.*?)</span><small>(.*?)</small>', today, re.S)
out.append('〔选项〕\n' + '\n'.join('▸ 【%s】%s（%s）' % (a, html.unescape(b), html.unescape(c)) for a, b, c in acts))
# 丁
pos2 = [m.start() for m in re.finditer('<!--2-->', az)]
for n, p in enumerate(pos2):
    q = az.index('<!--3-->', p)
    r = az.index('<!--4-->', q)
    body = az[p + 8:q].strip()
    voice = az[q + 8:r].strip()
    out.append('######## 丁%d 阿兹加尔\n%s\n〔心声〕\n%s' % (n + 1, body, voice))
open(os.path.join(D, 'read_others.txt'), 'w', encoding='utf-8').write('\n\n'.join(out) + '\n')

# 我们
res = []
for n in range(7, 54, 2):
    f = os.path.join(PLAY, '%02d_assistant.txt' % n)
    t = open(f, encoding='utf-8').read()
    a = t.find('§正文｜')
    b = t.find('§面板｜身份')
    if a < 0 or b < 0:
        res.append('==== 第 %d 条：没有正文（%d 字）' % (n, len(t)))
        continue
    u = open(os.path.join(PLAY, '%02d_user.txt' % (n - 1)), encoding='utf-8').read().strip()
    u = re.sub(r'\s+', ' ', u)
    lines = ['==== 第 %d 条 ====' % n, '【玩家】' + (u if len(u) <= 500 else u[:500] + '……（共 %d 字）' % len(u))]
    for ln in t[a:b].split('\n'):
        s = ln.strip()
        if not s:
            continue
        if s.startswith('§正文｜'):
            lines.append('〔' + s + '〕')
        elif s.startswith('§话｜'):
            p = s.split('｜', 3)
            lines.append('【%s·%s】%s' % (p[1], p[2], p[3]) if len(p) == 4 else s)
        elif s.startswith('§分支｜'):
            lines.append('▸ ' + s[4:])
        elif s.startswith('§'):
            lines.append('〔%s〕' % (s if len(s) <= 50 else s[:50] + '…'))
        else:
            lines.append(s)
    res.append('\n'.join(lines))
open(os.path.join(D, 'read_ours.txt'), 'w', encoding='utf-8').write('\n\n'.join(res) + '\n')
for fn in ('read_others.txt', 'read_ours.txt'):
    s = open(os.path.join(D, fn), encoding='utf-8').read()
    print(fn, len(s), '字', s.count('\n'), '行')
for blk in res:
    print(blk.split('\n')[0], len(blk))
