#!/usr/bin/env python3
# 注入层洗稿第三轮（11-30，用户：“让gemini顺便把四纪元和此刻的卡内文本（玩家反馈有问题需要洗一洗修一下去掉“鱼腥味”的那些地方）……给他过一下”）。
# 前两轮洗了常驻、纪元钟、规则、主提示词、底卡规则类、四纪旅伴的声口台词。这一轮洗四纪各页还没洗过的、跑卡时常进模型眼里的四类：
#   时段总纲（一页一两条，进了那一段就醒）、主线（一条主线一条）、凡世至强（带台词样例）、带台词样例的人物条。
# 走 entries.py 那一套（一行对一行、逐行核、护栏），活名以「条三」起头，pack 时用照命定之诗那一份说明（entries.py 认「条二」，这里也添了「条三」）。
#   python -I -X utf8 底稿/洗稿_注入层/cut_round3.py [--dry]     切活：输入/<活名>.md，写进 活.json，活名单 活名_条三.txt
# 一份活凑到六千字上下，同一个源稿的放在一起。单子.tsv 用｜隔标题，这几类标题里本身带｜，所以不走 entries.py cut，直接在这里切。
import json, os, re, sys, glob
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, '底稿/门面/第二轮/建档/命星池重写'))
import entries as E
import sync_card as S

NL = '\n'
CAT = re.compile(r'^## (?:(?:月银纪|纷争纪|山铜纪|迷宫纪)·(?:时段|主线|人物)|凡世至强)')
MAX = 6000


def want(e):
    h = E.title(e)
    if not CAT.match(h):
        return None
    if '·人物' in h and '台词样例' not in e:
        return None
    s, n = E.body_span(e)
    if n is None:
        return None
    return h


def main():
    dry = '--dry' in sys.argv
    jobs = E.load_jobs()
    names = []
    tot = 0
    for src in S.sources():
        t = open(os.path.join(ROOT, src), encoding='utf-8').read().replace('\r\n', NL)
        es = [(s, e, t[s:e]) for s, e in E.split_entries(t)]
        es = [x for x in es if want(x[2])]
        if not es:
            continue
        stem = re.sub(r'[^\w一-鿿]', '', os.path.splitext(os.path.basename(src))[0])[:14]
        era = src.split('/')[0][:3]
        groups, cur, n = [], [], 0
        for x in es:
            h = E.han(x[2])
            if cur and n + h > MAX:
                groups.append(cur)
                cur, n = [], 0
            cur.append(x)
            n += h
        if cur:
            groups.append(cur)
        for k, g in enumerate(groups):
            jn = '条三_%s_%s%s' % (era, stem, '' if len(groups) == 1 else '_%d' % (k + 1))
            names.append(jn)
            tot += sum(E.han(x[2]) for x in g)
            if not dry:
                open(os.path.join(E.IN, jn + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(x[2].rstrip() + NL for x in g))
                jobs[jn] = {'src': src, 'titles': [E.key(x[2]) for x in g]}
    if not dry:
        json.dump(jobs, open(E.JOBS, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)
        open(os.path.join(HERE, '活名_条三.txt'), 'w', encoding='utf-8', newline=NL).write(NL.join(names) + NL)
    print('活', len(names), '字', tot)


if __name__ == '__main__':
    main()
