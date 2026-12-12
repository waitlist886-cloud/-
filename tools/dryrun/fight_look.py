# 看一条回复里打仗那一段正文：抽出来给人读，再数几样（句长、一句里塞了几个动作、评书套话、叙述里的感叹号、提到主角兵器的次数）。
#   python -I -X utf8 fight_look.py <回复.txt…> [--body] [--out 目录]
import io, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
BODY = '--body' in sys.argv
OUT = None
if '--out' in sys.argv:
    OUT = sys.argv[sys.argv.index('--out') + 1]
    args = [a for a in args if a != OUT]

CLICHE = ['矮身', '垫步', '欺身', '沉腰', '下盘', '借力', '卸力', '拧腰', '虎口', '势大力沉', '千钧', '狠辣', '身形', '残影', '剑气', '坐马',
          '电光石火', '说时迟', '间不容发', '千钧一发', '雷霆万钧', '摧枯拉朽', '势如破竹', '气势']
FEEL = ['震', '麻', '阻', '沉', '脆响', '铿', '闷响', '火星', '分量', '手上一', '咬住', '切开', '划开', '钉进', '钉穿', '烧穿', '照亮', '照得', '热浪', '焦']
MIND = ['骗', '虚', '佯', '诱', '破绽', '看穿', '看破', '等的就是', '要的就是', '半拍', '慢了', '抢', '算好', '算准', '故意', '假']


def prose(f):
    L = io.open(f, encoding='utf8').read().replace('\r\n', '\n').split('\n')
    i0 = next(i for i, l in enumerate(L) if l.startswith('§正文'))
    i1 = next((i for i, l in enumerate(L) if i > i0 and l.startswith('§分支')), len(L))
    nar, show = [], []
    for l in L[i0 + 1:i1]:
        if not l.strip():
            continue
        if l.startswith('§话'):
            c = l.split('｜', 3)
            show.append('　「' + c[1].split('·')[0] + '」' + (c[3] if len(c) > 3 else ''))
        elif l.startswith('§'):
            c = l.split('｜')
            if c[0] in ('§技', '§起手') and len(c) > 3:
                show.append('　〔' + c[0][1:] + '：' + c[1].split('·')[0] + '，' + c[2] + '〕')
            elif c[0] == '§判' and len(c) > 9:
                show.append('　〔判：' + c[1] + '，' + c[6] + '，' + c[7] + '，' + c[8] + '〕')
            else:
                show.append('　〔' + c[0][1:] + '〕')
        else:
            nar.append(l)
            show.append(l)
    return nar, show, L


for f in args:
    nar, show, L = prose(f)
    txt = '\n'.join(nar)
    txt2 = re.sub(r'〔[^〕]*〕', '', txt)
    sents = [s for s in re.split(r'[。！？!?]\s*', txt2.replace('\n', '')) if s.strip()]
    ln = sorted(len(s) for s in sents)
    crowded = [s for s in sents if len(re.split(r'[，、；]', s)) >= 5]
    cl = {w: txt2.count(w) for w in CLICHE if txt2.count(w)}
    fe = sum(txt2.count(w) for w in FEEL)
    mi = sum(txt2.count(w) for w in MIND)
    paras = [p for p in nar if p.strip()]
    name = os.path.basename(os.path.dirname(f)) + '/' + os.path.basename(f)
    print('=====', name)
    print('  叙述', len(txt2), '字，', len(paras), '段，', len(sents), '句；一句中位', ln[len(ln) // 2] if ln else 0, '字，最长', ln[-1] if ln else 0,
          '字；五个分句以上的长句', len(crowded), '句（占 %d%%）' % (100 * len(crowded) // max(1, len(sents))))
    print('  叙述里的感叹号', txt2.count('！'), '；评书套话', cl or 0, '；手感的字', fe, '处（每千字 %.1f）' % (1000 * fe / max(1, len(txt2))),
          '；主意的字', mi, '处（每千字 %.1f）' % (1000 * mi / max(1, len(txt2))))
    recs = {k: sum(1 for l in L if l.startswith(k + '｜')) for k in ('§技', '§起手', '§判', '§话')}
    print('  记录行', recs, '；带【】的名字（叙述里）', len(re.findall(r'【[^】]{1,16}】', txt2)), '；括号注', len(re.findall(r'[（(][^）)]{0,30}(?:第[一二三四五六]颗|骰)[^）)]{0,20}[）)]', txt2)))
    last = [l for l in show if not l.startswith('　〔')][-1]
    print('  收在：', last[-70:])
    if BODY:
        print('\n'.join(show))
    if OUT:
        os.makedirs(OUT, exist_ok=True)
        io.open(OUT + '/' + name.replace('/', '__') + '.正文.txt', 'w', encoding='utf8', newline='\n').write('\n'.join(show) + '\n')
