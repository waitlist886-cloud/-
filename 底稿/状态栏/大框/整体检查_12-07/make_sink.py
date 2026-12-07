# 造“全家桶”回复：一条里六个模组的行都有，另带战斗横幅、检定、开饭、增益、家业、宠
import re, sys
out = sys.argv[1]      # 用法：python -I -X utf8 底稿/状态栏/大框/整体检查_12-07/make_sink.py <出文件.txt>（在仓库根上跑）
rd = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')
base = rd('底稿/演出/样本_演出_同装甲.txt')            # 演出、相遇日记、千风原、结算
sk = rd('底稿/时刻/样本_时刻_同装.txt')               # 时刻、技、起手、判、家业、宠
ce = rd('底稿/时刻/样本_时刻_册.txt')                 # 记忆区世界线的行
lines = base.split('\n')
def grab(src, pat): return [l for l in src.split('\n') if re.match(pat, l)]
# 1 时刻的牌和记忆区世界线的行
i = next(k for k, l in enumerate(lines) if l.startswith('§记忆｜'))
lines[i:i] = grab(sk, r'§MOD｜时刻｜')
j = next(k for k, l in enumerate(lines) if l.startswith('§记忆｜已完成'))
lines[j:j] = grab(ce, r'§记忆｜世界线｜')
# 2 家业、宠（接在背包后头、角色前头）
k = next(k for k, l in enumerate(lines) if l.startswith('§角色｜'))
lines[k:k] = grab(sk, r'§家业｜')
k2 = next(k for k, l in enumerate(lines) if l.startswith('§见闻｜'))
lines[k2:k2] = grab(sk, r'§宠｜')
# 3 正文里补 起手、技、判（样本里有的就不补）
txt = '\n'.join(lines)
if '§判｜' not in txt:
    add = grab(sk, r'§(起手|技|判)｜')
    p = txt.index('\n§面板｜身份')
    # 放在正文段落之间：找正文里最后一个空行
    body_end = txt.rindex('\n\n', 0, p)
    txt = txt[:body_end] + '\n\n' + '\n'.join(add) + txt[body_end:]
# 4 增益、开饭、跨纪的立绘
txt = re.sub(r'(?m)^(§面板｜资源｜[^\n]*)\n(?:§状态｜[^\n]*\n)?', lambda m: m.group(1) + '\n§状态｜金鸢王冠酥皮浓汤·这一仗打完·力量 +2、体魄潜力 +3%·白金宫同款｜湿冷·到衣裳烤干为止·SP 的回复减半·暗流\n', txt, count=1)
if '§膳｜' not in txt:
    p = txt.index('\n§面板｜身份')
    body_end = txt.rindex('\n\n', 0, p)
    txt = txt[:body_end] + '\n\n§膳｜白金宫同款·金鸢王冠酥皮浓汤｜宫廷的｜特性 【醇厚】体魄、【暖身】抗寒｜饭技能 饱足｜管到 这一仗打完' + txt[body_end:]
txt = txt.replace('｜立绘:艾莉娅\n', '｜立绘:纷争纪·茨维娅\n', 1) if '--xera' in sys.argv else txt
open(out, 'w', encoding='utf-8', newline='\n').write(txt)
import collections
c = collections.Counter(re.findall(r'(?m)^§(MOD｜[^｜]+|记忆｜世界线|技|起手|判|膳|状态|家业|宠|角色(?=｜))', txt))
print(dict(c), len(txt), '字')
