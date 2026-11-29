# 格式串清单与核对：反引号里以 § 起头的串，显示正则逐字认（照 prompt_src.formats 的取法）
# 用法：
#   python -I -X utf8 fmt_check.py dump 输出.txt 文件…
#   python -I -X utf8 fmt_check.py check 新稿.md 旧文件…        （旧的每一条，新稿里要有，或者有“旧整行＋｜新栏”）
import re, sys

def formats(t):
    return re.findall(r'`(§[^`\n]*)`', t)

def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')

mode = sys.argv[1]
if mode == 'dump':
    out = sys.argv[2]
    rows = []
    for p in sys.argv[3:]:
        for f in formats(read(p)):
            rows.append(p.split('/')[-1].split('\\')[-1][:2] + '\t' + f)
    open(out, 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
    print(len(rows), '条 →', out)
else:
    new = formats(read(sys.argv[2]))
    old = []
    for p in sys.argv[3:]:
        old += formats(read(p))
    lost = [f for f in dict.fromkeys(old) if f not in new and not any(g.startswith(f + '｜') for g in new)]
    extra = [g for g in dict.fromkeys(new) if g not in old and not any(g.startswith(f + '｜') for f in old)]
    print(f'旧 {len(set(old))} 条，新稿 {len(set(new))} 条；少了 {len(lost)} 条，新添 {len(extra)} 条')
    for f in lost:
        print('  少：', f[:160])
    for g in extra:
        print('  添：', g[:160])
