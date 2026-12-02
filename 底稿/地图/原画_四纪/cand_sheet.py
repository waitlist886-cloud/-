#!/usr/bin/env python3
# 12-03 查图用：把几处地点各自的四张候选并排拼成一张（一处一排），旁边印编号、地名和这一处的中文画面说明。
#   python -X utf8 底稿/地图/原画_四纪/cand_sheet.py <图所在的目录> <输出前缀> 编号…
# 候选照图里嵌着的提示词认（跟 era_map_art.py sort 一样）；一排从左到右是文件名的次序，排头印 _0 到 _3。
# 换图：python -X utf8 底稿/地图/原画_四纪/cand_sheet.py <目录> --pick 编号=序号 …  （把那一张拷成 <纪名>/<编号>.png）
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '状态栏', '大框')))
import era_map_art as A  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')


def index(d):
    recs = json.load(open(os.path.join(HERE, '页面', 'prompts.json'), encoding='utf-8'))
    cand = [(r[2], A.norm(r[6])) for r in recs]
    info = {r[2]: r for r in recs}
    cache = os.path.join(d, '_index.json')
    idx = json.load(open(cache, encoding='utf-8')) if os.path.exists(cache) else {}
    seen = {f for v in idx.values() for f in v}
    new = 0
    for fn in sorted(os.listdir(d)):
        if not fn.lower().endswith('.png') or fn in seen:
            continue
        desc = A.norm(A.png_desc(os.path.join(d, fn)))
        hit = [pid for pid, en in cand if en[:80] in desc]
        if len(hit) == 1:
            idx.setdefault(hit[0], []).append(fn)
            new += 1
    if new:
        for k in idx:
            idx[k].sort()
        json.dump(idx, open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
    return idx, info


def main():
    d = sys.argv[1]
    idx, info = index(d)
    if sys.argv[2] == '--pick':
        ji_dir = {pre: ji for key, ji, pre in A.ERAS}
        pf = os.path.join(HERE, 'picks.json')   # 人挑定的那一张（编号 → 文件名），era_map_art.py sort 照它取，不照默认的头一张
        picks = json.load(open(pf, encoding='utf-8')) if os.path.exists(pf) else {}
        for a in sys.argv[3:]:
            pid, n = a.split('=')
            src = idx[pid][int(n)]
            dst = os.path.join(HERE, ji_dir[pid[0]], pid + '.png')
            shutil.copyfile(os.path.join(d, src), dst)
            picks[pid] = src
            print('换了', pid, info[pid][3], '→ 第', n, '张', src[-14:])
        json.dump(picks, open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
        return
    from PIL import Image, ImageDraw, ImageFont
    out, ids = sys.argv[2], sys.argv[3:]
    font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 19)
    W, H, per = 480, 270, 5
    for p in range(0, len(ids), per):
        ch = ids[p:p + per]
        sh = Image.new('RGB', (4 * W, len(ch) * (H + 30)), (18, 18, 22))
        dr = ImageDraw.Draw(sh)
        for r, pid in enumerate(ch):
            y = r * (H + 30)
            dr.text((6, y + 3), '%s %s｜%s' % (pid, info[pid][3], info[pid][5][:86]), fill=(240, 230, 200), font=font)
            for c, fn in enumerate(idx.get(pid, [])[:4]):
                im = A.trim_bars(Image.open(os.path.join(d, fn)).convert('RGB'))
                im = im.resize((W, round(W * im.height / im.width))).crop((0, 0, W, H))
                sh.paste(im, (c * W, y + 30))
                dr.text((c * W + 6, y + 34), str(c), fill=(255, 255, 0), font=font)
        f = '%s_%d.jpg' % (out, p // per + 1)
        sh.save(f, quality=80)
        print(f)


if __name__ == '__main__':
    main()
