#!/usr/bin/env python3
# 平台那一头的字段照配置写进打好的卡。
# 11-28：封面、背景。卡里的 cover / background 是平台图库里的文件名（不是地址），原来每回打卡都带着底本 11-08 那一张旧封面，
#   导进去以后用户得手动再换一遍。out/发布卡_四纪大框/封面/平台封面.json 里填了的照它写，空着的不改。
# 11-29：用户把平台导出的卡放进了仓库（“直接把新的修改并入覆盖吧”）。平台那一头的字段不止封面：卡的 id、标题、简介、标签、
#   语言和几个开关、统计数，原来也都是底本那张老卡的，一导入就把用户在平台上改好的标题简介盖回去。
#   take_platform.py 从导出的卡里收成 封面/平台字段.json，这里原样写进卡（空值也照写，导出是什么就是什么）；
#   平台封面.json 里填了的再盖在上头（往后单独换封面用）。两份配置都没有就什么也不做。
#   python -I -X utf8 底稿/门面/共用/set_cover.py <卡.json> [<卡.json> …]
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
DIR = os.path.join(ROOT, 'out', '发布卡_四纪大框', '封面')
CONF = os.path.join(DIR, '平台封面.json')
PLAT = os.path.join(DIR, '平台字段.json')
KEYS = ('cover', 'coverWidth', 'coverHeight', 'background', 'backgroundWidth', 'backgroundHeight')
CONTENT = ('prompt', 'assistantRegexReplace', 'injectStyles', 'introPage', 'options')   # 内容那一头，配置里就算有也不写


def main():
    plat, conf = {}, {}
    if os.path.exists(PLAT):
        plat = {k: v for k, v in json.load(open(PLAT, encoding='utf-8')).items() if not k.startswith('_') and k not in CONTENT}
    if os.path.exists(CONF):
        conf = {k: v for k, v in json.load(open(CONF, encoding='utf-8')).items() if k in KEYS and v not in ('', None)}
    if not plat and not conf:
        print('没有 平台字段.json 和 平台封面.json，平台那一头照底本')
        return
    want = dict(plat)
    want.update(conf)
    for p in sys.argv[1:]:
        card = json.load(open(p, encoding='utf-8'))
        ch = {k: v for k, v in want.items() if k not in card or card.get(k) != v}
        if not ch:
            continue
        card.update(ch)
        # 11-29：刚写完的大卡常被 git（桌面端刷状态、别的会话）映射着读，这时候截断重写 Windows 回 Errno 22。等一等再试，试六回
        data = json.dumps(card, ensure_ascii=False, separators=(',', ':'))
        for k in range(6):
            try:
                with open(p, 'w', encoding='utf-8') as f:
                    f.write(data)
                break
            except OSError as e:
                if k == 5:
                    raise
                print('写不进去，等五秒再试', p, e)
                time.sleep(5)
        show = {k: (v if not isinstance(v, (str, list, dict)) or len(str(v)) < 40 else str(v)[:36] + '…') for k, v in ch.items() if k in ('title', 'cover', 'background', 'id')}
        print('平台字段', os.path.basename(p), '改了 %d 个' % len(ch), show)


if __name__ == '__main__':
    main()
