#!/usr/bin/env python3
# 12-02 前四纪地标原画提示词第二版：切活。
#   python -I -X utf8 底稿/地图/原画_四纪/提示词_第二版/mk_jobs.py
# 读画单 tsv、地点谱合表、第一版提示词（一档），写 _活/<批名>.md，一批一份材料。
#   一档：一纪两三批，材料带第一版的“画的是”和旧提示词（内容和年份照留，换写法）。
#   二档三档合着切，一批五十处上下，材料带地点谱里的时段、位置、出处、说明。
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..'))
ROOT = os.path.normpath(os.path.join(ART, '..', '..', '..'))
JOBS = os.path.join(HERE, '_活')
ERAS = ['月银纪', '纷争纪', '山铜纪', '迷宫纪前传']
T1_SIZE = {'月银纪': 24, '纷争纪': 34, '山铜纪': 39, '迷宫纪前传': 31}
T23_SIZE = 50
NL = chr(10)


def rows_of(ji):
    f = os.path.join(ART, '画单_%s.tsv' % ji)
    return list(csv.DictReader(open(f, encoding='utf-8'), delimiter=chr(9)))


def old_prompts(ji):
    s = open(os.path.join(ART, '提示词_%s.md' % ji), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^### ([msbq]\d{3})　(.+?)\n画的是：(.+?)\n```\n(.+?)\n```', s, re.M | re.S):
        out[m.group(1)] = (m.group(3).strip(), m.group(4).strip())
    return out


def table():
    f = os.path.join(ROOT, '底稿', '地图', '地点谱', '合表.tsv')
    out = {}
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter=chr(9)):
        out[(r['纪'], r['名字'])] = r
    return out


def chunks(a, n):
    k = max(1, round(len(a) / n))
    size = -(-len(a) // k)
    return [a[i:i + size] for i in range(0, len(a), size)]


def main():
    os.makedirs(JOBS, exist_ok=True)
    tb = table()
    names = []
    for ji in ERAS:
        rows = rows_of(ji)
        old = old_prompts(ji)
        t1 = [r for r in rows if r['档'] == '一']
        t23 = [r for r in rows if r['档'] != '一']
        miss = [r['编号'] for r in t1 if r['编号'] not in old]
        if miss:
            print('第一版里找不到：', ji, miss)
        for i, part in enumerate(chunks(t1, T1_SIZE[ji]), 1):
            name = '%s_一档_%d' % (ji, i)
            L = ['# %s（%d 处，一档，在第一版上换写法）' % (name, len(part)), '']
            for r in part:
                t = tb.get((ji, r['名字']), {})
                o = old.get(r['编号'], ('', ''))
                L += ['### %s　%s' % (r['编号'], r['名字']),
                      '- 类：%s｜年份：%s' % (r['类'], r['年份']),
                      '- 在哪里：%s' % r['在哪里']]
                if t.get('时段与年份'):
                    L.append('- 时段：%s' % t['时段与年份'])
                if t.get('出处'):
                    L.append('- 出处（卡里的条目名，可拿去搜）：%s' % t['出处'])
                L += ['- 第一版画的是：%s' % o[0], '- 第一版提示词：%s' % o[1], '']
            open(os.path.join(JOBS, name + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
            names.append((name, len(part)))
        for i, part in enumerate(chunks(t23, T23_SIZE), 1):
            name = '%s_二三档_%d' % (ji, i)
            L = ['# %s（%d 处，二档三档，新写）' % (name, len(part)), '']
            for r in part:
                t = tb.get((ji, r['名字']), {})
                L += ['### %s　%s' % (r['编号'], r['名字']),
                      '- 档：%s｜类：%s｜年份：%s' % (r['档'], r['类'], r['年份']),
                      '- 在哪里：%s' % r['在哪里']]
                for k, lab in (('时段与年份', '时段'), ('1001年叫什么', '1001年叫什么'), ('出处', '出处（卡里的条目名，可拿去搜）'), ('要说明的', '说明')):
                    if t.get(k):
                        L.append('- %s：%s' % (lab, t[k]))
                L.append('')
            open(os.path.join(JOBS, name + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
            names.append((name, len(part)))
    for n, c in names:
        print(n, c)
    print('合计', sum(c for _, c in names), '处，', len(names), '批')


if __name__ == '__main__':
    main()
