# 命星重写｜铺开的流水线（11-30）。在仓库根上跑：
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池重写/wash.py cut            切活：批/<活名>.md（规矩加这一批的星），活名单 批/_活.txt
#   python -I -X utf8 .../wash.py run [-j 8] [前缀]                        交 agy（GEMINI_MODEL，默认 gemini-4-carbon-high），成稿 成稿/<活名>.json，已有的跳过
#   WASH_WHO=gpt python … run …   Gemini 额度用完时转本机 Codex（成稿/_日志/_GPT写的.txt 记哪几份是它写的）
#   python -I -X utf8 .../wash.py recv [前缀]                              逐颗核，印不过的；--brief 只印各活的数
#   python -I -X utf8 .../wash.py show <活名|星名> [--all]                  给人验收：改前改后并排（默认只出不是“只改格式”的和核不过的）
#   python -I -X utf8 .../wash.py merge [--apply]                          照 成稿/ 和 收稿改动.json 写回 stars.json（不加 --apply 只报）
# 活分五种，活名的头一个字母：
#   T 俗称换真名（底卡至强条里现成的那一行收成三栏）   U 没有真名、要整颗重写的 Unique（两个候选）
#   V 本体够档的 Unique（改稀有度句、收格式）          L、E、R 别的旅伴星（Legend、Epic、Rare，Gemini 自己判只改格式还是重写）
#   O 底卡老池（只添描述和稀有度两句，正文不动）
import glob, json, os, re, subprocess, sys, collections
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8')
HERE = '底稿/门面/第二轮/建档/命星池重写/'
ROOT = os.getcwd()
POOL = '底稿/门面/小样_外壳/data/stars.json'
NL = chr(10)
sys.path.insert(0, HERE)
import mk_pack

RULES = mk_pack.RULES.split('## 交什么')[0]
NUM = {('Special', 'Rare'): '10', ('Special', 'Epic'): '15', ('Special', 'Legend'): '40', ('Special', 'Unique'): '100',
       ('Passive', 'Rare'): '10', ('Passive', 'Epic'): '20', ('Passive', 'Legend'): '30', ('Passive', 'Unique'): '100'}
# 样稿里定了的，不再派
DONE = {'门楣肩胛', '镇海之歌', '古闸之血', '终行演算', '大地之聆', '雷鸣龙吼', '万根回响', '三门喊声', '领名之誓', '灰墨心弦', '赊账记性'}
# 排查单第二节：没有真名、要整颗重写的 Unique
REWRITE_U = ['拖人肩背', '映潮之瞳', '天马驭翼', '安魂刻印', '山岳之心', '识秽之眼', '弦音预知', '湖之回响', '群青点名',
             '噬名不侵之铭', '盐誓舌尖', '倾心之印', '万环之钥']

