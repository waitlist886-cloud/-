# 命星池重写同步回卡（11-30，用户：“同步进卡吧”）。
# 只同步旅伴的生来星（Special、Passive），而且只同步效果变了或者换了名字的那几类：整颗重写、改了主动、改名。只改格式的效果没变，页上照旧。
# 技艺（Art）一颗没动；底卡老池、俗称换真名的不在这里（那几颗卡里本来就是真命星）。
#   python -X utf8 底稿/门面/第二轮/建档/命星池重写/sync_card.py stat          量一下：要同步几颗、各落在几个源稿里
#   python -X utf8 底稿/门面/第二轮/建档/命星池重写/sync_card.py apply [--write]   改源稿里的星条、旅伴条能力行（不加 --write 只报）
# 星条怎么改（页上的写法比池子里丰富，不整条覆盖）：
#   标题换新名；【调用】那一行照留，名字换新；头一段（“【X】是……”起）换成池子里的描述和稀有度两句；
#   整颗重写的，头一段后头那些讲持有人头一回露出来的句子拿掉（讲的是旧本事）；改了主动、改名的照留；
#   被动、主动、限制三条换成池子里的；修行关联照留；世界反应：整颗重写的拿掉，别的照留。
#   旅伴条能力行里这颗星括号里的短说明，整颗重写和改了主动的换成池子里的描述。
import json, re, os, sys, glob, collections
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.getcwd()
P = os.path.join(ROOT, '底稿/门面/第二轮/建档/命星池重写') + os.sep
OLD = {s['id']: s for s in json.load(open(P + '改前_stars.json', encoding='utf-8'))['stars']}
NEW = {s['id']: s for s in json.load(open(os.path.join(ROOT, '底稿/门面/小样_外壳/data/stars.json'), encoding='utf-8'))['stars']}
HOW = {}
for f in glob.glob(P + '成稿/*.json'):
    for o in json.load(open(f, encoding='utf-8')):
        HOW[str(o.get('id'))] = o.get('how')
for o in json.load(open(P + '收稿改动.json', encoding='utf-8')).get('pick', {}):
    HOW.setdefault(str(o), '整颗重写')

DIRS = ['月银纪史诗', '诸国期', '萨尔维斯', '纷争纪', '山铜纪', '迷宫纪前传', '月银纪补卷']
ASSEMBLED = re.compile(r'(纷争纪|山铜纪|迷宫纪前传)时段_')   # 这三纪的整页是拼出来的，改分段源稿


def norm(p):
    return p.replace(os.sep, '/')


def sources():
    out = []
    for d in DIRS:
        for f in glob.glob(os.path.join(ROOT, d, '**', '*.md'), recursive=True):
            r = norm(os.path.relpath(f, ROOT))
            if ASSEMBLED.search(os.path.basename(r)) and '/parts' not in r:
                continue
            if '/检查稿/' in r or '旧版' in r or '_backup' in r:
                continue
            out.append(r)
    return out


H = re.compile(r'^### (.+?) \((Special|Passive) \| (\w+)\)[ \t]*$', re.M)


# 俗称换真名的（池子里 T 那一批）不同步：页上那个俗称是故意留的，420 年有面板以前世人只叫得出俗称，真名在只给 AI 那一行和凡世至强条里
_ST = json.load(open(os.path.join(ROOT, '底稿/门面/共用/data/star_true.json'), encoding='utf-8'))
TRUE_PAIRS = {(x['n'], x['tn']) for x in _ST['stars']}
T_IDS = set()
for f in glob.glob(P + '成稿/T*.json'):
    for o in json.load(open(f, encoding='utf-8')):
        T_IDS.add(o.get('id'))


KEEP_OLD = {'拖人肩背'}   # 1001 年百家之肩的条目写着“那时候叫拖人肩背”，也是俗称那一层，star_true.json 里没列


def is_true_swap(i):
    return i in T_IDS or (OLD[i]['name'], NEW[i]['name']) in TRUE_PAIRS or OLD[i]['name'] in KEEP_OLD


def targets():
    t = []
    for i, s in NEW.items():
        if s.get('src') != 'companion' or i not in OLD or s['type'] not in ('Special', 'Passive'):
            continue
        if is_true_swap(i):
            continue
        how = HOW.get(str(i)) or '整颗重写'
        ren = OLD[i]['name'] != s['name']
        if how in ('整颗重写', '改了主动') or ren:
            t.append((i, how, ren))
    return t


def index(files):
    idx = collections.defaultdict(list)
    for f in files:
        for m in H.finditer(open(os.path.join(ROOT, f), encoding='utf-8').read()):
            idx[m.group(1)].append(f)
    return idx


def split_desc(desc):
    """池子的正文：Special。总述。被动：…。主动：…。限制：…  拆成 总述、被动、主动、限制。"""
    d = re.sub(r'^(Special|Passive)。', '', desc)
    parts = {}
    m = re.split(r'(被动：|主动：|限制：)', d)
    parts['总述'] = m[0].strip()
    for k, v in zip(m[1::2], m[2::2]):
        parts[k[:-1]] = v.strip()
    return parts


