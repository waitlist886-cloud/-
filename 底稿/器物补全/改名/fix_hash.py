#!/usr/bin/env python3
# 标题行在底本那一头换了（进卡补丁 TITLE_REPS），洗稿层那几条的底本哈希要跟着换。
#   python -I -X utf8 底稿/器物补全/改名/fix_hash.py <v12 的 build.log>
# 读 v12 停下来时列的“底本哈希对不上的”那几行（#号、文件、写的、底本），只换这几条的哈希；别的条对不上是真有事，不在这里管。
import io
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
log = io.open(sys.argv[1], encoding='utf-8', errors='replace').read()
n = 0
for num, f, old, new in re.findall(r'#(\d+)（([^，]+)，写的 ([0-9a-f]{12})，底本 ([0-9a-f]{12})）', log):
    p = os.path.join(ROOT, '底卡洗稿', f)
    s = io.open(p, encoding='utf-8', newline='').read()
    m = re.search(r'(?m)^## #%s [^\n]*遗物·[^\n]*\n- 底本哈希：%s' % (num, old), s)
    assert m, ('只管改了名的遗物条', num, f)
    s = s[:m.end() - 12] + new + s[m.end():]
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
    n += 1
print('换了', n, '条的底本哈希')
