# 同步进卡的第二步（11-30）：整颗重写的星，页上星条里【调用】、持有人头一回露出来的那一两句、修行关联还是照旧本事写的，交 Gemini 照新本事重写这三样，主会话收。
#   python -X utf8 底稿/门面/第二轮/建档/命星池重写/sync_gem.py cut            切活：同步/批/G01.md …（一份二十五颗上下，同一个源稿的排在一起）
#   python -X utf8 底稿/门面/第二轮/建档/命星池重写/sync_gem.py run [-j 8]     交 agy（gemini-4-carbon-high），成稿 同步/成稿/G01.json，已有的跳过
#   python -X utf8 底稿/门面/第二轮/建档/命星池重写/sync_gem.py recv [--write] 核、拼回源稿里的星条
# 旧星条从 HEAD 取（sync_card.py --write 以前的样子），新星条从工作区取。
import json, re, os, sys, glob, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_card as S

ROOT = os.getcwd()
HERE = S.P + '同步' + os.sep
NL = '\n'
BAN = ['账', '清点', '记账', '名册', '一丝', '一抹', '——', '；', '！', '…', '时辰', '威压', '修为', '月光', '月亮', '新月', '满月', '能量', '系统', '坐标', '频率']

RULES = '''# 命星同步进卡：给页上的星条重写三样

这张卡（日式西幻 JRPG、高魔，奥尔德兰）各页旅伴条底下有一节命星，一颗星一条。这些星的效果刚整颗重写过（“新星条”是现在的样子），可星条里有三样还照旧本事写着，要你照新本事重写：

1. 【调用】：一行，告诉跑卡的模型什么时候用这一条。照旧星条那一行的写法：前头的地方、年月照抄（“在诸国·焦土之界，”“灰的年月里，”），后头写持有人在做什么、碰上什么、或者有人问起什么时用，落在新本事上。持有人的名字照旧。以“时用。”收尾。
2. 来历：一到两句，写持有人头一回露出这份天赋的那件事，挑小时候或者刚长成的时候，写成看得见的场面。人、地方、年纪、家里是做什么的照旧星条里的事实（旧星条里那一段“【星名】是……”后头的几句就是旧来历），只是露出来的本事换成新本事。每一句末尾带（★）。不要重复新星条头一段已经说过的“谁家常有”那一句。
3. 修行关联：这颗星吃哪几门 Skill，两到四门，顿号隔开。挑这张卡常用的 Skill 名：察觉、感知、意志、身法、骑术、锻造、举重、统率、医疗、书写、鉴定、记忆、交涉、隐匿、奔跑、歌唱、烹饪、旅行、冥想、生存、游泳、学识、看护、潜行、信仰、驯兽、锻体、药学、驾车、追踪、祷告、机械、投掷、攀爬、发现隐藏、耐力、格挡、武器熟练度、射术、魔力操控、元素亲和。新本事用得上哪几门就挑哪几门。

规矩：
- 中文西幻语域，句子通顺，有人味。不写“他是天生的”“这份天赋让他”这种空话，写他做了什么、谁看见了。
- 不用这些字和标点：账、清点、记账、名册、一丝、一抹、威压、修为、时辰、能量、系统、坐标、频率；月亮、月光、新月、满月这些月相的字；破折号、分号、感叹号、省略号。冒号也不要用。
- 不加旧星条和新星条里都没有的设定（新的人名、新的地名、新的组织）。
- 不改星名，不改别的栏。

把成稿写成一个 JSON 文件，是一个数组，一颗星一个对象：{"id": 照抄, "调用": "【调用】……时用。", "来历": "……（★）……（★）", "修行关联": "察觉、身法"}。数组里的颗数、次序跟下面一样。

'''


def old_text(f):
    r = subprocess.run(['git', 'show', 'HEAD:' + f], cwd=ROOT, capture_output=True)
    return r.stdout.decode('utf-8') if r.returncode == 0 else ''


def blocks_by_name(text):
    return {name: text[st:en].strip() for st, en, name in S.cut_blocks(text)}


def items():
    T = [(i, how) for i, how, ren in S.targets() if how == '整颗重写']
    files = S.sources()
    idx = S.index(files)
    out = []
    for i, how in T:
        s = S.NEW[i]
        oldn = S.OLD[i]['name']
        fs = idx.get(s['name'], [])
        if len(fs) != 1:
            continue
        f = fs[0]
        nb = blocks_by_name(open(os.path.join(ROOT, f), encoding='utf-8').read()).get(s['name'])
        ob = blocks_by_name(old_text(f)).get(oldn)
        if not nb or not ob:
            continue
        out.append({'id': i, 'file': f, 'old': ob, 'new': nb})
    out.sort(key=lambda x: (x['file'], str(x['id'])))
    return out


