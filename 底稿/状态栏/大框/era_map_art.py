#!/usr/bin/env python3
# 12-02 前四纪地图页的地标原画：给每一处地点留一个原画位（跟 1001 那一张一样，点开地标，卡片左边出一张 16:9 的画）。
#   python -I -X utf8 底稿/状态栏/大框/era_map_art.py list            出画单（底稿/地图/原画_四纪/画单_<纪名>.tsv、画单.md），编号定了就不再变
#   <带 PIL 的 python> 底稿/状态栏/大框/era_map_art.py push           收图、转 webp、推图床 st5_map 分支 art/ 底下，写 era_map/art.json
#   然后照旧 era_map.py <全本卡> 重出样式（读 art.json，有图的地点挂 --art、--ad:block），再打卡。
# 放图：底稿/地图/原画_四纪/<纪名>/ 底下，文件名写编号或者地名都认（m012.png、神渡城.png、m012_神渡城.png），png、jpg、webp 都行。
#   同一处放了几张，取文件名排在前头的那一张。图不进库（.gitignore），只进图床。
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ART = os.path.join(ROOT, '底稿', '地图', '原画_四纪')
OUT = os.path.join(HERE, 'era_map')
REPO = 'waitlist886-cloud/aldran-img'
BRANCH = 'st5_map'
ERAS = [('moon', '月银纪', 'm'), ('strife', '纷争纪', 's'), ('bronze', '山铜纪', 'b'), ('maze', '迷宫纪前传', 'q')]
KN = {'capital': '巨城', 'city': '城与港', 'town': '镇与村', 'danger': '迷宫遗迹与险地', 'holy': '圣地与塔', 'geo': '山川与路'}


def tier(p):
    if p['z'] == 'capital' or (p['main'] and p['z'] != 'geo'):
        return '一'
    if p['main']:
        return '二'
    return '三'


def load_list(ji):
    f = os.path.join(ART, '画单_%s.tsv' % ji)
    if not os.path.exists(f):
        return []
    return list(csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'))


def cmd_list():
    os.makedirs(ART, exist_ok=True)
    md = ['# 前四纪地图页的地标原画画单（era_map_art.py list 出的）', '',
          '画好的图放进 `底稿/地图/原画_四纪/<纪名>/`，文件名写编号或地名（`m012.png`、`神渡城.png` 都认），16:9，跟 1001 年那批一个尺寸（1456×816 上下）。',
          '放好以后跑 `era_map_art.py push`，再重出样式、打卡。先画「一」档（巨城和主要的城镇圣地遗迹），再二档（主要的山川），三档是次要的地方，可以不画。', '']
    for key, ji, pre in ERAS:
        pins = json.load(open(os.path.join(OUT, 'map_%s.json' % key), encoding='utf-8'))['pins']
        old = {r['名字']: r for r in load_list(ji)}
        n = max([int(r['编号'][1:]) for r in old.values()] or [0])
        rows = []
        for p in pins:
            r = old.get(p['n'])
            if r:
                pid = r['编号']
            else:
                n += 1
                pid = '%s%03d' % (pre, n)
            yr = '%d–%d' % (p['a'], p['b'])
            rows.append({'编号': pid, '名字': p['n'], '档': tier(p), '类': p['k'], '图例': KN[p['z']], '主次': '主要' if p['main'] else '次要', '年份': yr, '在哪里': p['d']})
        rows.sort(key=lambda r: ('一二三'.index(r['档']), r['编号']))
        with open(os.path.join(ART, '画单_%s.tsv' % ji), 'w', encoding='utf-8', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter='\t')
            w.writeheader()
            w.writerows(rows)
        os.makedirs(os.path.join(ART, ji), exist_ok=True)
        cnt = {t: sum(1 for r in rows if r['档'] == t) for t in '一二三'}
        md += ['## %s（%d 处：一档 %d、二档 %d、三档 %d）' % (ji, len(rows), cnt['一'], cnt['二'], cnt['三']), '',
               '| 编号 | 名字 | 档 | 类 | 年份 | 在哪里 |', '|---|---|---|---|---|---|']
        md += ['| %s | %s | %s | %s | %s | %s |' % (r['编号'], r['名字'], r['档'], r['类'], r['年份'], r['在哪里'].replace('|', '｜')) for r in rows if r['档'] != '三']
        md += ['', '三档 %d 处见 `画单_%s.tsv`。' % (cnt['三'], ji), '']
        print(ji, len(rows), cnt)
    open(os.path.join(ART, '画单.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')


def git(cwd, *a):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise SystemExit('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-400:]))
    return r.stdout


def cmd_push():
    from PIL import Image
    found = {}
    for key, ji, pre in ERAS:
        rows = load_list(ji)
        by_id = {r['编号']: r for r in rows}
        by_name = {r['名字']: r for r in rows}
        d = os.path.join(ART, ji)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            stem, ext = os.path.splitext(fn)
            if ext.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
                continue
            m = re.match(r'^([msbq]\d{3})', stem)
            r = by_id.get(m.group(1)) if m else by_name.get(stem)
            if not r:
                print('认不出是哪一处，跳过：', ji, fn)
                continue
            if (key, r['名字']) in found:
                continue
            im = Image.open(os.path.join(d, fn)).convert('RGB')
            w = 1280
            im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, 'WEBP', quality=82, method=6)
            found[(key, r['名字'])] = (r['编号'], buf.getvalue())
    if not found:
        raise SystemExit('一张图也没有')
    tmp = tempfile.mkdtemp(prefix='ghmapart_')
    try:
        url = 'https://github.com/%s.git' % REPO
        git(tmp, 'clone', '-q', '--depth', '1', '--branch', BRANCH, url, 'r')
        wd = os.path.join(tmp, 'r')
        os.makedirs(os.path.join(wd, 'art'), exist_ok=True)
        for (key, name), (pid, data) in found.items():
            open(os.path.join(wd, 'art', pid + '.webp'), 'wb').write(data)
        git(wd, 'add', '-A')
        if git(wd, 'status', '--porcelain').strip():
            git(wd, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', 'st5_map：前四纪地标原画 %d 张' % len(found))
            git(wd, 'push', '-q', url, 'HEAD:refs/heads/%s' % BRANCH)
        commit = git(wd, 'rev-parse', 'HEAD').strip()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    base = 'https://cdn.jsdelivr.net/gh/%s@%s/art/' % (REPO, commit)
    out = {}
    for (key, name), (pid, data) in found.items():
        out.setdefault(key, {})[name] = base + pid + '.webp'
    json.dump(out, open(os.path.join(OUT, 'art.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('推了', len(found), '张', base, {k: len(v) for k, v in out.items()})


if __name__ == '__main__':
    {'list': cmd_list, 'push': cmd_push}[sys.argv[1]]()
