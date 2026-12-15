#!/usr/bin/env python3
# 把门面（外壳和四本书）推上图床仓库（11-15 拼装那一轮）。卡里的介绍页只留一段薄壳，页面、数据和图都从这里取。
#   python -I -X utf8 底稿/门面/共用/deploy_front.py [段名…] [--dry] [--list]
# 一段一个孤立分支（照 底稿/状态栏/comfy/gh_img_up.py 的做法：jsDelivr 一个版本不过 150 MB、单个文件不过 20 MB，这里一段不过 120 MB），
# 地址钉提交号：https://cdn.jsdelivr.net/gh/<仓库>@<提交>/<路径>。内容没变的段跳过。推送走本机 git 的凭据管理器。
# 外壳之外另有大图书馆插图那几段（front_plates_<段>，见下面 PLATE_SEGS）。
# 一本书拆三段：页面和小图（front_<书>）、原画（front_<书>_cg）、档案页的立绘加表情（front_<书>_ps）。迷宫纪的壁画小，留在页面那一段；
# 11-25 起它也有原画那一段（主线各幕的节点原画 assets/cg/ → front_maze_cg），档案图照旧拆 ps、pt 两段。新段的地址跟着 front.json 走，薄壳和外壳照 parts 认，不用改。
# 段里的路径就是页面上写的相对路径（assets/cg/x.webp 在 front_<书>_cg 里也放在 assets/cg/x.webp），外壳照 front.json 里各段的提交号拼地址。
# 推完写 共用/front.json：{"repo", "shell": 提交, "books": {"moon": {"core": 提交, "parts": {"assets/cg/": 提交, "assets/ps/": 提交}}, …}}，
# make_thin.py 照它出薄壳。清单（每段多少文件、多大、内容的哈希）记在 共用/front_manifest.json。
# 这是往公开仓库推：四本书的页面、数据里的字（时代页、卡片、世界之书）都在里头，跟卡的介绍页一样谁都看得到。
import fnmatch
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.normpath(os.path.join(HERE, '..'))
REPO = 'waitlist886-cloud/aldran-img'
CAP = 120 * 1024 * 1024
FILE_CAP = 19 * 1024 * 1024
KEEP_EXT = ('.html', '.js', '.css', '.json', '.webp', '.png', '.jpg', '.svg', '.woff2', '.mp3', '.ogg')
BOOKS = {'moon': '小样_月银纪书', 'strife': '小样_纷争纪书', 'bronze': '小样_山铜纪书', 'maze': '小样_迷宫纪书', 'now': '小样_此刻书'}          # now：此刻，迷宫纪 1001 年（11-24）
SPLIT = {'moon': ['assets/cg/', 'assets/ps/'], 'strife': ['assets/cg/', 'assets/ps/'], 'bronze': ['assets/cg/', 'assets/ps/'], 'maze': ['assets/cg/', 'assets/ps/', 'assets/pt/'], 'now': ['assets/cg/', 'assets/ps/']}          # 此刻 11-25 起档案换衣着，assets/ps/ 另放一段（front_now_ps）；12-13 起 assets/cg/ 也拆出来（整段过了镜像一包 50 兆的线）
# 书的目录里不往上推的：留底的旧页面、单独打开用的壳、拷进来的共用那一份（外壳那一段里有）、书里已经不用的旧图
SKIP = ['index_*.html', 'local.html', 'common/*', '共用/*', 'scenes/*', 'node_modules/*', 'assets/_*', '*/_*',
        'assets/stele/b[0-9][0-9]*.webp',          # 山铜纪改形制以前的旧碑图
        'assets/map/*', 'assets/ui/*']             # 月银纪那一本原来自带的地图和入口图，挪进共用了
