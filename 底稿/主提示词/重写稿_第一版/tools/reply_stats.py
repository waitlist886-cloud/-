# 一条回复各段占多少字；正文里对白占多少、带感叹号省略号的有几句
# 用法：python -I -X utf8 reply_stats.py 回复.txt [回复2.txt …]
import re, sys, collections

GROUP = [('推演底座', ('§底座', '§环境', '§骰', '§推演', '§评定', '§功能')), ('分支', ('§分支',)), ('战斗栏', ('§战斗', '§敌情', '§战况', '§史诗')),
         ('面板和装备', ('§面板', '§状态', '§装备')), ('能力和伟业', ('§能力', '§伟业')), ('背包', ('§物品', '§背包')), ('家业', ('§家业',)),
         ('角色', ('§角色', '§宠')), ('见闻', ('§见闻',)), ('MOD', ('§MOD',)), ('记忆', ('§记忆',)), ('预载', ('§预载',))]


def stats(path):
    L = open(path, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    size = collections.Counter()
    in_body = False
    say, narr, say_n, bang, ell, unnamed = 0, 0, 0, 0, 0, 0
    paras = []
    for l in L:
        if l.startswith('§正文'):
            in_body = True
            size['正文'] += len(l)
            continue
        hit = None
        for g, heads in GROUP:
            if l.startswith(heads):
                hit = g
                break
        if hit:
            in_body = False if hit != '正文' else in_body
            size[hit] += len(l) + 1
            continue
        if in_body or l.startswith(('§话', '§技', '§起手', '§判')):
            size['正文'] += len(l) + 1
            if l.startswith('§话｜'):
                f = l.split('｜', 3)
                t = f[3] if len(f) > 3 else ''
                say += len(t)
                say_n += 1
                bang += ('！' in t) + 0
                ell += ('……' in t) + 0
            elif l.strip() and not l.startswith('§'):
                narr += len(l)
                paras.append(len(l))
        elif l.strip():
            size['别的'] += len(l) + 1
    total = sum(size.values())
    print(f'== {path}\n   全条 {total} 字')
    for g in ['推演底座', '正文', '分支', '战斗栏', '面板和装备', '能力和伟业', '背包', '家业', '角色', '见闻', 'MOD', '记忆', '预载', '别的']:
        if size[g]:
            print(f'   {g:6s} {size[g]:6d} 字  {size[g] * 100 // total:3d}%')
    body = say + narr
    if body:
        short = sum(1 for p in paras if p < 40)
        print(f'   正文里：对白 {say} 字（{say * 100 // body}%），叙述 {narr} 字；§话 {say_n} 行，带感叹号 {bang} 行，带省略号 {ell} 行；叙述 {len(paras)} 段，四十字以下的短段 {short} 段，'
              f'段长中位 {sorted(paras)[len(paras) // 2] if paras else 0} 字')
    return size


for p in sys.argv[1:]:
    stats(p)
