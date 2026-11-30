#!/usr/bin/env python3
# 四纪旅伴条里 11-29 没洗的几栏（身份、外貌、容貌评价、装束、关系），11-30 用户看介绍页说“四纪旅伴条目似乎还是旧的”，门面档案露的正是这几栏。
# 当时不洗是因为 Gemini 一洗就写长一倍、往里添事；这一回只给这几行，一行对一行，篇幅卡在原来的一成以内，事实不添不少，收稿逐行核。
#   python -I -X utf8 底稿/洗稿_注入层/cast_lines.py cut            切活：栏行/批/L01.md …（一份八十行上下）
#   python -I -X utf8 底稿/洗稿_注入层/cast_lines.py run [-j 6]      交 agy，成稿 栏行/成稿/L01.json
#   python -I -X utf8 底稿/洗稿_注入层/cast_lines.py recv [--write]  核、换回源稿
import json, os, re, sys, glob, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿/门面/第二轮/建档/命星池重写'))
import sync_card as S

W = os.path.join(HERE, '栏行') + os.sep
NL = '\n'
FIELDS = ('身份', '外貌', '容貌评价', '装束', '关系')
BAN = ['——', '—', '；', '！', '…', '一丝', '一抹', '账', '清点', '头一回', '后头', '前头', '照旧', '作数', '认了', '时辰', '客栈', '掌柜', '月光', '月亮']
PER = 80

RULES = '''# 旅伴档案的几栏，请你洗一遍

这是一张日式西幻 JRPG 角色卡（奥尔德兰）里旅伴档案的几栏：身份、外貌、容貌评价、装束、关系。玩家在介绍页上会读到它们，跑卡的模型每次碰上这个人也会读到。玩家反馈这张卡的字“AI 味”“鱼腥味”重：句子端着，一句里塞太多半截话，读着像机器写的。

请你一行一行洗：把读着别扭、端着、拗口的句子改成通顺、有人味的中文。

规矩（要紧）：
- 一行对一行，行数、次序不变。每一行开头的栏名（身份：、外貌：……）照抄。
- 事实一样不添、一样不少：人名、地名、年份、数字、岁数、颜色、身高、物件、关系里的人和事，全部保留。不加原文没有的设定。
- 篇幅不超过原来那一行的一成。原文读着顺的那一行原样交回。
- 【】「」《》里的字一个不改。
- 已有的专名不换（种族名、命路名、地名、组织名、纪元名）。
- 不用破折号、分号、感叹号、省略号；不用一丝、一抹、头一回、后头、前头、照旧、作数这类字；不用客栈、掌柜、时辰这类中式古语；不写月亮、月光。

交回一个 JSON 数组，一行一个对象：{"k": 照抄, "t": "洗过的整行（带栏名）"}。写到成稿文件里。

'''


def collect():
    rows = []
    for f in S.sources():
        t = open(os.path.join(ROOT, f), encoding='utf-8').read()
        for m in re.finditer(r'(?m)^## 旅途同行：([^\n]+)\n', t):
            st = m.end()
            nx = re.search(r'(?m)^## ', t[st:])
            body = t[st:st + (nx.start() if nx else len(t) - st)]
            who = m.group(1)
            for ln in body.split(NL):
                mm = re.match(r'(%s)：' % '|'.join(FIELDS), ln)
                if mm and len(ln) > len(mm.group(0)) + 4:
                    rows.append({'k': '%s｜%s｜%s' % (f, who, mm.group(1)), 'f': f, 't': ln})
    return rows


