#!/usr/bin/env python3
# 鱼八股洗稿（11-30，用户回调研报告“A、B 一起做”，报告在 底稿/主提示词/鱼腥味调研_11-30.md 第六节）。
# 从打好的全本卡里找出撞鱼八股的台词和句子，回到源稿里定位（拼出来的整页不改，改分段源稿），切成活交 Gemini 一句换一句。
#   python -I -X utf8 底稿/洗稿_鱼八股/scan.py scan                 印各类条数，写 单子.json
#   python -I -X utf8 底稿/洗稿_鱼八股/scan.py cut [一份几条]       写 包/<n>.md
#   python -I -X utf8 底稿/洗稿_鱼八股/scan.py run [-j 6]           交 agy，成稿 成稿/<n>.json
#   python -I -X utf8 底稿/洗稿_鱼八股/scan.py recv [--apply]      核过的换回源稿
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
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')
LIST = os.path.join(HERE, '单子.json')
PACK = os.path.join(HERE, '包')
OUT = os.path.join(HERE, '成稿')

# 台词（引号里）：整句要洗的
DLG = [
    ('认错官腔', r'我?记下了|我?记住了|这条我认|^我认[。了]|明白了[。！]?$|^收到[。！]?$|交给我'),
    ('单字硬切', r'^(?:好|行|嗯|行吧|好吧|是|对|哦)[。！]?$'),
    ('自我表功', r'我一直都在|我在呢|我在这儿[。！]?$|有我在'),
    ('收尾八股', r'这就够了|那就够了'),
    ('复读短语', r'^有意思[。！]?$|你很有趣'),
]
# 叙述里：整句洗的
NAR = [
    ('不是而是', r'不是[^。，“”\n]{1,16}[，,]?而是'),
    ('今天的天气', r'像在说(?:今天的)?天气'),
]
# 拼出来的整页不改（改它们的分段源稿），说明、计划、备注这类给人看的不改
SKIP = re.compile(r'(纷争纪/纷争纪时段_|山铜纪/山铜纪时段_|迷宫纪前传/迷宫纪前传时段_|^底稿/|^out/|^交接存档/|^canon/|^skills/|^\.claude/|^tools/|^work/|_backup|说明|方向|计划|研读|检查稿|备注|起名|过目单|待办|CLAUDE)')


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def sources():
    out = []
    for p in glob.glob(os.path.join(ROOT, '**', '*.md'), recursive=True):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.count('/') == 0 or SKIP.search(rel):
            continue
        out.append(rel)
    return out