# 大图书馆书里的插图（11-24）：共用/assets/lib/plates/<段>/ 一段一个分支（front_plates_<段>），拷进外壳以后的路径是 common/assets/lib/plates/<段>/…，
# 外壳那一段不带它们。段名和哪几个厅在哪一段照 build_lib.py 的 PLATE_SEG。插图那几段先推，推完把各段的提交号写进 common/data/plates_cdn.json，
# 再推外壳（这一份跟着外壳走，library.js 读它把插图的地址换到那一段的提交号上）。只重画了插图也要连外壳一起推、再挪指针。
PLATE_DIR = os.path.join(HERE, 'assets', 'lib', 'plates')
PLATE_SEGS = sorted(d for d in os.listdir(PLATE_DIR) if os.path.isdir(os.path.join(PLATE_DIR, d))) if os.path.isdir(PLATE_DIR) else []
UNITS = {}
for sg in PLATE_SEGS:
    UNITS['front_plates_' + sg] = {'src': '小样_外壳', 'take': ['common/assets/lib/plates/%s/*' % sg], 'skip': ['*/_*']}
# 背景音乐（11-27）：八首 mp3 二十几 MB，另放一段 front_bgm，外壳那一段不带。推完把它的提交号写进 小样_外壳/data/bgm_cdn.json（跟着外壳走，播放器照它换地址）。
UNITS['front_bgm'] = {'src': '小样_外壳', 'take': ['assets/bgm/*'], 'skip': ['*/_*']}
# 前半生树的叶子画（12-05）：assets/bx/leaf_*.webp 照编号分几段（共用/leaf_seg.py），front_leaf_<段>，外壳那一段不带。
#   推完把各段的提交号写进 小样_外壳/data/leaf_cdn.json（跟着外壳走，openTree 照它给树那一页拼地址）。只重画了叶子也要连外壳一起推、再挪指针。
sys.path.insert(0, HERE)
import leaf_seg  # noqa: E402
for sg in leaf_seg.SEGS:
    UNITS['front_leaf_' + sg] = {'src': '小样_外壳', 'take': ['assets/bx/leaf_*'], 'skip': ['*/_*'], 'pick': (lambda s: (lambda rel: leaf_seg.seg_of_file(rel) == s))(sg)}
# 各纪的前半生树页（12-10）：tree/ 下除了 1001 那一页（index.html，载入页预载它）以外的 *.html 另放一段 front_tree，外壳那一段不带。
#   推完把它的提交号写进 小样_外壳/data/tree_cdn.json（跟着外壳走，openTree 开别纪的树时照它换地址）。只改了别纪的树页也要连外壳一起推、再挪指针。
# 12-13 别纪树页的底图（tree/map_<纪>*.webp）也跟着树页进 front_tree：外壳那一段贴着镜像一个包 50 MB 的线，再添底图就过了。
# 留在外壳里的只有 1001 那一页和它的底图 map_now.webp。
_ERA_TREE = lambda rel: rel.startswith('tree/') and rel not in ('tree/index.html', 'tree/map_now.webp')
UNITS['front_tree'] = {'src': '小样_外壳', 'take': ['tree/*'], 'skip': ['*/_*'], 'pick': _ERA_TREE}
UNITS['front_shell'] = {'src': '小样_外壳', 'take': ['index.html', 'shell.js', 'shell.css', 'old1001.html', 'common/*', 'data/*', 'assets/*', 'tree/*'], 'skip': ['local.html', '*/_*', 'common/assets/lib/plates/*', 'assets/bgm/*', 'assets/bx/leaf_*'],
                        'pick': lambda rel: not _ERA_TREE(rel)}
for b, d in BOOKS.items():
    UNITS['front_' + b] = {'src': d, 'take': ['index.html', 'data/*', 'assets/*'], 'skip': SKIP + [p + '*' for p in SPLIT[b]]}
    for p in SPLIT[b]:
        UNITS['front_%s_%s' % (b, p.split('/')[1])] = {'src': d, 'take': [p + '*'], 'skip': ['*/_*']}


