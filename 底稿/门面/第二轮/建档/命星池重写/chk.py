# 命星重写：查 Gemini 交回来的成稿。在仓库根上跑：
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池重写/chk.py 交稿/样稿_A.md [...]
# 一颗一行，列出不合规矩的地方；没有问题的只印字数。
import re, sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = '底稿/门面/第二轮/建档/命星池重写/'
TIER = {'灰雨之冠': ('Special', 'Unique'), '古井之心': ('Passive', 'Unique'), '雷鸣龙吼': ('Special', 'Legend'),
        '万根回响': ('Special', 'Epic'), '三门喊声': ('Passive', 'Rare'), '门楣肩胛': ('Special', 'Unique'),
        '镇海之歌': ('Special', 'Unique'), '古闸之血': ('Special', 'Epic'), '终行演算': ('Special', 'Legend'),
        '大地之聆': ('Special', 'Legend')}
NUM = {('Special', 'Rare'): '10', ('Special', 'Epic'): '15', ('Special', 'Legend'): '40', ('Special', 'Unique'): '100',
       ('Passive', 'Rare'): '10', ('Passive', 'Epic'): '20', ('Passive', 'Legend'): '30', ('Passive', 'Unique'): '100'}
BAN = ['——', '—', '；', '…', '！', '...', '你', '账', '债', '欠', '清点', '头一回', '后头', '身子', '照旧', '月亮', '月光', '满月', '新月',
       '连神', '威压', '修为', '登记']
RAR = {'Unique': r'只(此|有)一|唯一|独一|第二个', 'Legend': r'千年', 'Epic': r'百年|千年', 'Rare': r'常见|常有|多见'}


def parse(path):
    t = open(path, encoding='utf-8').read()
    out = []
    for sec in re.split(r'\n(?=## )', '\n' + t):
        m = re.match(r'\n?## ([^\n#]+)', sec)
        if not m:
            continue
        star = m.group(1).strip()
        cands = re.split(r'\n(?=### )', sec)
        for c in cands:
            f = dict(re.findall(r'\n(名字|描述|稀有度|正文|想法)[：:][ 　]*([^\n]+)', c))
            if '正文' in f:
                lab = re.match(r'### ([^\n]+)', c.lstrip('\n'))
                out.append((star, lab.group(1).strip() if lab else '', f))
    return out


def check(star, f):
    typ, tier = TIER.get(star, ('Special', '?'))
    p = []
    body = f['正文']
    for k in ('描述', '稀有度', '正文'):
        if k not in f:
            p.append('缺' + k)
    if not body.startswith(typ + '。'):
        p.append('开头不是 ' + typ + '。')
    whole = ' '.join(f.get(k, '') for k in ('描述', '稀有度', '正文'))
    for w in BAN:
        if w in whole:
            p.append('有“%s”' % w)
    if re.search(r'[他她]', whole):
        p.append('有他/她')
    if whole.count('持有者') > 2:
        p.append('持有者 %d 回' % whole.count('持有者'))
    if re.search(r'共鸣[^。]*灵格[^。]*极境', body):
        p.append('位阶排档')
    if typ == 'Special' and '主动：' not in body:
        p.append('没有主动')
    if typ == 'Passive' and '主动：' in body:
        p.append('Passive 带了主动')
    if '限制：' not in body:
        p.append('没有限制')
    else:
        lim = body.split('限制：', 1)[1]
        if lim.count('。') > 2:
            p.append('限制 %d 句' % lim.count('。'))
    for lab in re.findall(r'([^。，：\s]{1,10})：', body):
        if lab not in ('被动', '主动', '限制'):
            p.append('多余的冒号“%s：”' % lab)
    n = NUM.get((typ, tier))
    if n and not re.search(r'\+ ?' + n + r'%', body) and '巨额' not in body:
        p.append('加成不是 +%s%%' % n)
    for a in re.findall(r'\b(CHA|INT|PER|VIT|AGI|LUK|WIS|CON)\b', body):
        p.append('属性 ' + a)
    if tier in RAR and not re.search(RAR[tier], f.get('稀有度', '')):
        p.append('稀有度句对不上 ' + tier)
    L = len(re.sub(r'\s', '', body))
    cap = 240 if tier == "Unique" else 210
    if L > cap:
        p.append('正文 %d 字过长' % L)
    return L, p


if __name__ == '__main__':
    for a in sys.argv[1:]:
        for star, lab, f in parse(HERE + a):
            L, p = check(star, f)
            print('%s｜%s｜%s｜%d 字｜%s' % (star, lab, f.get('名字', star), L, '；'.join(p) if p else '过'))
