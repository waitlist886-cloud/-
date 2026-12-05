#!/usr/bin/env python3
# 12-05 大图书馆的书交 Claude API 洗（用户：“图书馆的那本公理派给api洗一下试试吧，使用我们的文风约束。以及追加补充一点，
# 像是这种类似的偏向‘教科书’的书籍或者理科书籍可以大方的使用科学和专用名称，不用为了口语化而口语化”）。
# 文风约束取卡里正文那几节（主提示词 07：旁白的措辞和句子、表达约束、这是西幻），加图书馆一直守的规矩（派活说明_第四批 那一套）。
# 材料：书自己设计备注里“取材”列的文件，挑出标题带作者名或书里点到的那几节；另可在命令行加别的节。
#   python -I -X utf8 底稿/洗稿_图书馆/api_wash.py try <书稿文件名> [模型…]     直接发（不走批处理），写 API试洗/<书>_<模型>.md，印用量和钱
#   python -I -X utf8 底稿/洗稿_图书馆/api_wash.py show <书稿文件名>              只印拼出来的提示有多长、带了哪几节材料
import io
import json
import os
import re
import sys
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'api'))
BOOKS = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆', '书稿')
OUT = os.path.join(HERE, 'API试洗')
P07 = os.path.join(ROOT, '底稿', '状态栏', '大框', '主提示词', '07_正文怎么写.md')
PRICE = {'claude-fable-5-2': (8.0, 40.0), 'claude-opus-5-5': (4.0, 20.0), 'claude-sonnet-5-5': (2.0, 10.0)}
# 理科、教科书一类的厅和书：放开用科学名词
SCI_HALLS = ('奥法与工程厅',)


def rd(p):
    return io.open(p, encoding='utf-8').read()


def sec07():
    """正文那几节里跟写书相干的：旁白怎么写（叙述、措辞、句子和段）、表达约束、这是西幻。跑团格式的（§话、推演、防抢话）不带。"""
    s = rd(P07)
    parts = []
    for name in ('旁白怎么写', '表达约束（只有这几条）', '这是西幻'):
        m = re.search(r'\n## %s\n(.*?)(?=\n## )' % re.escape(name), s, re.S)
        if m:
            body = m.group(1)
            if name == '旁白怎么写':
                body = re.split(r'\n景和人：', body)[0]
            parts.append('## %s\n%s' % (name, body.strip()))
    return '\n\n'.join(parts)


RULES = '''# 你在做什么

日式西幻 JRPG 角色卡《奥尔德兰年代记》的介绍页里有一座“大图书馆”，几百本书都是这个世界里有名有姓的人写的，玩家在页面上点开就能读。你要把其中一本重新洗一遍：事情、数字、设定、结构都不变，把字写成这本书的作者真会写出来的样子，读的人读得懂、读得下去、读完知道它讲了什么。

玩家对这些书的反馈：“一堆晦涩神秘小作文读起来费劲”“语焉不详”“旁白看不懂”“鱼腥味太重、ai 味”。所以这一遍要治的是：哑谜、冷笔（段尾一个又短又硬的句子装余韵、往小处收、拿一样东西顶替要说的话）、句子缺主语、新名词不交代、作者的口气不像这个人。

# 先想清楚三样

1. 现实里同一类的书是怎么写的（教科书、讲义、序言、回忆录、法典、游记……），学它的做法和口气：开头跟读者说什么、怎么称呼读者、术语怎么带出来、举什么例子、条目怎么排。只学做法，不抄句子，不带现实里的人名地名书名。
2. 写这本书的人：照材料里这个人的档案和声口。他平时干什么，写给谁看，为什么写，在哪写，手边有什么。作者的脾气和口头禅要留着，作者本来就说话绕、爱卖关子的，留他两三处毛病，别处照样把事说清。
3. 读的人读得懂：把自己当成书里写明的读者，再当成一个头一回点开、不认识这个世界的玩家，各读一遍。每一节读完说得出它讲了什么。这个世界自己的名词头一回出现，照作者的口气顺手带半句它是什么。一件事讲完整：谁、做了什么、后来怎样。

# 一字不动的

- 书头那几行 `> ` 元信息（厅、作者、成书、装帧、篇幅）、`## ` 小标题、扉页、目录、〔图〕〔注〕〔剧透〕这些〔〕标记、注脚（青墨、学生添的那些）、设计备注，原样照抄，一个字不改。
- 事实、数字、年份、人名、地名、器物名、术语的名字（这个世界已有的名词都有来源，不换成白话解释，只能在旁边带一句说明）。
- 歌、诗、誓词、祷文、名录、表格、公理条文这种本来就是短句定型的，不动。
- 不添原稿和材料里没有的设定。为了把事讲清要补的细节，只用书里或材料里已经有的。材料里标着“只给 AI”、真相、剧透的那一层，书里原来没写到的，照旧不写。

# 篇幅

跟原稿差不过两成。该重写的整节重写，不设改动多少的上限。

# 卡面标点和禁字

- 叙述不用 ——、—、；、…、！，也不用分号。引号里人说的话可以用 ！ 和 ……。
- 冒号只用在标签行和引语前。
- 不写月相：新月、满月、残月、月牙、弦月、月亮、月光（这个世界的月不这么写）。
- 东方语感的字和中式口语、古文不用（爹、娘、俺、啥、咱、吾、汝、灶、庙、师父、徒弟、银子、铜钱、客栈、掌柜、时辰、丈、尺、寸、刻当时间单位……）。
'''

