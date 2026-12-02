#!/usr/bin/env python3
# 改名表的事实核对（12-03）：Gemini 只看了每件故事的头几百字，它写的“名字怎么来的”和“缘故”要对着条目全文核。
#   python -I -X utf8 底稿/器物补全/改名/check_rename.py
# 核三样：一，名行和新名里的数（汉字写的、阿拉伯写的）在不在这一件的条目全文里；二，旧名里的词（去掉兵器类别）全文里出现几回，
#        对一下它说“故事里并无某某”的话；三，新名和备选在全仓库的源稿里撞不撞（底卡洗稿、各纪、通用条目、底卡新条目）。
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import mk_rename as M  # noqa: E402    （它一进来就把输出换成 utf-8 的了，这里不再包一层）

NL = chr(10)
NUM = r'[零一二两三四五六七八九十百千万]{2,}|[一二两三四五六七八九十百千][个位任回场道遍座夜年载步人块名条城]|\d+'


def full(lb, d):
    n = d['名']
    for e in lb:
        t = e.get('content') or ''
        if d['类'] == '单件遗物' and ('「%s」' % n) in t[:80]:
            return t
        if d['类'] == '套装散件' and d['出处'] in t[:60] and n in t:
            return t
    return ''


def main():
    cand, keep = M.items()
    lb = M.lore()
    old = {d['名']: d for d in cand}
    rows = [l.rstrip(NL).split(chr(9)) for l in io.open(os.path.join(HERE, '改名表_Gemini.tsv'), encoding='utf-8') if l.strip()]
    rows = [(r + [''] * 6)[:6] for r in rows if r[0] != '旧名']
    corpus = ''
    for pat in ('底卡洗稿/*.md', '底卡新条目/*.md', '底卡新条目_四纪大框/*.md', '通用条目/*.md', '月银纪*/**/*.md', '诸国期/*.md', '萨尔维斯/**/*.md',
                '纷争纪/**/*.md', '山铜纪/**/*.md', '迷宫纪前传/**/*.md', 'moon/batch*/*.md'):
        for p in glob.glob(os.path.join(ROOT, pat), recursive=True):
            try:
                corpus += io.open(p, encoding='utf-8').read()
            except Exception:
                pass
    base = io.open(os.path.join(ROOT, 'src', 'rili_v7.json'), encoding='utf-8').read()
    n_bad = 0
    for o, v, n, alt, line, why in rows:
        if v != '改':
            continue
        t = full(lb, old[o])
        notes = []
        for m in set(re.findall(NUM, line + n)):
            if m not in t:
                notes.append('数“%s”全文里没有' % m)
        stem = re.sub(r'(长剑|短剑|阔剑|重剑|巨剑|舞剑|旧剑|长刃|长枪|短枪|旧枪|长戟|长杖|银杖|长弓|铁槊|之矢|火矢|之镜|之铃|之珠|之果|抄本|歌谱|机括|铁胎|银符|秤杖|闸书|之掷|之名)$', '', o)
        if stem and len(stem) >= 2:
            k = t.count(stem) - t.count(o)
            m2 = re.search(r'并无([^，、。）]{1,6})', why)
            if m2:
                kw = m2.group(1).rstrip('其名埋铁')
                notes.append('它说并无“%s”：全文里“%s”出现 %d 回（去掉名字本身 %d 回）' % (m2.group(1), kw, t.count(kw), t.count(kw) - t.count(o) * o.count(kw)))
        for x, lab in ((n, '新名'), (alt, '备选')):
            if x and (x in corpus or x in base):
                notes.append('%s“%s”在源稿里已经有' % (lab, x))
        if notes:
            n_bad += 1
            print('%s → %s' % (o, n))
            for x in notes:
                print('    ' + x)
    print('有话要说的', n_bad, '件')


if __name__ == '__main__':
    main()
