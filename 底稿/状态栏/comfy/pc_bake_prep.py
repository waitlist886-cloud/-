# 主角预设烘图以前（11-30）：换族属的人（cast/主角/*.json 里写了 same_person 的）只出了常服、私服、正装三格，
# 战斗那一格、九格表情、艺术照照计划.md 第五节用本人的。把本人的 cell_battle.png、faces.png、art.png 拷进换族属的人的目录（已有的不盖），
# 再照常跑 cast_bake.py（CAST_BAKE=v3 CAST_SET=主角）。另：晨曦人·女·丰腴（pc_h_cx_f1）入门战斗装那一格露腿，不重画（她的脸是二十三身战斗装和八套换族属的底），
# 战斗格换成她自己的一身命路战斗装（阵剑），原来那一格挪进备选。
#   python -X utf8 pc_bake_prep.py      在 底稿/状态栏/comfy 下跑
import glob, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', '立绘_主角')
BAK = os.path.join(HERE, 'out', '立绘_主角_备选')
lead = {}
for f in glob.glob(os.path.join(HERE, 'cast', '主角', '*.json')):
    for e in json.load(open(f, encoding='utf-8')):
        if e.get('same_person'):
            lead[e['en']] = e['same_person']
n = 0
for k, b in lead.items():
    for fn in ('cell_battle.png', 'faces.png', 'art.png'):
        src, dst = os.path.join(OUT, b, fn), os.path.join(OUT, k, fn)
        if os.path.exists(src) and not os.path.exists(dst) and os.path.isdir(os.path.join(OUT, k)):
            shutil.copy(src, dst)
            n += 1
print('换族属', len(lead), '位，拷了', n, '个文件')
k, path = 'pc_h_cx_f1', 'zhenjian'
cb, src = os.path.join(OUT, k, 'cell_battle.png'), os.path.join(OUT, k, 'cell_b_%s.png' % path)
mark = os.path.join(BAK, k, '查图前_1130', 'cell_battle.png')
if os.path.exists(src) and not os.path.exists(mark):
    os.makedirs(os.path.dirname(mark), exist_ok=True)
    shutil.move(cb, mark)
    shutil.copy(src, cb)
    print(k, '战斗格换成', path)
    # 她的换族属的人拷的是本人那一格，跟着换
    for v, b in lead.items():
        if b == k and os.path.exists(os.path.join(OUT, v, 'cell_battle.png')):
            shutil.copy(cb, os.path.join(OUT, v, 'cell_battle.png'))
