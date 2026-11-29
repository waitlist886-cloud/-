#!/usr/bin/env python3
# 收 Gemini 洗的书（11-29）：机器查得了的先查一遍，剩下的主会话读。
#   python -I -X utf8 底稿/洗稿_图书馆/recv_gemini.py [书名 …]      不写书名就查 重写_Gemini/ 里所有成稿
# 查：小标题、元信息栏、〔〕标记跟原稿一样不一样；原稿里的数（年份、人数、层数）少没少；汉字多了几成；
#     卡面检查（check_people_v7 的硬问题、cardscan）；冷笔密度（cold_score.score）；改动单里有没有「添的句子和出处」那一节。
# 末了一张表。读的时候重点看：撑着书名和结尾的那个词讲明白没有，添的句子出处对不对。
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿')
OUT = os.path.join(HERE, '重写_Gemini')
sys.path.insert(0, HERE)
try:
    import cold_score as CS
except Exception:           # noqa: BLE001
    CS = None

NUM = re.compile(r'[〇一二三四五六七八九十百千两\d]{2,}')
han = lambda t: len(re.findall(r'[一-鿿]', t))


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')


def cold(t):
    if not CS or not hasattr(CS, 'score'):
        return None
    try:
        r = CS.score(t)
        return r.get('每千字') if isinstance(r, dict) else (r[-1] if isinstance(r, (list, tuple)) else r)
    except Exception:       # noqa: BLE001
        return None


def run(args):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8'] + args, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return (r.stdout or '') + (r.stderr or '')


def one(b):
    o, g = read(os.path.join(SRC, b + '.md')), read(os.path.join(OUT, b + '.md'))
    notes = []
    H = lambda t: re.findall(r'^##? .*$', t, flags=re.M)
    if H(o) != H(g):
        notes.append('小标题变了')
    M = lambda t: [l for l in t.split('\n') if l.startswith('> ')]
    if M(o) != M(g):
        notes.append('元信息栏变了')
    B = lambda t: sorted(re.findall(r'〔[^〕]{0,200}〕', t))
    if B(o) != B(g):
        notes.append('〔〕标记变了 %d→%d' % (len(B(o)), len(B(g))))
    co, cg = collections.Counter(NUM.findall(o)), collections.Counter(NUM.findall(g))
    lost = [k for k in co if cg[k] < co[k]]
    if lost:
        notes.append('少了的数：' + '、'.join(lost[:8]))
    hp = run(['tools/check_people_v7.py', os.path.join(OUT, b + '.md'), '.'])
    m = re.search(r'硬问题合计 (\d+)', hp)
    hard = int(m.group(1)) if m else -1
    cs = run(['tools/cardscan.py', os.path.join(OUT, b + '.md')])
    m = re.search(r'合计 (\d+)', cs)
    scan = int(m.group(1)) if m else -1
    d = os.path.join(OUT, b + '_改动单.md')
    src_sec = os.path.exists(d) and '添的句子和出处' in read(d)
    return [b, han(o), han(g), '%+.0f%%' % ((han(g) / max(1, han(o)) - 1) * 100), hard, scan, cold(os.path.join(SRC, b + '.md')), cold(os.path.join(OUT, b + '.md')), '有' if src_sec else '没有', '；'.join(notes) or '都对']


def main():
    books = sys.argv[1:] or sorted(f[:-3] for f in os.listdir(OUT) if f.endswith('.md') and not f.endswith('_改动单.md') and not f.startswith(('人设_', '对照_')))
    print('书｜原稿汉字｜洗后｜差｜硬问题｜卡面扫描｜冷笔 原｜冷笔 后｜出处那一节｜机器查出来的')
    for b in books:
        if not os.path.exists(os.path.join(SRC, b + '.md')):
            print(b, '｜没有原稿')
            continue
        print('｜'.join(str(x) for x in one(b)))


if __name__ == '__main__':
    main()
