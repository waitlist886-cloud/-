#!/usr/bin/env python3
# 12-05 API 洗过的书对原稿核：该一字不动的（> 元信息、## 小标题、〔〕标记、注脚、设计备注）动没动，数字丢没丢、多没多，
# 叙述里的禁用标点（引号外的 ！ …… 和 —— ；），禁字。再跑 check_people_v7。
#   python -I -X utf8 底稿/洗稿_图书馆/api_check.py <洗好的.md> <原稿书稿文件名>
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
BOOKS = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿')
BAN = ['一丝', '一抹', '时辰', '掌柜', '客栈', '宗门', '长老', '修为', '功法', '晋升', '登记', '爹', '娘', '俺', '啥', '咱', '吾', '汝',
       '灶', '师父', '徒弟', '银子', '铜钱', '月亮', '月光', '满月', '新月', '残月', '弦月', '月牙', '眼底掠过', '嘴角勾起', '不容置疑', '不易察觉']


def rd(p):
    return io.open(p, encoding='utf-8').read()


def part(s, head):
    m = re.search(r'(?ms)^## %s\n(.*?)(?=^## |\Z)' % re.escape(head), s)
    return m.group(1).strip() if m else None


def outside_quotes(s):
    return re.sub(r'“[^”]*”|「[^」]*」', '', s)


def main():
    new, book = sys.argv[1], sys.argv[2]
    if not book.endswith('.md'):
        book += '.md'
    a, b = rd(os.path.join(BOOKS, book)), rd(new)
    probs = []
    if re.findall(r'(?m)^> .*$', a) != re.findall(r'(?m)^> .*$', b):
        probs.append('书头 > 元信息变了')
    ha, hb = re.findall(r'(?m)^## .*$', a), re.findall(r'(?m)^## .*$', b)
    if ha != hb:
        probs.append('## 小标题变了：%s' % [x for x in ha if x not in hb] + ' / %s' % [x for x in hb if x not in ha])
    for h in ('扉页', '目录', '注脚', '设计备注', '附　古语名词表'):
        pa, pb = part(a, h), part(b, h)
        if pa is not None and pa != pb:
            probs.append('「%s」那一节动了' % h)
    ma, mb = re.findall(r'〔[^〕]*〕', a), re.findall(r'〔[^〕]*〕', b)
    if sorted(ma) != sorted(mb):
        probs.append('〔〕标记不一样：少 %s 多 %s' % ([x for x in ma if x not in mb][:5], [x for x in mb if x not in ma][:5]))
    # 数：正文里的阿拉伯数字和汉字数（去掉设计备注）
    body = lambda s: re.split(r'(?m)^## 设计备注', s)[0]
    num = lambda s: sorted(re.findall(r'\d+|[一二三四五六七八九十百千万两]+(?=[年月日天格条卷回台片根道指块人个只次处里分把])', body(s)))
    na, nb = num(a), num(b)
    from collections import Counter
    lost = Counter(na) - Counter(nb)
    extra = Counter(nb) - Counter(na)
    if lost:
        probs.append('原稿有、洗后少了的数：%s' % dict(lost))
    if extra:
        probs.append('（提醒）洗后多出来的数：%s' % dict(extra))
    tx = outside_quotes(body(b))
    for p in ('——', '—', '；', '！', '…'):
        n = tx.count(p)
        if n:
            probs.append('引号外的 %s %d 处' % (p, n))
    for w in BAN:
        if w in body(b) and w not in body(a):
            probs.append('新带进来的禁字 %s' % w)
    print('字数 原 %d → 洗后 %d（%+.0f%%）' % (len(body(a)), len(body(b)), (len(body(b)) / len(body(a)) - 1) * 100))
    for p in probs:
        print('  ', p)
    if not probs:
        print('   机器核没问题')
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(ROOT, 'tools', 'check_people_v7.py'), new, ROOT], capture_output=True, text=True, encoding='utf-8')
    print('   check_people_v7：', (r.stdout.strip().splitlines() or ['?'])[-1])


if __name__ == '__main__':
    main()
