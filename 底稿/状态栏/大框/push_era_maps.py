#!/usr/bin/env python3
# 12-01 前四纪地图页的底图推图床：底稿/门面/共用/assets/map/ 那六张 webp（世界之书四纪卷用的同一批，3072 宽、不带字），
# 推 waitlist886-cloud/aldran-img 的 st5_map 分支（不强推），地址钉提交号写进 era_map/img.json，era_map.py 照它写样式。
#   python -I -X utf8 底稿/状态栏/大框/push_era_maps.py
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '门面', '共用', 'assets', 'map'))
REPO = 'waitlist886-cloud/aldran-img'
BRANCH = 'st5_map'
NAMES = ['moon_base', 'moon_salvis', 'strife_mid', 'strife_futa', 'bronze', 'maze1001']


def git(cwd, *a):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise SystemExit('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-400:]))
    return r.stdout


tmp = tempfile.mkdtemp(prefix='ghmap_')
try:
    url = 'https://github.com/%s.git' % REPO
    wd = os.path.join(tmp, 'r')
    if git(tmp, 'ls-remote', '--heads', url, BRANCH).strip():
        git(tmp, 'clone', '-q', '--depth', '1', '--branch', BRANCH, url, 'r')
    else:
        os.makedirs(wd)
        git(wd, 'init', '-q')
        git(wd, 'checkout', '-q', '-b', BRANCH)
        open(os.path.join(wd, '.gitattributes'), 'w', newline='\n').write('* -text\n')
    for n in NAMES:
        shutil.copyfile(os.path.join(SRC, n + '.webp'), os.path.join(wd, n + '.webp'))
    git(wd, 'add', '-A')
    if git(wd, 'status', '--porcelain').strip():
        git(wd, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', 'st5_map：前四纪地图页的底图')
        git(wd, 'push', '-q', url, 'HEAD:refs/heads/%s' % BRANCH)
    commit = git(wd, 'rev-parse', 'HEAD').strip()
finally:
    shutil.rmtree(tmp, ignore_errors=True)
base = 'https://cdn.jsdelivr.net/gh/%s@%s' % (REPO, commit)
for n in NAMES:
    size = os.path.getsize(os.path.join(SRC, n + '.webp'))
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request('%s/%s.webp' % (base, n), headers={'User-Agent': 'aldran-map-check'}), timeout=60) as r:
                got = len(r.read())
            if got == size:
                break
        except Exception as ex:
            got = str(ex)
    print(n, size, '取到', got)
os.makedirs(os.path.join(HERE, 'era_map'), exist_ok=True)
json.dump({'base': base, 'branch': BRANCH, 'commit': commit}, open(os.path.join(HERE, 'era_map', 'img.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', base)