SCI = '''# 这一本是教科书、讲义、理论书

这一类书（讲义、教科书、算学、工程、自然科学的书，兵书、技艺谱、路册，法典和判例，名录、地理志、药典，神学和教义问答）可以大方地用这门学问的专门名称，比如算学和工程里的公理、引理、推论、命题、证明、定义、热膨胀、膨胀系数、密铺、重心、反馈、刚度、应力、方程组、迭代，武艺里的架势、步法、间距、破绽、发力，修行里的位阶、命星、命路、Art、Skill、熟练度，法典里的条、款、罚则、判例，药典里的药性、用量、禁忌。该用术语的地方就用术语，用准，头一回出现时照作者的口气带半句是什么意思就行。不为了口语化而口语化：不把一个准确的术语换成一串家常话，不把推导、条文、招式拆解写成闲聊，不为了亲切拆散该有的逻辑步骤。作者讲课的口气、脾气、玩笑照留，那是人；术语和道理照这门学问本来的样子写，那是书。
'''
THEORY = set()      # 分堆.tsv 里给 Fable 的那一堆（讲道理、给规矩、教本事的书），用 SCI 那一节
SPLIT = os.path.join(HERE, '分堆.tsv')
if os.path.exists(SPLIT):
    for _l in io.open(SPLIT, encoding='utf-8'):
        _p = _l.rstrip('\n').split('\t')
        if len(_p) == 2 and _p[1].startswith('claude-fable'):
            THEORY.add(_p[0])

OUTFMT = '''# 交什么

先写整本洗好的书，格式跟原稿一模一样（从 `# 书名` 那一行起，到设计备注末尾）。然后另起一行写 `=====改动单=====`，下面写：
- 现实参照：照了哪两三类、哪几本书的做法（凭记得的就写凭记得）。
- 作者是谁、写给谁、为什么写，你照这个定了什么口气。
- 改得最大的五到八处：原句、改后、为什么。
- 留着没改的冷句、绕的地方和缘故。
- 跟材料对不上、拿不准的地方（照原稿没改的也列）。
不加别的说明，不用代码块包。
'''


def sections(path, keys):
    """从一份条目文件里挑标题带 keys 之一的 ## 节"""
    s = rd(path)
    out = []
    for m in re.finditer(r'(?ms)^## (.+?)$(.*?)(?=^## |\Z)', s):
        if any(k in m.group(1) for k in keys):
            out.append('## ' + m.group(1) + m.group(2).rstrip())
    return out


MAT_CAP = 30000      # 一本书带的材料至多这么多字（一节太长只取头上）
SEC_CAP = 9000
FULLCARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_全本.json')
_CE = None


def card_entries():
    """全本卡里每一条：(标题, 正文)。标题是正文头一行 # 后头那一截"""
    global _CE
    if _CE is None:
        c = json.load(io.open(FULLCARD, encoding='utf-8'))
        _CE = []
        for e in c['prompt']['lorebook']:
            s = e.get('content', '')
            m = re.match(r'#+ ?(.+)', s)
            if m:
                _CE.append((m.group(1).strip(), s))
    return _CE


