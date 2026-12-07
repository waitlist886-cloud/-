#!/usr/bin/env python3
# 模组「时刻」的样本：拿现成的样本在 §记忆 前头添几行记录，把四种牌都凑出来。
#   python -I -X utf8 底稿/时刻/make_sample.py
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
BIG = ('底稿', '状态栏', '大框')

S = [
    ('兆', BIG + ('样本_对话_坡口.txt',), ['§MOD｜时刻｜兆｜十兆｜井口那一截光，今晚比昨晚高了一指']),
    ('临', BIG + ('样本_山铜纪_长阶.txt',), ['§MOD｜时刻｜临｜黎明篡位｜山铜纪668年花信月上旬九日｜她走上了长阶，旧冠断在剑下｜主角 在场',
                                       '§MOD｜时刻｜世界线｜大势 赛弗里德提早一夜动手，阶下倒下的人少了一半｜改写 无']),
    ('过', BIG + ('样本_月银纪_焚原.txt',), ['§MOD｜时刻｜过｜焚原｜补位｜斩龙的换成了从北海赶来的席恩，龙死在同一道断崖下',
                                       '§MOD｜时刻｜过｜第一堆火｜如常｜灰桥的火熬过了最长的一夜']),
    ('改写', BIG + ('样本_纷争纪_墙前.txt',), ['§MOD｜时刻｜过｜雨城的星｜改写｜篮子叫你抱出了南门，那个孩子不在这座城里长大',
                                         '§MOD｜时刻｜世界线｜大势 灰雨城南门的火换了人守｜改写 雨城的星，她往后长在你带她去的地方']),
    ('前传', ('底稿', '结算', '样本_结算_战斗_前传.txt'), ['§MOD｜时刻｜临｜三币圣约｜迷宫纪245年霜降月下旬三日｜断门底下签了字，三种钱从明年起认同一个价｜主角 不在场',
                                                   '§MOD｜时刻｜兆｜第七次大迷宫潮｜东坡的号台今晚没有人吹号，风里却有号声']),
    ('同装', ('底稿', '演出', '样本_演出_战斗.txt'), ['§MOD｜时刻｜兆｜十兆｜钟声第三下落定的时候，积水里的倒影比人慢了半拍']),
    ('写歪', BIG + ('样本_对话_坡口.txt',), ['§MOD｜历史时刻｜降临｜归还门｜1019年｜门开了', '§MOD｜时刻｜过｜十兆｜如常', '§MOD｜时刻｜世界线｜如常', '§MOD｜时刻｜预兆｜归还门']),
]


def main():
    for name, src, lines in S:
        p = os.path.join(ROOT, *src)
        if not os.path.exists(p):
            print('没有', src[-1])
            continue
        s = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
        m = re.search(r'^§记忆', s, re.M)
        assert m, src
        s = s[:m.start()] + '\n'.join(lines) + '\n' + s[m.start():]
        io.open(os.path.join(HERE, '样本_时刻_%s.txt' % name), 'w', encoding='utf-8', newline='\n').write(s)
        print('样本_时刻_%s.txt' % name, len(s))


if __name__ == '__main__':
    main()