def files_of(u):
    base = os.path.join(FRONT, u['src'])
    out = []
    for sub, dirs, fs in os.walk(base):
        for f in fs:
            rel = os.path.relpath(os.path.join(sub, f), base).replace(os.sep, '/')
            if not rel.lower().endswith(KEEP_EXT):
                continue
            if not any(fnmatch.fnmatch(rel, t) for t in u['take']):
                continue
            if any(fnmatch.fnmatch(rel, s) for s in u.get('skip', [])):
                continue
            if u.get('pick') and not u['pick'](rel):
                continue
            assert rel.isascii(), ('路径里有非 ASCII 字符，图床上不放', rel)
            out.append(rel)
    return sorted(out)


def sha1(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def git(cwd, *a):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise RuntimeError('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-600:]))
    return r.stdout.strip()


def write_plates_cdn(man):
    """插图各段的提交号写进 共用/data/plates_cdn.json，再拷一份进 小样_外壳/common/data/（外壳那一段要带上新的这一份）。"""
    parts = {sg: man['front_plates_' + sg]['commit'] for sg in PLATE_SEGS if 'front_plates_' + sg in man}
    lack = [sg for sg in PLATE_SEGS if sg not in parts]
    assert not lack, ('插图这几段还没推过，先推它们：' + '、'.join('front_plates_' + x for x in lack))
    body = json.dumps({'repo': REPO, 'parts': parts}, ensure_ascii=False, indent=1)
    for p in (os.path.join(HERE, 'data', 'plates_cdn.json'), os.path.join(FRONT, '小样_外壳', 'common', 'data', 'plates_cdn.json')):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if old != body:
            open(p, 'w', encoding='utf-8', newline='\n').write(body)
    print('plates_cdn.json', ' '.join('%s=%s' % (k, v[:10]) for k, v in parts.items()))


def write_bgm_cdn(man):
    """背景音乐那一段的提交号写进 小样_外壳/data/bgm_cdn.json（外壳那一段要带上新的这一份）。"""
    assert 'front_bgm' in man, '背景音乐那一段还没推过，先推 front_bgm'
    body = json.dumps({'repo': REPO, 'commit': man['front_bgm']['commit']}, ensure_ascii=False, indent=1)
    p = os.path.join(FRONT, '小样_外壳', 'data', 'bgm_cdn.json')
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    if old != body:
        open(p, 'w', encoding='utf-8', newline='\n').write(body)
    print('bgm_cdn.json', man['front_bgm']['commit'][:10])


def write_leaf_cdn(man):
    """叶子画各段的提交号写进 小样_外壳/data/leaf_cdn.json（外壳那一段要带上新的这一份）。一片叶子画也没有的段不推、不写。"""
    parts = {}
    for sg in leaf_seg.SEGS:
        n = 'front_leaf_' + sg
        if not files_of(UNITS[n]):
            continue
        assert n in man, ('叶子画那一段还没推过，先推它：' + n)
        parts[sg] = man[n]['commit']
    body = json.dumps({'repo': REPO, 'parts': parts}, ensure_ascii=False, indent=1)
    p = os.path.join(FRONT, '小样_外壳', 'data', 'leaf_cdn.json')
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    if old != body:
        open(p, 'w', encoding='utf-8', newline='\n').write(body)
    print('leaf_cdn.json', ' '.join('%s=%s' % (k, v[:10]) for k, v in parts.items()))


def write_tree_cdn(man):
    """别纪树页那一段的提交号写进 小样_外壳/data/tree_cdn.json（外壳那一段要带上新的这一份）。没有别纪的树页就不写。"""
    if not files_of(UNITS['front_tree']):
        return
    assert 'front_tree' in man, '别纪的树页那一段还没推过，先推它：front_tree'
    body = json.dumps({'repo': REPO, 'commit': man['front_tree']['commit']}, ensure_ascii=False, indent=1)
    p = os.path.join(FRONT, '小样_外壳', 'data', 'tree_cdn.json')
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    if old != body:
        open(p, 'w', encoding='utf-8', newline='\n').write(body)
    print('tree_cdn.json', man['front_tree']['commit'][:10])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    bad = [a for a in sys.argv[1:] if a.startswith('--') and a not in ('--dry', '--list')]          # 12-13 不认识的开关直接停：原来 --help 这类会被悄悄丢掉，等于不带参数全推
    assert not bad, ('不认识的开关 %s；只认 --dry、--list，不带段名就是全推' % bad)
    dry, only_list = '--dry' in sys.argv, '--list' in sys.argv
    todo = args or list(UNITS)
    man_path = os.path.join(HERE, 'front_manifest.json')
    man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else {}
    todo = sorted(todo, key=lambda n: 0 if n.startswith(('front_plates_', 'front_leaf_')) or n in ('front_bgm', 'front_tree') else 1)          # 插图、叶子画、背景音乐那几段排在外壳前头
    for name in todo:
        if name == 'front_shell' and PLATE_SEGS and not (dry or only_list):
            write_plates_cdn(man)
        if name == 'front_shell' and not (dry or only_list):
            write_bgm_cdn(man)
            write_leaf_cdn(man)
            write_tree_cdn(man)
        u = UNITS[name]
        base = os.path.join(FRONT, u['src'])
        fs = files_of(u)
        if not fs and name.startswith('front_leaf_'):
            print('%-18s 一片叶子画也没有，跳过' % name)
            continue
        size = sum(os.path.getsize(os.path.join(base, f)) for f in fs)
        big = [f for f in fs if os.path.getsize(os.path.join(base, f)) > FILE_CAP]
        assert not big, ('单个文件过 19 MB', big[:5])
        assert size <= CAP, ('%s 这一段 %.0f MB，过了 120 MB，要再拆' % (name, size / 1048576))
        assert fs, name + ' 一个文件也没有'
        need = {'front_shell': ['index.html', 'shell.js', 'shell.css', 'old1001.html', 'common/codex.js', 'common/codex.css', 'common/data/wb.json', 'data/build.json', 'data/bgm.json'], 'front_bgm': ['assets/bgm/gate.mp3'], 'front_tree': []}.get(name, ['index.html'] if name.count('_') == 1 else [])
        lack = [f for f in need if f not in fs]
        assert not lack, ('%s 少了要紧的文件（old1001.html 是 make_old1001.py 出的，common/ 是 sync.py 拷的）' % name, lack)
        h = hashlib.sha1()
        for f in fs:
            h.update(f.encode() + b'\0' + sha1(os.path.join(base, f)).encode() + b'\n')
        digest = h.hexdigest()
        line = '%-18s %4d 个文件 %6.1f MB' % (name, len(fs), size / 1048576)
        if only_list:
            print(line)
            for f in fs:
                print('     ', f)
            continue
        if man.get(name, {}).get('hash') == digest:
            print(line, ' 没变，跳过', man[name]['commit'][:10])
            continue
        if dry:
            print(line, ' 要推（--dry 不推）')
            continue
        tmp = tempfile.mkdtemp(prefix='front_')
        try:
            # 12-07：只传这一段里变了的文件（照 状态栏/comfy/gh_img_up.py 同一回的改法）。这一段上回推的提交先不带文件取回来，
            # 内容没变的照仓库里那一份记进新提交。原来每回整段重传，外壳那一段四十几兆，这条线路上传慢，会回 HTTP 408 断掉。
            import subprocess
            git(tmp, 'init', '-q')
            git(tmp, 'config', 'core.autocrlf', 'false')          # 文件原样进库（不然 Windows 上带回车的文本会被改成不带的，图床上的大小就跟本地对不上）
            git(tmp, 'remote', 'add', 'origin', 'https://github.com/%s.git' % REPO)
            git(tmp, 'config', 'remote.origin.promisor', 'true')
            git(tmp, 'config', 'remote.origin.partialclonefilter', 'blob:none')
            git(tmp, 'config', 'extensions.partialClone', 'origin')
            there = set()
            try:
                git(tmp, 'fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', name)
                there.update(l.split('\t', 1)[0].split()[2] for l in git(tmp, 'ls-tree', '-r', 'FETCH_HEAD').splitlines())
            except RuntimeError:
                pass          # 头一回推这一段
            # 喂给 git 的清单一律用字节（文本模式在 Windows 上把换行变成回车换行，git 会把带回车的文件名悄悄跳过）
            r = subprocess.run(['git', 'hash-object', '--stdin-paths'], cwd=tmp, input='\n'.join(os.path.abspath(os.path.join(base, f)) for f in fs).encode('utf-8'), capture_output=True)
            assert r.returncode == 0, r.stderr[-300:]
            blobs = dict(zip(fs, r.stdout.decode('ascii').split()))
            assert len(blobs) == len(fs), (len(blobs), len(fs))
            fresh = [f for f in fs if blobs[f] not in there]
            for f in fresh:
                assert git(tmp, 'hash-object', '-w', os.path.abspath(os.path.join(base, f))) == blobs[f]
            r = subprocess.run(['git', 'update-index', '--add', '--index-info'], cwd=tmp, input=''.join('100644 %s\t%s\n' % (blobs[f], f.replace(os.sep, '/')) for f in fs).encode('utf-8'), capture_output=True)
            assert r.returncode == 0, r.stderr[-300:]
            tree = git(tmp, 'write-tree', '--missing-ok')
            listed = git(tmp, '-c', 'core.quotepath=false', 'ls-tree', '-r', '--name-only', tree).splitlines()
            assert sorted(listed) == sorted(f.replace(os.sep, '/') for f in fs), ('目录里的文件对不上，不推', len(listed), len(fs))
            commit = git(tmp, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit-tree', tree, '-m', '%s：%d 个文件' % (name, len(fs)))
            print('%-18s 要真传的 %d 个文件' % (name, len(fresh)), flush=True)
            git(tmp, '-c', 'http.postBuffer=209715200', 'push', '-q', '--force', 'origin', '%s:refs/heads/%s' % (commit, name))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        man[name] = {'commit': commit, 'hash': digest, 'files': len(fs), 'bytes': size}
        json.dump(man, open(man_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(line, ' 推好了', commit[:10])
    if only_list or dry:
        return
    if all(('front_' + b) in man for b in BOOKS) and 'front_shell' in man:
        cfg = {'repo': REPO, 'shell': man['front_shell']['commit'], 'books': {}}
        for b in BOOKS:
            cfg['books'][b] = {'core': man['front_' + b]['commit'], 'parts': {p: man['front_%s_%s' % (b, p.split('/')[1])]['commit'] for p in SPLIT[b] if ('front_%s_%s' % (b, p.split('/')[1])) in man}}
        fp = os.path.join(HERE, 'front.json')
        prev = json.load(open(fp, encoding='utf-8')) if os.path.exists(fp) else {}
        same = all(prev.get(k) == cfg[k] for k in cfg)
        # n：这一份是哪一刻的（各段的提交号变了才往前走）。卡里的薄壳和图床上的指针（push_ptr.py）都带着它，薄壳只认比自己新的指针
        cfg['n'] = prev.get('n', 0) if same and prev.get('n') else int(__import__('time').time())
        if prev.get('g'):
            cfg['g'] = prev['g']          # 指针是第几代：push_ptr.py 管着（推的时候才往前走），这里只是别把它弄丢
        json.dump(cfg, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('front.json 写好了' + ('（没变）' if same else '（变了，推完预取过以后跑 push_ptr.py 把指针挪过去）'))


if __name__ == '__main__':
    main()
