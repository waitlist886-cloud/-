#!/usr/bin/env python3
# 模组版本对照：照库里每一版模组文件，列出它往页面里插的样式文件名，写成 out/发布卡_四纪大框/DLC/模组版本对照.md。
# 用处：玩家说模组不好使，请他把那一条回复的页面复制下来（开头几行就是各模组的 <link>），照文件名对这张表，就知道他装的是哪一版。
# 日里的模组发了新版，玩家手里已经装着的那一版不会自己换（11-24 探针），旧版的毛病要请玩家重新装一回。
#   python -I -X utf8 tools/mod_versions.py        往后发了模组新版（提交以后）重跑一回
import io
import os
import re
import subprocess

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DLC = 'out/发布卡_四纪大框/DLC/'
OUT = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC', '模组版本对照.md')


def git(*a):
    return subprocess.run(['git', '-c', 'core.quotepath=false', *a], cwd=ROOT, capture_output=True).stdout.decode('utf-8', 'replace')


def key(v):
    m = re.match(r'(\d\d)-(\d\d)([a-z]?)', v)
    return (m.group(1), m.group(2), m.group(3)) if m else (v,)


def main():
    names = sorted({l.strip() for l in git('log', '--all', '--pretty=format:', '--name-only', '--', DLC).splitlines()
                    if '模组_' in l and l.endswith('.json') and '本地测' not in l})
    rows = {}
    for f in names:
        m = re.match(r'.*奥尔德兰模组_(.+?)_(\d\d-\d\d[a-z]?)\.json$', f)
        c = git('log', '--all', '--pretty=%h', '--diff-filter=A', '-1', '--', f).strip()
        if not m or not c:
            continue
        css = sorted(set(re.findall(r'aldran_[a-z]+(?:_[a-z]+)?_[0-9a-f]{12}\.css', git('show', c + ':' + f))))
        rows.setdefault(m.group(1), []).append((m.group(2), css))
    # 目录里新出、还没提交的那一份也列上（照盘上的文件读）
    for f in os.listdir(os.path.join(ROOT, DLC)):
        m = re.match(r'奥尔德兰模组_(.+?)_(\d\d-\d\d[a-z]?)\.json$', f)
        if m and m.group(2) not in [v for v, _ in rows.get(m.group(1), [])]:
            body = io.open(os.path.join(ROOT, DLC, f), encoding='utf-8').read()
            rows.setdefault(m.group(1), []).append((m.group(2), sorted(set(re.findall(r'aldran_[a-z]+(?:_[a-z]+)?_[0-9a-f]{12}\.css', body)))))
    # 现行：目录里眼下这一卷版本最新的那一份（目录里另有几份会话以前留下、没提交的旧文件，不算）
    have = {}
    for f in os.listdir(os.path.join(ROOT, DLC)):
        m = re.match(r'奥尔德兰模组_(.+?)_(\d\d-\d\d[a-z]?)\.json$', f)
        if m:
            have.setdefault(m.group(1), []).append(m.group(2))
    now = {n: max(v, key=key) for n, v in have.items()}
    out = ['# 模组版本对照', '',
           '玩家说某个模组不好使，先看他装的是哪一版：请他把那一条回复的页面复制下来（或者在浏览器里看那一条回复开头的几行），'
           '里头 `<link rel="stylesheet" data-aldran-…>` 的文件名照下表对。日里的模组发了新版，玩家手里已经装着的那一版不会自己换，'
           '旧版的毛病要请他把旧的卸了、重新装一回新版。', '',
           '由 `tools/mod_versions.py` 照库里的历史生成，发了新版（提交以后）重跑一回。末一列写“现行”的是目录里眼下那一份。', '']
    for name in sorted(rows):
        out += ['## ' + name, '', '| 版本 | 样式文件 | |', '|---|---|---|']
        vs = sorted(rows[name], key=lambda r: key(r[0]))
        for ver, css in vs:
            same = [v for v, c in vs if c == css and v != ver]
            note = ('现行' if now.get(name) == ver else '') + (('（样式跟 %s 一样，世界书不同）' % '、'.join(same)) if same else '')
            shown = '<br>'.join('`%s`' % c for c in css) if len(css) <= 2 else '`%s` 等 %d 个（一纪一份）' % (css[0], len(css))
            out.append('| %s | %s | %s |' % (ver, shown, note))
        out.append('')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    print(OUT, sum(len(v) for v in rows.values()), '版')


if __name__ == '__main__':
    main()
