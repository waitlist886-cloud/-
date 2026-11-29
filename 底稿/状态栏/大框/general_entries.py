# 11-10 基本算式（用户回“甲，其余也都按倾向来”）：
# 1. 通用条目/*.md 里「## 奥尔德兰·X｜Y」起的节，四纪和 1001 年都用，不挡纪元，接在世界书末尾（apply_general）。
# 2. 底卡新条目/*.md（1001 年的路程、产业）进四纪大框：触发改成同时满足 1001 年以后的底座和原来的字眼，别纪的局里不醒（apply_1001_new）。
#    日里一条消息一条消息分开算，回复里写着底座，所以这两样要在同一条回复里同时出现，玩家刚问的这一轮慢一轮。
#    11-18 起 底卡新条目_四纪大框/*.md（山铜纪剧情铺开那一轮 1001 年那一头）也照这个收，只进四纪大框，1001 年切片不收。
# 读法借 new_base.py（节末一行「> 条目设置」，或者紧跟标题底下那一行）。
import re

import new_base as NB

GEN_HEAD = re.compile(r'^## 奥尔德兰·(.+)$')
GEN_DIR = NB.os.path.join(NB.ROOT, '通用条目')
# 11-29：这一批条目要“1001 年”和话题在同一条消息里才醒。玩家头一句没有底座，原来头一轮一定醒不了；
# 添两种头一句：自由输入开头写着 迷宫纪此刻／迷宫纪1001／迷宫纪开局（快速开局、直接开局）的，和 1001 年的老凭证（命途已确认、没写纪元）。
# 这两种都只认消息开头六十个字，前三百字里有“纪元：”（四纪的凭证和开局钮头一行）或“§”（回复的记录行）的不认：
# 别纪凭证的命星说明里常有一句“迷宫纪1001年叫另一个名字”，裸着写“迷宫纪1001”会把前传、山铜纪的头一轮当成 1001 年（11-29b 对账查出来的）。
ERA_1001 = ('/(?:<br>|hud-meta">|纪元：)迷宫纪(?:100[1-9]|10[1-9]\\d|1[1-9]\\d\\d)年'
            '|^(?![\\s\\S]{0,300}(?:纪元：|§))[\\s\\S]{0,60}(?:命途已确认|迷宫纪(?:此刻|1001|(?:快速|直接)?开局))/')


def _with_head(head, fn, *a):
    old = NB.HEAD
    NB.HEAD = head
    try:
        return fn(*a)
    finally:
        NB.HEAD = old


def apply_general(card, n_base=1397):
    lb = card['prompt']['lorebook']
    new = _with_head(GEN_HEAD, NB.entries, lb[:n_base], GEN_DIR)
    lb.extend(new)
    return len(new)


def _one_regex(words):
    parts = []
    for w in words:
        if len(w) > 2 and w.startswith('/') and w.endswith('/'):
            parts.append(w[1:-1])
        else:
            parts.append(re.escape(w))
    rx = '/(?:%s)/' % '|'.join(parts)
    re.compile(rx[1:-1])
    return rx


FOUR_DIR = NB.os.path.join(NB.ROOT, '底卡新条目_四纪大框')


def apply_1001_new(card, n_base=1397):
    lb = card['prompt']['lorebook']
    new = NB.entries(lb[:n_base])
    # 11-18 山铜纪剧情铺开：底卡新条目_四纪大框/ 只进四纪大框（make_1001_slice.py 只收 底卡新条目/），
    # 优先级接在上一批后头，挡别纪的写法同上
    if NB.os.path.isdir(FOUR_DIR):
        new += NB.entries(lb[:n_base] + new, FOUR_DIR)
    for e in new:
        e['triggerWords'] = [ERA_1001, _one_regex(e['triggerWords'])]
        e['triggerWordsType'] = 'AND'
        e['triggerRange'] = ['user', 'assistant']
        e['scanDepth'] = max(2, e['scanDepth'])
    lb.extend(new)
    return len(new)
