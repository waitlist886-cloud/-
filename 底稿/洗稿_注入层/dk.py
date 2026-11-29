#!/usr/bin/env python3
# 注入层洗稿·底卡洗稿层那一头（11-29）：底卡条目在 底卡洗稿/批次_*.md 里，一条是「## #号 标题」、几行说明、一块 ```` 围起来的正文。
# 这一支切活、收稿，派活还是走 run_entries.sh（它只管 包/、交稿/ 两个目录，活名在 活.json 里）。
#   python -I -X utf8 底稿/洗稿_注入层/dk.py cut <活名前缀> <#号 #号 … 或 @号单.json> [一份几个字=3000]
#   python -I -X utf8 底稿/洗稿_注入层/dk.py recv [--apply] [活名 …]
# 收稿跟 entries.py 的按行那一档一样：一行对一行并，哪一行核不过那一行留原样；标题行和 ```` 外头的说明行不动。
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import entries as E  # noqa: E402

DK = os.path.join(E.ROOT, '底卡洗稿')
NL = '\n'
BLK = re.compile(r'^## (#\d+)([^\n]*)\n(?:(?!^## #)[\s\S])*?^````\n([\s\S]*?)^````', re.M)


def load_dk():
    """{#号: (文件, 标题, 正文起, 正文止)}，连同各文件的字"""
    files, idx = {}, {}
    for fn in sorted(os.listdir(DK)):
        if not fn.endswith('.md'):
            continue
        p = os.path.join(DK, fn)
        raw = open(p, encoding='utf-8', newline='').read()
        files[p] = raw
        t = raw.replace('\r\n', NL)
        for m in BLK.finditer(t):
            idx[m.group(1)] = (p, m.group(2).strip(), m.start(3), m.end(3))
    return files, idx


def cmd_cut(prefix, ids, maxhan=3000):
    os.makedirs(E.IN, exist_ok=True)
    files, idx = load_dk()
    jobs = E.load_jobs()
    miss = [i for i in ids if i not in idx]
    if miss:
        print('洗稿层里没有：', miss)
    ids = [i for i in ids if i in idx]
    groups, cur, n = [], [], 0
    for i in ids:
        p, ti, s, e = idx[i]
        body = files[p].replace('\r\n', NL)[s:e]
        h = E.han(body)
        if cur and n + h > maxhan:
            groups.append(cur)
            cur, n = [], 0
        cur.append((i, ti, body))
        n += h
    if cur:
        groups.append(cur)
    for k, g in enumerate(groups):
        name = '%s_%02d' % (prefix, k + 1)
        txt = NL.join('## %s %s\n\n%s' % (i, ti, body.rstrip(NL) + NL) for i, ti, body in g)
        open(os.path.join(E.IN, name + '.md'), 'w', encoding='utf-8', newline=NL).write(txt)
        jobs[name] = {'dk': [i for i, _, _ in g]}
        print(name, len(g), '条', sum(E.han(b) for _, _, b in g), '字')
    json.dump(jobs, open(E.JOBS, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)


def cmd_recv(names, apply):
    os.makedirs(E.RECV, exist_ok=True)
    jobs = E.load_jobs()
    done = json.load(open(E.DONE, encoding='utf-8')) if os.path.exists(E.DONE) else {}
    if not names:
        names = [n for n, j in jobs.items() if 'dk' in j and n not in done and os.path.exists(os.path.join(E.OUT, n + '.md'))]
    for name in names:
        job = jobs[name]
        f = os.path.join(E.OUT, name + '.md')
        if not os.path.exists(f):
            print(name, '没有交稿'); continue
        new = open(f, encoding='utf-8').read().replace('\r\n', NL)
        new = re.sub(r'^````[^\n]*\n', '', new, flags=re.M)
        m = re.search(r'^## 备注[^\n]*\n', new, re.M)
        note = ''
        if m:
            note, new = new[m.end():].strip(), new[:m.start()]
        pos = [(x.start(), x.group(1)) for x in re.finditer(r'^## (#\d+)[^\n]*\n', new, re.M)]
        nb = {}
        for k, (s, i) in enumerate(pos):
            e = pos[k + 1][0] if k + 1 < len(pos) else len(new)
            nb[i] = new[s:e].split(NL, 1)[1]
        md = ['# %s' % name, '']
        changed = kept = whole = 0
        s0 = s1 = 0
        # 一条一条换，换完一条重新量位置（同一个文件里几条的位置会跟着动）
        for i in job['dk']:
            files, idx = load_dk()
            p, ti, s, e = idx[i]
            raw = files[p]
            crlf = '\r\n' in raw
            t = raw.replace('\r\n', NL)
            old = t[s:e]
            md += ['## %s %s' % (i, ti), '']
            if i not in nb:
                md += ['缺　交稿里没有这一条', '']
                whole += 1
                continue
            ol = old.split(NL)
            ix = [k for k, l in enumerate(ol) if l.strip()]
            nl = [l for l in nb[i].split(NL) if l.strip()]
            s0 += sum(old.count(w) for w in E.SLANG)
            if len(ix) != len(nl):
                md += ['✗ 行数 %d→%d，整条留原样' % (len(ix), len(nl)), '']
                s1 += sum(old.count(w) for w in E.SLANG)
                whole += 1
                continue
            for k, y in zip(ix, nl):
                x = ol[k]
                if x.strip() == y.strip():
                    continue
                y = E.fix_colon(x, y)
                bad = E.check_line(x, y, main=True)
                warn = [b for b in bad if b.startswith('△')]
                bad = [b for b in bad if not b.startswith('△')]
                if bad:
                    kept += 1
                    md += ['✗ 这一行留原样：' + '；'.join(bad), '- 原：' + x.strip(), '- 洗：' + y.strip(), '']
                else:
                    changed += 1
                    md += warn + ['- 原：' + x.strip(), '- 洗：' + y.strip(), '']
                    ol[k] = x[:len(x) - len(x.lstrip())] + y.strip()
            body = NL.join(ol)
            s1 += sum(body.count(w) for w in E.SLANG)
            if apply and body != old:
                t = t[:s] + body + t[e:]
                open(p, 'w', encoding='utf-8', newline='').write(t.replace(NL, '\r\n') if crlf else t)
        if note:
            md += ['## 模型的备注', '', note, '']
        print('%s　换 %d 行，留原样 %d 行，整条没换 %d 条；方言腔的词 %d→%d' % (name, changed, kept, whole, s0, s1))
        open(os.path.join(E.RECV, name + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(md))
        if apply:
            done[name] = {'换行': changed, '留原样': kept, '整条没换': whole}
            json.dump(done, open(E.DONE, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    os.chdir(E.ROOT)
    a = sys.argv[1:]
    if a and a[0] == 'cut':
        ids = []
        for x in a[2:]:
            if x.startswith('@'):
                ids += ['#%d' % int(i) for i in json.load(open(x[1:], encoding='utf-8'))]
            elif x.startswith('#'):
                ids.append(x)
        mh = [int(x) for x in a[2:] if x.isdigit()]
        cmd_cut(a[1], ids, mh[0] if mh else 3000)
    elif a and a[0] == 'recv':
        cmd_recv([x for x in a[1:] if not x.startswith('--')], '--apply' in a)
    else:
        print('用法见文件头')
