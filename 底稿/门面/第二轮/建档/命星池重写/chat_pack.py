# 命星重写｜给用户贴进 Gemini 对话的包，和收回来的那一头（11-30）。在仓库根上跑：
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池重写/chat_pack.py pack            写 给Gemini对话/命星_Epic_<n>.md（GPT 写的 Epic 十六份，两份并一包）
#   python -I -X utf8 .../chat_pack.py recv <贴回来的文字.txt> [--apply]           从回复里抽 JSON 数组，按 id 分回各份活，替掉 成稿/ 里 GPT 那一版
# 来由：Gemini 命令行的额度用完（要六天），用户说“后续的门面洗稿你可以整理成txt或者md直接发给我，我gemini的对话额度还没用过，
# 我可以直接发给对话里的gemini”。对话里的 Gemini 读不了仓库，包里材料要全。GPT 那一版存进 成稿/_GPT版/，收回来的核不过的那一颗留 GPT 版。
import json, os, re, sys, shutil

sys.stdout.reconfigure(encoding='utf-8')
HERE = '底稿/门面/第二轮/建档/命星池重写/'
NL = chr(10)
sys.path.insert(0, HERE)
import wash

JOBS = ['E%02d' % i for i in range(12, 28)]
PER = 2
OUT = HERE + '给Gemini对话/'

HEAD = '''# 命星牌面重写（第 %d 包，共 %d 包，这一包 %d 颗）

这一份里材料是全的，不用找别的文件。照下面的规矩把每一颗写完，**把结果放在一个 json 代码块里回复**，代码块外面不要写别的话。颗数多，一颗也别漏，次序照下面给的。

'''

EXTRA = '''
## 补几条（前几批收稿时看出来的）

- 不用“息”当时间单位（十息、一息），写“十次呼吸”“片刻”“半分钟”；不用“丈”，写“步”。
- 不写“他”“她”“你”，要主语写“持有者”，或者把主语省掉。
- 句架子别每颗都一样：“启源可……，英雄以上可……全城”这种写法一包里至多一半的星用，换着写成“起初……，到传奇……”“小到……，大到……”，或者干脆不写位阶。限制里“用完某处不适一天”也别每颗都写，限制写这颗星真正管不到什么。
- 重写的星，名字能不换就不换。原名里带账、数、算、债这类字的可以换。
'''


def stars_of(job):
    t = open(HERE + '批/%s.md' % job, encoding='utf-8').read()
    return t.split('# 这一份的星', 1)[1].split(NL, 1)[1].strip()


def pack():
    os.makedirs(OUT, exist_ok=True)
    spec = wash.OUT_SPEC % ''
    spec = spec.replace('把成稿写成一个 JSON 文件，内容是一个数组，一颗星一个对象，次序和颗数跟下面给的一样：',
                        '回复一个 json 代码块，里面是一个数组，一颗星一个对象，次序和颗数跟下面给的一样：')
    spec = spec.replace('只写这一个文件，不许运行任何终端命令，不改别的文件。', '代码块外面不要写别的话。')
    groups = [JOBS[i:i + PER] for i in range(0, len(JOBS), PER)]
    files = []
    for n, g in enumerate(groups, 1):
        body = NL.join(stars_of(j) for j in g)
        cnt = body.count(NL + '### ') + (1 if body.startswith('### ') else 0)
        txt = (HEAD % (n, len(groups), cnt)) + wash.RULES + NL + spec + EXTRA + NL + '# 这一份怎么做' + NL + NL + wash.NOTE['X'] + NL + NL + '# 这一包的星（%d 颗）' % cnt + NL + NL + body + NL
        p = OUT + '命星_Epic_%d.md' % n
        open(p, 'w', encoding='utf-8', newline=NL).write(txt)
        files.append((p, cnt, len(txt)))
    for p, c, L in files:
        print(p, c, '颗', L, '字')


def recv(path, apply):
    raw = open(path, encoding='utf-8').read()
    arrs = []
    for m in re.finditer(r'```(?:json)?\s*(\[[\s\S]*?\])\s*```', raw):
        arrs.append(m.group(1))
    if not arrs:
        i, k = raw.find('['), raw.rfind(']')
        arrs = [raw[i:k + 1]]
    got = {}
    for a in arrs:
        for o in json.loads(a):
            got[str(o.get('id'))] = o
    print('抽到', len(got), '颗')
    d = wash.load()
    by = {str(s['id']): s for s in d['stars']}
    T = wash.true_lines()
    tot = {'换': 0, '核不过留 GPT 版': 0}
    for job in JOBS:
        ids = wash.expected_ids(job)
        hit = [i for i in ids if i in got]
        if not hit:
            continue
        cur = json.load(open(HERE + '成稿/%s.json' % job, encoding='utf-8'))
        pos = {str(o.get('id')): n for n, o in enumerate(cur)}
        for i in hit:
            o = dict(got[i])
            for k in ('brief', 'rare', 'desc'):   # 11-30：merge.norm 本来就会换的字，先换了再核，别为它退回 GPT 版
                if isinstance(o.get(k), str):
                    o[k] = o[k].replace('威压', '震慑')
            old = by[i]
            chk = dict(o, _old=old, _type=old['type'], _tier=old['tier'])
            bad = wash.check(chk, old, 'E')
            if bad:
                tot['核不过留 GPT 版'] += 1
                print('  核不过，留 GPT 版：%s｜%s｜%s' % (job, o.get('name'), '；'.join(bad)))
                continue
            if i in pos:
                cur[pos[i]] = o
            else:
                cur.append(o)
            tot['换'] += 1
        if apply:
            os.makedirs(HERE + '成稿/_GPT版', exist_ok=True)
            bk = HERE + '成稿/_GPT版/%s.json' % job
            if not os.path.exists(bk):
                shutil.copy(HERE + '成稿/%s.json' % job, bk)
            open(HERE + '成稿/%s.json' % job, 'w', encoding='utf-8', newline=NL).write(json.dumps(cur, ensure_ascii=False, indent=1))
            with open(HERE + '成稿/_日志/_GPT写的.txt', encoding='utf-8') as f:
                left = [x for x in f.read().split() if x != job]
            open(HERE + '成稿/_日志/_GPT写的.txt', 'w', encoding='utf-8', newline=NL).write(NL.join(left) + NL)
            open(HERE + '成稿/_日志/_Gemini对话写的.txt', 'a', encoding='utf-8').write(job + NL)
    print(tot, '' if apply else '（没写，加 --apply）')


if __name__ == '__main__':
    if sys.argv[1:2] == ['pack']:
        pack()
    elif sys.argv[1:2] == ['recv']:
        recv(sys.argv[2], '--apply' in sys.argv)
    else:
        print('看文件头上的用法')