def material(book):
    """书设计备注“取材”那一行列的文件里挑相干的节：标题带作者名（全名、名、姓）、取材里写的“人物某某”，
    或者取材那一行在这个文件后头括号里点到的词。没有取材的书不带材料。"""
    s = rd(os.path.join(BOOKS, book))
    au = re.search(r'^> 作者｜([^。，、\n]+)', s, re.M)
    author = au.group(1).strip() if au else ''
    take = re.search(r'取材：(.*)', s)
    line = take.group(1) if take else ''
    keys = set()
    for nm in re.split(r'[ 　、，和]|说|记|写|讲|编|批', author):
        nm = re.sub(r'[（(].*$', '', nm).strip()
        if 2 <= len(nm) <= 12 and nm not in ('不署名', '正文'):
            keys.add(nm)
            for part in nm.split('·'):
                if len(part) >= 2:
                    keys.add(part)
    for k in re.findall(r'人物([^（，、\s`]{2,8})', line):
        keys.add(k)
    mats, total = [], 0
    # 取材多半写的是卡里条目的名字（「旅途同行：麦伦」「刈龙之镰」），照条目标题去全本卡里捞；作者是卡里有条目的人，他那几条先放
    qs = []
    for q in re.findall(r'「([^」]{2,40})」', line):
        qs.append(q)
        if '：' in q:
            qs.append(q.split('：', 1)[1])
    hits = []
    for t, body in card_entries():
        if any(k in t for k in keys if len(k) >= 2) and re.search(r'人物|旅伴|旅途同行|凡世至强|传奇|档案', t):
            hits.append((0, t, body))
        elif any(q in t for q in qs):
            hits.append((1, t, body))
    seen = set()
    for _, t, body in sorted(hits, key=lambda x: x[0]):
        if t in seen:
            continue
        seen.add(t)
        blk = '### 卡里条目｜%s\n\n%s' % (t, body[:SEC_CAP])
        if total + len(blk) > MAT_CAP:
            break
        mats.append(blk)
        total += len(blk)
    for m in re.finditer(r'`([^`]+\.md)`(?:（([^）]*)）)?', line):
        f, hint = m.group(1), m.group(2) or ''
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            continue
        hk = set(keys) | set(w for w in re.split(r'[、，。；\s]', hint) if 2 <= len(w) <= 10)
        got = [g[:SEC_CAP] for g in sections(p, sorted(hk))]
        if not got:
            continue
        blk = '### 取自 %s\n\n' % f + '\n\n'.join(got)
        if total + len(blk) > MAT_CAP:
            blk = blk[:max(0, MAT_CAP - total)]
        if blk:
            mats.append(blk)
            total += len(blk)
        if total >= MAT_CAP:
            break
    return author, mats


def system_for(book):
    hall = book.split('_')[0]
    sci = hall in SCI_HALLS or book[:-3] in THEORY
    return RULES + '\n\n# 卡里正文的文风约束（照这几节写；跟跑团格式有关的话，书里用不上就不管）\n\n' + sec07() + '\n\n' + (SCI if sci else '') + '\n' + OUTFMT


def prompt(book):
    hall = book.split('_')[0]
    author, mats = material(book)
    user = '这一本：`%s`（%s）。\n\n# 材料（作者和书里写到的事在卡里的条目）\n\n%s\n\n# 原稿\n\n%s' % (book, hall, '\n\n'.join(mats) or '（没有挑出材料）', rd(os.path.join(BOOKS, book)))
    return system_for(book), user, author, mats


CHUNK = 9000        # 正文过一万二千字的书照 ## 一节一节切成几段交，一段至多这么多字（一份的输出连思考装得下）
LONG = 12000


def chunks(book):
    """长书照 ## 切段：头一段带书头和扉页、目录，设计备注不交（照抄原稿），各段单独洗再接回去"""
    s = rd(os.path.join(BOOKS, book))
    body, _, notes = s.partition('\n## 设计备注')
    if len(body) <= LONG:
        return None, notes
    parts = re.split(r'(?m)(?=^## )', body)
    out, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) > CHUNK:
            out.append(cur)
            cur = ''
        cur += p
    if cur:
        out.append(cur)
    return out, notes


