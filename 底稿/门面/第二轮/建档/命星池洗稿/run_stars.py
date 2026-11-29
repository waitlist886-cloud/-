#!/usr/bin/env python3
# 命星池洗稿（11-29）：把 stars.json 里每颗星的 desc 成批交给模型照 派活说明.md 洗，洗好的收在 交稿/<批号>.json，核过再用 apply 写回 stars.json。
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池洗稿/run_stars.py cut [每批几颗=40]        切批，写 批/<批号>.json（已经有的不重切）
#   python -I -X utf8 …/run_stars.py run <gpt|gemini> [批号 …] [-j 并几路=3]                 没有交稿的批交给模型洗
#   python -I -X utf8 …/run_stars.py check [批号 …]                                         机器核：颗数、id、数、位阶名、标签、禁用的字、篇幅
#   python -I -X utf8 …/run_stars.py apply                                                  核过的批写回 stars.json（旧的 desc 留在 交稿/_原稿.json）
# 模型都不自己读写文件：说明和这一批的星拼成一份提示喂进去，它把 JSON 数组当回复吐出来。
#   gpt：本机 Codex，`codex exec --sandbox read-only -o 末条`，提示走标准输入。
#   gemini：本机 agy，`agy --model gemini-4-carbon-medium --mode plan -p "读文件 X……只输出"`（提示先写成文件）。
import glob
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
STARS = os.path.join(ROOT, '底稿', '门面', '小样_外壳', 'data', 'stars.json')
BATCH, OUT, LOG = os.path.join(HERE, '批'), os.path.join(HERE, '交稿'), os.path.join(HERE, '_日志')
BRIEF = os.path.join(HERE, '派活说明.md')
BAD = ['——', '—', '；', '…', '！', '...', '头一回', '后头', '前头', '身子', '咱们', '照旧', '作数', '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光']
RANKS = ['启源', '共鸣', '灵格', '极境', '英雄', '传奇', '凡极']
LABELS = ['被动：', '主动：', '限制：']


def han(s):
    return len(re.findall('[一-鿿]', s))


def nums(s):
    # 阿拉伯数字照原样比；中文数字不比（一倍、两三处会换说法），留给人读
    return sorted(re.findall(r'\d+(?:\.\d+)?', s))


def allow():
    # 主会话读过、放行的（机器报了、其实没毛病）：交稿/_放行.txt 一行一个 id
    p = os.path.join(OUT, '_放行.txt')
    return set(open(p, encoding='utf-8').read().split()) if os.path.exists(p) else set()


def load_stars():
    return json.load(open(STARS, encoding='utf-8'))


