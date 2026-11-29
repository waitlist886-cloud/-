#!/usr/bin/env python3
# 四纪各页分段源稿的星条里，加成写着这张卡没有的属性（CHA、INT、PER、VIT）的，改成六维里的。11-29。
#   python -I -X utf8 底稿/收尾_11-29/fix_attrs_pages.py [--apply]
# 六维只有 STR、DEX、MANA、MIND、VGR、FTH。对照跟门面星池那一回一样（底稿/门面/第二轮/建档/命星池洗稿/fix_attrs.py）：
# INT 归 MIND，PER 归 DEX，CHA 归 FTH，换完一对里重了的第二项换成 ALT 里的；另加 VIT 归 VGR（星池里没有这一样，页上有十二处）。
# 只动“属性 +数”这种加成写法，备注里说到这几个词的话不动。改完重拼那几页（山铜纪四五六，前传一二四五六）。
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MAP = {'INT': 'MIND', 'PER': 'DEX', 'CHA': 'FTH', 'VIT': 'VGR'}
ALT = {'MIND': 'FTH', 'DEX': 'MIND', 'FTH': 'MIND', 'VGR': 'STR'}
SIX = {'STR', 'DEX', 'MANA', 'MIND', 'VGR', 'FTH'}
PAT = re.compile(r'\b([A-Z]{3,4})(\s*[／/]\s*)([A-Z]{3,4})(?=\s*\+\s*\d)|\b([A-Z]{3,4})(?=\s*\+\s*\d)')


def fix(t):
    log = []

    def rep(m):
        if m.group(4):
            a = m.group(4)
            if a not in MAP:
                return m.group(0)
            log.append((m.group(0), MAP[a]))
            return MAP[a]
        a, b = m.group(1), m.group(3)
        if a not in MAP and b not in MAP:
            return m.group(0)
        a2, b2 = MAP.get(a, a), MAP.get(b, b)
        if a2 == b2:
            b2 = ALT[a2]
        assert a2 in SIX and b2 in SIX, (a, b)
        new = a2 + '／' + b2
        log.append((m.group(0), new))
        return new
    # 一行一行换；备注里讲“某属性不在六维里”的那种话不动
    out = [ln if '不在六维' in ln else PAT.sub(rep, ln) for ln in t.split('\n')]
    return '\n'.join(out), log


def main():
    apply_ = '--apply' in sys.argv
    files = []
    for pat in ('山铜纪/parts*/*.md', '迷宫纪前传/parts*/*.md', '纷争纪/parts*/*.md'):
        files += sorted(glob.glob(os.path.join(ROOT, pat)))
    n = 0
    for f in files:
        raw = open(f, encoding='utf-8', newline='').read()
        new, log = fix(raw)
        if not log:
            continue
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        for a, b in log:
            print('%s｜%s → %s' % (rel, a, b))
        n += len(log)
        if apply_:
            open(f, 'w', encoding='utf-8', newline='').write(new)
    print('一共 %d 处' % n, '（写盘了）' if apply_ else '（没写盘，加 --apply）')


if __name__ == '__main__':
    main()