CHUNK_FMT = '''# 这一本太长，分段交

整本分 %d 段，这是第 %d 段。只洗这一段，原样从这一段第一行写到最后一行，不写书里别的段，不写设计备注。前后段的事照材料和这一段上下文接得上就行。末尾照样另起一行写 `=====改动单=====` 和这一段的改动单。
'''


def jobs(only=None):
    """一本书一份（长书一段一份）；模型照 分堆.tsv"""
    model = {}
    for l in io.open(SPLIT, encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if len(p) == 2:
            model[p[0]] = p[1]
    J = []
    for name, m in sorted(model.items()):
        if only and name not in only:
            continue
        book = name + '.md'
        if os.path.exists(os.path.join(DONE, name + '.md')):
            continue
        system, user, author, mats = prompt(book)
        cs, _ = chunks(book)
        if not cs:
            J.append((name, 0, 1, m, system, user))
            continue
        head = user.split('# 原稿\n\n')[0]
        for k, c in enumerate(cs):
            J.append((name, k, len(cs), m, system + '\n' + CHUNK_FMT % (len(cs), k + 1), head + '# 原稿（第 %d 段，共 %d 段）\n\n%s' % (k + 1, len(cs), c)))
    return J


DONE = os.path.join(HERE, 'API洗')
BATCH = os.path.join(DONE, '日志', 'batch.json')


def params(m, system, user):
    p = {'model': m, 'max_tokens': 128000, 'system': system, 'messages': [{'role': 'user', 'content': user}]}
    if not m.startswith('claude-fable'):
        p['thinking'] = {'type': 'adaptive'}
        p['output_config'] = {'effort': 'high'}
    return p


def batch(cmd, only=None):
    import review_batch as rb
    os.makedirs(os.path.join(DONE, '日志'), exist_ok=True)
    if cmd in ('build', 'submit'):
        J = jobs(only)
        nb = len(set(j[0] for j in J))
        print('要洗 %d 本，%d 份（长书切段）；Fable %d 份、Opus %d 份｜请求合计 %d 字' % (nb, len(J), sum(1 for j in J if 'fable' in j[3]), sum(1 for j in J if 'opus' in j[3]), sum(len(j[4]) + len(j[5]) for j in J)))
        if cmd == 'submit' and J:
            reqs = [{'custom_id': 'b_%d' % i, 'params': params(j[3], j[4], j[5])} for i, j in enumerate(J)]
            d = json.loads(rb.call(rb.API, {'requests': reqs}))
            json.dump({'id': d['id'], 'jobs': [[j[0], j[1], j[2], j[3]] for j in J]}, io.open(BATCH, 'w', encoding='utf-8'), ensure_ascii=False)
            print('交上去了：', d['id'], d.get('processing_status'))
        return
    if cmd == 'wait':
        b = json.load(io.open(BATCH, encoding='utf-8'))
        for _ in range(1440):
            d = json.loads(rb.call(rb.API + '/' + b['id']))
            print(time.strftime('%H:%M'), d.get('processing_status'), d.get('request_counts'), flush=True)
            if d.get('processing_status') == 'ended':
                break
            time.sleep(120)
        got, cost = {}, 0.0
        for line in rb.call(d['results_url']).splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            name, k, n, m = b['jobs'][int(r['custom_id'].split('_')[1])]
            res = r['result']
            if res['type'] != 'succeeded':
                print('！%s 第%d段没成：%s' % (name, k + 1, json.dumps(res, ensure_ascii=False)[:200]))
                continue
            msg = res['message']
            u = msg.get('usage', {})
            pr = PRICE.get(m, (4.0, 20.0))
            cost += (u.get('input_tokens', 0) * pr[0] + u.get('output_tokens', 0) * pr[1]) / 1e6 / 2
            text = ''.join(c.get('text', '') for c in msg['content'] if c.get('type') == 'text')
            if msg.get('stop_reason') != 'end_turn':
                print('！%s 第%d段停在 %s' % (name, k + 1, msg.get('stop_reason')))
            got.setdefault(name, {})[k] = (n, text, m)
        for name, parts in sorted(got.items()):
            n = next(iter(parts.values()))[0]
            if len(parts) < n:
                print('！%s 只回来 %d/%d 段，先不拼' % (name, len(parts), n))
                for k, (_, text, m) in parts.items():
                    io.open(os.path.join(DONE, '日志', '%s_第%d段.txt' % (name, k + 1)), 'w', encoding='utf-8').write(text)
                continue
            books, notes = [], []
            for k in range(n):
                t, _, nt = parts[k][1].partition('=====改动单=====')
                books.append(t.strip())
                notes.append(('## 第 %d 段\n\n' % (k + 1) if n > 1 else '') + nt.strip())
            full = '\n\n'.join(books)
            if n > 1:      # 切过段的，设计备注照原稿接回去
                full += '\n\n## 设计备注' + chunks(name + '.md')[1]
            io.open(os.path.join(DONE, name + '.md'), 'w', encoding='utf-8').write(full.strip() + '\n')
            io.open(os.path.join(DONE, '改动单', name + '.md'), 'w', encoding='utf-8').write('\n\n'.join(notes).strip() + '\n') if os.path.isdir(os.path.join(DONE, '改动单')) else None
        print('合计约 $%.2f（批处理价）' % cost)


def call(model, system, user):
    from claude_api import key
    params = {'model': model, 'max_tokens': 64000, 'system': system, 'messages': [{'role': 'user', 'content': user}]}
    if not model.startswith('claude-fable'):
        params['thinking'] = {'type': 'adaptive'}
        params['output_config'] = {'effort': 'high'}
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps(params).encode('utf-8'), method='POST',
                                 headers={'x-api-key': key(), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=1800).read().decode('utf-8'))