OUT_SPEC = '''## 交什么

把成稿写成一个 JSON 文件，内容是一个数组，一颗星一个对象，次序和颗数跟下面给的一样：

```json
{"id": "原样抄", "name": "星名（不换就写原名）", "brief": "描述那一句", "rare": "稀有度那一句", "desc": "正文", "how": "只改格式", "why": "一句话：动了什么、为什么"}
```

how 只有三种写法：“只改格式”（效果没动，只收成三栏、改稀有度句、压短）、“改了主动”（原来的主动只是把被动再说一遍，或者本体是被动硬配的，换了一个真主动）、“整颗重写”（本体太凡俗、是一件东西、满篇算账、面太窄，重写了）。
%s
JSON 要合法：字符串里不出现英文双引号和换行。只写这一个文件，不许运行任何终端命令，不改别的文件。
'''
NOTE = {
    'T': '这一份全是卡里现成的真命星，名字和效果已经定了，不新编，只把给的那一行原文收成三栏。原文里的“她”“他”是原主人，写成通用的（省主语或者写持有者）。“那时候叫某某”“第一次露出来是某年某事”这种原主人自己的来历不进正文，“世界反应”那一栏可以化进稀有度那一句。how 都写“只改格式”。档都是 Unique。属性加成原文有就照原文，没有就照这颗星的本事挑两项补 +100%。',
    'U': '这一份的星档是 Unique，可本体不够档或者面太窄，要整颗重写，可以换名字（名字照 JRPG 命星的起法，不用“身体部位加功能”，不用“某某之誓、某某之握”）。每颗交两个候选：数组里同一个 id 连着出现两个对象，第二个的 why 开头写“候选二”。下面每颗给了原主人是谁，从这个人的命和来路里找那件古今只此一份的事。how 都写“整颗重写”。',
    'V': '这一份的星档是 Unique，本体够档。要做的：稀有度那一句改成古今只此一人（原来写着几百年、几代、一世只有一人、同一时刻只有一人的都改掉）；收成三栏、压短；主动后头的代价并进限制；位阶四档收成一句；原主人自己那一段故事里的东西（某一年某一夜、某一件道具）从效果里拿掉；面太窄的放宽。名字不换。how 多半是“只改格式”，真动了效果才写别的。',
    'X': '这一份是别的旅伴带进来的星。先照规矩看这颗星有没有毛病，自己判 how。没毛病的只收成三栏、改稀有度句、压短，效果和数不动，属性加成那两项照原稿。有这几种毛病的要重写：本体其实是一件东西（刺的纹、一本册子、一只匣子、一顶帽子）；本事的主体是算账、记账、查账；主动只是把被动换个说法再讲一遍；效果锁死在某一段剧情里（只认某一种闸、某一条根道、某一个人的名册）；本事太凡俗配不上它的档。重写的可以换名字，不换更好。下面每颗给了原主人是谁，重写的时候从这个人的血、家、身体、出生的地方里找。',
    'O': '这一份是最早那一批命星，正文已经是对的，不许动：desc 原样抄回来，一个字不改。只添两句：brief（一句话说这颗星是什么，三十字上下，不用“你”）和 rare（稀有度那一句，照尺子）。这一批没有原主人，rare 不用写谁家，Unique 写古今只此一人，Legend 写几千年一个，Epic 写几百年一个，Rare 写常见。how 都写“只改格式”。例外：正文里有跟稀有度尺子打架的话（比如 Unique 写着许多人有过），desc 里只改那半句，why 里写明。',
}


def load():
    # 写回过以后，洗之前的池子在 改前_stars.json，切活、核对都对着它
    base = HERE + '改前_stars.json'
    return json.load(open(base if os.path.exists(base) else POOL, encoding='utf-8'))


def holder_ctx():
    """旅伴星的原主人：名字，旅伴条的身份那一行（截短）。"""
    ctx = {}
    files = [f for f in glob.glob('**/*.md', recursive=True)
             if re.search(r'时段_|第.{1,3}歌_', os.path.basename(f)) and 'parts' not in f and not f.startswith(('底稿', '交接'))]
    cache = {}
    for s in load()['stars']:
        if not s.get('src'):
            continue
        fp = [f for f in files if s['from_page'] in f]
        if not fp:
            continue
        if fp[0] not in cache:
            cache[fp[0]] = re.split(r'\n(?=## )', open(fp[0], encoding='utf-8').read())
        for sec in cache[fp[0]]:
            if '【' + s['name'] + '】' in sec and '固定锚定' in sec:
                who = re.sub(r'^## *(旅途同行：)?', '', sec.split(NL)[0]).split('（')[0].strip()
                m = re.search(r'\n[-*]? ?\**身份\**[：｜]([^\n]*)', sec)
                ctx[s['id']] = (who, (m.group(1) if m else '')[:170])
                break
    return ctx


