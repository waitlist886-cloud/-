#!/usr/bin/env python3
# 12-05 大图书馆 API 洗稿收稿时的机械修（可重跑）：
# 一、冒号：卡面的规矩是冒号只用在行首八个字以内的标签（卓娅：、注一：、〔图一：）。派活说明里我写了“冒号只用在标签行和引语前”，
#     模型就把“他说，‘……’”大量写成了“他说：‘……’”。标签以外的冒号一律换成逗号（设计备注、书头那几行不动）。
# 二、禁词“登记”照上下文换成记名、记下。
#   python -I -X utf8 底稿/洗稿_图书馆/api_fix.py
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DONE = os.path.join(HERE, 'API洗')
LABEL = re.compile(r'^(- )?[^，。：]{1,8}：')
DENGJI = [('登记过以后', '记过名以后'), ('登记名字', '记下名字'), ('登记的名册', '记下的名册'), ('登记队名', '写下队名'),
          ('登记以后', '记名以后'), ('登记', '记名')]


def fix(s):
    head, sep, notes = s.partition('\n## 设计备注')
    lines = head.split('\n')
    n = 0
    for i, ln in enumerate(lines):
        if ln.startswith('>') or ln.startswith('#') or '：' not in ln:
            continue
        m = LABEL.match(ln)
        if m:
            rest = ln[m.end():]
            if '：' in rest:
                n += rest.count('：')
                lines[i] = ln[:m.end()] + rest.replace('：', '，')
        else:
            n += ln.count('：')
            lines[i] = ln.replace('：', '，')
    head = '\n'.join(lines)
    k = 0
    for a, b in DENGJI:
        k += head.count(a)
        head = head.replace(a, b)
    return head + sep + notes, n, k


def main():
    tn = tk = 0
    for f in sorted(os.listdir(DONE)):
        if not f.endswith('.md'):
            continue
        p = os.path.join(DONE, f)
        s = io.open(p, encoding='utf-8').read()
        t, n, k = fix(s)
        if t != s:
            io.open(p, 'w', encoding='utf-8').write(t)
        tn += n
        tk += k
    print('冒号换成逗号 %d 处，登记换掉 %d 处' % (tn, tk))


if __name__ == '__main__':
    main()
