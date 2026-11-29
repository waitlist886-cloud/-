#!/usr/bin/env python3
# 把新门面做进卡（11-15 拼装那一轮）：卡的 introPage 换成一段薄壳，页面、数据和图在图床上。
#   python -I -X utf8 底稿/门面/共用/into_card.py <打好的卡.json> <输出的卡.json> [--no-old]
# 先后（都在仓库根上跑）：
#   1. 照常打四纪大框（v12 --fast，再 make_four_era_card.py），这时卡的介绍页还是原来那一整页。
#   2. python -I -X utf8 底稿/门面/小样_外壳/make_old1001.py <打好的卡.json>     原来那一整页留作 1001 年那条路
#   3. python -I -X utf8 底稿/门面/共用/deploy_front.py                          推图床，写 front.json
#   4. 这一支：introPage 换成薄壳（make_thin.py 照 front.json 出的），更新说明添一句。别的字段一个不动。
#      11-17 起薄壳里存的退路是一页简式建档（lite_page.py，一万八千字节，不连外网，五个开局都能选），
#      图床的几个镜像都连不上（或者八秒还没载下来）的时候玩家点一下换上它。原来是把那一整页旧介绍页（一百六十万字，2.6MB）存进去，
#      要照旧那样加 --old；--no-old 什么退路都不存。
# 核对：输出的卡跟输入的卡只差 introPage 和 changelog。
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_thin  # noqa: E402

NOTE = '11-15 介绍页换成新门面：牌桌上选纪元，四本书各看各的时代，右上角一本世界之书，建档完一下填进输入框。迷宫纪1001年的建档、读档和旧世界之书在牌桌左上角原样留着。门面的图和页面放在图床上，载不下来的时候可以点一下用简式建档。'


def main():
    src, dst = [a for a in sys.argv[1:] if not a.startswith('--')][:2]
    raw = open(src, encoding='utf-8').read()
    card = json.loads(raw)
    old = card.get('introPage') or ''
    assert 'FRONT_CFG' not in old and len(old) > 200000, '这张卡的介绍页已经不是原来那一整页了，拿 make_four_era_card.py 刚打出来的那一张当输入'
    keep_old = '--old' in sys.argv                 # 原来那一整页留在薄壳里当退路（11-15 到 11-16 的做法）
    lite = not keep_old and '--no-old' not in sys.argv   # 11-17 起默认存简式建档
    thin = make_thin.thin_html(old=old if keep_old else None, lite=lite, ver='11-18')
    assert 'FRONT_CFG' in thin and (len(thin) < 40000 or keep_old)
    card['introPage'] = thin
    cl = card.get('changelog') or ''
    if NOTE[:14] not in cl:
        cl2 = (NOTE + '\n' + cl).strip()
        if len(cl2) > 2048:           # 平台的更新说明至多 2048 字，放不下就从末尾收
            cl2 = cl2[:2048]
        card['changelog'] = cl2
    compact = ', ' not in raw[:20000] and '": ' not in raw[:20000]
    # 11-29：进了库的大卡常被 git 映射着读，这时候重写 Windows 回 Errno 22，等五秒再试
    import time
    data = json.dumps(card, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(card, ensure_ascii=False)
    for k in range(8):
        try:
            with open(dst, 'w', encoding='utf-8', newline='') as f:
                f.write(data)
            break
        except OSError as e:
            if k == 7:
                raise
            print('写不进去，等五秒再试', e)
            time.sleep(5)
    back = json.load(open(dst, encoding='utf-8'))
    src_card = json.loads(raw)
    diff = sorted(k for k in set(back) | set(src_card) if back.get(k) != src_card.get(k))
    print('介绍页', len(old), '字 →', len(thin), '字；跟输入的卡不一样的字段：', diff)
    assert set(diff) <= {'introPage', 'changelog'}, diff
    print('写好了', dst, '%.1f MB' % (os.path.getsize(dst) / 1048576))


if __name__ == '__main__':
    main()
