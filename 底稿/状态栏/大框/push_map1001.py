#!/usr/bin/env python3
# 12-03 1001 年地图页的图搬到自己的图床：底图原来挂在美团的图床上，140 处地标原画挂在 imgur、ibb、ax1x 上。
# 玩家截图里地图只剩点、没有底图；imgur 在国内本来就取不到。都搬到 aldran-img 的 st6_map1001 分支，走 jsDelivr。
#   <带 PIL 的 python> 底稿/状态栏/大框/push_map1001.py      推图、写 map1001_img.json（原地址 → 图床地址）
# modules_css.py 出 1001 地图样式时照 map1001_img.json 换地址；map_data.json 不动（门面那几份数据也读它）。
# imgur 那 136 张用门面此刻那一本取下来的副本（小样_此刻书/assets/mp/<imgur 键>.webp），别的现取。
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MP = os.path.join(ROOT, '底稿', '门面', '小样_此刻书', 'assets', 'mp')
REPO = 'waitlist886-cloud/aldran-img'
BRANCH = 'st6_map1001'


def git(cwd, *a):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise SystemExit('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-400:]))
    return r.stdout


def fetch(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=90).read()


def main():
    d = json.load(open(os.path.join(HERE, 'map_data.json'), encoding='utf-8'))
    urls = sorted(set(re.findall(r'https?://[^"\\ ]+', json.dumps(d, ensure_ascii=False))))
    tmp = tempfile.mkdtemp(prefix='ghmap1001_')
    names = {}
    try:
        wd = os.path.join(tmp, 'r')
        os.makedirs(wd)
        git(wd, 'init', '-q')
        git(wd, 'checkout', '-q', '-b', BRANCH)
        n_local = n_net = 0
        for u in urls:
            m = re.search(r'imgur\.com/([A-Za-z0-9]+)\.', u)
            if u == d['img']:
                name = 'base1001.webp'
                im = Image.open(io.BytesIO(fetch(u))).convert('RGB')
                im.save(os.path.join(wd, name), 'WEBP', quality=86, method=6)
                n_net += 1
            elif m and os.path.exists(os.path.join(MP, m.group(1) + '.webp')):
                name = m.group(1) + '.webp'
                shutil.copyfile(os.path.join(MP, name), os.path.join(wd, name))
                n_local += 1
            else:
                name = 'x%02d.webp' % len([v for v in names.values() if v.startswith('x')])
                im = Image.open(io.BytesIO(fetch(u))).convert('RGB')
                if im.width > 1280:
                    im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
                im.save(os.path.join(wd, name), 'WEBP', quality=80, method=6)
                n_net += 1
            names[u] = name
        git(wd, 'add', '-A')
        git(wd, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', '1001 年地图页的底图和地标原画 %d 张' % len(names))
        git(wd, 'push', '-q', '-f', 'https://github.com/%s.git' % REPO, 'HEAD:refs/heads/%s' % BRANCH)
        commit = git(wd, 'rev-parse', 'HEAD').strip()
        size = sum(os.path.getsize(os.path.join(wd, f)) for f in os.listdir(wd) if f.endswith('.webp'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    base = 'https://cdn.jsdelivr.net/gh/%s@%s/' % (REPO, commit)
    out = {'commit': commit, 'branch': BRANCH, 'map': {u: base + n for u, n in names.items()}}
    json.dump(out, open(os.path.join(HERE, 'map1001_img.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('推了 %d 张（本地副本 %d、现取 %d），%.1f MB，%s' % (len(names), n_local, n_net, size / 1048576, base))


if __name__ == '__main__':
    main()
