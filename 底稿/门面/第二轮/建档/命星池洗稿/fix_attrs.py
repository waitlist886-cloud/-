#!/usr/bin/env python3
# 命星池里写了这张卡没有的属性（CHA、INT、PER）和不照标准写法的加成（×2、翻倍）的，改成六维里的写法。
#   python -I -X utf8 …/fix_attrs.py [--apply]
# 六维只有 STR、DEX、MANA、MIND、VGR、FTH。INT 归 MIND（学习、专注），PER 归 DEX（命中、精密动作），CHA 归 FTH（没有魅力这一维，说服和感召最近的是它）。
# 换完一对里重了的（MIND／INT 成了 MIND／MIND），第二项换成 ALT 里的。这些星是 11-24 从山铜纪、前传的页上收进来的，页上的星条同样写着这三样，卡里那一头还没改。
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import audit_stars as A

MAP = {'INT': 'MIND', 'PER': 'DEX', 'CHA': 'FTH'}
ALT = {'MIND': 'FTH', 'DEX': 'MIND', 'FTH': 'MIND'}
HAND = {'寒霜耐性': ('守夜和抵抗昏睡的判定小幅提高。', '守夜和抵抗昏睡的判定小幅提高，VGR／MIND +10%。')}
PAIR = re.compile(r'\b([A-Z]{3,4})\s*([／/])\s*([A-Z]{3,4})\b')


def fix(s):
    d = s['desc']

    def rep(m):
        a, b = MAP.get(m.group(1), m.group(1)), MAP.get(m.group(3), m.group(3))
        if a == b:
            b = ALT.get(a, b)
        return a + '／' + b
    d = PAIR.sub(rep, d)
    d = re.sub(r'\b(CHA|INT|PER)\b', lambda m: MAP[m.group(1)], d)
    k = (s['type'], s['tier'])
    if k in A.STD:
        d = re.sub(r'((?:STR|DEX|MANA|MIND|VGR|FTH)／(?:STR|DEX|MANA|MIND|VGR|FTH))\s*(?:×\s*2|翻倍)', lambda m: m.group(1) + ' +%d%%' % A.STD[k], d)
    if s['name'] in HAND and HAND[s['name']][0] in d:
        d = d.replace(*HAND[s['name']])
    return d


def main():
    data = A.R.load_stars()
    n = 0
    for s in data['stars']:
        new = fix(s)
        if new != s['desc']:
            a = re.findall(r'[A-Z]{3,4}\s*[／/]\s*[A-Z]{3,4}[^。，]{0,8}', s['desc'])
            b = re.findall(r'[A-Z]{3,4}\s*[／/]\s*[A-Z]{3,4}[^。，]{0,8}', new)
            print('%s %s：%s → %s' % (s['id'], s['name'], a, b))
            n += 1
            if '--apply' in sys.argv:
                s['desc'] = new
    if '--apply' in sys.argv:
        json.dump(data, open(A.R.STARS, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('改', n, '颗', '（已写）' if '--apply' in sys.argv else '（没写，加 --apply）')


if __name__ == '__main__':
    main()