def cmd_scan(a):
    d = json.load(open(CARD, encoding='utf-8'))
    txt = NL.join((e.get('content') or '') for e in d['prompt']['lorebook'])
    items, seen = [], set()
    for q in re.findall(r'“([^”\n]{1,160})”', txt):
        s = q.strip()
        for k, pat in DLG:
            if re.search(pat, s) and ('“' + q + '”') not in seen:
                seen.add('“' + q + '”')
                items.append({'kind': k, 'old': '“' + q + '”'})
                break
    body = re.sub(r'“[^”\n]*”', lambda m: '〔' + '·' * (len(m.group(0)) - 2) + '〕', txt)
    for k, pat in NAR:
        for m in re.finditer(pat, body):
            st = max(body.rfind('。', 0, m.start()), body.rfind(NL, 0, m.start())) + 1
            en = body.find('。', m.end())
            en = len(body) if en < 0 else en + 1
            if NL in body[m.end():en]:
                en = body.find(NL, m.end())
            sent = txt[st:en].strip()
            if 8 <= len(sent) <= 220 and sent not in seen:
                seen.add(sent)
                items.append({'kind': k, 'old': sent})
    # 回源稿定位
    src = {rel: read(os.path.join(ROOT, rel)) for rel in sources()}
    found, miss = [], []
    for it in items:
        where = [rel for rel, t in src.items() if it['old'] in t]
        if where:
            it['files'] = where
            # 上下文：头一处所在的那一行
            t = src[where[0]]
            i = t.index(it['old'])
            ls, le = t.rfind(NL, 0, i) + 1, t.find(NL, i)
            line = t[ls:le if le >= 0 else len(t)]
            it['ctx'] = line[:400]
            found.append(it)
        else:
            miss.append(it)
    for i, it in enumerate(found):
        it['id'] = 'y%03d' % i
    json.dump({'items': found, 'miss': miss}, open(LIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print('找到', Counter(x['kind'] for x in found), '源稿里找不到', Counter(x['kind'] for x in miss))


BRIEF = '''# 派活说明｜洗鱼八股（11-30）

这是日里角色卡《奥尔德兰》（西幻、高魔、JRPG）的世界书。玩家反馈卡的对话有“鱼味”：DeepSeek 那一套一眼认得出的套路（网上叫鱼八股）。卡里的台词样例和叙述里有一批句子正好是这种套路，跑卡的模型照着学。你把下面每一句换掉。

## 鱼八股是什么（这些都要去掉）
- 认错官腔：拿“我记下了、记住了、这条我认、明白了、收到、交给我”当一句回话。
- 单字硬切：一整句只有一个字或两个字：“好。”“行。”“嗯。”“行吧。”
- 自我表功：“我一直都在”“有我在”“我在呢”，拿自己的存在当安慰。
- 收尾八股：“这就够了”“那就够了”。
- 复读短语：“有意思。”“你很有趣。”
- 叙述里的“不是……而是……”对仗，“语气平淡得像在说今天的天气”。

## 怎么换
- **台词**：换成这个人在这个场合会说的、带内容的一句话：一个看法、一个追问、一个具体的细节，或者顺嘴扯开的闲话。答应可以说好、行，后头接上他要的那样东西（“行，你先把绳子递过来。”）。长短跟原句差不多，原句很短的可以长到二三十个字。照上下文那一行看这是谁、在跟谁说、什么场合，口气照这个人（粗人粗口，贵族讲究，孩子像孩子）。
- **叙述的句子**：把“不是 A，而是 B”改成直接说 B（必要时带一笔 A），或者换成一个具体的动作、细节；“像在说今天的天气”换成他手上在干什么。事实、人名、数字、专有名词一个不改，篇幅差不多。
- **有的句子其实不是鱼八股**（比如“记住了没有？”是在追问、话里本来就有内容，或者“不是……而是”是在讲一条规矩的两种情形、改了会丢意思）：原样返回，reason 写“不改”。
- 卡面规矩：不用破折号、分号、省略号（台词里可以用！和……），不用「」，不用一丝、一抹、嘴角勾起、喉结、眨了眨眼这类词，不用古风武侠词（客栈、时辰、掌柜……），不用京腔儿化，神用“祂”。西幻语域。
- 不写现实的人名地名，不添原句没有的设定。

## 交什么
只输出一个 json 代码块：一个数组，一句一项，照给你的 id：
```json
[{"id": "y001", "new": "换好的整句（台词连两头的引号一起给）", "reason": "一句话说改了什么，或者 不改"}]
```
'''


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    n = int(a[0]) if a else 60
    items = json.load(open(LIST, encoding='utf-8'))['items']
    for f in glob.glob(os.path.join(PACK, '*.md')):
        os.remove(f)
    for i in range(0, len(items), n):
        part = items[i:i + n]
        L = [BRIEF, '', '## 这一份的句子', '']
        for it in part:
            L.append('### %s（%s）' % (it['id'], it['kind']))
            L.append('原句：' + it['old'])
            L.append('上下文那一行：' + it['ctx'])
            L.append('')
        open(os.path.join(PACK, '%02d.md' % (i // n)), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
    print(len(items), '句', (len(items) + n - 1) // n, '份')


def one(k):
    src, dst = os.path.join(PACK, k + '.md'), os.path.join(OUT, k + '.json')
    if os.path.exists(dst) and os.path.getsize(dst) > 200:
        return k, '已有'
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    msg = ('读 %s 这一个文件，照里头的派活说明把每一句换好，把那个 json 数组（不带代码围栏）写到 %s。不许运行任何终端命令，只读这一个文件，只写这一个文件。'
           '写完只回一句“写好了”。') % (src.replace(os.sep, '/'), dst.replace(os.sep, '/'))
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '25m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(HERE, '_日志'), exist_ok=True)
    open(os.path.join(HERE, '_日志', k + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    return k, '写了' if os.path.exists(dst) and os.path.getsize(dst) > 200 else '没写出来'


def cmd_run(a):
    os.makedirs(OUT, exist_ok=True)
    j = int(a[a.index('-j') + 1]) if '-j' in a else 6
    keys = sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(PACK, '*.md')))
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, keys):
            print(k, r, flush=True)


BAD_P = ('——', '—', '；', '...', ';', '「', '」')
BAD_W = ['一丝', '一抹', '嘴角', '喉结', '眨了眨眼', '客栈', '时辰', '掌柜', '朝廷', '宗门', '修为', '威压', '不容置疑', '我记下', '记住了',
         '这就够了', '那就够了', '我一直都在', '有我在', '不是', '月亮', '月光', '能量', '系统', '熵', '坐标', '登记', '晋升']


def check(it, new):
    bad = []
    old = it['old']
    body = re.sub(r'“[^”\n]*”', '', new)
    bad += ['标点 ' + p for p in BAD_P if p in new]
    bad += ['标点 ' + p for p in ('…', '！') if p in body]
    for w in BAD_W:
        if w in new and w not in old:
            bad.append('词 ' + w)
    if old.startswith('“') != new.startswith('“') or old.endswith('”') != new.endswith('”'):
        bad.append('引号')
    if new.count('“') != new.count('”'):
        bad.append('引号不配对')
    if NL in new:
        bad.append('换行')
    if len(new) > max(60, len(old) * 3):
        bad.append('太长 %d' % len(new))
    if it['kind'] in ('不是而是', '今天的天气'):
        for x in re.findall(r'\d+', old):
            if x not in new:
                bad.append('丢了数 ' + x)
    return bad


def cmd_recv(a):
    items = {x['id']: x for x in json.load(open(LIST, encoding='utf-8'))['items']}
    got = {}
    for f in sorted(glob.glob(os.path.join(OUT, '*.json'))):
        t = read(f).strip()
        t = re.sub(r'^```(?:json)?\s*|\s*```$', '', t)
        try:
            for x in json.loads(t):
                got[x['id']] = x
        except Exception as e:
            print('读不了', f, e)
    ok, keep, badn = [], 0, 0
    for i, it in items.items():
        g = got.get(i)
        if not g:
            continue
        new = (g.get('new') or '').strip()
        if not new or new == it['old'] or '不改' in (g.get('reason') or '')[:6]:
            keep += 1
            continue
        bad = check(it, new)
        if bad:
            badn += 1
            print('✗', i, it['kind'], it['old'][:40], '→', new[:50], '；'.join(bad))
            continue
        ok.append((it, new))
    print('收到 %d／%d，换 %d，不改 %d，核不过 %d' % (len(got), len(items), len(ok), keep, badn))
    if '--apply' in a:
        texts = {}
        for it, new in ok:
            for rel in it['files']:
                p = os.path.join(ROOT, rel)
                texts.setdefault(rel, read(p))
                texts[rel] = texts[rel].replace(it['old'], new)
        for rel, t in texts.items():
            open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline=NL).write(t)
        json.dump([{'id': it['id'], 'kind': it['kind'], 'old': it['old'], 'new': new, 'files': it['files']} for it, new in ok],
                  open(os.path.join(HERE, '换了的.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('写了', len(texts), '个文件')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'scan': cmd_scan, 'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv}[cmd](sys.argv[2:])
