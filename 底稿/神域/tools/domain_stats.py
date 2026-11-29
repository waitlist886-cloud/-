#!/usr/bin/env python3
# 七十二域：量一量平在哪、重在哪（11-29，给 七十二域_方向稿.md 第二节用）。
#   python -I -X utf8 底稿/神域/tools/domain_stats.py            印各项的数
#   python -I -X utf8 底稿/神域/tools/domain_stats.py --refs      每个三迹名在卡里、书里被引了几回（改名要动多少处）
# 只读，不写任何文件。
import collections
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TABLE = os.path.join(ROOT, '底稿', '神域', '七十二域全表_第一版.md')
CARD = os.path.join(ROOT, '通用条目', '神域_七十二域.md')
GODS = sorted(glob.glob(os.path.join(ROOT, '纷争纪', '补卷', '补卷_6[0-7]_神谱_*.md'))) + \
    sorted(glob.glob(os.path.join(ROOT, '月银纪补卷', '神谱_0[1-8]_*.md'))) + \
    [os.path.join(ROOT, '底卡新条目', '神域_今天的八位.md')]
BOOKS = glob.glob(os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿', '*.md'))


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')


def parse_table():
    """[(柱, 域, 正位句, 逆位句, [(迹名, 说明)…])]"""
    out, pillar, cur = [], '', None
    for ln in read(TABLE).split('\n'):
        m = re.match(r'## (\S+?)(?:十二?域|十域)（', ln)
        if m:
            pillar = m.group(1)
            continue
        m = re.match(r'\*\*(\S+?之域)\*\*', ln)
        if m:
            cur = [pillar, m.group(1), '', '', []]
            out.append(cur)
            continue
        if cur is None:
            continue
        if ln.startswith('- 正位｜'):
            cur[2] = ln.split('。', 1)[1].strip()
        elif ln.startswith('- 逆位｜'):
            cur[3] = ln.split('。', 1)[1].strip()
        elif ln.startswith('- 三迹｜'):
            for part in ln[len('- 三迹｜'):].strip().rstrip('。').split('。'):
                nm, _, desc = part.strip().partition('，')
                cur[4].append((nm, desc))
    return out


def main():
    doms = parse_table()
    print('域', len(doms), '个；三迹', sum(len(d[4]) for d in doms), '样')
    # 一、正位那一句的句架
    de = [d for d in doms if re.search(r'[一-鿿]得[一-鿿]', d[2])]
    print('\n一、正位那一句里是「某得某」句架的：%d / %d' % (len(de), len(doms)))
    per = collections.Counter(d[0] for d in de)
    tot = collections.Counter(d[0] for d in doms)
    print('  各柱：' + '，'.join('%s %d/%d' % (k, per[k], tot[k]) for k in tot))
    ln = [len(re.findall(r'[一-鿿]', d[2])) for d in doms]
    print('  正位句的字数：最短 %d，最长 %d，中位 %d' % (min(ln), max(ln), sorted(ln)[len(ln) // 2]))
    # 二、逆位那一句的几种手法（照字面粗分，一句可以中几样）
    kinds = [('否定（不、没有、无）', r'不|没有|无'), ('停不下来（一直、永远、还、直到）', r'一直|永远|还在|直到|不停|不再'),
             ('调包（别的、不是原来、反的、先动）', r'别的|不是原来|反的|先动|第二味'), ('差一点（差、慢、迟）', r'差|慢|迟迟'),
             ('推给别人、反过来（成了、推给、只剩）', r'成了|推给|只剩|连手')]
    print('\n二、逆位那一句照字面粗分：')
    for name, pat in kinds:
        print('  %s：%d' % (name, sum(1 for d in doms if re.search(pat, d[3]))))
    # 三、三迹的名字
    names = [(d[1], nm) for d in doms for nm, _ in d[4]]
    c = collections.Counter(nm for _, nm in names)
    print('\n三、三迹的名字：两个字的 %d / %d' % (sum(1 for _, nm in names if len(nm) == 2), len(names)))
    print('  重名：' + ('、'.join('%s（%s）' % (k, '、'.join(dn for dn, nm in names if nm == k)) for k, v in c.items() if v > 1) or '无'))
    same = [(dn, nm) for dn, nm in names if nm == dn[:-2]]
    print('  跟自己那一域同名：' + '、'.join(nm for _, nm in same))
    pill = {'离弦', '负山', '翻页', '返青', '立边', '静光', '不退'}
    print('  跟柱同名：' + '、'.join('%s（%s）' % (nm, dn) for dn, nm in names if nm in pill))
    # 四、撞车的簇：照说明里的字粗筛，给人看的
    clusters = [('认路、找人、到得了', r'路|方向|往哪|走得到|走到同一|找回|往回找|指得出|靠得上'),
                ('认真假、现原形', r'现出原形|认得谁|认得出|报不出|真金|是不是真心|救人还是害人'),
                ('开锁、松绑', r'锁|镣铐|绳结|缠死'),
                ('先知道（兆、天气、下一手）', r'几日|哪一旬|是吉是凶|往哪边变|下一手|以前半日|以前，知道'),
                ('递一句话', r'一句话|同一句话|递一句|把话带回|名字和死法'),
                ('合伤、接断处', r'合上|接正|长出来|长得住|止住|不烂'),
                ('挡、守、护', r'挡|守住|不进来|不过线|不近身|进不来|推不动'),
                ('借眼睛', r'借.{0,8}眼睛'), ('火与灯', r'火|灯'), ('名字', r'名字|真名')]
    print('\n四、三迹的说明照字面粗筛（一样可以中几簇）：')
    for name, pat in clusters:
        hit = [(d[0], d[1], nm) for d in doms for nm, desc in d[4] if re.search(pat, nm + desc)]
        ps = sorted({h[0] for h in hit})
        print('  %s：%d 样，分在 %d 柱 %d 域｜%s' % (name, len(hit), len(ps), len({h[1] for h in hit}),
                                              '、'.join('%s·%s' % (h[1][:-2], h[2]) for h in hit)))
    # 五、神域专长在二百多位身上的分布
    feats = collections.Counter()
    n = 0
    for p in GODS:
        for m in re.finditer(r'^- 神域专长：([^。\n]+)。', read(p), re.M):
            n += 1
            for f in re.split(r'[，、]', m.group(1)):
                feats[f.strip()] += 1
    print('\n五、神域专长：%d 位的专长行，用到 %d 枚' % (n, len(feats)))
    print('  ' + '，'.join('%s %d' % kv for kv in feats.most_common()))
    # 六、域条目的栏目是不是一个模子
    card = read(CARD)
    ents = re.split(r'^## ', card, flags=re.M)[1:]
    shape = collections.Counter(tuple(re.findall(r'^- ([^：\n]{1,6})：', e, re.M)) for e in ents)
    print('\n六、进卡的域条目 %d 条，栏目的排法 %d 种：' % (len(ents), len(shape)))
    for k, v in shape.most_common(3):
        print('  %d 条｜%s' % (v, '、'.join(k)))
    sz = [len(re.findall(r'[一-鿿]', e)) for e in ents]
    print('  一条的汉字数：最短 %d，最长 %d，合计 %d' % (min(sz), max(sz), sum(sz)))
    if '--refs' in sys.argv:
        print('\n七、三迹名被引的次数（域条目｜两纪神谱和今天八位｜图书馆书稿）：')
        gods = '\n'.join(read(p) for p in GODS)
        books = '\n'.join(read(p) for p in BOOKS)
        for dn, nm in names:
            print('  %s·%s：%d｜%d｜%d' % (dn[:-2], nm, card.count(nm), gods.count(nm), books.count(nm)))


if __name__ == '__main__':
    main()
