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
# 12-04 立绘表按纪拆开（用户问网页和手机怎么优化，定了先做这一样）：样式里一半多是“照名字和纪认人”的立绘、神、史诗战的图
#   （four_era_art.py 出的，条条带 :has(.sz-era.era-x)），每一局只用得上这一纪的。split_era 把这些行照纪分成五份，
#   各自加作用域、出手机那一份，再把认纪的那一截换成重复的类名（era_strip，一纪一个文件就不用再认纪；权重比原来高一级，
#   因为这一份的 link 插在回复开头，排在大样式前头，同权重会输给大样式），照 sha 起名 aldran_por_<纪>_<sha>.css、aldran_m_por_<纪>_<sha>.css，
#   跟大样式一回推上去；link 接在「纪元·era-x」那几条规则的替换串后头（认出是哪一纪就插那一纪的两份，各带 media）。
import hashlib
import json
import os
import re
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
BRANCH = 'card_css5'   # 12-23 card_css4 也过了 50 兆（data.jsdelivr.com 回 Package size exceeded），换 card_css5；12-06 card_css3 也满了（59 MB，新推的回 403 Package size exceeded），换 card_css4；12-04 card_css2 也满了（12-01 到 12-03 打了二十来回卡，一回两份三兆），照样换一支；12-01 card_css 攒的旧样式过了 jsDelivr 一个包 50 MB 的线（新推的取不到，回 403 Package size exceeded），另起一个分支；发出去的老卡钉在 card_css 的老提交上照旧取得到。这一支再攒满了照样换 card_css3
MARK = '/* 奥尔德兰：样式在图床'
LINK_RULE_TAG = 'data-aldran-css'
MEDIA_PC = '(min-width:640px) and (min-height:521px)'
MEDIA_M = '(max-width:639px),(max-height:520px)'


ERAS = ['moon', 'strife', 'bronze', 'pre', 'maze']
ERA_ONE = re.compile(r':has\(\.sz-era\.era-(\w+)')
ERA_ANY = re.compile(r':has\(\.sz-era:is\(((?:\.era-\w+,?)+)\)\)')
ERA_ANY_SP = re.compile(r':has\(\.sz-era:is\(((?:\.era-\w+,?)+)\)\) ')


def split_era(css):
    """(留在大样式里的, {纪: 这一纪的立绘那几行})。只挪整行是一条规则的；认不出是哪一纪的留在大样式里"""
    main, era = [], {e: [] for e in ERAS}
    n = 0
    for line in css.split('\n'):
        t = line.strip()
        if ':has(.sz-era' in t and t.count('{') == 1 and t.endswith('}') and not t.startswith('@'):
            m1, m2 = ERA_ONE.search(t), ERA_ANY.search(t)
            es = [m1.group(1)] if m1 else [x[5:] for x in m2.group(1).split(',') if x] if m2 else []
            if es and all(e in era for e in es):
                for e in es:
                    era[e].append(line)
                n += 1
                continue
        main.append(line)
    return '\n'.join(main), {e: '\n'.join(v) for e, v in era.items()}, n


