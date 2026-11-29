# 核心结算的小干跑：只把相关的几段规矩和上一轮的记忆区拼成一份提示，看一个只读这一份的模型写得对不对
# 用法：python -I -X utf8 make_settle_test.py <长样本.txt> <输出.txt>
import re, sys

long_sample, dst = sys.argv[1], sys.argv[2]
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')
D = '底稿/状态栏/大框/主提示词/'
sk = read(D + '05_输出驱动_骨架.md')
fn = [l for l in sk.split('\n') if l.startswith('- 功能命令轮')][0]
head = '\n'.join(sk.split('\n')[:4])
mem = read(D + '04_检定结算与记忆.md')
mem = mem[mem.index('## 输出入口'):]
ent = read('通用条目/功能_核心结算.md')
ent = ent[ent.index('## 奥尔德兰·快捷命令｜核心结算'):]
ent = '## 快捷命令｜核心结算' + ent[len('## 奥尔德兰·快捷命令｜核心结算'):]
ent = ent[:ent.index('> 条目设置')].rstrip()
rear = read(D + '后置词.md')[:230] + '……（后置词往下略）'

L = read(long_sample).split('\n')
keep = []
n_long = 0
for l in L:
    if l.startswith(('§底座', '§环境')):
        keep.append(l)
    elif l.startswith('§记忆｜长期｜'):
        n_long += 1
        if n_long <= 6:
            keep.append(l)
    elif l.startswith('§记忆｜'):
        keep.append(l)
prev = '\n'.join(keep)

out = f'''【这是一份截短了的提示，只留了跟这一轮有关的几段。照它写。】

===== 主提示词（节选）=====
{head}

{fn}

{mem}

===== 这一轮醒着的世界书条目 =====
{ent}

===== 上一轮你的回复（节选：只留了底座、环境和记忆区，别的记录这里略去）=====
{prev}

===== 玩家这一轮的消息 =====
【结算核心记忆】

===== 后置词（节选）=====
{rear}
'''
open(dst, 'w', encoding='utf-8', newline='\n').write(out)
print('ok', dst, len(out), '字；上一轮记忆', sum(1 for l in keep if l.startswith('§记忆')), '行')
