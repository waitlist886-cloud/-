#!/usr/bin/env python3
# 12-05 前半生树的叶子画：一片叶子一张，画法跟出生地小画同一套（gen_tree_art.py 的 scene()、PLATE、CARD_STYLE）。
#   CODEX_HOME=C:/Users/waitl/.codex_b python -X utf8 gen_leaf_art.py [all | 出生地编号…]   WORKERS=3 几张并着跑
#   python -X utf8 gen_leaf_art.py list                                                   数还差几张
#   python -X utf8 gen_leaf_art.py prep [--force]                                         只把原图处理成 webp
# 画面是 Gemini 照牌面写的英文（叶子画面/<出生地>.json，leafart.py 派的活）。
# 原图 底稿/状态栏/comfy/out/门面_前半生树/叶子/<叶子编号>.png（不进库），已有的跳过；
# 成图 底稿/门面/小样_外壳/assets/bx/leaf_<叶子编号>.webp，裁 16:9、横 480、q74。跑完重跑 mk_tree.py 就挂上（树/叶子画单.tsv 的文件名）。
import io, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_tree_art as T  # noqa: E402
G = T.G
SC = os.path.join(HERE, '叶子画面')
OUT = os.path.join(T.OUT, '叶子')
os.makedirs(OUT, exist_ok=True)


def scenes():
    J = {}
    for f in sorted(os.listdir(SC)):
        if f.endswith('.json'):
            place = f[:-5]
            for k, v in json.load(io.open(os.path.join(SC, f), encoding='utf-8')).items():
                if k.startswith('c_t_') and isinstance(v, str):      # 只认叶子编号对英文画面（12-05 api_batch.json 混进来崩过一回）
                    J[k] = (place, v)
    return J


def webp(key, force=False):
    from PIL import Image
    src = os.path.join(OUT, key + '.png')
    dst = os.path.join(T.AS, 'leaf_' + key + '.webp')
    if not os.path.exists(src) or (os.path.exists(dst) and not force and os.path.getmtime(dst) >= os.path.getmtime(src)):
        return False
    im = Image.open(src).convert('RGB')
    W, H = im.size
    th = min(H, round(W * 9 / 16)); tw = round(th * 16 / 9)
    im = im.crop(((W - tw) // 2, (H - th) // 2, (W - tw) // 2 + tw, (H - th) // 2 + th)).resize((480, 270), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=74, method=6)
    return True


def one(key, place, v):
    stem = os.path.join(OUT, key)
    if os.path.exists(stem + '.png'):
        webp(key)
        return True
    prompt = T.scene(place, v, place in T.WILD_PLACES) + ' Wide 16:9 composition.'
    for n in range(4):
        t0 = time.time()
        try:
            G.gen(stem, prompt + G.CARD_STYLE + G.F.WEST_PLAIN + G.F.CLEAN + G.NOFACE, refs=G.PLATE_REF())
            webp(key, force=True)
            for i in range(2, 6):
                x = '%s_%d.png' % (stem, i)
                if os.path.exists(x):
                    os.remove(x)
            print('好了', key, '%ds' % (time.time() - t0), flush=True)
            return True
        except Exception as e:
            log = stem + '.log'
            tail = open(log, encoding='utf-8', errors='replace').read()[-600:] if os.path.exists(log) else ''
            limited = any(w in tail.lower() for w in ('usage limit', 'rate limit', 'quota', '429', 'too many'))
            wait = (900 if limited else 30) * (n + 1)
            print('失败', key, '第%d回' % (n + 1), str(e)[:120], '额度' if limited else '', '等%ds' % wait, flush=True)
            time.sleep(wait)
    return False


if __name__ == '__main__':
    a = sys.argv[1:]
    J = scenes()
    if a[:1] == ['list']:
        miss = [k for k in J if not os.path.exists(os.path.join(OUT, k + '.png'))]
        print('有画面 %d 片，还没出 %d 张' % (len(J), len(miss)))
        sys.exit(0)
    if a[:1] == ['prep']:
        print('webp', sum(webp(k, '--force' in a) for k in J))
        sys.exit(0)
    keys = [k for k in J if (a == ['all'] or J[k][0] in a)]
    # 此刻那一本最常落的阿卡迪亚几处先出
    keys.sort(key=lambda k: (not J[k][0].startswith('ak_'), J[k][0], k))
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', '3'))) as ex:
        ok = sum(ex.map(lambda k: one(k, *J[k]), keys))
    print('出了', ok, '/', len(keys))