def cut(n):
    os.makedirs(BATCH, exist_ok=True)
    if [f for f in glob.glob(os.path.join(BATCH, '*.json')) if os.path.basename(f) != '000.json']:
        print('批已经切过了，不重切'); return
    ss = load_stars()['stars']
    # 先洗玩家抱怨最多的 Epic 以上，再洗 Rare
    order = sorted(range(len(ss)), key=lambda i: (ss[i]['tier'] == 'Rare', i))
    for b in range(0, len(order), n):
        rows = [{k: ss[i][k] for k in ('id', 'name', 'type', 'tier', 'desc')} for i in order[b:b + n]]
        json.dump(rows, open(os.path.join(BATCH, '%03d.json' % (b // n + 1)), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('切了', (len(order) + n - 1) // n, '批')


def parse(text):
    m = re.search(r'\[[\s\S]*\]', text)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        return None


def one(who, bid):
    src = os.path.join(BATCH, bid + '.json')
    dst = os.path.join(OUT, bid + '.json')
    if os.path.exists(dst):
        return bid, '已有'
    os.makedirs(OUT, exist_ok=True); os.makedirs(LOG, exist_ok=True)
    prompt = ('下面是一份派活说明和一批要洗的命星。你不用也不要读写任何文件、不要运行任何命令，材料都在这里。照说明洗，回复里只输出那个 JSON 数组。\n\n'
              '=================== 派活说明 ===================\n' + open(BRIEF, encoding='utf-8').read()
              + '\n\n=================== 这一批（JSON） ===================\n' + open(src, encoding='utf-8').read() + '\n')
    pf = os.path.join(LOG, bid + '.prompt.txt')
    open(pf, 'w', encoding='utf-8').write(prompt)
    last = os.path.join(LOG, bid + '.' + who + '.last.txt')
    if who == 'gpt':
        cands = sorted(glob.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'OpenAI', 'Codex', 'bin', '*', 'codex.exe')), key=os.path.getmtime)
        if not cands:
            return bid, '找不到 codex'
        with open(pf, 'rb') as fi, open(os.path.join(LOG, bid + '.gpt.log'), 'wb') as fo:
            subprocess.run([cands[-1], 'exec', '--skip-git-repo-check', '--sandbox', 'read-only', '-C', LOG, '-c', 'model_reasoning_effort="medium"', '-o', last, '-'],
                           stdin=fi, stdout=fo, stderr=subprocess.STDOUT)
        text = open(last, encoding='utf-8').read() if os.path.exists(last) else ''
    else:
        rel = os.path.relpath(pf, ROOT).replace(os.sep, '/')
        r = subprocess.run(['agy', '--model', os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-medium'), '--mode', 'plan', '--print-timeout', '20m', '-p',
                            '读文件 %s ，照里面的派活说明把那一批命星洗了。不许运行任何终端命令，不许改任何文件。回复里只输出那个 JSON 数组，不要别的话。' % rel],
                           cwd=ROOT, capture_output=True, shell=(os.name == 'nt'))
        text = r.stdout.decode('utf-8', 'replace')
        open(last, 'w', encoding='utf-8').write(text + '\n----\n' + r.stderr.decode('utf-8', 'replace'))
    rows = parse(text)
    if not rows:
        return bid, '没吐出数组（看 _日志/%s.%s.last.txt）' % (bid, who)
    json.dump({'by': who, 'rows': rows}, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return bid, '写完（%s）' % who


def check_batch(bid, verbose=True):
    src = json.load(open(os.path.join(BATCH, bid + '.json'), encoding='utf-8'))
    p = os.path.join(OUT, bid + '.json')
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding='utf-8'))
    rows = d['rows']
    probs = []
    if [str(r.get('id')) for r in rows] != [str(s['id']) for s in src]:
        probs.append('颗数或 id 对不上（原 %d，交 %d）' % (len(src), len(rows)))
        return probs, d.get('by'), 0, 0
    a = b = 0
    for s, r in zip(src, rows):
        o, n = s['desc'], r.get('desc') or ''
        a += han(o); b += han(n)
        x = []
        if not n.startswith(o.split('。')[0] + '。'):
            x.append('开头的类别变了')
        if re.search('你', n):
            x.append('有“你”')
        if n.count('持有者') > 3:
            x.append('持有者 %d 回' % n.count('持有者'))
        if nums(o) != nums(n):
            x.append('数对不上 %s → %s' % (nums(o), nums(n)))
        for k in RANKS:
            if (k in o) != (k in n):
                x.append('位阶名 ' + k)
        for k in LABELS:
            if o.count(k) != n.count(k):
                x.append('标签 ' + k)
        bad = [w for w in BAD if w in n]
        if bad:
            x.append('禁用的字 ' + '、'.join(bad))
        if han(n) > han(o) * 1.35 + 14:   # 说清楚比短要紧，收稿时放到多三成半；说明里写的是两成
            x.append('长了 %d→%d' % (han(o), han(n)))
        if han(n) < han(o) * 0.6:
            x.append('短了 %d→%d' % (han(o), han(n)))
        if x and str(s['id']) not in allow():
            probs.append('%s %s：%s' % (s['id'], s['name'], '；'.join(x)))
    return probs, d.get('by'), a, b


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    args = sys.argv[2:]
    if cmd == 'cut':
        cut(int(args[0]) if args else 40)
    elif cmd == 'run':
        who = args[0]
        j = 3
        if '-j' in args:
            j = int(args[args.index('-j') + 1]); args = args[:args.index('-j')]
        ids = args[1:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(BATCH, '*.json')))]
        with ThreadPoolExecutor(j) as ex:
            for bid, msg in ex.map(lambda b: one(who, b), ids):
                print(bid, msg, flush=True)
    elif cmd == 'check':
        ids = args or [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(OUT, '[0-9]*.json')))]
        bad = 0
        for bid in ids:
            r = check_batch(bid)
            if r is None:
                print(bid, '没有交稿'); continue
            probs, by, a, b = r
            print('%s（%s）汉字 %d→%d，要看的 %d 颗' % (bid, by, a, b, len(probs)))
            for x in probs:
                print('   ', x)
            bad += len(probs)
        print('合计要看的', bad)
    elif cmd == 'apply':
        data = load_stars()
        by_id = {str(s['id']): s for s in data['stars']}
        keep = os.path.join(OUT, '_原稿.json')
        old = json.load(open(keep, encoding='utf-8')) if os.path.exists(keep) else {}
        n = 0
        for f in sorted(glob.glob(os.path.join(OUT, '[0-9]*.json'))):
            bid = os.path.basename(f)[:-5]
            probs, by, a, b = check_batch(bid)
            skip = {x.split(' ')[0] for x in probs}
            for r in json.load(open(f, encoding='utf-8'))['rows']:
                k = str(r['id'])
                if k in skip or k not in by_id:
                    continue
                old.setdefault(k, by_id[k]['desc'])
                if by_id[k]['desc'] != r['desc']:
                    by_id[k]['desc'] = r['desc']; n += 1
        json.dump(old, open(keep, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        json.dump(data, open(STARS, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
        print('写回', n, '颗；机器核出毛病的没写，照旧是原稿')
    else:
        print(__doc__ or '用法见文件头')


if __name__ == '__main__':
    main()
