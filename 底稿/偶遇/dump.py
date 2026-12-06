#!/usr/bin/env python3
"""按名字翻出一个人在迷宫纪1001年那一局里醒得了的条目（标题或正文开头三百字里带这个名字的），写到标准输出。
用法：python -I -X utf8 底稿/偶遇/dump.py <名字> [<名字>…] [--full]   不加 --full 每条只印前 2500 字"""
import io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CARD = os.path.join(HERE, '..', '..', 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')
sys.stdout.reconfigure(encoding='utf-8')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
full = '--full' in sys.argv
L = json.load(io.open(CARD, encoding='utf-8'))['prompt']['lorebook']
def era_ok(e):
    t = (e.get('content') or '').split('\n')[0]
    tw = ' '.join(e.get('triggerWords') or [])
    if re.match(r'#+ ?(月银纪|纷争纪|山铜纪)', t): return False
    if '迷宫纪·' in t[:8] and '100[1-9]' not in tw: return False   # 前传那几页的
    if re.search(r'纪元：(?:月银纪|纷争纪|山铜纪)', tw) and '迷宫纪' not in tw: return False
    return True
for n in args:
    for e in L:
        s = e.get('content') or ''
        if n in s[:300] and era_ok(e):
            print('=' * 20, s.split('\n')[0][:80])
            print(s if full else s[:2500])
            print()
