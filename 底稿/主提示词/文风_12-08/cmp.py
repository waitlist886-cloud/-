# 别家卡（三张）和阿兹加尔两条、我们那一局：同一把尺子量正文
import re, sys, json, os, html, glob
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(os.path.dirname(D), 'play')
today = open(os.path.join(D, 'today.txt'), encoding='utf-8').read()
az = open(os.path.join(D, 'az_paste1.txt'), encoding='utf-8').read()


def strip_tags(s):
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(s).strip()


def between(s, a, b, start=0):
    i = s.index(a, start) + len(a)
    j = s.index(b, i)
    return s[i:j]


samples = {}
# A 塞拉菲斯学院：正文在 <div><p>…</div><ai> 里，台词在 dlg-text
A = between(today, '--><div>', '</div><ai>')
a_dlg = [('莱奥', strip_tags(x)) for x in re.findall(r'<div class="dlg-text">(.*?)</div>', A, re.S)]
A2 = re.sub(r'<div class="dlg-box".*?</div>\s*</div>\s*</div>', '\n', A, flags=re.S)
a_nar = [strip_tags(x) for x in re.findall(r'<p>(.*?)</p>', A2, re.S)]
samples['甲 塞拉菲斯学院'] = (a_nar, a_dlg, '你')
# B 伊索恩：推演 details 之后、命运之书之前
bi = today.index('<details class="cot">')
bj = today.index('</details>', today.index('〔步骤10', bi)) + len('</details>')
bk = today.index('<div class="ith-book">', bj)
B = today[bj:bk]
b_dlg = []
for m in re.finditer(r'<span class="nm">(.*?)<small>.*?<div class="ln">(.*?)</div>', B, re.S):
    b_dlg.append((strip_tags(m.group(1)), strip_tags(m.group(2))))
B2 = re.sub(r'<div class="say npc">.*?</div></div></div>', '\n', B, flags=re.S)
b_nar = [x.strip() for x in B2.split('\n') if x.strip() and not x.strip().startswith('<')]
samples['乙 伊索恩'] = (b_nar, b_dlg, '你')
# C 维伦斯：hy-tx 里
C = between(today, '<div class="hy-tx">', '</div></div>\n<div class="hyb-pg hyb-st">')
c_dlg = []
for m in re.finditer(r'<b class="hy-nm">(.*?)<small>.*?</b><p>(.*?)</p></div>', C, re.S):
    c_dlg.append((strip_tags(m.group(1)), strip_tags(m.group(2))))
C2 = re.sub(r'<div class="hy-ln".*?</p></div>', '\n', C, flags=re.S)
c_nar = [strip_tags(x) for x in re.findall(r'<p>(.*?)</p>', C2, re.S)]
samples['丙 维伦斯'] = (c_nar, c_dlg, '你')
# D 阿兹加尔两条：<!--2--> 到 <!--3-->，台词是行内的“…”
parts = az.split('<!--2-->')
for k, seg in enumerate(parts[1:3]):
    body = seg.split('<!--3-->')[0]
    paras = [x.strip() for x in body.split('\n') if x.strip()]
    dlg, nar = [], []
    for p in paras:
        qs = re.findall(r'“([^”]*)”', p)
        dlg += [('?', q) for q in qs]
        rest = re.sub(r'“[^”]*”', '', p).strip('：: ，')
        if len(rest) >= 4:
            nar.append(rest)
    samples['丁%d 阿兹加尔' % (k + 1)] = (nar, dlg, '你' if k == 0 else '林恩')

# 我们：头一轮（第 7 条）、全局、末四轮
def ours(nums):
    nar, dlg = [], []
    for n in nums:
        t = open(os.path.join(PLAY, '%02d_assistant.txt' % n), encoding='utf-8').read()
        a = t.find('§正文｜'); b = t.find('§面板｜身份')
        for ln in t[a:b].split('\n')[1:]:
            s = ln.strip()
            if not s:
                continue
            if s.startswith('§话｜'):
                p = s.split('｜', 3)
                if len(p) == 4:
                    dlg.append((p[1], p[3]))
            elif not s.startswith('§'):
                nar.append(s)
    return nar, dlg
