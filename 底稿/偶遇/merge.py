#!/usr/bin/env python3
"""三组交稿并成一份进卡的底卡新条目：底卡新条目/传奇的偶遇_1001.md。
女性那几位的栏名“他的话”改成“她的话”（照正文里她、他哪个用得多判，印出来人核），收窄两条太宽的触发。可重跑。
用法：python -I -X utf8 底稿/偶遇/merge.py"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, '底卡新条目', '传奇的偶遇_1001.md')
GROUPS = ['甲组', '乙组', '丙组']

# 太宽的触发换掉（杂货铺、早市、菜市逛街时到处出现）
TRIG_FIX = {
    '芙莉莲': '/旧书摊|魔导具摊|旧货摊|(?:没用|古怪)的(?:小)?魔法书/',
}
# 派派照交稿的 /早市|菜市|背着三口锅|锅莓家的/：她到处跑，赶早市就是碰上她的那件事，早市、菜市平常的回复里不常出现

HEAD = '''# 底卡新条目｜传奇的偶遇：四十六位传奇不当差的时候，在各人的地盘上撞见（12-05）

> 这一节是说明，不进卡。12-05 夜用户：“顺便也给其他传奇也在各自的活动范围内添加一些彩蛋相遇条件吧，比如我之前提过的遇到港口钓鱼的亚历山大，陪孙女买菜的莱因哈特，便装排队买可丽饼的莉西娅之类的”。
> 底卡里早有一条「传奇的日常｜他们下班之后是什么样」（二十七位的场面），可它只认“传奇的日常”“传奇下班”这几个字，玩的时候几乎醒不了。这里拆成一位一条，挂在各人的地盘上（地名加在做的事），玩家走到那里就有机会碰上。原有二十七位的场面照留，添了时候、地方、怎么碰上；新写十九位（卢米安、苍风、艾瑟莉娅、埃兰迪尔、夜魇、麦格尼、赫尔曼、琥珀、烈刃、派派、奥尔文、米蕾卡、格拉德、索菲亚、莫里斯、诺维安、巴罗、加兰、瑟芙、霍尔特、薇赛拉），莉西娅添了便装排队买可丽饼。凯斯珀（大敌线）、巴尔缇娜和阿蕾缇娅（上位存在）不写，照原有那一条。
> Claude 子任务分三组写（派活说明 底稿/偶遇/派活说明.md，交稿 底稿/偶遇/交稿/），主会话并稿（底稿/偶遇/merge.py）。场面里的小地方、小习惯是这一轮起的（★），没写进各人的档案。只进迷宫纪1001年那一局，四纪大框照 general_entries.apply_1001_new 挂1001年以后的底座。
'''


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    blocks = []
    for g in GROUPS:
        s = io.open(os.path.join(HERE, '交稿', g + '.md'), encoding='utf-8').read()
        parts = re.split(r'\n(?=## 迷宫纪·偶遇｜)', s)
        blocks += [p.strip() for p in parts if p.lstrip().startswith('## 迷宫纪·偶遇｜')]
    out = []
    for b in blocks:
        name = re.match(r'## 迷宫纪·偶遇｜([^（·]+)', b).group(1)
        body = re.sub(r'\n- 他的话：[^\n]*', '', b)
        she, he = body.count('她'), body.count('他')
        if she > he:
            b = b.replace('\n- 他的话：', '\n- 她的话：')
        for k, rx in TRIG_FIX.items():
            if name.startswith(k):
                b = re.sub(r'触发 `[^`]*`', lambda m, rx=rx: '触发 `%s`' % rx, b)   # 用函数，替换串里的 \n 不让 re 当成换行
        out.append(b)
        print('%-6s 她%3d 他%3d → %s' % (name, she, he, '她的话' if she > he else '他的话'))
    io.open(OUT, 'w', encoding='utf-8').write(HEAD + '\n' + '\n\n'.join(out) + '\n')
    print('并了 %d 条 → %s' % (len(out), OUT))


if __name__ == '__main__':
    main()
