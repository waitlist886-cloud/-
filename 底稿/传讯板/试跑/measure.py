#!/usr/bin/env python3
# 量千风原试跑的结果：一臂几轮，逐轮看热门换没换、同一帖的楼号接没接上、地方散不散、几帖在说主角一行人、旅伴露面几楼。
#   python -I -X utf8 底稿/传讯板/试跑/measure.py <臂> [<臂>…] [--hist 臂:到第几轮] [--show]
#   “说主角的帖”是照字找的（队伍里的名字、队名、阔剑、新人这些），只当提醒，要人读一遍才作数；--show 把这几帖的标题印出来。
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
RUNS = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '千风原试跑')
PARTY = ['林恩', '哀丽底斯', '艾莉娅', '米娅', '莉安娜', '路西艾拉', '灰巷七号']
HINT = PARTY + ['阔剑', '新人', '见习团', '双子', '双胞胎', '五人', '五个人', '三号排水渠', '三号渠', '瓶腹蛙', '蒂法', '爱丽丝']
FL = re.compile(r'^(?:(?:第|#)?(\d{1,6}) ?[楼Ff层Ll] {0,2})?(.*?)[：:](.*)$', re.S)


def parse(text):
    posts, head = [], None
    for line in text.replace('\r\n', '\n').split('\n'):
        if not line.startswith('§MOD｜千风原｜'):
            continue
        c = line.split('｜')
        kind = c[2]
        if kind == '开板':
            head = c[3:]
            continue
        if kind not in ('热', '帖'):
            continue
        k = next((i for i, x in enumerate(c) if re.match(r'赞 ?\d', x)), None)
        tail = c[k + 1:] if k is not None else []
        floors = []
        for f in tail:
            m = FL.match(f)
            if m:
                floors.append((int(m.group(1)) if m.group(1) else None, m.group(2).strip(), m.group(3).strip()))
        if kind == '热':
            p = dict(kind='热', no=c[3], place=c[4], who=c[5], title=c[6], heat=c[7], floors=floors, raw=line)
        else:
            p = dict(kind='帖', no='', place=c[3], who=c[4], title=c[5], body=c[6] if len(c) > 6 else '',
                     re=next((x for x in c if re.match(r'回 ?\d', x)), ''), floors=floors, raw=line)
        posts.append(p)
    return head, posts


def about_party(p):
    s = p['title'] + p.get('body', '') + p['who'] + ''.join(f[1] + f[2] for f in p['floors'])
    hard = [w for w in PARTY if w in s]
    soft = [w for w in HINT if w in s and w not in PARTY]
    return hard, soft


def companion_floors(p):
    n = 0
    for who in [p['who']] + [f[1] for f in p['floors']]:
        m = re.search(r'[（(]([^）)]+)[）)]', who)
        if m and any(w in m.group(1) for w in PARTY):
            n += 1
    return n


def main():
    show = '--show' in sys.argv
    hist = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--hist'), '')
    args = [a for a in sys.argv[1:] if not a.startswith('--') and a != hist]
    harm, hupto = (hist.split(':') + ['0'])[:2] if hist else ('', '0')
    for arm in args:
        print('==== ' + arm)
        last_floor, hot_run, prev_hot, prev_titles = {}, {}, set(), {}
        for n in range(1, 20):
            src = harm if (harm and n <= int(hupto)) else arm
            f = os.path.join(RUNS, src, '轮%d_千风原.txt' % n)
            if not os.path.exists(f):
                break
            head, posts = parse(io.open(f, encoding='utf-8').read())
            hot = [p for p in posts if p['kind'] == '热']
            oth = [p for p in posts if p['kind'] == '帖']
            ids = [p['no'] for p in hot]
            new_hot = [i for i in ids if i not in prev_hot]
            for i in list(hot_run):
                if i not in ids:
                    del hot_run[i]
            for i in ids:
                hot_run[i] = hot_run.get(i, 0) + 1
            places = [re.split(r'[·・]', p['place'])[0] for p in posts]
            numbered = sum(1 for p in posts for fl in p['floors'] if fl[0] is not None)
            total = sum(len(p['floors']) for p in posts)
            cont = []
            for p in posts:
                key = p['no'] or ('T:' + p['title'])
                nums = [fl[0] for fl in p['floors'] if fl[0] is not None]
                # 上一轮“别的帖”涨进热门的：照标题认
                old = last_floor.get(key)
                if old is None and p['no'] and ('T:' + p['title']) in last_floor:
                    old = last_floor['T:' + p['title']]
                if old is not None and nums:
                    cont.append('%s %s→%s%s' % (p['no'] or '“%s”' % p['title'][:8], old, nums[0], '' if nums[0] > old else ' ✗没接上'))
                elif old is not None and not nums and p['floors']:
                    cont.append('%s 上一轮到 %s，这一轮没写楼号 ✗' % (p['no'] or p['title'][:8], old))
                if nums:
                    last_floor[key] = nums[-1]
                    last_floor['T:' + p['title']] = nums[-1]
            flagged = [(p, about_party(p)) for p in posts]
            hard = [p for p, (h, s) in flagged if h]
            soft = [p for p, (h, s) in flagged if s and not h]
            comp = sum(companion_floors(p) for p in posts)
            kept_other = [p for p in oth if ('T:' + p['title']) in prev_titles]
            print('第 %d 轮%s｜%s' % (n, '（历史取自 ' + src + '）' if src != arm else '', '｜'.join(head or ['没写开板'])))
            print('   热门 %d 帖 %s｜新上来的 %d｜各自连着待了 %s 轮' % (len(hot), ' '.join(ids), len(new_hot), ' '.join(str(hot_run[i]) for i in ids)))
            print('   别的帖 %d 帖，其中上一轮就有的 %d｜楼 %d 层，带楼号的 %d｜热帖各 %s 楼，别的帖各 %s 楼' % (
                len(oth), len(kept_other), total, numbered, '/'.join(str(len(p['floors'])) for p in hot), '/'.join(str(len(p['floors'])) for p in oth)))
            print('   楼号：' + ('；'.join('%s %s' % (p['no'] or '帖', '%s–%s' % (p['floors'][0][0], p['floors'][-1][0]) if p['floors'] else '无楼') for p in posts)))
            if cont:
                print('   接着数的：' + '；'.join(cont))
            print('   地方 %d 处：%s' % (len(set(places)), '、'.join(sorted(set(places)))))
            print('   点了队伍里名字的帖 %d｜带阔剑、新人、蒂法这类字的帖 %d（要人读）｜旅伴和主角露面 %d 楼' % (len(hard), len(soft), comp))
            if show:
                for p in hard:
                    print('      〔点名〕' + p['kind'] + ' ' + p['place'] + '｜' + p['title'])
                for p in soft:
                    print('      〔沾边〕' + p['kind'] + ' ' + p['place'] + '｜' + p['title'] + ' ← ' + '、'.join(about_party(p)[1]))
            prev_hot = set(ids)
            prev_titles = {('T:' + p['title']): 1 for p in posts}


if __name__ == '__main__':
    main()
