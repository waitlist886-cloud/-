#!/usr/bin/env python3
# 四纪「示范」条换成定稿（11-29）。Gemini 重写的那一版没用（交稿/示范_*.md 留着对照）：篇幅涨了五到七成，添了原稿没有的设定，
# 月银纪还多出一节裁定锁。定稿是主会话在原稿上手改的：旁白交代生名词，电报句和报数的台词换成平常话，段末不收冷句，去掉北方口语。
#   python -I -X utf8 底稿/洗稿_注入层/示范_定稿/splice_demo.py [--apply]
# 月银纪、山铜纪、纷争纪三条整块换三段场面（小题行到末一段），标题、【调用】、裁定锁、条目设置不动。前传那一条原稿本来就有活人对话，只换下面列的句子。
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
NL = '\n'
BLOCK = [
    ('月银纪', 'moon/batch1/g1_core.md', '前六千年的一段。', '就只是一只包铜的木箱。'),
    ('山铜纪', '山铜纪/补卷/第一项_常驻与纪元钟.md', '段城的行会，长夜的年月的一段。', '“要下雨了，衣裳收一收。”'),
    ('纷争纪', '纷争纪/补卷/第一项_常驻与纪元钟.md', '墙上，炮的年月的一段。', '头顶的铃一只一只地响，在点它那一列。'),
]
QIAN = '迷宫纪前传/补卷/第一项_常驻与纪元钟.md'
REPS = [
    ('公会头一回开印以后，在这里放人下去、拉人上来的一直是他，不收钱，谁下去他都先问一遍名字。', '公会第一次开印收人以后，在这里放人下去、拉人上来的一直是他，不收钱，谁下去他都先问一遍名字。'),
    ('今天头一个下去的是个提夫林姑娘', '今天第一个下去的是个提夫林姑娘'),
    ('“叫什么？”', '“叫什么名字？”'),
    ('“灯芯？你自己挑的？挑得好，底下黑。”', '“灯芯？你自己挑的吧？挑得好啊，底下黑着呢。”'),
    ('“头一回下？别往远处看，看你脚底下那一块，踩实了再挪。”', '“第一次下吧？别往远处看，看你脚底下那一块，踩实了再挪。”'),
    ('跟她一队的埃里克在后头紧着背带', '跟她一队的埃里克在后面紧着背带'),
    ('外头排的人已经从台阶排到了街口', '外面排的人已经从台阶排到了街口'),
    ('这是她手底下最快的活，也是最慢的。', '点墨点她下笔很快，画圈的时候总要停一停。'),
    ('夜里就下去了。红边不过夜。”', '夜里就下去了。红边的单子不过夜。”'),
    ('“第二层。跑得比我快，我在后头追了他半层。”', '“第二层。跑得比我还快，我在后面追了他半层呢。”'),
    ('“我带？上回我带的那个，现在在结算台后头坐着呢。”', '“又是我带？上回我带的那个，现在还在结算台后面坐着呢。”'),
    ('“坐着也是回来了。”她把最后一枚钉子按进去', '“那不也是回来了嘛。”她把最后一枚钉子按进去'),
    ('“羊上不了站台。”茵格丽德把木牌塞回他手里，“你先上车，走不动的先走，这是会长定的。”', '“羊可上不了站台。”茵格丽德把木牌塞回他手里，“你先上车吧，走不动的先走，这是会长定的。”'),
    ('“那就是我走不动了，你扶我上去。”', '“那就当是我走不动了，你扶我上去吧。”'),
    ('“今晚几趟？”西坡那个兵问。', '“今晚还有几趟？”西坡那个兵问。'),
    ('“七趟。你们的电报怎么说？”', '“七趟。你们那边的电报怎么说？”'),
    ('“那就是天亮以后到。”', '“那就还来得及……但愿吧。”'),
]


def main(apply):
    for era, src, a, b in BLOCK:
        p = os.path.join(ROOT, src)
        raw = open(p, encoding='utf-8', newline='').read()
        crlf = '\r\n' in raw
        t = raw.replace('\r\n', NL)
        i = t.index('·示范')                      # 示范条的标题
        s = t.index(a, i)
        e = t.index(b, s) + len(b)
        new = open(os.path.join(HERE, era + '.md'), encoding='utf-8').read().replace('\r\n', NL).strip()
        assert new.startswith(a), era
        old = t[s:e]
        print('%s　原 %d 字 → 定稿 %d 字（对白 %d 句 → %d 句）' % (era, len(old), len(new), old.count('“'), new.count('“')))
        if apply:
            t = t[:s] + new + t[e:]
            open(p, 'w', encoding='utf-8', newline='').write(t.replace(NL, '\r\n') if crlf else t)
    p = os.path.join(ROOT, QIAN)
    raw = open(p, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    t = raw.replace('\r\n', NL)
    i = t.index('## 迷宫纪·示范')
    j = t.index('### 裁定锁', i)
    seg = t[i:j]
    for x, y in REPS:
        assert seg.count(x) == 1, (x, seg.count(x))
        seg = seg.replace(x, y)
    print('前传　换 %d 句' % len(REPS))
    if apply:
        t = t[:i] + seg + t[j:]
        open(p, 'w', encoding='utf-8', newline='').write(t.replace(NL, '\r\n') if crlf else t)
    print('已写' if apply else '没写，加 --apply')


if __name__ == '__main__':
    main('--apply' in sys.argv)
