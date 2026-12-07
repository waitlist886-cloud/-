#!/usr/bin/env python3
# 11-07 晚：ImgBB 从 15:02 UTC 起一直限流，用户回“那可能直接github吧，反正公开也没什么”。图放进 GitHub 的公开仓库，走 jsDelivr 取。
# jsDelivr 的限制（它的 README）：GitHub 上单个文件不过 20 MB，一个包（仓库的一个版本）不过 150 MB。所以一套图一个孤立分支，
# 大的照文件名顺序切成几段，一段不过 120 MB；地址钉在那一段的提交上（jsDelivr 对提交号永久缓存，分支名只缓存 12 个钟头）：
#   https://cdn.jsdelivr.net/gh/<仓库>@<提交号>/<文件名>
# 清单写 out/图床/gh_<套>.json（文件名 → sha1、size、url、commit），跟 imgbb_*.json 一个样子，用 url 那一栏。
# 推送走本机 git 的凭据管理器（跟主仓库一样），不经手密码和令牌。仓库要用户先在 GitHub 上建好（公开、空的）。
# 用法：python gh_img_up.py <套> <图目录> [--repo waitlist886-cloud/aldran-img] [--dry] [--cap=45 一段几兆] [--redo 清单对得上也重推]
#   推完跑 gh_warm.py <套>：照清单把每个文件从镜像取一遍，合计不对的 0 才算推好。
#   套用 ASCII 名字（1001、strife、bronze、pre、salvis、zhuguo、moonepic、epic、gods），当分支名；已经推过、内容没变的段跳过。
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', '图床')
FILE_CAP = 19 * 1024 * 1024
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = {a.split('=')[0]: (a.split('=', 1)[1] if '=' in a else True) for a in sys.argv[1:] if a.startswith('--')}
# 12-07：jsDelivr 现在一个包（一个提交）过了 50 MB 就回 403（Package size exceeded the configured limit of 50 MB），不是每个文件都拒，
# 取到过的照给、没取过的多半被拒。1001 那一套 12-06 添了三十八位以后是 58 MB，抽查十三张有两张被拒。一段的上限从 120 MB 改成 45 MB（--cap=兆 可改），
# 过了线的套会分成 <套>_1、<套>_2 几个分支。推完跑 gh_warm.py <套> 核一遍。
CAP = int(float(opt.get('--cap', 45)) * 1024 * 1024)
SET, SRC = args[0], args[1]
REPO = opt.get('--repo', 'waitlist886-cloud/aldran-img')
DRY = '--dry' in opt
assert SET.isascii() and SET.replace('_', '').isalnum(), '套名用 ASCII：' + SET


