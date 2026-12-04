# 12-05 前半生树的叶子画（用户：“每片叶子我觉得都可以有一张自己的画”“美术资源也可以派活去跑了”）。
#   python -I -X utf8 leafart.py cut [一份几处=8]      照 树/叶子画单.tsv 切活，写 叶子画面/活/<份>.md
#   bash leafart_run.sh [并几路=4] [份…]                交 Gemini 写英文画面，成稿 叶子画面/<出生地>.json
#   python -I -X utf8 leafart.py check                  核漏片、长短、禁的字
#   CODEX_HOME=C:/Users/waitl/.codex_b python -X utf8 gen_leaf_art.py [all|出生地…]   出图（另一支）
import io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
LIST = os.path.join(TREE, '树', '叶子画单.tsv')
OUT = os.path.join(HERE, '叶子画面')
JOB = os.path.join(OUT, '活')
AGE = ['6 to 8', '8 to 10', '10 to 12', '12 to 14', '14 to 16', '16 to 18']


def rows():
    R = {}
    with io.open(LIST, encoding='utf-8') as f:
        next(f)
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) < 6:
                continue
            R.setdefault(p[1], []).append({'id': p[0], 'slot': int(p[2]) if p[2].isdigit() else 0, 't': p[3], 'd': p[4]})
    return R


def place_scene():
    sys.path.insert(0, HERE)
    import gen_tree_art as T  # noqa
    return T.P


def cut(n):
    R = rows(); P = place_scene()
    os.makedirs(JOB, exist_ok=True)
    keys = sorted(R, key=lambda k: (not k.startswith('ak_'), k))
    for i in range(0, len(keys), n):
        part = keys[i:i + n]
        name = '份%02d' % (i // n + 1)
        out = ['# %s：%d 处出生地，%d 片叶子' % (name, len(part), sum(len(R[k]) for k in part))]
        for k in part:
            if all(os.path.exists(os.path.join(OUT, k + '.json')) and r['id'] in json.load(io.open(os.path.join(OUT, k + '.json'), encoding='utf-8')) for r in R[k]):
                continue
            out.append('\n## 出生地 %s\n这一处的样子（英文，出生地那张小画用的）：%s\n' % (k, P.get(k, '（自己写的那一处，照牌面写一座寻常的城镇）')))
            for r in R[k]:
                out.append('- %s｜年纪 %s｜%s｜%s' % (r['id'], AGE[min(r['slot'], 5)], r['t'], r['d']))
        io.open(os.path.join(JOB, name + '.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('切了', (len(keys) + n - 1) // n, '份')


def check():
    R = rows(); bad = 0; done = 0
    for k, rs in R.items():
        f = os.path.join(OUT, k + '.json')
        if not os.path.exists(f):
            continue
        J = json.load(io.open(f, encoding='utf-8'))
        for r in rs:
            v = J.get(r['id'], '')
            why = []
            if not v:
                why.append('没写')
            elif not (60 <= len(v) <= 500):
                why.append('长短 %d' % len(v))
            if re.search(r'\bmoon', v, re.I):
                why.append('月亮')
            if re.search(r'[一-鿿]', v):
                why.append('带汉字')
            if why:
                bad += 1; print(k, r['id'], '、'.join(why))
            else:
                done += 1
    print('能用 %d，要看 %d，一共 %d' % (done, bad, sum(len(v) for v in R.values())))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['cut']:
        cut(int(a[1]) if len(a) > 1 else 8)
    elif a[:1] == ['check']:
        check()
