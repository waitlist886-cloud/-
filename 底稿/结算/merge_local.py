#!/usr/bin/env python3
# 本地看模组：把模组的显示正则接在本体卡的后头（平台上模组就是排在本体 499 条之后套的），写成一张临时卡给 tools/dryrun/render.mjs。
#   python -I -X utf8 底稿/结算/merge_local.py <本体卡.json> <模组_本地测.json> <出卡.json> [再一个模组.json …]
import io
import json
import sys


def main():
    base, out, mods = sys.argv[1], sys.argv[3], [sys.argv[2]] + sys.argv[4:]
    card = json.load(io.open(base, encoding='utf-8'))
    n0 = len(card['assistantRegexReplace'])
    for m in mods:
        card['assistantRegexReplace'] += json.load(io.open(m, encoding='utf-8'))['assistantRegexReplace']
    json.dump(card, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('本体', n0, '条，接上模组以后', len(card['assistantRegexReplace']), '条 →', out)


if __name__ == '__main__':
    main()
