# sync_card.py 的后一步：同步进卡的星里改了名的，旧名在卡的源稿里还剩哪些。
#   python -X utf8 底稿/门面/第二轮/建档/命星池重写/sync_names.py            列出来
#   python -X utf8 底稿/门面/第二轮/建档/命星池重写/sync_names.py --write    把【旧名】、「旧名」和四个字以上的裸旧名换成新名
# 两三个字的旧名只换带括号的（裸的多半是寻常话），裸的列出来人看。
import os, re, sys, glob, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_card as S

ROOT = os.getcwd()
EXTRA_DIRS = ['底卡新条目', '通用条目', '底卡洗稿', '纷争纪/补卷', '山铜纪/补卷', '迷宫纪前传/补卷', '月银纪补卷', 'out/进卡_v12/tools']


def main():
    write = '--write' in sys.argv
    ren = {}
    for i, how, r in S.targets():
        if r:
            ren[S.OLD[i]['name']] = S.NEW[i]['name']
    files = S.sources()
    for d in EXTRA_DIRS:
        for f in glob.glob(os.path.join(ROOT, d, '**', '*.*'), recursive=True):
            if f.endswith(('.md', '.py')):
                r = S.norm(os.path.relpath(f, ROOT))
                if r not in files:
                    files.append(r)
    left = collections.Counter()
    bare = []
    n = 0
    for f in files:
        p = os.path.join(ROOT, f)
        t = open(p, encoding='utf-8').read()
        o = t
        for a, b in ren.items():
            for q in ('【%s】', '「%s」', '《%s》'):
                if q % a in t:
                    n += t.count(q % a)
                    t = t.replace(q % a, q % b)
            if len(a) >= 4 and a in t:
                n += t.count(a)
                t = t.replace(a, b)
            elif a in t:
                for m in re.finditer(re.escape(a), t):
                    bare.append((f, a, t[max(0, m.start() - 15):m.end() + 15].replace('\n', ' ')))
        if t != o and write:
            open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print('改名', len(ren), '换了', n, '处', '' if write else '（没写，加 --write）')
    print('两三个字、裸着出现的', len(bare))
    for b in bare[:60]:
        print('  ', b)


if __name__ == '__main__':
    main()