def cut():
    os.makedirs(HERE + '批', exist_ok=True)
    its = items()
    jobs = []
    for k in range(0, len(its), 25):
        name = 'G%02d' % (k // 25 + 1)
        jobs.append(name)
        body = [RULES]
        for x in its[k:k + 25]:
            body.append('## id %s（%s）\n\n旧星条：\n\n%s\n\n新星条：\n\n%s\n' % (x['id'], x['file'], x['old'], x['new']))
        open(HERE + '批/%s.md' % name, 'w', encoding='utf-8', newline=NL).write(NL.join(body))
    open(HERE + '批/_活.txt', 'w', encoding='utf-8', newline=NL).write(NL.join(jobs) + NL)
    print('颗数', len(its), '活', len(jobs))


def run(args):
    j = int(args[args.index('-j') + 1]) if '-j' in args else 8
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    os.makedirs(HERE + '成稿', exist_ok=True)
    jobs = open(HERE + '批/_活.txt', encoding='utf-8').read().split()
    todo = [x for x in jobs if not os.path.exists(HERE + '成稿/%s.json' % x)]
    print('要跑', len(todo), flush=True)

    def one(name):
        msg = '读 %s批/%s.md，照里面的规矩写成稿，写到 %s成稿/%s.json。只写这一个文件，不许运行任何终端命令，不改别的文件。' % (HERE, name, HERE, name)
        subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '25m', '-p', msg], cwd=ROOT, shell=True, capture_output=True)
        print(name, '到了' if os.path.exists(HERE + '成稿/%s.json' % name) else '没写出来', flush=True)

    with ThreadPoolExecutor(j) as ex:
        list(ex.map(one, todo))


def check(o, x):
    p = []
    for k in ('调用', '来历', '修行关联'):
        v = o.get(k, '')
        if not v:
            p.append('缺' + k)
            continue
        for b in BAN:
            if b in v:
                p.append('%s有“%s”' % (k, b))
        if '：' in v or ':' in v:
            p.append(k + '有冒号')
    if not o.get('调用', '').startswith('【调用】') or not o.get('调用', '').endswith('时用。'):
        p.append('调用开头结尾不对')
    if '（★）' not in o.get('来历', ''):
        p.append('来历没带★')
    if len(o.get('来历', '')) > 170:
        p.append('来历过长 %d' % len(o.get('来历', '')))
    return p


def splice(block, o):
    lines = block.split('\n')
    out = []
    for ln in lines:
        if ln.startswith('【调用】'):
            out.append(o['调用'])
        elif ln.startswith('- 修行关联：'):
            out.append('- 修行关联：' + o['修行关联'].rstrip('。') + '。')
        else:
            out.append(ln)
    # 来历接在头一段（【星名】……）后头
    for n, ln in enumerate(out):
        m = re.match(r'### (.+?) \(', out[0])
        if m and ln.startswith('【%s】' % m.group(1)):
            out[n] = ln + o['来历']
            break
    if not any(l.startswith('- 修行关联：') for l in out):
        for n, ln in enumerate(out):
            if ln.startswith('- 主动：') or (ln.startswith('- 被动：') and not any(l.startswith('- 主动：') for l in out)):
                out.insert(n + 1, '- 修行关联：' + o['修行关联'].rstrip('。') + '。')
                break
    return '\n'.join(out)


def recv(args):
    write = '--write' in args
    its = {str(x['id']): x for x in items()}
    got = {}
    for f in sorted(glob.glob(HERE + '成稿/G*.json')):
        try:
            for o in json.load(open(f, encoding='utf-8')):
                got[str(o.get('id'))] = o
        except Exception as e:
            print('读不了', f, e)
    bad = 0
    byfile = collections.defaultdict(list)
    for i, o in got.items():
        x = its.get(i)
        if not x:
            continue
        p = check(o, x)
        if p:
            bad += 1
            print('  核不过', i, S.NEW[x['id']]['name'], '；'.join(p))
            continue
        byfile[x['file']].append((x, o))
    print('收到', len(got), '要的', len(its), '核不过', bad, '没到', len([i for i in its if i not in got]))
    n = 0
    for f, lst in byfile.items():
        path = os.path.join(ROOT, f)
        t = open(path, encoding='utf-8').read()
        for x, o in lst:
            nb = blocks_by_name(t).get(S.NEW[x['id']]['name'])
            if not nb or nb not in t:
                print('  找不到星条', f, x['id'])
                continue
            t = t.replace(nb, splice(nb, o), 1)
            n += 1
        if write:
            open(path, 'w', encoding='utf-8', newline=NL).write(t)
    print('拼了', n, '' if write else '（没写，加 --write）')


if __name__ == '__main__':
    a = sys.argv[1:]
    {'cut': lambda: cut(), 'run': lambda: run(a), 'recv': lambda: recv(a)}[a[0]]()
