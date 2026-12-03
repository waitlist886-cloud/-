#!/usr/bin/env python3
# 早期器物通换名字（12-03）。对照表：改名表_Gemini.tsv（头一轮）加 定名.json（用户认的取舍：哪些留原名、第二轮挑定的）。
#   python -I -X utf8 底稿/器物补全/改名/rename_relics.py survey          各旧名在仓库里出现在哪、几回（不写盘）
#   python -I -X utf8 底稿/器物补全/改名/rename_relics.py apply [--write] 通换，再把各条的【名】那一行换成新的来由；不加 --write 只报
# 换哪些文件：仓库里进库的文本（md、json、tsv、py、js、html、txt），下面 SKIP 里的目录不换（成卡、旧底本、清点、交接存档、
#            这一轮自己的改名材料、各轮留档的交稿）。整页是分段拼的，两边一起换，不用重拼。
# 【名】那一行：只有底卡洗稿里“遗物·…「名」”那一条有；通换以后整行换成 “【名】” 加对照表里的名行。
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
NL = chr(10)
EXT = ('.md', '.json', '.tsv', '.py', '.js', '.html', '.txt', '.mjs', '.css')
SKIP = ('out/', 'src/', 'canon/', '交接存档/', '语料/', '底稿/器物补全/改名/', '底稿/规则之书/写稿包/', '底稿/规则之书/试写/', '底稿/规则之书/试跑/',
        '底稿/洗稿', '底稿/审稿/', '底稿/档案重写/', '底稿/命星', '底稿/补完_10-31/', '底稿/补写_11-30/', '底稿/传奇', '底稿/门面/第二轮/大图书馆/书稿',
        '底稿/主提示词/', '底稿/收尾', 'tools/dryrun/', '底稿/迷宫纪前传/', '底稿/山铜纪/', '底稿/神谱/', '底稿/合篇/', '底稿/羁绊/', '底稿/旅印合篇/',
        '底稿/立绘/', '底稿/DLC/', '底稿/排查_八股/', '底稿/咏唱/', '底稿/神域/', '底稿/真龙/', '底稿/龙之廊/', '底稿/生活技能/', '底稿/势力经营/')


def table():
    rows = [l.rstrip(NL).split(chr(9)) for l in io.open(os.path.join(HERE, '改名表_Gemini.tsv'), encoding='utf-8') if l.strip()]
    rows = [(r + [''] * 6)[:6] for r in rows if r[0] != '旧名']
    pick = json.load(io.open(os.path.join(HERE, '定名.json'), encoding='utf-8'))
    m, line = {}, {}
    for o, v, n, alt, ln, why in rows:
        if v != '改' or o in pick['留原名']:
            continue
        if o in pick['第二轮']:
            p = pick['第二轮'][o]
            if not p:
                continue          # 第二轮还没定
            n, ln = p['新名'], p['名行']
        m[o], line[o] = n, ln
    return m, line


# out/进卡_v12/tools/ 下两支跟标题对的脚本是手改的，不在通换里：进卡补丁_rili_v12.py（TITLE_REPS 添底本标题 → 新标题，`titles` 出那几行；
# RELIC_OWNER_BL 的标题开头换成新的），patch_strife.py（两处 head 换成新名，ops 对的是底本正文不动）。
FRONT = '底稿/门面/'     # 门面的数据（建档赐物池 gifts.json、规则之书、图鉴）先不换：线上那张卡的触发还只认旧名，门面先换了，
#                          建档凭证里带的新名字叫不醒条目。卡重打、用户导进平台以后再带 --front 跑一回，然后推图床。


def files(front=False):
    out = subprocess.check_output(['git', '-c', 'core.quotepath=off', 'ls-files'], cwd=ROOT).decode('utf-8').split(NL)
    for p in out:
        if not p or not p.endswith(EXT) or p.startswith(SKIP):
            continue
        if p.startswith(FRONT) and not front:
            continue
        yield p


def unfront(write):
    """头一回通换把门面也换了：只把“换回旧名以后跟 HEAD 一字不差”的文件写回 HEAD 的样子（别的改动一处不碰）"""
    m, _ = table()
    back = sorted(((v, k) for k, v in m.items()), key=lambda kv: -len(kv[0]))
    for p in files(front=True):
        if not p.startswith(FRONT):
            continue
        s = read(p)
        if not s or not any(n in s for n, _ in back):
            continue
        t = s
        for n, o in back:
            t = t.replace(n, o)
        try:
            head = subprocess.check_output(['git', 'show', 'HEAD:' + p], cwd=ROOT).decode('utf-8')
        except Exception:
            head = None
        same = head is not None and t.replace(chr(13), '') == head.replace(chr(13), '')
        print('退回' if same else '没退（换回旧名以后跟 HEAD 不一样，要人看）', p)
        if same and write:
            io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='').write(t)