def new_block(block, s, how, oldname):
    lines = block.split('\n')
    head = '### %s (%s | %s)' % (s['name'], s['type'], s['tier'])
    body = '\n'.join(lines[1:])
    body = body.replace('【%s】' % oldname, '【%s】' % s['name'])
    # 分出：调用段、头一段（【名】是……）、条目（- 开头）、尾巴（> 条目设置 不会在一颗里，留着）
    paras = []
    blist = []
    for ln in body.strip('\n').split('\n'):
        if ln.startswith('- '):
            blist.append(ln)
        elif ln.strip():
            paras.append(ln)
    out_paras = []
    bullets = '\n'.join(blist) if blist else None
    for p in paras:
        if p.startswith('【调用】'):
            out_paras.append(p)
        elif p.startswith('- '):
            bullets = p
        elif p.startswith('【%s】' % s['name']) and not any(x.startswith('【%s】' % s['name']) and x is not p for x in out_paras):
            first = '【%s】%s' % (s['name'], s['brief'].rstrip('。') + '。')
            rare = s.get('rare', '').strip()
            if rare and not rare.endswith('。'):
                rare += '。'
            story = ''
            if how != '整颗重写':
                sents = re.split(r'(?<=。)', p)
                story = ''.join(sents[1:]).strip()
                # 头一句后头紧跟的“谁家常有”类的话也换掉：只留写到持有人名字以后的句子
            out_paras.append(first + rare + story)
        else:
            out_paras.append(p)
    if bullets is None:
        return None
    sp = split_desc(s['desc'])
    keep = collections.OrderedDict()
    for ln in bullets.split('\n'):
        m = re.match(r'- (被动|主动|修行关联|限制|世界反应|同用)：', ln)
        if m:
            keep[m.group(1)] = ln
    nb = []
    if '被动' in sp:
        nb.append('- 被动：' + sp['被动'])
    if '主动' in sp:
        nb.append('- 主动：' + sp['主动'])
    for k in ('修行关联', '同用'):
        if k in keep:
            nb.append(keep[k])
    if '限制' in sp:
        nb.append('- 限制：' + sp['限制'])
    if how != '整颗重写' and '世界反应' in keep:
        nb.append(keep['世界反应'])
    out_paras.append('\n'.join(nb))
    return head + '\n\n' + '\n\n'.join(out_paras) + '\n'


def cut_blocks(text):
    """把文里每一颗 ### 星 的块切出来：从标题到下一个 ### 、## 、> 条目设置 或文末。"""
    res = []
    for m in H.finditer(text):
        st = m.start()
        nx = re.search(r'^(### |## |# |> 条目设置)', text[m.end():], re.M)
        en = m.end() + nx.start() if nx else len(text)
        res.append((st, en, m.group(1)))
    return res


ABIL = re.compile(r'(Special|Passive)【([^】]+)】\(([^)（]*?)(，[^)]*)?\)')


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stat'
    write = '--write' in sys.argv
    files = sources()
    idx = index(files)
    T = targets()
    if mode == 'stat':
        c = collections.Counter()
        ex = []
        for i, how, ren in T:
            n = len(idx.get(OLD[i]['name'], []))
            c[n] += 1
            if n != 1 and len(ex) < 15:
                ex.append((OLD[i]['name'], NEW[i].get('from_page'), idx.get(OLD[i]['name'], [])))
        print('要同步', len(T), collections.Counter((h, r) for _, h, r in T))
        print('源稿里有几处同名星条', dict(c))
        for e in ex:
            print('  ', e)
        return
    by_old = {}
    for i, how, ren in T:
        by_old.setdefault(OLD[i]['name'], []).append((i, how))
    rep = collections.Counter()
    miss = []
    changed = {}
    for f in files:
        path = os.path.join(ROOT, f)
        text = open(path, encoding='utf-8').read()
        orig = text
        for st, en, name in reversed(cut_blocks(text)):
            if name not in by_old:
                continue
            if len(by_old[name]) > 1:
                rep['同名两颗跳过'] += 1
                continue
            i, how = by_old[name][0]
            nb = new_block(text[st:en].rstrip('\n'), NEW[i], how, name)
            if nb is None:
                miss.append((f, name))
                continue
            tail = text[st:en][len(text[st:en].rstrip('\n')):]
            text = text[:st] + nb.rstrip('\n') + tail + text[en:]
            rep['星条'] += 1
        # 能力行：同一颗星名在旅伴条、背景条里的“Special【名】(档，短说明)”
        def ab(m):
            name = m.group(2)
            if name not in by_old or len(by_old[name]) > 1:
                return m.group(0)
            i, how = by_old[name][0]
            s = NEW[i]
            tier = m.group(3)
            short = m.group(4) or ''
            if how in ('整颗重写', '改了主动'):
                short = '，' + s['brief'].rstrip('。')
            tier2 = re.sub(r'^(Rare|Epic|Legend|Unique)', s['tier'], tier)
            rep['能力行'] += 1
            return '%s【%s】(%s%s)' % (m.group(1), s['name'], tier2, short)
        text = ABIL.sub(ab, text)
        if text != orig:
            changed[f] = text
    print(dict(rep), '改了', len(changed), '份')
    if miss:
        print('没认出星条的', miss[:10])
    if write:
        for f, t in changed.items():
            open(os.path.join(ROOT, f), 'w', encoding='utf-8', newline='\n').write(t)
        print('写了')
    else:
        print('（没写，加 --write）')


if __name__ == '__main__':
    main()
