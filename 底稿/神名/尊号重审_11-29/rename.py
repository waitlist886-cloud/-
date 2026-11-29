#!/usr/bin/env python3
# 尊号后半段换名：照 定稿.tsv（域｜正或逆｜原来那一段｜新的一段，全角竖线隔开，# 起头的行不算）在源稿里换。
#   python -I -X utf8 底稿/神名/尊号重审_11-29/rename.py [--apply]
# 只换“成对”出现的：从神号起到这一段为止的整串（代痛之身，满身别人的青紫），那是当尊号用的地方。
# 这一段单独出现的（样子那一栏的描写、史诗战的阶段名、立绘清单）不动，跑完列出来给人看。
# 管的目录见 DIRS：进卡的源稿、神名表、神域两版交稿、图书馆书稿。门面的数据（lib、atlas 的 json）是生成的，要另跑 build_lib、build_atlas。
import glob
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zh

D, ROOT = zh.D, zh.ROOT
os.chdir(ROOT)
NL = chr(10)
DIRS = ['底稿/神名/神名表.tsv', '纷争纪/补卷/*.md', '月银纪补卷/*.md', '山铜纪/补卷/*.md', '迷宫纪前传/补卷/*.md', '底卡新条目/*.md', '底卡新条目_四纪大框/*.md',
        '通用条目/*.md', '底稿/神域/交稿/*.md', '底稿/神域/第二版/交稿/*.md', '底稿/门面/第二轮/大图书馆/书稿/*.md', '底卡洗稿/*.md',
        '纷争纪/纷争纪时段_*.md', '纷争纪/parts*/*.md', '山铜纪/山铜纪时段_*.md', '山铜纪/parts*/*.md', '迷宫纪前传/迷宫纪前传时段_*.md', '迷宫纪前传/parts*/*.md',
        '月银纪史诗/*.md', '诸国期/诸国期时段_*.md', '萨尔维斯/萨尔维斯时段_*.md', '底稿/DLC/新料/**/*.md', '底稿/真龙/稿/*.md', '底稿/神域/规则层_第一版.md']


def main():
    apply_ = '--apply' in sys.argv
    rows = []
    for ln in open(os.path.join(HERE, '定稿.tsv'), encoding='utf-8').read().split(NL):
        if ln.strip() and not ln.startswith('#'):
            c = [x.strip() for x in ln.split('｜')]
            assert len(c) >= 4, ln
            rows.append(c[:4])
    data = D.data()['by']
    files = []
    for g in DIRS:
        files += glob.glob(g, recursive=True)
    files = sorted(set(files))
    txt = {f: open(f, encoding='utf-8', newline='').read() for f in files}
    whole = NL.join(txt.values())
    plan = []
    for dom, side, old, new in rows:
        d = data[dom]
        zun = d['正尊号'] if side == '正' else d['逆尊号']
        assert old in zun, (dom, side, old, zun)
        assert new and new != old and '，' not in new, (dom, new)
        assert whole.count(new) == 0, ('新的一段卷里已经有了', dom, new)
        k = zun.find(old)
        pair_old = zun[:k + len(old)]
        plan.append((dom, side, old, new, pair_old, zun[:k] + new))
    assert len(set(p[3] for p in plan)) == len(plan), '新的一段有重的'
    n_all = 0
    for dom, side, old, new, po, pn in plan:
        n = solo = 0
        for f in files:
            t = txt[f]
            a = t.count(po)
            if a:
                txt[f] = t.replace(po, pn)
                n += a
            solo += txt[f].count(old)
        n_all += n
        print('%s｜%s｜%s → %s｜换 %d 处｜单独留着 %d 处' % (dom, side, old, new, n, solo))
    if apply_:
        for f in files:
            raw = open(f, encoding='utf-8', newline='').read()
            if raw != txt[f]:
                open(f, 'w', encoding='utf-8', newline='').write(txt[f])
    print('一共换 %d 处' % n_all, '（写盘了）' if apply_ else '（没写盘，加 --apply）')


if __name__ == '__main__':
    main()
