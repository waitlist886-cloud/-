#!/usr/bin/env python3
# 12-05 大图书馆 API 洗完以后逐本核：书头 > 元信息、## 小标题、〔〕标记、扉页目录注脚设计备注、名词表动没动，数字丢没丢，
# 引号外的禁用标点、新带进来的禁字，篇幅，check_people_v7 硬问题比原稿多没多。印一张表，问题书单写 API洗/日志/核对.tsv。
#   python -I -X utf8 底稿/洗稿_图书馆/api_review.py [书…]        核
#   python -I -X utf8 底稿/洗稿_图书馆/api_review.py apply         把核过没问题的换进书稿（原稿在 git 里）；有问题的不换
import io
import os
import re
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
BOOKS = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿')
DONE = os.path.join(HERE, 'API洗')
LOG = os.path.join(DONE, '日志', '核对.tsv')
BAN = ['一丝', '一抹', '时辰', '掌柜', '客栈', '宗门', '长老', '修为', '功法', '晋升', '登记', '爹', '娘', '俺', '啥', '吾', '汝',
       '师父', '徒弟', '银子', '铜钱', '月亮', '月光', '满月', '新月', '残月', '弦月', '月牙', '眼底掠过', '嘴角勾起', '不容置疑', '不易察觉',
       '朝廷', '衙门', '镖局', '丫头', '晌午', '一炷香', '一盏茶']
KEEP = ('扉页', '目录', '注脚', '设计备注', '借阅单', '借阅记录')


def rd(p):
    return io.open(p, encoding='utf-8').read()


def part(s, head):
    m = re.search(r'(?ms)^## %s[^\n]*\n(.*?)(?=^## |\Z)' % re.escape(head), s)
    return m.group(1).strip() if m else None


def body(s):
    return re.split(r'(?m)^## 设计备注', s)[0]


def outside(s):
    return re.sub(r'“[^”]*”|「[^」]*」|『[^』]*』', '', s)


def hard(path):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(ROOT, 'tools', 'check_people_v7.py'), path, ROOT],
                       capture_output=True, text=True, encoding='utf-8')
    m = re.search(r'硬问题合计 (\d+)', r.stdout)
    return int(m.group(1)) if m else -1


def check(name):
    a, b = rd(os.path.join(BOOKS, name + '.md')), rd(os.path.join(DONE, name + '.md'))
    P, W = [], []          # P 硬问题（不换），W 提醒
    if re.findall(r'(?m)^> .*$', a) != re.findall(r'(?m)^> .*$', b):
        P.append('书头元信息变了')
    ha, hb = re.findall(r'(?m)^## .*$', a), re.findall(r'(?m)^## .*$', b)
    if ha != hb:
        P.append('小标题变了')
    for h in KEEP:
        pa, pb = part(a, h), part(b, h)
        if pa is not None and pa != pb:
            (P if h in ('设计备注', '注脚') else W).append('「%s」动了' % h)
    ma, mb = Counter(re.findall(r'〔[^〕]*〕', a)), Counter(re.findall(r'〔[^〕]*〕', b))
    if ma != mb:
        P.append('〔〕标记不一样 少%s 多%s' % (list((ma - mb).elements())[:3], list((mb - ma).elements())[:3]))
    num = lambda s: Counter(re.findall(r'\d+', body(s)))
    lost = num(a) - num(b)
    if lost:
        W.append('少了阿拉伯数字 %s' % dict(lost))
    tx = outside(body(b))
    for p in ('——', '；', '…'):
        if tx.count(p) > outside(body(a)).count(p):
            W.append('引号外 %s 多了 %d' % (p, tx.count(p) - outside(body(a)).count(p)))
    for w in BAN:
        if body(b).count(w) > body(a).count(w):
            W.append('新带进来 %s' % w)
    la, lb = len(body(a)), len(body(b))
    ratio = lb / la - 1 if la else 0
    if ratio > 0.4 or ratio < -0.25:
        P.append('篇幅 %+.0f%%' % (ratio * 100))
    elif ratio > 0.25 or ratio < -0.15:
        W.append('篇幅 %+.0f%%' % (ratio * 100))
    ha_, hb_ = hard(os.path.join(BOOKS, name + '.md')), hard(os.path.join(DONE, name + '.md'))
    if hb_ > ha_:
        P.append('check_people 硬问题 %d→%d' % (ha_, hb_))
    return la, lb, P, W


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    names = sorted(f[:-3] for f in os.listdir(DONE) if f.endswith('.md'))
    if a and a[0] == 'apply':
        ok = [l.split('\t')[0] for l in rd(LOG).splitlines()[1:] if l.split('\t')[2] == '0']
        for n in ok:
            io.open(os.path.join(BOOKS, n + '.md'), 'w', encoding='utf-8').write(rd(os.path.join(DONE, n + '.md')))
        print('换进书稿 %d 本' % len(ok))
        return
    if a:
        names = [n.replace('.md', '') for n in a]
    rows = ['书\t字数\t硬问题数\t硬问题\t提醒']
    bad = 0
    for n in names:
        la, lb, P, W = check(n)
        bad += bool(P)
        rows.append('%s\t%d→%d\t%d\t%s\t%s' % (n, la, lb, len(P), '；'.join(P), '；'.join(W)))
        if P or W:
            print('%s %d→%d｜%s｜%s' % (n, la, lb, '；'.join(P) or '-', '；'.join(W) or '-'))
    io.open(LOG, 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
    print('核了 %d 本，有硬问题的 %d 本（不换）' % (len(names), bad))


if __name__ == '__main__':
    main()
