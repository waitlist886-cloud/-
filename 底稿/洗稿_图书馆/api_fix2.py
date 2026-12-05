#!/usr/bin/env python3
# 12-05 大图书馆 API 洗稿收稿的第二道（可重跑）：
# 一、书头 > 那几行、## 注脚 那一节照原稿放回（规矩里本来就不许动，有几本动了，api_fix.py 改冒号也会改到注脚）。
# 二、〔〕记号（图注、批注）里，只是冒号叫 api_fix.py 换成逗号的，照原稿放回。
# 三、几处字面：《万兽四夜》“铺满月银”被检查认成月相；《神谱·纷争纪》卷三开头一句把剧透记号写进了正文。
#   python -I -X utf8 底稿/洗稿_图书馆/api_fix2.py
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
BOOKS = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿')
DONE = os.path.join(HERE, 'API洗')
SPOT = {
    '戏台与说书_万兽四夜': [('积雪底下铺满月银的那片地', '积雪底下铺着一层月银的那片地')],
    '神与魔神厅_神谱·纷争纪': [('最后是〔剧透〕底下祂经过的那一场大仗', '最后是剧透开关后头祂经过的那一场大仗')],
}


def section(s, head):
    m = re.search(r'(?ms)^## %s[^\n]*\n.*?(?=^## |\Z)' % re.escape(head), s)
    return m


def main():
    n_head = n_note = n_mark = n_spot = 0
    for f in sorted(os.listdir(DONE)):
        if not f.endswith('.md'):
            continue
        name = f[:-3]
        a = io.open(os.path.join(BOOKS, f), encoding='utf-8').read()
        p = os.path.join(DONE, f)
        b0 = b = io.open(p, encoding='utf-8').read()
        # 书头：原稿 > 那几行整块换回
        ha = re.findall(r'(?m)^> .*$', a)
        hb = re.findall(r'(?m)^> .*$', b)
        if ha != hb and len(ha) == len(hb):
            for x, y in zip(ha, hb):
                if x != y:
                    b = b.replace(y, x, 1)
            n_head += 1
        # 注脚整节换回
        ma, mb = section(a, '注脚'), section(b, '注脚')
        if ma and mb and ma.group(0) != mb.group(0):
            b = b.replace(mb.group(0), ma.group(0), 1)
            n_note += 1
        # 〔〕里只差冒号的放回
        for x in set(re.findall(r'〔[^〕]*〕', a)):
            if x not in b and '：' in x:
                y = x.replace('：', '，')
                if y in b:
                    b = b.replace(y, x)
                    n_mark += 1
        for x, y in SPOT.get(name, []):
            if x in b:
                b = b.replace(x, y)
                n_spot += 1
        if b != b0:
            io.open(p, 'w', encoding='utf-8').write(b)
    print('书头放回 %d 本，注脚放回 %d 本，〔〕冒号放回 %d 处，字面改 %d 处' % (n_head, n_note, n_mark, n_spot))


if __name__ == '__main__':
    main()
