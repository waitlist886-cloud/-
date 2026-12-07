#!/usr/bin/env python3
# 12-07 图床上的一套图推完以后从 jsDelivr 取一遍：核每个文件取得到、大小跟清单一样，顺带让镜像先把文件备好。
# 一套图一个提交，过了 50 MB 的包镜像头几回会回 403（Package size exceeded the configured limit of 50 MB），隔一会儿再取就有了，
# 取到过一回以后镜像自己存着。12-07 重推 1001 那一套（58 MB）时 art_t_lila.webp 连着四回 403，别的当场 200。
#   python -I -X utf8 底稿/状态栏/comfy/gh_warm.py <套> [几遍，默认 4] [每遍隔几秒，默认 90]
# 照 底稿/门面/共用/warm_front.py 的做法；清单是 out/图床/gh_<套>.json（gh_img_up.py 写的）。
import concurrent.futures as cf
import io
import json
import os
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'gh-warm'})
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, len(r.read())
    except Exception as e:          # noqa: BLE001
        return getattr(e, 'code', 0) or 0, 0


def main():
    name = sys.argv[1]
    rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    gap = int(sys.argv[3]) if len(sys.argv) > 3 else 90
    man = json.load(io.open(os.path.join(HERE, 'out', '图床', 'gh_%s.json' % name), encoding='utf-8'))
    todo = sorted(man)
    for n in range(rounds):
        bad = []
        with cf.ThreadPoolExecutor(4) as ex:
            for k, (st, size) in zip(todo, ex.map(lambda k: get(man[k]['url']), todo)):
                if st != 200 or size != int(man[k]['size']):
                    bad.append((k, st, size))
        print('第 %d 遍：取了 %d 个，不对的 %d 个' % (n + 1, len(todo), len(bad)), flush=True)
        if not bad:
            break
        for k, st, size in bad[:6]:
            print('  ', k, st, size, flush=True)
        todo = [k for k, _, _ in bad]
        if n + 1 < rounds:
            time.sleep(gap)
    print('合计不对的', len(bad), flush=True)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
