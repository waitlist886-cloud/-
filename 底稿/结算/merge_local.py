#!/usr/bin/env python3
# 本地看模组：把模组的显示正则接在本体卡的后头（平台上模组就是排在本体 499 条之后套的），写成一张临时卡给 tools/dryrun/render.mjs。
#   python -I -X utf8 底稿/结算/merge_local.py <本体卡.json> <模组_本地测.json> <出卡.json> [再一个模组.json …]
#   注意次序：第三个参数是出卡。12-07 有一回把六个模组连着排在本体卡后头，第二个模组的文件就被当成出卡写坏了（从库里还原的），下面拦住。
import io
import json
import os
import sys


def main():
    base, out, mods = sys.argv[1], sys.argv[3], [sys.argv[2]] + sys.argv[4:]
    name = os.path.basename(out)
    if name.startswith(('奥尔德兰模组_', '奥尔德兰DLC_')) and '本地' not in name and '临时' not in name:
        sys.exit('第三个参数是出卡的路径，这一个看着是模组文件（%s），停。次序：本体卡 模组 出卡 [别的模组…]' % name)
    if os.path.exists(out) and os.path.getsize(out) > 0:
        try:
            old = json.load(io.open(out, encoding='utf-8'))
        except Exception:
            old = None
        if isinstance(old, dict) and 'prompt' in old and 'injectStyles' in old and len(old.get('assistantRegexReplace') or []) < 300:
            sys.exit('出卡的路径上已经有一份模组（%s），不盖，停。次序：本体卡 模组 出卡 [别的模组…]' % name)
    card = json.load(io.open(base, encoding='utf-8'))
    n0 = len(card['assistantRegexReplace'])
    for m in mods:
        card['assistantRegexReplace'] += json.load(io.open(m, encoding='utf-8'))['assistantRegexReplace']
    json.dump(card, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('本体', n0, '条，接上模组以后', len(card['assistantRegexReplace']), '条 →', out)


if __name__ == '__main__':
    main()
