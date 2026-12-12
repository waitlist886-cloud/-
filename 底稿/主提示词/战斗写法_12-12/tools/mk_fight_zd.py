# 一次性：打起来怎么写（12-12e）的改后提示。
#   底子是 千风原试跑/整条_水渠/轮5_全文.txt（12-12d 的主提示词，Opus 写过一遍，当改前），
#   只把主提示词和后置词换成现在工作区里的源稿，再添上按位阶醒的那一条（主角启源，带低位阶那一条），别的一字不动。
#   python -I -X utf8 mk_fight_zd.py <仓库根> <输出目录>
import io, os, re, subprocess, sys

ROOT, OUT = sys.argv[1], sys.argv[2]
SRC = '底稿/状态栏/大框/主提示词'
BASE = ROOT + '/tools/dryrun/runs/千风原试跑/整条_水渠'


def rd(p):
    return io.open(p, encoding='utf8').read().replace('\r\n', '\n').lstrip('﻿')


def head(rel):
    return subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:' + rel], capture_output=True, check=True).stdout.decode('utf8').replace('\r\n', '\n').lstrip('﻿')


names = sorted(n for n in os.listdir(ROOT + '/' + SRC) if re.match(r'^\d\d_.+\.md$', n))
old_sp = ''.join(head(SRC + '/' + n) for n in names).rstrip('\n')
new_sp = ''.join(rd(ROOT + '/' + SRC + '/' + n) for n in names).rstrip('\n')
old_rear = head(SRC + '/后置词.md').rstrip('\n')
new_rear = rd(ROOT + '/' + SRC + '/后置词.md').rstrip('\n')
assert old_sp != new_sp and old_rear != new_rear

full = rd(BASE + '/轮5_全文.txt')
assert full.count(old_sp) == 1, ('主提示词对不上改前的那一份', full.count(old_sp))
assert full.count(old_rear) == 1, ('后置词对不上', full.count(old_rear))
full = full.replace(old_sp, new_sp).replace(old_rear, new_rear)

ents = {}
for s in re.split(r'(?m)^(?=# 战斗的写法·)', rd(ROOT + '/' + SRC + '/战斗条目.md')):
    m = re.match(r'# 战斗的写法·(\S+)\n', s)
    if m:
        ents[m.group(1)] = s.strip('\n')
low = ents['启源与共鸣']
assert '§面板｜位阶｜LVL 7 启源' in full, '上一轮的面板不是启源'
anchor = '# 调子·热血\n'
assert full.count(anchor) == 1
full = full.replace(anchor, low + '\n\n' + anchor)

os.makedirs(OUT, exist_ok=True)
p = OUT + '/轮5_全文.txt'
io.open(p, 'w', encoding='utf8', newline='\n').write(full)
io.open(OUT + '/轮5_玩家.txt', 'w', encoding='utf8', newline='\n').write(rd(BASE + '/轮5_玩家.txt'))
print('主提示词', len(old_sp), '→', len(new_sp), '字；后置词', len(old_rear), '→', len(new_rear), '字；添的条目', len(low), '字；全文', len(full), '字，',
      os.path.getsize(p), '字节，', full.count('\n') + 1, '行')
