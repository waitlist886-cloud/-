#!/usr/bin/env python3
# 两卷统一换掉中式口语（照 旧字换词表_10-20.md 和写作口径）。可重跑。 ci.py [--write]
import glob, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = ['白胖娃娃', '本大爷']
REP = [('先跟咱娘请个假', '先跟我妈妈请个假'), ('咱俩', '我们俩'), ('咱们', '我们'), ('他媳妇', '他妻子'), ('媳妇', '妻子'), ('我爹', '我爸爸'), ('爹妈', '爸妈'),
       ('旅店老板娘', '旅店女店主'), ('旅店的老板娘', '旅店的女店主'), ('酒馆老板娘', '酒馆女店主'), ('老板娘', '女店主'), ('老街坊', '老邻居'), ('街坊', '邻居'),
       ('小师父', '小师傅'), ('徒弟', '学徒'), ('晌午', '正午'), ('铺子里', '店里'), ('分铺子', '分店面'), ('铺子', '店'), ('羊皮袄', '羊皮外套'), ('磕头', '跪下'), ('绸缎富商', '丝绸富商'), ('庄户人', '农家人'),
       ('替娃', '替孩子'), ('驮娃', '驮着孩子'), ('工友的娃', '工友的孩子'), ('采药娃', '采药的孩子'), ('看娃圣兽', '看孩子的圣兽'), ('小娃娃', '小宝宝'), ('娃娃', '小孩'),
       ('老学究坐堂批卷', '老教授坐在那儿批卷子'), ('当回说书人', '当回讲故事的人'), ('当评书讲给', '一段一段讲给'), ('纳撒尼尔大叔', '纳撒尼尔'), ('通体青灰', '通体青白'), ('大青马', '大白马'),
       ('粗汉子', '壮汉'), ('三四个汉子', '三四个壮汉'), ('老先生当年卡在', '那位老师当年卡在')]
for p in sorted(glob.glob(os.path.join(HERE, '成稿', '*.md'))):
    s0 = s = open(p, encoding='utf-8').read()
    for i, k in enumerate(KEEP): s = s.replace(k, '\x00%d\x00' % i)
    for a, b in REP:
        for m in re.finditer(re.escape(a), s):
            if a in ('铺子', '徒弟', '磕头', '娃娃', '汉子'): print(os.path.basename(p)[:-3], '｜', s[max(0, m.start() - 12):m.start()] + '【' + a + '→' + b + '】' + s[m.end():m.end() + 10].replace('\n', ' '))
        s = s.replace(a, b)
    for i, k in enumerate(KEEP): s = s.replace('\x00%d\x00' % i, k)
    if s != s0 and '--write' in sys.argv: open(p, 'w', encoding='utf-8', newline='\n').write(s)
