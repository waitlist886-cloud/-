#!/usr/bin/env python3
"""拿我们的卡（全本，连 DLC）对几份参照原件逐字比重合：两边都去掉标点空格，16 字滑窗，命中的连成段。
用法：python -I -X utf8 plag.py <输出目录>"""
import io
import json
import os
import re
import sys

DL = r'C:\Users\waitl\Downloads'
REPO = r'E:\aldran_art'
SRC = {
    '命定之诗v4.3': os.path.join(DL, '命定之诗与黄昏之歌v4.3.json'),
    '命定之诗v4.2': os.path.join(DL, '命定之诗与黄昏之歌v4.2.json'),
    'Kemini5-3.8': os.path.join(DL, '命定之诗Kemini5-3.8.json'),
    'Prime1.18': os.path.join(DL, 'Prime-1.18.json'),
    'Meowssiah2.1.9': os.path.join(DL, 'Meowssiah-2.1.9-3.json'),
    '阿兹加尔世界书': os.path.join(DL, '阿兹加尔魔法大陆_worldbook_整合版.json'),
    '阿兹加尔卡': os.path.join(DL, '⭐️阿兹加尔魔法大陆🔮（完备升级版）——Tales of Magician-20251224-153821.json'),
}
NY = os.path.join(REPO, '底稿', '收尾_11-28', '命定之诗预设_文风对照.md')   # Ny-Claude 原件不在本机，只有 11-28 抽的几段
OURS = {
    '本卡全本': os.path.join(REPO, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json'),
}
N = 16
KEEP = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbfA-Za-z0-9]')


def strings(o, out):
    if isinstance(o, str):
        if len(o) >= 12:
            out.append(o)
    elif isinstance(o, dict):
        for v in o.values():
            strings(v, out)
    elif isinstance(o, list):
        for v in o:
            strings(v, out)
    return out


def load(p):
    if p.endswith('.md'):
        return [io.open(p, encoding='utf-8').read()]
    raw = io.open(p, encoding='utf-8-sig', errors='replace').read()
    try:
        return strings(json.loads(raw), [])
    except ValueError:
        print('  （不是规整的 JSON，当整段文字比）', os.path.basename(p), flush=True)
        return [raw.replace('\\n', '\n')]


def norm(s):
    """去掉标点空格，留下每个字在原文里的位置"""
    chars, pos = [], []
    for i, c in enumerate(s):
        if KEEP.match(c):
            chars.append(c)
            pos.append(i)
    return ''.join(chars), pos


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    srcs = {k: load(p) for k, p in SRC.items() if os.path.exists(p)}
    # Ny-Claude 的段落：只取对照稿里引的原文（> 开头的引用行和代码块）
    ny = io.open(NY, encoding='utf-8').read() if os.path.exists(NY) else ''
    srcs['Ny-Claude（摘段）'] = [ny]
    # 每份参照：16 字的串 → 份名；另存整份去标点的文，好回查
    gram, ntext = {}, {}
    for k, ss in srcs.items():
        t = '\u0001'.join(norm(s)[0] for s in ss)
        ntext[k] = t
        for i in range(len(t) - N + 1):
            g = t[i:i + N]
            if '\u0001' in g:
                continue
            gram.setdefault(g, set()).add(k)
        print(k, '字数', len(t), flush=True)
    print('参照串', len(gram), flush=True)
    ours = {k: load(p) for k, p in OURS.items()}
    rows = []
    for ok, ss in ours.items():
        for si, s in enumerate(ss):
            t, pos = norm(s)
            hit = [None] * len(t)
            for i in range(len(t) - N + 1):
                ks = gram.get(t[i:i + N])
                if ks:
                    for j in range(i, i + N):
                        hit[j] = (hit[j] or set()) | ks
            i = 0
            while i < len(t):
                if not hit[i]:
                    i += 1
                    continue
                j, ks = i, set()
                while j < len(t) and hit[j]:
                    ks |= hit[j]
                    j += 1
                span = s[pos[i]:pos[j - 1] + 1]
                cjk = len(re.findall(r'[\u4e00-\u9fff]', span))
                head = s.strip().split('\n')[0][:40]
                rows.append({'len': j - i, 'cjk': cjk, 'src': sorted(ks), 'ours': ok, 'where': head, 'span': span})
                i = j
    rows.sort(key=lambda r: -r['len'])
    json.dump(rows, io.open(os.path.join(out_dir, 'hits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print('重合段', len(rows), '｜带十个汉字以上的', sum(1 for r in rows if r['cjk'] >= 10))
    c = Counter()
    for r in rows:
        if r['cjk'] >= 10:
            for k in r['src']:
                c[k] += r['len']
    print('各份参照重合字数（十个汉字以上的段）', c.most_common())


if __name__ == '__main__':
    main()
