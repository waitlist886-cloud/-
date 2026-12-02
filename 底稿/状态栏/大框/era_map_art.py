#!/usr/bin/env python3
# 12-02 前四纪地图页的地标原画：给每一处地点留一个原画位（跟 1001 那一张一样，点开地标，卡片左边出一张 16:9 的画）。
#   python -I -X utf8 底稿/状态栏/大框/era_map_art.py list            出画单（底稿/地图/原画_四纪/画单_<纪名>.tsv、画单.md），编号定了就不再变
#   <带 PIL 的 python> 底稿/状态栏/大框/era_map_art.py push           收图、转 webp、推图床 st5_map 分支 art/ 底下，写 era_map/art.json
#   python -I -X utf8 底稿/状态栏/大框/era_map_art.py pull <链接.json>  照 {编号: 图床链接} 把图取到 <纪名>/<编号>.<ext>（链接是用户在出图页面里贴的，
#                                                                    主会话拿 ArtifactData 读 imgs 那一集存成 json；取过没变的跳过），取完再 push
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


def has_bars(path):
    try:
        from PIL import Image
        im = Image.open(path)
        g = im.convert('L')
        w, h = g.size
        xs = range(0, w, max(1, w // 60))
        return int(all(max(g.getpixel((x, y)) for x in xs) < 14 for y in (2, 8, h - 9, h - 3)))
    except Exception:
        return 0


def trim_bars(im):
    # 12-02 Midjourney 有几张自己带了上下黑边（宽银幕那种），地图卡上是一条黑带：整行近乎全黑的从上下剪掉，再居中裁回 16:9
    g = im.convert('L')
    w, h = g.size
    xs = range(0, w, max(1, w // 80))

    def dark(y):
        return max(g.getpixel((x, y)) for x in xs) < 14
    t = 0
    while t < h // 4 and dark(t):
        t += 1
    b = 0
    while b < h // 4 and dark(h - 1 - b):
        b += 1
    if t > 3 or b > 3:
        im = im.crop((0, t, w, h - b))
        w, h = im.size
        nw = round(h * 16 / 9)
        if nw < w:
            x0 = (w - nw) // 2
            im = im.crop((x0, 0, x0 + nw, h))
    return im


def cmd_push():
    # 12-03 一纪一个孤立分支（前传一档单独一支）：960 张 webp 合起来一百多 MB，jsDelivr 一个分支过了 50 MB 取不到（card_css 撞过）。
    # 每回把本地这一支的图整支重推（图在 底稿/地图/原画_四纪/<纪名>/，不进库），art.json 里各支钉各自的提交号。
    from PIL import Image
    groups = {}
    for key, ji, pre in ERAS:
        rows = load_list(ji)
        by_id = {r['编号']: r for r in rows}
        by_name = {r['名字']: r for r in rows}
        d = os.path.join(ART, ji)
        if not os.path.isdir(d):
            continue
        seen = set()
        for fn in sorted(os.listdir(d)):
            stem, ext = os.path.splitext(fn)
            if ext.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
                continue
            m = re.match(r'^([msbq]\d{3})', stem)
            r = by_id.get(m.group(1)) if m else by_name.get(stem)
            if not r:
                print('认不出是哪一处，跳过：', ji, fn)
                continue
            if r['名字'] in seen:
                continue
            seen.add(r['名字'])
            im = trim_bars(Image.open(os.path.join(d, fn)).convert('RGB'))
            w = 1280
            im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, 'WEBP', quality=80, method=6)
            br = 'st5_art_%s%s' % (key, '1' if key == 'maze' and r['档'] == '一' else ('2' if key == 'maze' else ''))
            groups.setdefault(br, []).append((key, r['名字'], r['编号'], buf.getvalue()))
    if not groups:
        raise SystemExit('一张图也没有')
    out = {}
    url = 'https://github.com/%s.git' % REPO
    for br, items in sorted(groups.items()):
        size = sum(len(x[3]) for x in items)
        assert size < 48 * 1048576, ('这一支过了 48 MB，要再拆', br, size)
        tmp = tempfile.mkdtemp(prefix='ghmapart_')
        try:
            wd = os.path.join(tmp, 'r')
            os.makedirs(os.path.join(wd, 'art'))
            git(wd, 'init', '-q')
            git(wd, 'checkout', '-q', '-b', br)
            for key, name, pid, data in items:
                open(os.path.join(wd, 'art', pid + '.webp'), 'wb').write(data)
            git(wd, 'add', '-A')
            git(wd, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', '%s：前四纪地标原画 %d 张' % (br, len(items)))
            git(wd, 'push', '-q', '-f', url, 'HEAD:refs/heads/%s' % br)
            commit = git(wd, 'rev-parse', 'HEAD').strip()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        base = 'https://cdn.jsdelivr.net/gh/%s@%s/art/' % (REPO, commit)
        for key, name, pid, data in items:
            out.setdefault(key, {})[name] = base + pid + '.webp'
        print('推了 %s %d 张 %.1f MB %s' % (br, len(items), size / 1048576, commit[:10]))
    json.dump(out, open(os.path.join(OUT, 'art.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('合计', {k: len(v) for k, v in out.items()})


def img_url(u):
    # imgur 的页面链接换成直链；图集（/a/、/gallery/）换不了
    m = re.match(r'^https?://(?:www\.|m\.)?imgur\.com/([A-Za-z0-9]{5,8})(?:[/?#].*)?$', u)
    if m:
        return 'https://i.imgur.com/%s.png' % m.group(1)
    return u


def kind(data):
    if data[:8] == bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]):
        return '.png'
    if data[:3] == bytes([0xFF, 0xD8, 0xFF]):
        return '.jpg'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return '.webp'
    return ''


def cmd_pull():
    # 用户在出图页面（底稿/地图/原画_四纪/页面/）里贴的图床链接，主会话读出来存成 {编号: 链接} 的 json，
    # 这一步照它把图取到 底稿/地图/原画_四纪/<纪名>/<编号>.<ext>；取过、链接没变的跳过，换了链接的重取。
    import time
    import urllib.request
    src = sys.argv[2]
    links = json.load(open(src, encoding='utf-8'))
    state_f = os.path.join(ART, '_links.json')
    state = json.load(open(state_f, encoding='utf-8')) if os.path.exists(state_f) else {}
    ji_of = {pre: ji for key, ji, pre in ERAS}
    known = {r['编号'] for key, ji, pre in ERAS for r in load_list(ji)}
    ok = skip = bad = 0
    for pid in sorted(links):
        u = (links[pid] or '').strip()
        if pid not in known or not re.match(r'^https?://', u):
            print('不认：', pid, u[:80])
            bad += 1
            continue
        d = os.path.join(ART, ji_of[pid[0]])
        os.makedirs(d, exist_ok=True)
        have = [f for f in os.listdir(d) if f.startswith(pid + '.')]
        if state.get(pid) == u and have:
            skip += 1
            continue
        data = None
        err = ''
        for i in range(4):
            try:
                req = urllib.request.Request(img_url(u), headers={'User-Agent': 'Mozilla/5.0'})
                data = urllib.request.urlopen(req, timeout=90).read()
                break
            except Exception as e:
                err = str(e)[:100]
                time.sleep(3 * (i + 1))
        ext = kind(data) if data else ''
        if not ext:
            print('取不到或者不是图：', pid, u, err)
            bad += 1
            continue
        for f in have:
            os.remove(os.path.join(d, f))
        open(os.path.join(d, pid + ext), 'wb').write(data)
        state[pid] = u
        ok += 1
        if ok % 20 == 0:
            print('已取', ok)
            json.dump(state, open(state_f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        time.sleep(0.4)
    json.dump(state, open(state_f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('取了 %d，跳过 %d，没取到 %d；本地一共 %d 处有链接记录' % (ok, skip, bad, len(state)))


def png_desc(path):
    # Midjourney 下载的 png 在 tEXt 里写着 Description（整段提示词），文件名只留提示词开头几个词，认不出是哪一处
    import struct
    d = open(path, 'rb').read()
    if d[:8] != bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]):
        return ''
    i = 8
    while i + 8 <= len(d):
        n = struct.unpack('>I', d[i:i + 4])[0]
        t = d[i + 4:i + 8]
        if t == b'tEXt':
            k, _, v = d[i + 8:i + 8 + n].partition(bytes([0]))
            if k == b'Description':
                return v.decode('utf-8', 'replace')
        if t == b'IDAT':
            break
        i += 12 + n
    return ''


def norm(s):
    s = s.lower()
    s = re.sub(r'--\w+.*$', '', s)   # 参数以后都不算
    return re.sub(r'[^a-z]+', ' ', s).strip()


def cmd_sort():
    # 用户把 Midjourney 的图原样放进一个或几个文件夹，照图里写着的提示词认出是哪一处，拷成 <纪名>/<编号>.png。
    #   era_map_art.py sort <文件夹> [<文件夹>…] [--apply]   不加 --apply 只报
    # 认法：拿 底稿/地图/原画_四纪/页面/prompts.json 里每一处的英文画面，跟图里的提示词比最长的公共一段（去掉题材词和画风词以后）。
    # 同一处有几张的，取文件名排前头的那一张，别的列出来给用户挑；认不出的列出来。
    import difflib
    import shutil as _sh
    apply = '--apply' in sys.argv
    dirs = [a for a in sys.argv[2:] if not a.startswith('--')]
    recs = json.load(open(os.path.join(ART, '页面', 'prompts.json'), encoding='utf-8'))
    ji_dir = {pre: ji for key, ji, pre in ERAS}
    cand = [(r[2], norm(r[6])) for r in recs]
    found, miss = {}, []
    for d in dirs:
        for dp, _, fns in os.walk(d):
          for fn in sorted(fns):
            p = os.path.join(dp, fn)
            if not fn.lower().endswith('.png'):
                continue
            desc = norm(png_desc(p))
            if not desc:
                miss.append((fn, '图里没有提示词'))
                continue
            best, score = None, 0.0
            hit = [pid for pid, en in cand if en[:80] in desc]   # 先找一字不差的，几百张图时不用逐条比
            if len(hit) == 1:
                best, score = hit[0], 1.0
            for pid, en in (cand if not best else []):
                if en[:60] in desc:
                    sc = 1.0
                else:
                    m = difflib.SequenceMatcher(None, en, desc, autojunk=False).find_longest_match(0, len(en), 0, len(desc))
                    sc = m.size / max(1, len(en))
                if sc > score:
                    best, score = pid, sc
            if score < 0.5:
                miss.append((fn, '最像 %s，只对上 %.0f%%' % (best, score * 100)))
                continue
            found.setdefault(best, []).append((fn, p, score))
    pf = os.path.join(ART, 'picks.json')   # 12-03 查图时人挑定的那一张（cand_sheet.py --pick 写的）排最前头
    picks = json.load(open(pf, encoding='utf-8')) if os.path.exists(pf) else {}
    for pid in found:   # 一组四张都下来了：挑定的最先，再是不带上下黑边的
        found[pid].sort(key=lambda v: (v[0] != picks.get(pid), has_bars(v[1]) if pid not in picks else 0, v[0]))
    print('认出 %d 处（%d 张），认不出 %d 张' % (len(found), sum(len(v) for v in found.values()), len(miss)))
    names = {r[2]: r[3] for r in recs}
    for pid in sorted(found):
        v = found[pid]
        extra = '' if len(v) == 1 else '（另有 %d 张：%s）' % (len(v) - 1, '、'.join(f[:12] + '…' + f[-12:] for f, _, _ in v[1:]))
        print('  %s %s ← %s…%s %s' % (pid, names[pid], v[0][0][:14], v[0][0][-14:], extra))
        if apply:
            dst_dir = os.path.join(ART, ji_dir[pid[0]])
            os.makedirs(dst_dir, exist_ok=True)
            for f in os.listdir(dst_dir):
                if f.startswith(pid + '.'):
                    os.remove(os.path.join(dst_dir, f))
            _sh.copyfile(v[0][1], os.path.join(dst_dir, pid + '.png'))
    for fn, why in miss:
        print('  认不出', fn[:40], why)


if __name__ == '__main__':
    {'list': cmd_list, 'push': cmd_push, 'pull': cmd_pull, 'sort': cmd_sort}[sys.argv[1]]()
