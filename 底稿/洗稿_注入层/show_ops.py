#!/usr/bin/env python3
# 收稿用：把一份文件洗前洗后的差别逐处列出来，常见的安全替换（照→按、那一→空、；→。……）不列，只看剩下的。
#   python -I -X utf8 底稿/洗稿_注入层/show_ops.py <旧文件或 HEAD:路径> <新文件> [--all]
# 旧文件写成 HEAD:相对路径 就从 git 里取。一处写成 …前文〔旧→新〕后文…
import difflib
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
SAFE = [('照', '按'), ('照', '按照'), ('照', '参照'), ('照', '看'), ('照', '见'), ('照', '根据'), ('照', '对照'), ('照', '照常'), ('那一', ''), ('这一', ''), ('那一', '那'),
        ('这一', '这'), ('这一', '本'), ('那一', '本'), ('；', '。'), ('，', '、'), ('回', '次'), ('头', '第'), ('后头', '后面'), ('前头', '前面'), ('里头', '里面'),
        ('外头', '外面'), ('上头', '上面'), ('照旧', '仍然'), ('照旧', '还是'), ('照样', '同样'), ('照样', '照常'), ('', '的'), ('的', ''), ('', '了'), ('', '就'),
        ('', '都'), ('', '也'), ('', '要'), ('', '会'), ('', '来'), ('', '时'), ('', '如果'), ('', '而'), ('', '并'), ('', '再'), ('', '则'), ('', '但'), ('', '可以'),
        ('叫', '让'), ('几时', '什么时候'), ('', '以及'), ('', '或者'), ('、', '或'), ('一', ''), ('', '去'), ('', '是'), ('', '才'), ('', '只'), ('了', '到')]


def load(p):
    if p.startswith('HEAD:'):
        return subprocess.run(['git', 'show', p], capture_output=True).stdout.decode('utf-8').replace('\r\n', '\n')
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')


def main():
    a, b = load(sys.argv[1]).split('\n'), load(sys.argv[2]).split('\n')
    every = '--all' in sys.argv
    if len(a) != len(b):
        print('行数不一样', len(a), len(b))
        return
    n = shown = 0
    for i, (x, y) in enumerate(zip(a, b)):
        if x == y:
            continue
        n += 1
        ops = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
            if tag == 'equal':
                continue
            o, w = x[i1:i2], y[j1:j2]
            if not every and (o, w) in SAFE:
                continue
            ops.append('…%s〔%s→%s〕%s…' % (x[max(0, i1 - 10):i1], o, w, x[i2:i2 + 6]))
        if ops:
            shown += 1
            print('%d｜%s' % (i + 1, '  '.join(ops)))
    print('改了 %d 行，列出 %d 行' % (n, shown))


if __name__ == '__main__':
    main()
