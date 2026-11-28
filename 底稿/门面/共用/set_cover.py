#!/usr/bin/env python3
# 卡的封面、背景照一份配置写进打好的卡（11-28）。卡里的 cover / background 是平台图库里的文件名（不是地址），
# 原来每回打卡都带着底本 11-08 那一张旧封面，导进去以后用户得手动再换一遍。
# 用户在平台上换好封面以后，把平台导出的卡里 cover、coverWidth、coverHeight（背景同理）抄进 out/发布卡_四纪大框/封面/平台封面.json，
# 往后打卡这一步照它写，不用再换。配置里没有的字段不动；配置文件不存在就什么也不做。
#   python -I -X utf8 底稿/门面/共用/set_cover.py <卡.json> [<卡.json> …]
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CONF = os.path.join(ROOT, 'out', '发布卡_四纪大框', '封面', '平台封面.json')
KEYS = ('cover', 'coverWidth', 'coverHeight', 'background', 'backgroundWidth', 'backgroundHeight')


def main():
    if not os.path.exists(CONF):
        print('没有 平台封面.json，封面照底本')
        return
    conf = {k: v for k, v in json.load(open(CONF, encoding='utf-8')).items() if k in KEYS and v not in ('', None)}
    for p in sys.argv[1:]:
        card = json.load(open(p, encoding='utf-8'))
        ch = {k: v for k, v in conf.items() if card.get(k) != v}
        if not ch:
            continue
        card.update(ch)
        json.dump(card, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('封面', os.path.basename(p), ch)


if __name__ == '__main__':
    main()
