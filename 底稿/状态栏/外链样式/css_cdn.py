#!/usr/bin/env python3
# 卡的样式挪上图床（11-22）。11-21 外链样式探针在手机上跑通以后做的：卡的样式格（injectStyles，四纪大框里一百五十万字）整份搬到
# 图床仓库 waitlist886-cloud/aldran-img 的 card_css 分支，卡里的样式格只留一行说明，显示正则末尾添一条，在每条回复的末尾插一个
# <link rel="stylesheet">。往后美术和样式加多少都不占卡。
#   python -I -X utf8 底稿/状态栏/外链样式/css_cdn.py <卡.json> <输出的卡.json> [--no-push]
# 先后（四纪大框）：make_four_era_card.py 打出来以后、拷 _原介绍页.json 和 into_card.py 以前跑这一支。
#
# 做的事：
#   1. 样式照平台的规矩加 .custom-styles 作用域（scope.mjs，postcss；第一次在本目录 npm install）。平台只对样式格做这一步，
#      link 载进来的样式它不管，所以先做好，跟原来放在样式格里一个效果（平台拿掉的 @import、@supports 这些也照样拿掉）。
#   2. 照内容的 sha256 起名 aldran_<前十二位>.css，推到 card_css 分支（不强推，旧的文件和提交都留着，发出去的老卡一直取得到），
#      地址钉提交号，清单记在 manifest.json；同一份样式推过了就照清单用原来那个地址，不再推。
#   3. 从 jsDelivr 取一回，大小对上才往下走（也顺带把它预热进 CDN 缓存）。
#   4. 卡：injectStyles 换成一行注释，assistantRegexReplace 末尾添一条（只在前端显示，不进给模型的上下文）：
#      /$/ → 空一行加 <link rel="stylesheet" href="…">。日里的聊天页是虚拟列表，同时挂在页面上的只有视口附近四五行，
#      每条回复各插一份，叠起来也就两三份（11-22 本地量过：五条回复每条一份，样式重算 10ms，只插一份 5ms）。
# 核对：输出的卡跟输入的卡只差 injectStyles、injectStylesSizeBytes 和多出来的那一条正则。
# 12-01 拆电脑、手机两份（底稿/状态栏/手机端_方向稿.md「甲」，用户在日里 iPhone 上用探针卡验过平台留得住 link 上的 media）：
#   整份照旧是电脑那一份（aldran_<sha>.css）；大框/mobile_css.py 从它过滤出手机那一份（aldran_m_<sha>.css，守门、立绘表并纪、无限循环的动画）。
#   两份一回推上去（同一个提交），manifest 各记一条；末一条显示正则插两个 link，各带 media，两条互补，横屏手机（矮屏）归手机：
#     电脑 (min-width:640px) and (min-height:521px)，手机 (max-width:639px),(max-height:520px)
#   --dry：只把两份样式写进 out/、印名字和大小，不推、不写卡（推图床交给主会话跑）。--no-push 照旧（不推，卡里写 NOPUSH）。
# 12-01 前四纪地图页（大框/era_map.py）：一纪一份地图样式 大框/era_map/map_<纪>.css，照样加作用域、照 sha 起名 aldran_map_<纪>_<sha>.css，
#   跟大样式一回推上去；地址填回那一纪「地图页·X」规则替换串里的 @MAPCSS_<纪>@（link 写在地图页里，只在那一纪的局里下载）。
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '大框'))
import mobile_css  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, 'out')
MAN = os.path.join(HERE, 'manifest.json')
REPO = 'waitlist886-cloud/aldran-img'
BRANCH = 'card_css3'   # 12-04 card_css2 也满了（12-01 到 12-03 打了二十来回卡，一回两份三兆），照样换一支；12-01 card_css 攒的旧样式过了 jsDelivr 一个包 50 MB 的线（新推的取不到，回 403 Package size exceeded），另起一个分支；发出去的老卡钉在 card_css 的老提交上照旧取得到。这一支再攒满了照样换 card_css3
MARK = '/* 奥尔德兰：样式在图床'
LINK_RULE_TAG = 'data-aldran-css'
MEDIA_PC = '(min-width:640px) and (min-height:521px)'
MEDIA_M = '(max-width:639px),(max-height:520px)'