def era_strip(css, e):
    """一纪一份的文件里，认纪的那一截 :has(.sz-era.era-x…) 换成认状态栏前头那枚同级的记号（.sz-eram，显示正则「纪元·旁记」放的）：
    `守门:has(.sz-era.era-x) 后半截` → `守门 .sz-eram.sz-eram.era-x ~ * 后半截`，带年份的把 :is([data-y^=…]) 接在记号上。
    还认纪，是因为样式表整页共用，一段对话里跨了纪、两纪的回复同时挂在页面上时不能串。权重各比原来高一级（见文件头 12-04 那一段）"""
    mark = ' .sz-eram.sz-eram.era-%s' % e
    css, n1 = re.subn(r':has\(\.sz-era\.era-%s(:is\([^()]*\))?\) ' % e, lambda m: mark + (m.group(1) or '') + ' ~ * ', css)
    css, n2 = ERA_ANY_SP.subn(lambda m: mark + ' ~ * ' if ('.era-' + e) in m.group(1).split(',') else m.group(0), css)
    assert '.sz-era.era-' not in css and ':is(.era-' not in css and ':has(.sz-era' not in css, [l[:200] for l in css.split(chr(10)) if '.sz-era.era-' in l or ':is(.era-' in l or ':has(.sz-era' in l][:3]
    return css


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
    css_all = css
    css, era_raw, n_era = split_era(css_all)
    scoped = scope(css)
    mob, st = mobile_css.mobile(scoped)
    eras = {}
    for e in ERAS:
        if not era_raw[e].strip():
            continue
        sc = scope(era_raw[e])
        mb, _ = mobile_css.mobile(sc)
        pair = []
        for pre, text in (('aldran_por_%s_' % e, era_strip(sc, e)), ('aldran_m_por_%s_' % e, era_strip(mb, e))):
            data = text.encode('utf-8')
            fname = '%s%s.css' % (pre, hashlib.sha256(data).hexdigest()[:12])
            open(os.path.join(OUTDIR, fname), 'wb').write(data)
            pair.append((fname, data))
        eras[e] = pair
    print('立绘表照纪拆开：挪出 %d 条，' % n_era + '；'.join('%s %d KB' % (e, len(v[0][1]) // 1024) for e, v in eras.items()))
    era_rules = [r for r in rules if re.search(r'<i class="sz-era era-(\w+)"', r['replaceString'])]
    assert len(era_rules) >= len(eras), '认纪的规则少了'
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
    allf.update({f: d for pair in eras.values() for f, d in pair})
    todo = {f: d for f, d in allf.items() if f not in man}
    if not todo:
        print('两份都推过了')
    elif '--no-push' in sys.argv:
        for f in todo:
            man[f] = {'commit': 'NOPUSH'}
    else:
        commit = push(todo)
        for f, d in todo.items():
            man[f] = {'commit': commit, 'bytes': len(d), 'src_chars': len(css)} if f == fpc else {'commit': commit, 'bytes': len(d), 'from': fpc if f in out else 'era_por' if '_por_' in f else 'era_map'}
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

    def era_links(t):          # 认纪的那几条规则：替换串后头接这一纪的立绘样式（电脑、手机各一份）
        m = re.search(r'<i class="sz-era era-(\w+)"', t)
        if not m or m.group(1) not in eras:
            return t
        (f1, _), (f2, _) = eras[m.group(1)]
        return t + '<link rel="stylesheet" media="%s" href="%s"><link rel="stylesheet" media="%s" href="%s">' % (MEDIA_PC, url[f1], MEDIA_M, url[f2])
    for r in rules:
        r['replaceString'] = era_links(r['replaceString'])
    rules.append({'regex': '/$/', 'replaceString': '\n\n' + links,
                  'enabled': True, 'messageRole': 'assistant', 'applyMode': 'front-end'})
    old = json.load(open(src, encoding='utf-8'))
    diff = sorted(k for k in set(old) | set(card) if old.get(k) != card.get(k))
    assert set(diff) <= {'injectStyles', 'injectStylesSizeBytes', 'assistantRegexReplace'}, diff
    for r in old['assistantRegexReplace']:
        for key, (f, d) in maps.items():
            r['replaceString'] = r['replaceString'].replace('@MAPCSS_%s@' % key, url[f])
        r['replaceString'] = era_links(r['replaceString'])
    assert old['assistantRegexReplace'] == rules[:-1]
    json.dump(card, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('ok', dst, os.path.getsize(dst) // 1024, 'KB（原', os.path.getsize(src) // 1024, 'KB）；样式', len(css_all), '字挪上图床', url[fpc], '手机', url[fm])


if __name__ == '__main__':
    main()