def read(p):
    try:
        return io.open(os.path.join(ROOT, p), encoding='utf-8', newline='').read()
    except Exception:
        return None


def survey():
    m, _ = table()
    hit = {}
    for p in files():
        s = read(p)
        if not s:
            continue
        for o in m:
            k = s.count(o)
            if k:
                hit.setdefault(p, {})[o] = k
    tot = {}
    for p in sorted(hit):
        print('%4d  %s  %s' % (sum(hit[p].values()), p, ' '.join('%s×%d' % kv for kv in sorted(hit[p].items(), key=lambda kv: -kv[1])[:4])))
        for o, k in hit[p].items():
            tot[o] = tot.get(o, 0) + k
    print('文件', len(hit), '合计', sum(tot.values()))
    print('一回也没出现的旧名：', [o for o in m if o not in tot])


# 五张弓的形制字原来取的是旧名的末一个字（胎、珠、括、明、矢），换了名字以后不成话，一律改成弓（标题行、形制那一行、引到标题的地方）
FORM_FIX = {'葬山铁': ('胎', '弓'), '少年时的亮珠': ('珠', '弓'), '凿平的姓氏': ('括', '弓'), '一掌微光': ('明', '弓'), '城东第三夜': ('矢', '弓')}


def form_fix(t):
    for n, (a, b) in FORM_FIX.items():
        t = t.replace('%s「%s」' % (a, n), '%s「%s」' % (b, n)).replace('%s·%s' % (a, n), '%s·%s' % (b, n))
    return t


def titles():
    """底本里的标题行 → 新标题行（进卡补丁 TITLE_REPS 用），照底本 src/rili_v7.json 找"""
    m, _ = table()
    raw = io.open(os.path.join(ROOT, 'src', 'rili_v7.json'), encoding='utf-8').read()
    import re
    out = []
    for o, n in m.items():
        hs = re.findall(r'# 遗物·[^\\"「」]*「%s」' % re.escape(o), raw)
        if len(hs) != 1:
            print('#', o, '底本里标题行', len(hs), '处（套装散件没有自己的标题，不用换）')
            continue
        out.append((hs[0], form_fix(hs[0].replace('「%s」' % o, '「%s」' % n))))
    for a, b in out:
        print("    ('%s', '%s')," % (a, b))


def apply(write, front=False):
    m, line = table()
    order = sorted(m, key=len, reverse=True)
    nfile = nrep = nline = 0
    done_line = set()
    for p in files(front):
        s = read(p)
        if not s:
            continue
        t = s
        for o in order:
            if o in t:
                nrep += t.count(o)
                t = t.replace(o, m[o])
        t = form_fix(t)
        if p.startswith('底卡洗稿/'):
            L = t.split(NL)
            cur = None
            for i, l in enumerate(L):
                if l.startswith('# 遗物·'):
                    cur = next((o for o in m if ('「%s」' % m[o]) in l), None)
                elif l.startswith('# ') or l.startswith('## #'):
                    cur = None
                if cur and l.startswith('【名】') and line.get(cur):
                    cr = chr(13) if l.endswith(chr(13)) else ''
                    # 后头补一句旧称：老存档的背包里还是旧名字，模型读到这一句对得上号
                    L[i] = '【名】' + line[cur] + ('' if cur in line[cur] else '从前也叫%s。' % cur) + cr
                    nline += 1
                    done_line.add(cur)
                    cur = None
            t = NL.join(L)
        if t != s:
            nfile += 1
            if write:
                io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='').write(t)
    if write:
        # 新名 → 旧名：状态栏的图标（bag_icons.py）和底卡的触发（base_triggers.py）照它两个名字都认
        ap = os.path.join(HERE, '别名.json')
        al = json.load(io.open(ap, encoding='utf-8')) if os.path.exists(ap) else {}
        al.update({v: k for k, v in m.items()})
        json.dump(al, io.open(ap, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('换了 %d 个名字，%d 个文件 %d 处；【名】行换了 %d 条' % (len(m), nfile, nrep, nline), '' if write else '（没写盘，加 --write）')
    miss = [o for o in m if line.get(o) and o not in done_line]
    if miss:
        print('【名】行没对上的（套装散件没有这一行，别的要人看）：', miss)


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'survey'
    w = '--write' in sys.argv
    survey() if c == 'survey' else unfront(w) if c == 'unfront' else titles() if c == 'titles' else apply(w, '--front' in sys.argv)