def git(cwd, *a, check=True):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if check and r.returncode:
        raise RuntimeError('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-400:]))
    return r


def scope(css):
    os.makedirs(OUTDIR, exist_ok=True)
    src = os.path.join(OUTDIR, '_raw.css')
    dst = os.path.join(OUTDIR, '_scoped.css')
    open(src, 'w', encoding='utf-8', newline='').write(css)
    if not os.path.isdir(os.path.join(HERE, 'node_modules', 'postcss')):
        subprocess.run('npm install --silent', cwd=HERE, shell=True, check=True)
    r = subprocess.run(['node', os.path.join(HERE, 'scope.mjs'), src, dst], capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        raise SystemExit('scope.mjs 失败：' + r.stderr[-800:])
    print('作用域', r.stdout.strip())
    return open(dst, encoding='utf-8', newline='').read()


def push(files):
    """files：{文件名: 字节}，一回提交推上去"""
    tmp = tempfile.mkdtemp(prefix='ghcss_')
    try:
        url = 'https://github.com/%s.git' % REPO
        has = git(tmp, 'ls-remote', '--heads', url, BRANCH).stdout.strip()
        if has:
            git(tmp, 'clone', '-q', '--depth', '1', '--branch', BRANCH, url, 'r')
            wd = os.path.join(tmp, 'r')
        else:
            wd = os.path.join(tmp, 'r')
            os.makedirs(wd)
            git(wd, 'init', '-q')
            git(wd, 'checkout', '-q', '-b', BRANCH)
            with open(os.path.join(wd, '.gitattributes'), 'w', newline='\n') as fh:
                fh.write('* -text\n')      # 文件照原样进库，不换行尾
        for fname, data in files.items():
            with open(os.path.join(wd, fname), 'wb') as fh:
                fh.write(data)
        git(wd, 'add', '-A')
        git(wd, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', 'card_css：%s' % '、'.join(files))
        commit = git(wd, 'rev-parse', 'HEAD').stdout.strip()
        git(wd, 'push', '-q', url, 'HEAD:refs/heads/%s' % BRANCH)
        return commit
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def fetch_check(url, size):
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'aldran-css-check'})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
                ct = r.headers.get('Content-Type', '')
            if len(body) == size:
                print('取到了', len(body), '字节', ct)
                return
            print('大小对不上', len(body), size)
        except Exception as ex:
            print('第', i + 1, '回没取到：', ex)
    raise SystemExit('图床上的样式取不到或者大小不对：' + url)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    src = args[0]
    dst = None if dry else args[1]
    card = json.load(open(src, encoding='utf-8'))
    css = card.get('injectStyles') or ''
    if css.startswith(MARK):
        raise SystemExit('这张卡的样式已经在图床上了')
    rules = card['assistantRegexReplace']
    assert not any(LINK_RULE_TAG in r['replaceString'] for r in rules)
    scoped = scope(css)
    mob, st = mobile_css.mobile(scoped)
    # 12-01 前四纪的地图样式
    mapdir = os.path.join(HERE, '..', '大框', 'era_map')
    maps = {}
    for key in ('moon', 'strife', 'bronze', 'maze'):
        if not any(('@MAPCSS_%s@' % key) in r['replaceString'] for r in rules):
            continue
        data = scope(open(os.path.join(mapdir, 'map_%s.css' % key), encoding='utf-8').read()).encode('utf-8')
        fname = 'aldran_map_%s_%s.css' % (key, hashlib.sha256(data).hexdigest()[:12])
        open(os.path.join(OUTDIR, fname), 'wb').write(data)
        maps[key] = (fname, data)
        print('地图样式', key, fname, len(data), '字节')
    out = {}
    for pre, text in (('aldran_', scoped), ('aldran_m_', mob)):
        data = text.encode('utf-8')
        fname = '%s%s.css' % (pre, hashlib.sha256(data).hexdigest()[:12])
        open(os.path.join(OUTDIR, fname), 'wb').write(data)
        out[fname] = data
    fpc, fm = list(out)
    print('电脑那一份', fpc, len(out[fpc]), '字节；手机那一份', fm, len(out[fm]), '字节', st)
    if dry:
        print('--dry：两份样式写在', OUTDIR, '，没推，没写卡')
        return
    man = json.load(open(MAN, encoding='utf-8')) if os.path.exists(MAN) else {}
    allf = dict(out)
    allf.update({f: d for f, d in maps.values()})
    todo = {f: d for f, d in allf.items() if f not in man}
    if not todo:
        print('两份都推过了')
    elif '--no-push' in sys.argv:
        for f in todo:
            man[f] = {'commit': 'NOPUSH'}
    else:
        commit = push(todo)
        for f, d in todo.items():
            man[f] = {'commit': commit, 'bytes': len(d), 'src_chars': len(css)} if f == fpc else {'commit': commit, 'bytes': len(d), 'from': fpc if f in out else 'era_map'}
        json.dump(man, open(MAN, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
        print('推好了', commit, '、'.join(todo))
    url = {f: 'https://cdn.jsdelivr.net/gh/%s@%s/%s' % (REPO, man[f]['commit'], f) for f in allf}
    for f, d in allf.items():
        if man[f]['commit'] != 'NOPUSH':
            fetch_check(url[f], len(d))
    stub = '%s %s（手机 %s），显示正则的末一条在每条回复末尾插两个 link，各带 media（css_cdn.py，11-22；12-01 拆两份）。原样式 %d 字。 */' % (MARK, url[fpc], url[fm], len(css))
    # 11-24：介绍页开着时平台顶栏、输入框的样子留在卡里（那时还没有回复，link 还没插进来）
    chrome = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '大框', 'platform_chrome.css')
    stub += '\n' + open(chrome, encoding='utf-8').read()
    card['injectStyles'] = stub
    if 'injectStylesSizeBytes' in card:
        card['injectStylesSizeBytes'] = len(stub.encode('utf-8'))
    links = ('<link rel="stylesheet" %s media="%s" href="%s">' % (LINK_RULE_TAG, MEDIA_PC, url[fpc])
             + '<link rel="stylesheet" %s media="%s" href="%s">' % (LINK_RULE_TAG, MEDIA_M, url[fm]))
    for key, (f, d) in maps.items():
        for r in rules:
            r['replaceString'] = r['replaceString'].replace('@MAPCSS_%s@' % key, url[f])
    assert not any('@MAPCSS_' in r['replaceString'] for r in rules), '地图样式的占位没填上'
    rules.append({'regex': '/$/', 'replaceString': '\n\n' + links,
                  'enabled': True, 'messageRole': 'assistant', 'applyMode': 'front-end'})
    old = json.load(open(src, encoding='utf-8'))
    diff = sorted(k for k in set(old) | set(card) if old.get(k) != card.get(k))
    assert set(diff) <= {'injectStyles', 'injectStylesSizeBytes', 'assistantRegexReplace'}, diff
    for r in old['assistantRegexReplace']:
        for key, (f, d) in maps.items():
            r['replaceString'] = r['replaceString'].replace('@MAPCSS_%s@' % key, url[f])
    assert old['assistantRegexReplace'] == rules[:-1]
    json.dump(card, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('ok', dst, os.path.getsize(dst) // 1024, 'KB（原', os.path.getsize(src) // 1024, 'KB）；样式', len(css), '字挪上图床', url[fpc], '手机', url[fm])


if __name__ == '__main__':
    main()
