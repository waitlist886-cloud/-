#!/usr/bin/env python3
"""改写比对：我们提示词里的每一条（一行、一个要点），去几份原件的每一条里找用字最像的（汉字二元组的重合比例），
排出来给人看。逐字比抓不到“照着人家的条目换个说法”，这一支抓这种。
用法：python -I -X utf8 para.py <输出.md> [阈值，默认 0.45]"""
import io
import json
import re
import sys
from collections import defaultdict

sys.path.insert(0, __file__.rsplit('\\', 1)[0])
import plag as P  # noqa: E402

SRCS = ['命定之诗v4.3', 'Kemini5-3.8', 'Prime1.18', 'Meowssiah2.1.9']
CJK = re.compile(r'[一-鿿]')


def units(texts):
    out = []
    for t in texts:
        for ln in re.split(r'\n|(?<=。)|(?<=；)', t.replace('\\n', '\n')):
            ln = ln.strip(' -*#>/\t')
            if len(CJK.findall(ln)) >= 14:
                out.append(ln)
    return out


def bigrams(s):
    c = ''.join(CJK.findall(s))
    return {c[i:i + 2] for i in range(len(c) - 1)}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    outp = sys.argv[1]
    th = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
    card = json.load(io.open(P.OURS['本卡全本'], encoding='utf-8'))
    pr = card['prompt']
    ours = []
    for k in ('systemPrompt', 'headPrompt', 'rearPrompt'):
        if pr.get(k):
            ours += [(k, u) for u in units([pr[k]])]
    for e in pr.get('lorebook', []):
        s = e.get('content', '')
        head = s.split('\n')[0][:30]
        ours += [(head, u) for u in units([s])]
    # 原件：每份拆成条，建二元组倒排
    src_units, idx = [], defaultdict(list)
    df = defaultdict(int)
    for k in SRCS:
        for u in set(units(P.load(P.SRC[k]))):
            bg = bigrams(u)
            if len(bg) < 12:
                continue
            i = len(src_units)
            src_units.append((k, u, bg))
            for g in bg:
                idx[g].append(i)
                df[g] += 1
    print('我们', len(ours), '条｜原件', len(src_units), '条', flush=True)
    common = {g for g, n in df.items() if n > 400}   # 太常见的二元组（的人、一个）不拿来找候选
    rows = []
    seen = set()
    for where, u in ours:
        if u in seen:
            continue
        seen.add(u)
        bg = bigrams(u)
        if len(bg) < 12:
            continue
        cnt = defaultdict(int)
        for g in bg - common:
            for i in idx.get(g, ()):
                cnt[i] += 1
        best = None
        for i, c in sorted(cnt.items(), key=lambda x: -x[1])[:30]:
            k, su, sbg = src_units[i]
            inter = len(bg & sbg)
            score = inter / min(len(bg), len(sbg))
            if best is None or score > best[0]:
                best = (score, k, su)
        if best and best[0] >= th:
            rows.append((best[0], where, u, best[1], best[2]))
    rows.sort(key=lambda r: -r[0])
    with io.open(outp, 'w', encoding='utf-8') as f:
        for sc, where, u, k, su in rows:
            f.write('### %.2f ｜我们：%s ｜对：%s\n\n- 我们：%s\n- 原件：%s\n\n' % (sc, where, k, u[:400], su[:400]))
    from collections import Counter
    print('相似度 %.2f 以上的 %d 条' % (th, len(rows)))
    print('按我们这一头的出处：', Counter(r[1] for r in rows).most_common(15))
    print('按原件：', Counter(r[3] for r in rows).most_common())


if __name__ == '__main__':
    main()
