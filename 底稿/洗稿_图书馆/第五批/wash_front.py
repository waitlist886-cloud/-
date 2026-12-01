#!/usr/bin/env python3
# 门面数据里的字去鱼八股和 AI 腔（12-01，用户：“派给gemini给门面页都洗一遍鱼八股和ai腔”）。
# 只扫源数据（卡片、剧情润色稿、外壳 data、此刻书 src），挑出带鱼味或冷笔腔的句子，一句换一句交 Gemini，收回来照原字串换回源文件。
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash_front.py scan             数一数、写 门面_单子.json
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash_front.py cut [每份几条]   切活 门面包/F01.md…
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash_front.py run [-j 4]
#   python -I -X utf8 底稿/洗稿_图书馆/第五批/wash_front.py recv [--apply]  核：人名数目引号标点、篇幅；过了的换回源文件（照 JSON 里转义后的原字串换，格式不动）
import concurrent.futures as cf
import glob
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
NL = chr(10)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
FRONT = os.path.join(ROOT, '底稿', '门面')
PACK = os.path.join(HERE, '门面包')
OUT = os.path.join(HERE, '门面成稿')
LIST = os.path.join(HERE, '门面_单子.json')
LOG = os.path.join(HERE, '_日志')

FISH = [r'不是[^。，“”\n]{1,16}[，,]?而是', r'看似[^。]{1,20}实则', r'本质上|某种程度上|值得一提|总的来说|说到底|由此可见|不难看出',
        r'这就够了|那就够了', r'我?记下了|这条我认|我一直都在|交给我', r'喉结|眨了眨眼|嘴角|瞳孔一缩|心头一[震凛]|深吸一口气', r'沉声道|淡淡地说|冷冷[道地]|缓缓开口',
        r'一笔账|算清|记在账上|交账|对账|这笔账|账本|清点', r'头一回|后头|照旧|作数|咱们|好家伙', r'一丝|一抹',
        r'(立住了|我认了|认了|算数|收了|不画|不问|不写|没说话)。', r'[。？][^。？\n，、“”]{1,6}。$']


def files():
    fs = glob.glob(os.path.join(FRONT, '卡片', '**', '*.json'), recursive=True)
    fs += glob.glob(os.path.join(FRONT, '剧情润色', '**', '*.json'), recursive=True)
    fs += [f for f in glob.glob(os.path.join(FRONT, '小样_外壳', 'data', '*.json')) if os.path.basename(f) not in ('bgm.json', 'bgm_cdn.json', 'sfx.json', 'pc_art.json', 'bx_art.json')]
    fs += glob.glob(os.path.join(FRONT, '小样_*书', 'src', '*.json'))
    return sorted(set(fs))


def strings(x, out):
    if isinstance(x, str):
        if len(re.findall(r'[一-鿿]', x)) >= 8 and not x.startswith('http'):
            out.append(x)
    elif isinstance(x, dict):
        for v in x.values():
            strings(v, out)
    elif isinstance(x, list):
        for v in x:
            strings(v, out)


def hits(s):
    return [p for p in FISH if re.search(p, s, re.M)]