ALLR = [7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 43, 45, 47, 49, 51, 53]
samples['我们·头一轮'] = ours([7]) + ('林恩',)
samples['我们·全局'] = ours(ALLR) + ('林恩',)
samples['我们·末四轮'] = ours([47, 49, 51, 53]) + ('林恩',)


def sents(paras):
    out = []
    for p in paras:
        for s in re.split(r'(?<=[。！？…])(?![”」])', p):
            s = s.strip()
            if len(s) >= 2:
                out.append(s)
    return out


def med(a):
    a = sorted(a)
    return a[len(a) // 2] if a else 0


TELL = {
    '稳准利落一族': r'稳稳|沉稳|稳健|精准|利落|干脆|妥帖|笃定|从容',
    '猛地顿时一族': r'猛地|顿时|瞬间|骤然|硬生生|死死|刹那|陡然',
    '像仿佛如同': r'仿佛|如同|宛如|好似|似的|一般|像是|像',
    '一丝一抹几分': r'一丝|一抹|一缕|几分',
    '微微缓缓轻轻': r'微微|缓缓|轻轻|淡淡|静静',
    '眼眸目光嘴角': r'眼眸|眸子|目光|嘴角|眼底|瞳孔',
    '少女少年姑娘': r'少女|少年|姑娘',
    '心理词': r'心里|心中|心头|暗自|暗想|暗笑|脑海|觉得|意识到|没想到|恨不得|只觉|想起|琢磨|盘算',
    '机制词': r'处决|破防|架势|检定|阅历|经验|面板|属性|判定|结算|优评|三连优|位阶|启源|熟练度|阶位|等级',
    '数量词': r'[0-9一二两三四五六七八九十百千半几]+(?:枚|便士|索恩|月银|银币|铜币|铜分|银马克|金冠|步|息|斤|层|头|点|分钟|个钟头|成|倍|格|条|块|只|张|趟|天|年|米|里|人)',
}

rows = []
for name, (nar, dlg, pov) in samples.items():
    ss = sents(nar)
    sl = [len(s) for s in ss]
    nch = sum(len(p) for p in nar)
    dl = [len(t) for _, t in dlg]
    dch = sum(dl)
    na = '\n'.join(nar)
    K = nch / 1000.0
    r = {
        '样本': name, '旁白字': nch, '台词字': dch, '旁白占': '%d%%' % (100 * nch // max(1, nch + dch)),
        '段数': len(nar), '段均长': nch // max(1, len(nar)), '段≤40字': '%d%%' % (100 * sum(1 for p in nar if len(p) <= 40) // max(1, len(nar))),
        '句中位': med(sl), '句≤20': '%d%%' % (100 * sum(1 for x in sl if x <= 20) // max(1, len(sl))), '句>80': '%d%%' % (100 * sum(1 for x in sl if x > 80) // max(1, len(sl))),
        '的/句': '%.1f' % (sum(s.count('的') for s in ss) / max(1, len(ss))),
        '旁白！': '%d%%' % (100 * sum(1 for s in ss if s.endswith('！')) // max(1, len(ss))),
        '台词条': len(dl), '台词中位': med(dl), '台词≤20': '%d%%' % (100 * sum(1 for x in dl if x <= 20) // max(1, len(dl))),
        '你/千字': '%.1f' % (na.count('你') / K), '主角名/千字': '%.1f' % (na.count('林恩') / K) if pov == '林恩' else '-',
    }
    for k, p in TELL.items():
        r[k] = '%.1f' % (len(re.findall(p, na)) / K)
    r['台词带数'] = '%d%%' % (100 * sum(1 for _, t in dlg if re.search(TELL['数量词'], t)) // max(1, len(dlg)))
    rows.append(r)

keys = list(rows[0].keys())
for k in keys:
    print('%-10s' % k + ''.join('%12s' % str(r[k])[:11] for r in rows))
json.dump({k: v[:2] for k, v in samples.items()}, open(os.path.join(D, 'samples.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