def true_lines():
    txt = ''
    for f in glob.glob('底卡洗稿/*.md') + glob.glob('底卡新条目/*.md'):
        txt += open(f, encoding='utf-8').read() + NL
    t = json.load(open('底稿/门面/共用/data/star_true.json', encoding='utf-8'))
    out = collections.OrderedDict()
    for x in t['stars']:
        if x['n'] == x['tn']:
            continue
        m = re.search(r'\n- (Special|Passive)：(【' + re.escape(x['tn']) + r'】\((\w+)\)｜[^\n]+)', txt)
        out.setdefault(x['tn'], {'who': x['who'], 'type': m.group(1), 'tier': m.group(3), 'line': m.group(2), 'folk': []})['folk'].append(x['n'])
    return out


def cut():
    d = load()
    S = d['stars']
    ctx = holder_ctx()
    T = true_lines()
    folk = {n for v in T.values() for n in v['folk']}
    by = {s['name']: s for s in S}
    os.makedirs(HERE + '批', exist_ok=True)
    os.makedirs(HERE + '成稿', exist_ok=True)
    jobs = []

    def star_block(s, extra=''):
        who = ctx.get(s['id'])
        head = '### %s（%s·%s）id=%s' % (s['name'], s['type'], s['tier'], s['id'])
        lines = [head]
        if who:
            lines.append('原主人：%s。%s' % who)
        if extra:
            lines.append(extra)
        lines.append('现在牌面上的字：' + s['desc'])
        return NL.join(lines)

    def emit(kind, name, blocks, spec_extra=''):
        key = 'X' if kind in 'LER' else kind
        body = [RULES, OUT_SPEC % spec_extra, '# 这一份怎么做', '', NOTE[key], '', '# 这一份的星（%d 颗）' % len(blocks), ''] + [b + NL for b in blocks]
        open(HERE + '批/%s.md' % name, 'w', encoding='utf-8', newline=NL).write(NL.join(body))
        jobs.append(name)

    # T：真命星。池子里对应的条目用头一颗俗称的 id（样稿定了的不派；池子里已有真名条目的用它的 id）
    tl = []
    for tn, v in T.items():
        if tn in ('灰雨之冠', '古井之心'):
            continue
        sid = by[tn]['id'] if tn in by else by[v['folk'][0]]['id']
        tl.append('### %s（%s·%s）id=%s' % (tn, v['type'], v['tier'], sid) + NL + '原主人：%s。池子里原来收的是俗称：%s。' % (v['who'], '、'.join(v['folk'])) + NL + '卡里的原文：' + v['line'])
    for i in range(0, len(tl), 8):
        emit('T', 'T%02d' % (i // 8 + 1), tl[i:i + 8])
    # U：整颗重写的 Unique
    ul = [star_block(by[n]) for n in REWRITE_U]
    for i in range(0, len(ul), 5):
        emit('U', 'U%02d' % (i // 5 + 1), ul[i:i + 5], '这一份每颗要两个候选。')
    # V：够档的 Unique
    skip = folk | set(REWRITE_U) | DONE | set(T)
    vl = [star_block(s) for s in S if s.get('src') and s['tier'] == 'Unique' and s['name'] not in skip]
    for i in range(0, len(vl), 9):
        emit('V', 'V%02d' % (i // 9 + 1), vl[i:i + 9])
    # L、E、R：别的旅伴星
    for tier, size in (('Legend', 14), ('Epic', 18), ('Rare', 24)):
        xl = [star_block(s) for s in S if s.get('src') and s['tier'] == tier and s['name'] not in skip]
        for i in range(0, len(xl), size):
            emit(tier[0], '%s%02d' % (tier[0], i // size + 1), xl[i:i + size])
    # O：老池
    ol = ['### %s（%s·%s）id=%s' % (s['name'], s['type'], s['tier'], s['id']) + NL + '正文（原样抄回 desc）：' + s['desc'] for s in S if not s.get('src')]
    for i in range(0, len(ol), 42):
        emit('O', 'O%02d' % (i // 42 + 1), ol[i:i + 42])
    open(HERE + '批/_活.txt', 'w', encoding='utf-8', newline=NL).write(NL.join(jobs) + NL)
    c = collections.Counter(j[0] for j in jobs)
    print('活', len(jobs), dict(c))
    print('T', len(tl), 'U', len(ul), 'V', len(vl), 'O', len(ol))


def run(args):
    j = 8
    if '-j' in args:
        j = int(args[args.index('-j') + 1])
    pre = [a for a in args if not a.startswith('-') and not a.isdigit()]
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    jobs = [x for x in open(HERE + '批/_活.txt', encoding='utf-8').read().split() if not pre or x.startswith(tuple(pre))]
    todo = [x for x in jobs if not os.path.exists(HERE + '成稿/%s.json' % x)]
    print('要跑', len(todo), '已有', len(jobs) - len(todo), flush=True)

    def one(name):
        msg = '读 %s批/%s.md，照里面的规矩和这一份的做法写成稿，写到 %s成稿/%s.json。只写这一个文件，不许运行任何终端命令，不改别的文件。' % (HERE, name, HERE, name)
        subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '25m', '-p', msg], cwd=ROOT, shell=True, capture_output=True)
        ok = os.path.exists(HERE + '成稿/%s.json' % name)
        print(name, '到了' if ok else '没写出来', flush=True)

    def one_gpt(name):
        # Gemini 额度用完以后的退路（11-30）：本机 Codex，材料拼成一份提示走标准输入，它把 JSON 数组当回复吐出来
        cands = sorted(glob.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'OpenAI', 'Codex', 'bin', '*', 'codex.exe')), key=os.path.getmtime)
        if not cands:
            print(name, '找不到 codex', flush=True)
            return
        log = HERE + '成稿/_日志'
        os.makedirs(log, exist_ok=True)
        pf, last = os.path.join(log, name + '.prompt.txt'), os.path.join(log, name + '.last.txt')
        head = ('下面是一份派活说明和这一份要写的星。你不用也不要读写任何文件、不要运行任何命令，材料都在这里了。'
                '说明里说“把成稿写成一个 JSON 文件”的地方，对你换成：把那个 JSON 数组直接当回复输出，回复里只有这个数组，不要别的话，不要代码围栏。' + NL
                + '补两条：Rare 的稀有度句里要有“常见”或“常有”，不写“偶有”“隔几代才出一个”；只改格式的星，属性加成那几项照原稿，原稿只有一项就写一项。' + NL + NL)
        open(pf, 'w', encoding='utf-8', newline=NL).write(head + open(HERE + '批/%s.md' % name, encoding='utf-8').read())
        if os.path.exists(last):
            os.remove(last)
        with open(pf, 'rb') as fi, open(os.path.join(log, name + '.gpt.log'), 'wb') as fo:
            subprocess.run([cands[-1], 'exec', '--skip-git-repo-check', '--sandbox', 'read-only', '-C', log, '-c', 'model_reasoning_effort="medium"', '-o', last, '-'],
                           stdin=fi, stdout=fo, stderr=subprocess.STDOUT)
        ok = False
        if os.path.exists(last):
            raw = open(last, encoding='utf-8').read().strip()
            raw = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw)
            i, k = raw.find('['), raw.rfind(']')
            try:
                arr = json.loads(raw[i:k + 1])
                open(HERE + '成稿/%s.json' % name, 'w', encoding='utf-8', newline=NL).write(json.dumps(arr, ensure_ascii=False, indent=1))
                open(os.path.join(log, '_GPT写的.txt'), 'a', encoding='utf-8').write(name + NL)
                ok = True
            except Exception as e:
                print(name, 'JSON 读不了', str(e)[:80], flush=True)
        print(name, '到了（GPT）' if ok else '没写出来（GPT）', flush=True)

    with ThreadPoolExecutor(j) as ex:
        list(ex.map(one_gpt if os.environ.get('WASH_WHO') == 'gpt' else one, todo))


BAN = ['——', '—', '；', '…', '！', '...', '你', '账', '债', '清点', '头一回', '后头', '身子', '照旧', '月亮', '月光', '满月', '新月',
       '威压', '修为', '登记', '国运']
RAR = {'Unique': r'只(此|有)(这)?一|唯一|独一|第二个|仅此|只出过|再无', 'Legend': r'千年', 'Epic': r'百年|千年', 'Rare': r'常见|常有|多见|不少|寻常|不罕见|较常|常出'}


def nums(s):
    return sorted(re.findall(r'\d+(?:\.\d+)?%?', re.sub(r'CD ?\d+ ?(h|天|小时)', '', s)))


def check(o, old, kind):
    """o 成稿里的一个对象，old 池子里的原条目（T 类是 None），返回问题列表。"""
    p = []
    for k in ('id', 'name', 'brief', 'rare', 'desc', 'how'):
        if not o.get(k):
            p.append('缺' + k)
    if p:
        return p
    typ, tier = o.get('_type'), o.get('_tier')
    body = o['desc']
    whole = o['brief'] + ' ' + o['rare'] + ' ' + body
    if kind == 'O':
        if old and body != old['desc'] and '只改' not in o.get('why', '') and '改' not in o.get('why', ''):
            p.append('老池正文被动了')
    else:
        if not body.startswith(typ + '。'):
            p.append('开头不是 ' + typ + '。')
        for w in BAN:
            if w in whole:
                p.append('有“%s”' % w)
        if re.search(r'[他她]', re.sub('其他|他人|他处|他物', '', whole)):
            p.append('有他/她')
        if whole.count('持有者') > 2:
            p.append('持有者 %d 回' % whole.count('持有者'))
        if re.search(r'共鸣[^。]*灵格[^。]*极境', body):
            p.append('位阶排档')
        if typ == 'Special' and '主动：' not in body:
            p.append('没有主动')
        if typ == 'Passive' and '主动：' in body:
            p.append('Passive 带了主动')
        if '限制：' not in body:
            p.append('没有限制')
        elif body.split('限制：', 1)[1].count('。') > 2:
            p.append('限制超过两句')
        for lab in re.findall(r'([^。，：\s]{1,10})：', body):
            if lab not in ('被动', '主动', '限制'):
                p.append('多余的冒号“%s：”' % lab)
        n = NUM.get((typ, tier))
        if n and not re.search(r'\+ ?' + n + r'%', body) and '巨额' not in body:
            p.append('加成不是 +%s%%' % n)
        for a in re.findall(r'\b(CHA|INT|PER|VIT|AGI|LUK|WIS|CON)\b', body):
            p.append('属性 ' + a)
        L = len(re.sub(r'\s', '', body))
        if L > (240 if tier == 'Unique' else 210):
            p.append('正文 %d 字过长' % L)
        if o['how'] == '只改格式' and old and kind != 'T':
            a = re.search(r'([A-Z]{3,4}(?:／[A-Z]{3,4})*) ?\+', old['desc'])
            b = re.search(r'([A-Z]{3,4}(?:／[A-Z]{3,4})*) ?\+', body)
            if a and b and '／' in a.group(1) and a.group(1) != b.group(1):
                p.append('属性从 %s 变成 %s' % (a.group(1), b.group(1)))
            ca, cb = re.search(r'CD ?(\d+ ?(?:h|天|小时))', old['desc']), re.search(r'CD ?(\d+ ?(?:h|天|小时))', body)
            hrs = lambda s: int(re.match(r'\d+', s).group()) * (24 if '天' in s else 1)   # 11-30：1天 和 24h 算一样
            if ca and cb and hrs(ca.group(1)) != hrs(cb.group(1)):
                p.append('CD 从 %s 变成 %s' % (ca.group(1), cb.group(1)))
    if tier in RAR and not re.search(RAR[tier], o['rare']):
        p.append('稀有度句对不上 ' + tier)
    if '"' in whole or NL in whole:
        p.append('有引号或换行')
    return p


def read_job(name, S_by_id, T):
    """读一份成稿，给每个对象补上 _type、_tier、_old。"""
    path = HERE + '成稿/%s.json' % name
    raw = open(path, encoding='utf-8').read().strip()
    raw = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw)
    arr = json.loads(raw)
    tmeta = {}
    if name[0] == 'T':
        for tn, v in T.items():
            tmeta[tn] = v
    for o in arr:
        old = S_by_id.get(str(o.get('id')))
        o['_old'] = old
        if name[0] == 'T' and o.get('name') in tmeta:
            o['_type'], o['_tier'] = tmeta[o['name']]['type'], tmeta[o['name']]['tier']
        elif old:
            o['_type'], o['_tier'] = old['type'], old['tier']
    return arr


def expected_ids(name):
    t = open(HERE + '批/%s.md' % name, encoding='utf-8').read()
    return re.findall(r'\n### [^\n]*id=([^\n]+)', t)


def recv(args):
    brief = '--brief' in args
    pre = [a for a in args if not a.startswith('-')]
    d = load()
    by = {str(s['id']): s for s in d['stars']}
    T = true_lines()
    jobs = [x for x in open(HERE + '批/_活.txt', encoding='utf-8').read().split() if not pre or x.startswith(tuple(pre))]
    tot = collections.Counter()
    for name in jobs:
        if not os.path.exists(HERE + '成稿/%s.json' % name):
            tot['没到'] += 1
            print(name, '没到')
            continue
        try:
            arr = read_job(name, by, T)
        except Exception as e:
            tot['读不了'] += 1
            print(name, 'JSON 读不了', str(e)[:80])
            continue
        want = expected_ids(name)
        got = [str(o.get('id')) for o in arr]
        miss = [i for i in want if i not in got]
        bad = 0
        hows = collections.Counter(o.get('how') for o in arr)
        for o in arr:
            p = check(o, o['_old'], name[0])
            if p:
                bad += 1
                if not brief:
                    print('  %s｜%s｜%s' % (name, o.get('name'), '；'.join(p)))
        tot['颗'] += len(arr)
        tot['不过'] += bad
        for k, v in hows.items():
            tot[k] += v
        print(name, len(arr), '颗', '缺 %d' % len(miss) if miss else '', '不过 %d' % bad if bad else '', dict(hows))
    print(dict(tot))


def show(args):
    full = '--all' in args
    key = [a for a in args if not a.startswith('-')][0]
    d = load()
    by = {str(s['id']): s for s in d['stars']}
    T = true_lines()
    jobs = open(HERE + '批/_活.txt', encoding='utf-8').read().split()
    for name in jobs:
        if not os.path.exists(HERE + '成稿/%s.json' % name):
            continue
        if key in jobs and name != key:
            continue
        try:
            arr = read_job(name, by, T)
        except Exception:
            continue
        for o in arr:
            if key not in jobs and key not in (o.get('name'), (o['_old'] or {}).get('name')):
                continue
            p = check(o, o['_old'], name[0])
            if key in jobs and not full and o.get('how') == '只改格式' and not p:
                continue
            old = o['_old']
            print('=== %s｜%s（%s·%s）｜%s｜%s' % (name, o.get('name'), o.get('_type'), o.get('_tier'), o.get('how'), '；'.join(p) or '过'))
            if old and name[0] not in 'TO':
                print('  改前｜' + old['name'] + '｜' + old['desc'])
            print('  描述｜' + o.get('brief', ''))
            print('  稀有｜' + o.get('rare', ''))
            print('  正文｜' + o.get('desc', ''))
            print('  缘故｜' + o.get('why', ''))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'cut':
        cut()
    elif cmd == 'run':
        run(sys.argv[2:])
    elif cmd == 'recv':
        recv(sys.argv[2:])
    elif cmd == 'show':
        show(sys.argv[2:])
    else:
        print(__doc__ or '看文件头上的用法')