def cmd_scan(a):
    items, seen = [], set()
    for f in files():
        try:
            data = json.load(open(f, encoding='utf-8'))
        except Exception:       # noqa: BLE001
            continue
        ss = []
        strings(data, ss)
        for s in ss:
            if s in seen or not hits(s):
                continue
            seen.add(s)
            items.append({'id': 'S%04d' % (len(items) + 1), 'f': os.path.relpath(f, ROOT).replace(os.sep, '/'), 's': s})
    json.dump(items, open(LIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    by = {}
    for it in items:
        k = it['f'].split('/')[2]
        by[k] = by.get(k, 0) + 1
    print(len(items), '条', by)


BRIEF = '''# 派活说明｜门面上的字去鱼八股和 AI 腔（12-01）

这是日里角色卡《奥尔德兰》介绍页门面上的字：人物卡片的背景和初见、主线的介绍和幕的描述、建档页的说明、命星的牌面、开局起点的描述。玩家这几天集中在说“鱼味”“AI 腔”。下面每一条是一句或一段，带着它在哪个文件。你一条一条改，**一条对一条**。

改什么：
- “不是……而是……”“看似……实则”“说到底”“本质上”“某种程度上”“值得一提”“总的来说” → 直接说是什么。
- 一句冷硬的短判断收尾或开头（“规矩就是规矩。”“他认了。”“这就够了。”“没说话。”“收了。”） → 把那件具体的事接上，或者换成一个动作、一样东西。
- 拿账打比方（一笔账、算清、记在账上、对账、清点、账本当比喻） → 照实说。真在说钱和账本的照留。
- 咱们、好家伙、头一回、后头、照旧、作数 → 我们、第一次、后面、还是、算数……；一丝、一抹 → 换掉。
- 嘴角、喉结、眨了眨眼、深吸一口气、沉声道、淡淡地说、冷冷道 → 换成这个人自己的动作，或者只用“说”。
- 人物台词里“记下了”“这条我认”“我一直都在”“交给我” → 换成他接下来做的事，或者带一样东西的回话。

不许动：人名、地名、书名、术语、年份、数目、【】「」《》里的东西、引号里引的诗和誓词原文。不添卡里没有的设定。篇幅跟原来差不过两成半。
没有毛病的条目原样抄回去（只是被机器误挑出来的，比如真在说账本、真在点清东西）。
卡面：叙述里不用破折号、分号、省略号、感叹号；引号里人说的话可以用感叹号和省略号。不写月亮、月光这类月相字。

交什么：只写一个文件（路径在末尾），内容是一个 JSON 对象，键是条目编号，值是改好的整条字（包括没改的原样抄回）。不要别的字，不要代码块记号。
不许运行任何终端命令，只读这一个文件，只写那一个文件。
'''


def cmd_cut(a):
    n = int(a[0]) if a else 40
    items = json.load(open(LIST, encoding='utf-8'))
    os.makedirs(PACK, exist_ok=True)
    for i in range(0, len(items), n):
        k = 'F%02d' % (i // n + 1)
        L = [BRIEF, '', '=================== 条目 ===================', '']
        for it in items[i:i + n]:
            L += ['[%s]（%s）' % (it['id'], it['f'].split('/', 2)[2]), it['s'], '']
        L += ['=================== 写到这个路径 ===================', os.path.join(OUT, k + '.json').replace(os.sep, '/')]
        open(os.path.join(PACK, k + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
    print('切了', (len(items) + n - 1) // n, '份')


def one(k):
    p = os.path.join(OUT, k + '.json')
    if os.path.exists(p) and os.path.getsize(p) > 50:
        return k, '已有'
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(LOG, exist_ok=True)
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    msg = '读 %s 这一个文件，照里头的说明把条目一条一条改好，写到末尾给的路径。不许运行任何终端命令，只读这一个文件，只写那一个文件。写完只回一句“写好了”。' % os.path.join(PACK, k + '.md').replace(os.sep, '/')
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '30m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    open(os.path.join(LOG, '门面_' + k + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + (r.stderr or ''))
    return k, '写了' if os.path.exists(p) else '没写成'


def cmd_run(a):
    j = int(a[a.index('-j') + 1]) if '-j' in a else 4
    ks = sorted(f[:-3] for f in os.listdir(PACK) if f.endswith('.md'))
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, ks):
            print(k, r, flush=True)


KEEP = re.compile(r'【[^】]*】|「[^」]*」|《[^》]*》|\d+')
BAD_P = ('——', '—', '；', '...', ';', '…', '！')


def ok_pair(o, n):
    bad = []
    if sorted(KEEP.findall(o)) != sorted(KEEP.findall(n)):
        bad.append('专名或数')
    ho = len(re.findall(r'[一-鿿]', o))
    hn = len(re.findall(r'[一-鿿]', n))
    if not 0.75 <= hn / max(ho, 1) <= 1.3:
        bad.append('篇幅')
    q = re.sub(r'“[^”]*”', '', n)
    bad += [x for x in BAD_P if x in q and x not in re.sub(r'“[^”]*”', '', o)]
    if o.count('“') != n.count('“'):
        bad.append('引号')
    return bad


def cmd_recv(a):
    items = {it['id']: it for it in json.load(open(LIST, encoding='utf-8'))}
    got = {}
    for f in glob.glob(os.path.join(OUT, '*.json')):
        t = open(f, encoding='utf-8').read().strip()
        t = re.sub(r'^```\w*|```$', '', t).strip()
        try:
            got.update(json.loads(t))
        except Exception as e:      # noqa: BLE001
            print('读不了', os.path.basename(f), e)
    ch, same, bad = [], 0, []
    for i, n in got.items():
        it = items.get(i)
        if not it or not isinstance(n, str):
            continue
        if n.strip() == it['s'].strip():
            same += 1
            continue
        b = ok_pair(it['s'], n)
        (bad if b else ch).append((it, n, b))
    print('收回 %d 条，原样 %d，改了能换 %d，没过 %d，还没交 %d' % (len(got), same, len(ch), len(bad), len(items) - len(got)))
    for it, n, b in bad[:30]:
        print('  ✗', it['id'], b, it['s'][:40], '→', n[:40])
    json.dump([{'id': it['id'], 'f': it['f'], 'old': it['s'], 'new': n} for it, n, b in ch], open(os.path.join(HERE, '门面_换了的.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if '--apply' in a:
        byf = {}
        for it, n, b in ch:
            byf.setdefault(it['f'], []).append((it['s'], n))
        for f, pairs in byf.items():
            p = os.path.join(ROOT, f)
            t = open(p, encoding='utf-8').read()
            for o, n in pairs:
                eo = json.dumps(o, ensure_ascii=False)[1:-1]
                en = json.dumps(n, ensure_ascii=False)[1:-1]
                if eo in t:
                    t = t.replace(eo, en)
                else:
                    print('  原字串找不到', f, o[:30])
            json.loads(t)
            open(p, 'w', encoding='utf-8').write(t)
        print('换回', len(byf), '个文件')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'scan': cmd_scan, 'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv}[cmd](sys.argv[2:])