def main():
    sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
    a = sys.argv[1:]
    if a[0] == 'batch':
        os.makedirs(os.path.join(DONE, '改动单'), exist_ok=True)
        return batch(a[1], set(x.replace('.md', '') for x in a[2:]) or None)
    cmd, book = a[0], a[1]
    if not book.endswith('.md'):
        book += '.md'
    system, user, author, mats = prompt(book)
    print('作者', author, '｜材料', len(mats), '份', '｜system %d 字、user %d 字' % (len(system), len(user)))
    if cmd == 'show':
        for m in mats:
            print('  ', m.split('\n')[0], len(m))
        return
    models = a[2:] or ['claude-opus-5-5']
    os.makedirs(OUT, exist_ok=True)
    res = {}

    def run(m):
        t0 = time.time()
        try:
            d = call(m, system, user)
        except Exception as e:
            res[m] = ('没成：%s' % str(e)[:300], None, 0)
            return
        res[m] = (''.join(c.get('text', '') for c in d['content'] if c.get('type') == 'text'), d, time.time() - t0)
    th = [threading.Thread(target=run, args=(m,)) for m in models]
    [t.start() for t in th]
    [t.join() for t in th]
    for m in models:
        text, d, sec = res[m]
        if d is None:
            print(m, text)
            continue
        u = d.get('usage', {})
        thk = (u.get('output_tokens_details') or {}).get('thinking_tokens', 0)
        pr = PRICE.get(m, (4.0, 20.0))
        cost = (u.get('input_tokens', 0) * pr[0] + u.get('output_tokens', 0) * pr[1]) / 1e6
        book_txt, _, notes = text.partition('=====改动单=====')
        stem = os.path.join(OUT, '%s_%s' % (book[:-3], m.replace('claude-', '')))
        io.open(stem + '.md', 'w', encoding='utf-8').write(book_txt.strip() + '\n')
        io.open(stem + '_改动单.md', 'w', encoding='utf-8').write(notes.strip() + '\n')
        print('%s：书 %d 字（原 %d）｜进 %d 出 %d（思考 %d）｜%.0f 秒｜停在 %s｜$%.2f（批处理减半 $%.2f）' % (
            m, len(book_txt.strip()), len(rd(os.path.join(BOOKS, book))), u.get('input_tokens', 0), u.get('output_tokens', 0), thk, sec,
            d.get('stop_reason'), cost, cost / 2))


if __name__ == '__main__':
    main()