def sha1(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def git(cwd, *a):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise RuntimeError('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-400:]))
    return r.stdout.strip()


files = sorted(f for f in os.listdir(SRC) if os.path.isfile(os.path.join(SRC, f)) and f.endswith('.webp') and not f.startswith(('.', '_')))   # 只传烘好的图，查图时留在目录里的拼图不传
big = [f for f in files if os.path.getsize(os.path.join(SRC, f)) > FILE_CAP]
assert not big, ('单个文件过 19 MB，jsDelivr 不给', big[:5])
chunks, cur, size = [], [], 0
for f in files:
    s = os.path.getsize(os.path.join(SRC, f))
    if cur and size + s > CAP:
        chunks.append(cur)
        cur, size = [], 0
    cur.append(f)
    size += s
if cur:
    chunks.append(cur)
man_path = os.path.join(OUT, 'gh_%s.json' % SET)
man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else {}
print('== %s：%d 张，%.0f MB，分 %d 段' % (SET, len(files), sum(os.path.getsize(os.path.join(SRC, f)) for f in files) / 1048576, len(chunks)))
for n, part in enumerate(chunks, 1):
    branch = SET if len(chunks) == 1 else '%s_%d' % (SET, n)
    sums = {f: sha1(os.path.join(SRC, f)) for f in part}
    if '--redo' not in opt and all(man.get(f, {}).get('sha1') == sums[f] and man[f].get('branch') == branch for f in part):   # --redo：清单对得上也重推（上一回推坏了的时候）
        print('   %s 没变，跳过' % branch)
        continue
    if DRY:
        print('   %s：%d 张（--dry 不推）' % (branch, len(part)))
        continue
    tmp = tempfile.mkdtemp(prefix='ghimg_')
    try:
        # 12-07：只传仓库里还没有的图。这一套上回推的提交先不带图取回来（--filter=blob:none，只有提交和目录），
        # 图的内容没变的照它在仓库里的那一份记进新提交，不用再传；只有改过的、新添的才真传。
        # 原来每回新开一个空仓库整段重传，这条线路上传慢，四十几兆的一段回回 HTTP 408 断掉；换分段、只改几张图的时候现在几秒就推完。
        url = 'https://github.com/%s.git' % REPO
        git(tmp, 'init', '-q')
        git(tmp, 'remote', 'add', 'origin', url)
        git(tmp, 'config', 'remote.origin.promisor', 'true')
        git(tmp, 'config', 'remote.origin.partialclonefilter', 'blob:none')
        git(tmp, 'config', 'extensions.partialClone', 'origin')
        # 仓库里这一套已经有的图：这一套的各个分支（<套>、<套>_n）和留着的旧提交（keep_<套>…）的尖上那一个提交，加上清单里记的提交
        there = set()
        tips = {}
        for l in git(tmp, 'ls-remote', 'origin').splitlines():
            h, ref = l.split('\t', 1)
            name = ref.replace('refs/heads/', '')
            if name == SET or name.startswith((SET + '_', 'keep_' + SET + '_')):
                tips[h] = name
        for v in man.values():
            if isinstance(v, dict) and v.get('commit'):
                tips.setdefault(v['commit'], '清单')
        for old in sorted(tips):
            try:
                git(tmp, 'fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', old)
                there.update(l.split('\t', 1)[0].split()[2] for l in git(tmp, 'ls-tree', '-r', old).splitlines())
            except RuntimeError as e:
                print('   %s 的提交 %s 取不回来（%s）' % (tips[old], old[:10], str(e)[-80:]))
        # 喂给 git 的清单一律用字节：Windows 上按文本喂，换行会变成回车换行，git 把带回车的文件名当成非法路径悄悄跳过（12-07 头一回就这样推上去十几个空提交）
        r = subprocess.run(['git', 'hash-object', '--stdin-paths'], cwd=tmp, input='\n'.join(os.path.abspath(os.path.join(SRC, f)) for f in part).encode('utf-8'),
                           capture_output=True)
        assert r.returncode == 0, r.stderr[-300:]
        blobs = dict(zip(part, r.stdout.decode('ascii').split()))
        assert len(blobs) == len(part), (len(blobs), len(part))
        fresh = [f for f in part if blobs[f] not in there]
        for f in fresh:
            assert git(tmp, 'hash-object', '-w', os.path.abspath(os.path.join(SRC, f))) == blobs[f]
        r = subprocess.run(['git', 'update-index', '--add', '--index-info'], cwd=tmp, input=''.join('100644 %s\t%s\n' % (blobs[f], f) for f in part).encode('utf-8'),
                           capture_output=True)
        assert r.returncode == 0, r.stderr[-300:]
        tree = git(tmp, 'write-tree', '--missing-ok')
        listed = git(tmp, 'ls-tree', '-r', '--name-only', tree).splitlines()
        assert sorted(listed) == sorted(part), ('目录里的文件对不上，不推', len(listed), len(part))
        commit = git(tmp, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit-tree', tree, '-m', '%s：%d 张' % (branch, len(part)))
        print('   %s：%d 张里要真传的 %d 张' % (branch, len(part), len(fresh)), flush=True)
        for k in range(3):   # 断了再试两回
            try:
                git(tmp, '-c', 'http.postBuffer=209715200', 'push', '-q', '--force', 'origin', '%s:refs/heads/%s' % (commit, branch))
                break
            except RuntimeError:
                if k == 2:
                    raise
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for f in part:
        man[f] = {'sha1': sums[f], 'size': str(os.path.getsize(os.path.join(SRC, f))), 'branch': branch, 'commit': commit,
                  'url': 'https://cdn.jsdelivr.net/gh/%s@%s/%s' % (REPO, commit, f)}
    os.makedirs(OUT, exist_ok=True)
    json.dump(man, open(man_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('   %s 推好了：%d 张，提交 %s' % (branch, len(part), commit[:10]))
print('清单', man_path, len(man), '条')
