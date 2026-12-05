# -*- coding: utf-8 -*-
"""千风原示范帖收稿：把 Gemini 对话回的五个代码块拆成 示范帖/<纪>.md，核格式和禁字。

用法：python -I -X utf8 底稿/传讯板/示范帖/recv.py <回复.txt> [--apply]
不加 --apply 只报不写。写过的照样覆盖（旧的留成 <纪>.md.bak）。
回复的样子：每一纪一行键（moon、strife、bronze、pre、now，可以带别的字），下面一个代码块。
写完重跑 qf_mod.py 出模组，示范帖接在各纪那一条末尾。
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ['moon', 'strife', 'bronze', 'pre', 'now']
BAN_PUNCT = ['——', '—', '；', ';', '...']
BAN_WORDS = ['时辰', '掌柜', '客栈', '宗门', '长老', '修为', '功法', '一丝', '一抹', '晋升', '登记', '系统', '量子',
             '能量', '坐标', '爹', '娘', '俺', '啥', '咱', '吾', '汝', '朝廷', '学宫', '门客', '镖局', '百官', '丫头',
             '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '手机', '网络', '电脑', '互联网']
ROW = re.compile(r'^§MOD｜千风原｜(开板|热|帖)｜(.*)$')


def split(txt):
    """按键切：键那一行后头的第一个代码块"""
    got = {}
    for m in re.finditer(r'(?m)^[^\n`]*?\b(moon|strife|bronze|pre|now)\b[^\n`]*\n+```[^\n]*\n(.*?)\n```', txt, re.S):
        k, body = m.group(1), m.group(2)
        if k not in got:
            got[k] = body.strip()
    return got


def check(k, body):
    probs = []
    groups = re.split(r'\n\s*\n', body.strip())
    if len(groups) != 2:
        probs.append('该是两组（平常、肃穆），实有 %d 组' % len(groups))
    for gi, g in enumerate(groups):
        rows = [L for L in g.split('\n') if L.strip()]
        kinds = []
        for L in rows:
            m = ROW.match(L.strip())
            if not m:
                probs.append('认不出的行：' + L[:60])
                continue
            kind, rest = m.group(1), m.group(2).split('｜')
            kinds.append(kind)
            if kind == '开板' and len(rest) < 3:
                probs.append('开板少格：' + L[:60])
            if kind == '热':
                if len(rest) < 6 or not rest[0].startswith('#') or not rest[4].startswith('热度'):
                    probs.append('热帖格式不对：' + L[:70])
                for r in rest[5:]:
                    if not re.match(r'^[^：:]{1,24}[：:].+', r):
                        probs.append('楼没写成 ID：一句：' + r[:40])
            if kind == '帖':
                if len(rest) != 5 or not rest[4].startswith('回'):
                    probs.append('帖格式不对（地方｜发帖人｜标题｜正文｜回 n）：' + L[:70])
            # 冒号只在 ID：一句
            for cell in rest:
                if cell.count('：') + cell.count(':') > 1:
                    probs.append('一格里冒号多了：' + cell[:40])
        if kinds[:1] != ['开板']:
            probs.append('第 %d 组头一行不是开板' % (gi + 1))
        if gi == 1 and rows and '肃穆' not in rows[0]:
            probs.append('第二组开板末尾没写｜肃穆')
    for p in BAN_PUNCT:
        if p in body:
            probs.append('禁用标点 ' + p)
    # 省略号只许 ……，单个 … 不许
    if re.search(r'(?<!…)…(?!…)', body):
        probs.append('单个 …')
    for w in BAN_WORDS:
        if w in body:
            probs.append('禁词 ' + w)
    if '旅伴名' not in body:
        probs.append('（提醒）平常那一组没有 ID（旅伴名）的示范')
    return probs


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    txt = io.open(sys.argv[1], encoding='utf-8').read()
    apply = '--apply' in sys.argv
    got = split(txt)
    for k in KEYS:
        if k not in got:
            print('== %s 没找到' % k)
            continue
        probs = check(k, got[k])
        hard = [p for p in probs if not p.startswith('（提醒）')]
        print('== %s %d 行｜问题 %d' % (k, len([L for L in got[k].split('\n') if L.strip()]), len(hard)))
        for p in probs:
            print('   ', p)
        if apply and not hard:
            f = os.path.join(HERE, k + '.md')
            if os.path.exists(f):
                os.replace(f, f + '.bak')
            io.open(f, 'w', encoding='utf-8', newline='\n').write(got[k] + '\n')
            print('    写了', f)
        elif apply:
            print('    有问题，没写（改回复里那几行再收，或者手改）')


if __name__ == '__main__':
    main()
