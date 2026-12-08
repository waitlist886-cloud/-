"""文风试改（叙事者）：量改前改后两边的回复，再抽成能直接读的文本。
  python -I -X utf8 底稿/主提示词/文风_12-08/ab_stat.py [局名…]
读 tools/dryrun/runs/文风_12-08/<局>/ 下的 原来的回复.txt（用户那一局真跑出来的）、轮5_回复_旧.txt、轮5_回复_新.txt，
印一张表，再把每一份的正文按原来的先后写成 读_<名>.txt（台词带名字，分支在末尾）。
"""
import io
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
B = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '文风_12-08')
HERO = '林恩'
FILES = [('原来', '原来的回复.txt'), ('旧', '轮5_回复_旧.txt'), ('新', '轮5_回复_新.txt'), ('终', '轮5_回复_终.txt')]  # 终：打好的 12-08d 卡（没跑过的跳过）
NUM = r'[0-9一二两三四五六七八九十百千半几]+(?:枚|便士|索恩|月银|银币|铜币|步|息|斤|公斤|层|头|点|分钟|个钟头|钟头|成|倍|格|条|块|只|张|趟|天|年|米|里|人|口气)'
PANEL = r'负重|阅历|评级|优评|三连优|经验值|面板|迈上了|实战感悟|越阶|位阶|LVL|D-级|E\+'
CLOCK = r'[0-9一二三四五六七八九十两]+点[0-9一二三四五六七八九十零]*分?|[0-9一二三四五六七八九十两]+分钟'
PRAISE = r'稳稳|沉稳|稳当|利落|干脆利落|千锤百炼|气定神闲|行家|绝活|屈才|不愧|好身手|好眼力|了不起|厉害|佩服|偷瞄|刮目'


def body(t):
    a = t.find('§正文｜')
    b = t.find('§面板｜身份')
    if a < 0:
        return None
    if b < 0 or b < a:
        b = len(t)
    return t[a:b]


def parse(t):
    nar, dlg, br, seq = [], [], [], []
    for ln in t.split('\n')[1:]:
        s = ln.strip()
        if not s:
            continue
        if s.startswith('§话｜'):
            p = s.split('｜', 3)
            if len(p) == 4:
                dlg.append((p[1], p[3]))
                seq.append('【%s·%s】%s' % (p[1], p[2], p[3]))
        elif s.startswith('§分支｜'):
            br.append(s[4:])
        elif s.startswith('§'):
            seq.append('〔%s〕' % (s if len(s) <= 40 else s[:40] + '…'))
        else:
            nar.append(s)
            seq.append(s)
    return nar, dlg, br, seq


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


def pct(n, d):
    return '%d%%' % (100 * n // d) if d else '-'


def echo(player, nar, dlg):
    """玩家这一句里最长的一段引语（或整句）有没有原样出现在正文开头三行里"""
    q = re.findall(r'“([^”]{12,})”', player)
    key = max(q, key=len) if q else player.strip()[:40]
    key = key[:30]
    head = ''.join([x for _, x in dlg[:2]] + nar[:2])
    return '是' if key and key in head else '否'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    runs = sys.argv[1:] or sorted(os.listdir(B))
    for r in runs:
        d = os.path.join(B, r)
        if not os.path.isdir(d):
            continue
        player = io.open(os.path.join(d, '轮5_玩家.txt'), encoding='utf-8').read()
        rows = []
        for tag, fn in FILES:
            f = os.path.join(d, fn)
            if not os.path.exists(f):
                continue
            t = io.open(f, encoding='utf-8').read().replace('\r', '')
            b = body(t)
            if b is None:
                rows.append((tag, None))
                continue
            nar, dlg, br, seq = parse(b)
            ss = sents(nar)
            sl = [len(s) for s in ss]
            na = '\n'.join(nar)
            nch = sum(len(p) for p in nar)
            dl = [len(x) for _, x in dlg]
            hero = [x for w, x in dlg if HERO in w]
            other = [x for w, x in dlg if HERO not in w]
            K = max(nch, 1) / 1000.0
            row = {
                '全文字': len(t), '正文字': nch + sum(dl), '旁白段': len(nar), '段均长': nch // max(1, len(nar)),
                '短段≤40': pct(sum(1 for p in nar if len(p) <= 40), len(nar)), '最长段': max([len(p) for p in nar] or [0]),
                '句中位': med(sl), '句>80': pct(sum(1 for x in sl if x > 80), len(sl)),
                '台词条': len(dl), '台词中位': med(dl), '主角台词': '%d条%d字' % (len(hero), sum(len(x) for x in hero)),
                '分支均长': sum(len(x) for x in br) // max(1, len(br)), '分支带引号': sum(1 for x in br if '“' in x or '「' in x),
                '开头复述': echo(player, nar, dlg),
                '数量词/千字': '%.1f' % (len(re.findall(NUM, na)) / K), '面板词': len(re.findall(PANEL, na)),
                '钟点': len(re.findall(CLOCK, na)), '夸词': len(re.findall(PRAISE, na)) + sum(len(re.findall(PRAISE, x)) for x in other),
            }
            rows.append((tag, row))
            io.open(os.path.join(d, '读_%s.txt' % tag), 'w', encoding='utf-8', newline='\n').write(
                '\n\n'.join(seq) + '\n\n〔分支〕\n' + '\n'.join('▸ ' + x for x in br) + '\n')
        print('==== %s' % r)
        keys = next((list(x.keys()) for _, x in rows if x), [])
        print('%-10s' % '' + ''.join('%14s' % tag for tag, _ in rows))
        for k in keys:
            print('%-10s' % k + ''.join('%14s' % (str(x[k]) if x else '没有正文') for _, x in rows))


if __name__ == '__main__':
    main()
