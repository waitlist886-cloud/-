# 面板装备格都穿上东西的样本（长局样本的装备那几行换掉），看装备小卡被裁没有。
# 用法：python -I -X utf8 make_equip_sample.py <长局_样本.txt> <出.txt>
import sys

src, dst = sys.argv[1], sys.argv[2]
L = open(src, encoding='utf-8').read().split('\n')
NEW = [
    '§装备｜主手｜逆鳞｜Legend｜长剑·×1.6·ATK+18｜对龙与龙裔的伤害加四成，剑身上的鳞纹遇上龙息会一片一片竖起来，持剑的人不受龙威压制',
    '§装备｜副手｜不问来处｜Epic｜短弓·×1.2·DEX+2｜没有纹饰的白蜡木短弓，射出去的箭不带杀气，野兽和魔物在箭离弦以前察觉不到，头一箭必定先手',
    '§装备｜头｜旧皮帽｜Normal｜帽·PV+1｜帽檐压得很低的深褐软皮帽，内衬缝过两回｜无',
    '§装备｜上衣｜半拍长歌｜Legend｜胸甲·重·PV+22·耐久96%｜精金打的胸甲，挨打的那一下慢半拍才落到身上，架势损耗减三成，每场仗头一回破防不算数',
    '§装备｜下装｜帆布长裤｜Normal｜长裤｜深灰帆布，膝盖上打过两回补丁｜无',
    '§装备｜鞋｜长眠不渡｜Epic｜长靴·轻·PV+4·DEX+1｜踩过冥河滩的旧皮靴，踏水不沉，在亡者的地界里走路没有声音，潜行检定高一档',
    '§装备｜饰品｜空山问｜Epic｜口簧·MIND+3｜一指长的龙骨口簧，对着山谷拨一下，一里以内有没有活物、在哪个方向，回声会告诉你，一天三回',
    '§装备｜配饰｜幼铃｜Epic｜铃·FTH+2｜系在腰带上的小铜铃，有恶意的东西靠近三十步以内自己响，睡着的时候也响，一夜至多响一回',
    '§装备｜内衣｜亚麻贴身衫',
    '§装备｜内裤｜亚麻短裤',
    '§装备｜袜｜羊毛袜｜Normal｜羊毛袜｜母亲织的灰色粗线袜｜无',
]
i0 = next(i for i, l in enumerate(L) if l.startswith('§装备｜'))
i1 = max(i for i, l in enumerate(L) if l.startswith('§装备｜'))
assert all(l.startswith('§装备｜') for l in L[i0:i1 + 1]), '装备行不连着'
L[i0:i1 + 1] = NEW
open(dst, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print('装备行', i1 - i0 + 1, '→', len(NEW))
