# 命星重写：把定稿拼成给用户看的样稿页（改前、改后、说明）。在仓库根上跑：
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池重写/build_page.py
# 读 交稿/样稿_定稿.md 和建档池现在的牌面字，写 样稿_第一版.md。
import json, re, sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = '底稿/门面/第二轮/建档/命星池重写/'
NL = chr(10)
sys.path.insert(0, HERE)
import chk

pool = {}
for s in json.load(open('底稿/门面/小样_外壳/data/stars.json', encoding='utf-8'))['stars']:
    pool.setdefault(s['name'], s)
OLD = {'灰雨之冠': ['领名之誓', '灰墨心弦'], '古井之心': ['赊账记性']}
KIND = {'灰雨之冠': '俗称换真名（两颗并一颗）', '古井之心': '俗称换真名', '雷鸣龙吼': '只改稀有度那一句和格式',
        '万根回响': '只改格式，面放宽一点', '三门喊声': '只改格式', '门楣肩胛': '整颗重写的 Unique（两个候选）',
        '镇海之歌': 'Unique，名字不换，效果放开重写', '古闸之血': '东西改成天赋', '终行演算': '算账抬成魔法',
        '大地之聆': '被动硬配的主动，换成真主动'}
ORDER = ['门楣肩胛', '镇海之歌', '古闸之血', '终行演算', '大地之聆', '灰雨之冠', '古井之心', '雷鸣龙吼', '万根回响', '三门喊声']

t = open(HERE + '交稿/样稿_定稿.md', encoding='utf-8').read()
secs = {}
for sec in re.split(r'\n(?=## )', NL + t):
    m = re.match(r'\n?## ([^\n#]+)', sec)
    if not m:
        continue
    cands = []
    for c in re.split(r'\n(?=### )', sec)[1:]:
        lab = re.match(r'### ([^\n]+)', c).group(1).strip()
        f = dict(re.findall(r'\n(名字|描述|稀有度|正文|持有者|想法)[：:][ 　]*([^\n]+)', c))
        cands.append((lab, f))
    secs[m.group(1).strip()] = cands

out = ['# 命星重写｜样稿（第一版，11-29）', '',
       '十颗，每类毛病至少一颗。Gemini 4 Carbon 写的候选，主会话逐颗验收、改定。口径在同目录 `口径_第一版.md`，74 颗 Unique 的分类在 `排查_Unique.md`。',
       '', '改后每颗三栏：描述、稀有度、正文。Unique 多一行持有者（存世还是已故照迷宫纪 1001 年算）。', '']
n = 0
for star in ORDER:
    typ, tier = chk.TIER[star]
    n += 1
    out += ['## %d. %s（%s·%s）' % (n, star, typ, tier), '', '这一颗示范的是：' + KIND[star] + '。', '']
    for o in OLD.get(star, [star]):
        s = pool[o]
        out += ['**改前**｜%s（%s·%s），%d 字' % (o, s['type'], s['tier'], len(re.sub(r'\s', '', s['desc']))), '', '> ' + s['desc'], '']
    for lab, f in secs[star]:
        L = len(re.sub(r'\s', '', f['正文']))
        head = '**改后**' if lab == '定稿' else '**改后·' + lab + '**'
        out += ['%s｜%s，%d 字' % (head, f['名字'], L), '',
                '- 描述：' + f['描述'], '- 稀有度：' + f['稀有度'], '- 正文：' + f['正文']]
        if '持有者' in f:
            out.append('- 持有者：' + f['持有者'])
        out += ['', '说明：' + f['想法'], '']
open(HERE + '样稿_第一版.md', 'w', encoding='utf-8', newline=NL).write(NL.join(out))
print('ok', n, '颗')