def cut():
    os.makedirs(W + '批', exist_ok=True)
    rows = collect()
    jobs = []
    for k in range(0, len(rows), PER):
        name = 'L%02d' % (k // PER + 1)
        jobs.append(name)
        body = [RULES, '## 要洗的行', '']
        for r in rows[k:k + PER]:
            body.append(json.dumps({'k': r['k'], 't': r['t']}, ensure_ascii=False))
        open(W + '批/%s.md' % name, 'w', encoding='utf-8', newline=NL).write(NL.join(body) + NL)
    open(W + '批/_活.txt', 'w', encoding='utf-8', newline=NL).write(NL.join(jobs) + NL)
    print('行', len(rows), '活', len(jobs), '字', sum(len(r['t']) for r in rows))


def run(args):
    j = int(args[args.index('-j') + 1]) if '-j' in args else 6
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    os.makedirs(W + '成稿', exist_ok=True)
    jobs = open(W + '批/_活.txt', encoding='utf-8').read().split()
    todo = [x for x in jobs if not os.path.exists(W + '成稿/%s.json' % x)]
    print('要跑', len(todo), flush=True)

    def one(name):
        msg = '读 %s批/%s.md，照里面的规矩洗，写到 %s成稿/%s.json。只写这一个文件，不许运行任何终端命令，不改别的文件。' % (W, name, W, name)
        subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '25m', '-p', msg], cwd=ROOT, shell=True, capture_output=True)
        print(name, '到了' if os.path.exists(W + '成稿/%s.json' % name) else '没写出来', flush=True)

    with ThreadPoolExecutor(j) as ex:
        list(ex.map(one, todo))


def nums(s):
    return sorted(re.findall(r'\d+', s))


def spans(s):
    return sorted(re.findall(r'【[^】\n]+】|「[^」\n]+」|《[^》\n]+》', s))


def check(old, new):
    p = []
    lab = old.split('：', 1)[0] + '：'
    if not new.startswith(lab):
        p.append('栏名变了')
    if len(new) > len(old) * 1.12 + 4:
        p.append('长了 %d→%d' % (len(old), len(new)))
    if nums(old) != nums(new):
        p.append('数字变了')
    if spans(old) != spans(new):
        p.append('括号里的字变了')
    for b in BAN:
        if b in new and b not in old:
            p.append('添了“%s”' % b)
    if '\n' in new:
        p.append('换行')
    # 专名：原文里的中文人名、地名（两个字以上、带·的）要都在
    for m in re.finditer(r'([一-鿿]{1,6})·([一-鿿]{1,6})', old):
        nm = m.group(1)[-2:] + '·' + m.group(2)[:2]          # 只认·两边各两个字，前头的字是句子不是名字
        if nm not in new:
            p.append('少了 ' + nm)
    return p


def recv(args):
    write = '--write' in args
    rows = {r['k']: r for r in collect()}
    got = {}
    for f in sorted(glob.glob(W + '成稿/L*.json')):
        try:
            for o in json.load(open(f, encoding='utf-8')):
                got[o.get('k')] = o.get('t', '')
        except Exception as e:
            print('读不了', f, e)
    rep = collections.Counter()
    byf = collections.defaultdict(list)
    for k, new in got.items():
        r = rows.get(k)
        if not r:
            rep['对不上'] += 1
            continue
        if new.strip() == r['t'].strip():
            rep['没改'] += 1
            continue
        p = check(r['t'], new.strip())
        if p:
            rep['核不过'] += 1
            if rep['核不过'] <= 30:
                print('  核不过', k, '；'.join(p))
            continue
        byf[r['f']].append((r['t'], new.strip()))
        rep['换'] += 1
    print(dict(rep), '没到', len([k for k in rows if k not in got]))
    if write:
        for f, lst in byf.items():
            p = os.path.join(ROOT, f)
            t = open(p, encoding='utf-8').read()
            for a, b in lst:
                if t.count(a) == 1:
                    t = t.replace(a, b)
                else:
                    rep['原行不唯一跳过'] += 1
            open(p, 'w', encoding='utf-8', newline=NL).write(t)
        print('写了', dict(rep))
    else:
        print('（没写，加 --write）')


if __name__ == '__main__':
    a = sys.argv[1:]
    {'cut': cut, 'run': lambda: run(a), 'recv': lambda: recv(a)}[a[0]]()
