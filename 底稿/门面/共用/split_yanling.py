#!/usr/bin/env python3
# 完整版转成 yanling（kind yanling.play.card）的小包（12-16）。
#   python -X utf8 底稿/门面/共用/split_yanling.py <全本.json> <DLC目录> <DLC版本> <网站导出的 .yanling.json> <出目录> [--max-mb 1.9]
# 外壳、简介、提示词用网站导出的那一份（用户改过简介），只重装世界书。字段对照是拿 01 号包导进去再导出来逐条比出来的：
#   触发词、黑名单各拼成一串，“, ”隔开；AND/OR、扫描深度、扫描范围照搬；优先级没有，先后照原卡；加权抽一条没见到对应的写法。
# 所以这里改两样：1 正则里不留逗号（no_comma，见下）；2 加权条目写成一条，叫模型自己抽。
import collections, copy, datetime, glob, json, os, re, sys, uuid, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import split_card as S


def atoms(p):
    """把正则切成 [文字, 量词]，分组当一个整体。"""
    out, i = [], 0
    while i < len(p):
        j = i
        if p[i] == '\\':
            m = re.match(r'\\(?:u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|.)', p[i:], re.S); j = i + m.end()
        elif p[i] == '[':
            j = i + 1
            while p[j] != ']':
                j += 2 if p[j] == '\\' else 1
            j += 1
        elif p[i] == '(':
            d, j = 0, i
            while True:
                if p[j] == '\\': j += 2; continue
                if p[j] == '[':
                    j += 1
                    while p[j] != ']': j += 2 if p[j] == '\\' else 1
                    j += 1; continue
                d += (p[j] == '(') - (p[j] == ')'); j += 1
                if d == 0: break
        else:
            j = i + 1
        m = re.match(r'(?:[*+?]|\{\d+(?:,\d*)?\})\??', p[j:])
        q = m.group() if m and p[i] not in '|^$' else ''
        out.append((p[i:j], q)); i = j + len(q)
    return out


WIDE = collections.Counter()


def body(p):
    r = ''
    for a, q in atoms(p):
        if a[0] == '(':
            h = re.match(r'\((?:\?(?:[:=!]|<[=!]))?', a).group()
            a = h + body(a[len(h):-1]) + ')'
        else:
            a = a.replace(',', r'\x2c').replace('，', r'\uff0c').replace('、', r'\u3001')
        m = re.match(r'\{(\d+),(\d*)\}', q)
        if not m:
            r += a + q; continue
        lo = int(m[1]); head = a * lo if lo < 4 else a + '{%d}' % lo
        if not m[2]:
            r += head + a + '*?'; continue
        n = int(m[2]) - lo
        if n > 30:          # 远距离的“至多几百字以内”放成这一条消息里都算
            WIDE[q] += 1; r += head + a + '*?'
        else:               # 一层套一层的可有可无，跟 {0,n} 一模一样，也不会回溯爆掉
            r += head + '(?:%s' % a * n + ')?' * n
    return r


def no_comma(w):
    if not (w[0] == '/' and w.rfind('/') > 0) or not re.search('[,，、]', w):
        return w
    k = w.rindex('/')
    x = '/' + body(w[1:k]) + w[k:]
    assert not re.search('[,，、]', x), x
    return x


SEAL = None
def fold(es):
    """加权条目 → 一条叫模型自己抽的。命运骰六条并成一条。"""
    out, dice = [], [e for e in es if e['contentMethod'] == 'weighted' and '命运骰' in e['contents'][0]['content']]
    for e in es:
        if e['contentMethod'] != 'weighted':
            out.append(e); continue
        c = [x['content'] for x in e['contents']]
        if e in dice:
            if e is not dice[0]:
                continue
            assert len(dice) == 6
            seal = [re.search(r'命运骰：(\d+\S)', x)[1] for x in c]
            tail = dice[-1]['contents'][0]['content'].split('\n', 1)[1]
            assert '骰是平台掷的，你只抄' in tail, tail
            tail = tail.replace('骰是平台掷的，你只抄', '骰由你在动笔以前掷好，掷完只抄')
            t = ('# 本轮的六颗命运骰\n动笔以前先掷六颗二十面骰，1 到 20 每个点数机会一样，六颗各掷各的，跟剧情顺不顺、谁在出手没有关系。'
                 '先把六颗定死，再想这一轮怎么写，写到一半不许回头改。低点数和高点数一样常见，别总落在 10 到 17 之间，也别跟上一轮一样。'
                 '\n点数后头的印字照这张表：' + ' '.join(seal) + '\n' + tail)
        else:
            t = ('# 备用的一张表（这一轮只用一条）\n下面 %d 条里随机抽一条来用，每条机会一样，别总挑开头几条，别跟上一回抽到的重。'
                 '没抽到的当作没看见，不在正文里提这张表。\n' % len(c)) + '\n'.join('%d. %s' % (i + 1, x) for i, x in enumerate(c))
        n = {k: v for k, v in e.items() if k != 'contents'}
        n.update(content=t, contentMethod='single'); out.append(n)
    return out


# 那边没见到加权抽取，骰子改成模型自己掷，提示词里说“平台掷、你只抄”的几句跟着换（每句要正好一处）
DICE = {'prompt': [
    ('每一轮的提示里都会附上六颗命运骰（d20，写成 本轮第一颗命运骰：n）。动笔以前，先在 §环境 下一行写', '每一轮动笔以前，你先掷好六颗命运骰（d20，掷法和印字表见【本轮的六颗命运骰】那一条），在 §环境 下一行写'),
    ('把第一颗到第六颗的点数按照提示原样抄录', '把第一颗到第六颗掷出来的点数照实写下'),
    ('提示里每颗骰的点数后面连着一个字，那是这颗骰的印，抄进 §骰 的时候点数连着印一起抄', '每个点数有一个固定的字，那是这颗骰的印，写进 §骰 的时候点数连着印一起写'),
    ('提示里没有命运骰的回合不写 §骰 那一行，直接按实力判定，不要自行编造点数。', '功能命令轮不写 §骰 那一行。'),
    ('每一轮动笔前先看提示里有没有命运骰，有就写 §骰，', '每一轮动笔前先掷，先写 §骰，'),
    ('骰子是平台掷的，你只抄，不掷。抄的时候把点数改大改小', '骰子在想好剧情以前就掷定，掷定以后只照着用。用的时候把点数改大改小'),
    ('（提示里带着六颗命运骰的回合才写：按第一颗到第六颗的次序原样抄，', '（每一轮都写，功能命令轮除外：按第一颗到第六颗掷出来的次序写，'),
    ('提示里有时还附着几张从骰表抽出的牌，行首写着【路上】【天气】【差事】【迷宫馈赠】，和命运骰一样每轮重抽，用得上才用', '提示里有时还附着几张骰表，各条行首写着【路上】【天气】【差事】【迷宫馈赠】，用得上的时候一张表随机抽一条，每轮重抽'),
], 'suffix': [
    ('提示里有六颗命运骰就写 §骰，从第一颗到第六颗原样抄，点数连着印字，一颗也不改。骰是平台掷的，你只抄不掷。', '先掷六颗命运骰写进 §骰，从第一颗到第六颗，点数连着印字，1 到 20 机会一样，掷定了一颗也不改，不照剧情挑点数。'),
]}


uid = lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL, 'aldran/' + s))
def conv(e, i):
    if any(w.endswith('展对') for w in e['triggerWords']):      # 12-13 那一版里被顿号切成两半的一条，接回去
        t = e['triggerWords']; q = next(j for j, w in enumerate(t) if w.endswith('展对'))
        e = dict(e, triggerWords=t[:q] + [t[q] + '、' + t[q + 1]] + t[q + 2:])
    tw, bw = [no_comma(w) for w in e['triggerWords']], [no_comma(w) for w in e['blackListWords']]
    return dict(id=uid('e%d' % i), title='', memo='', enabled=e['enabled'],
                trigger=dict(scan=e['triggerRange'], expr=', '.join(tw), logic=e['triggerWordsType'],
                             blacklist=', '.join(bw), blacklistLogic=e['blackListWordsType'], scanDepth=e['scanDepth']),
                groups=[], contents=[dict(id=uid('c%d' % i), text=e['content'], inject='retrieval', maxTriggers=0)])


def main():
    src, dlc, ver, web, out = [a for a in sys.argv[1:] if not a.startswith('--')][:5]
    MAX = int(float(sys.argv[sys.argv.index('--max-mb') + 1] if '--max-mb' in sys.argv else 1.9) * 1e6)
    lb = json.load(open(src, encoding='utf-8'))['prompt']['lorebook']
    W = json.load(open(web, encoding='utf-8'))
    assert W['kind'] == 'yanling.play.card' and W['version'] == 1
    own = {}
    for f in sorted(glob.glob(os.path.join(dlc, '奥尔德兰DLC_*_%s.json' % ver))):
        n = os.path.basename(f)[len('奥尔德兰DLC_'):-len('_%s.json' % ver)]
        for e in json.load(open(f, encoding='utf-8'))['prompt']['lorebook']:
            own[S.norm(e)] = n
    G = collections.OrderedDict((g, []) for g in ['底卡'] + S.ERAS); D = collections.OrderedDict()
    # 每轮都要在的（功能、开关、常亮）放进最前头一份，单导 01 也能掷骰、有规矩
    for e in lb:
        n = own.get(S.norm(e))
        (D.setdefault('DLC ' + n, []) if n else G[S.group_of(e)]).append(e)
    G['底卡'].sort(key=lambda e: 0 if '/^/' in e['triggerWords'] or e['folder'].startswith('92·') else 1)
    k = 0; groups = []
    for g, es in list(G.items()) + list(D.items()):
        r = []
        for e in fold(es):
            k += 1; c = conv(e, k); r.append((e['folder'], c, S.nbytes(c) + 1))
        groups.append((g, r))
    sk = copy.deepcopy(W); sk['card']['lore'] = []
    for f, rs in DICE.items():
        for x, y in rs:
            assert sk['card']['basics'][f].count(x) == 1, x
            sk['card']['basics'][f] = sk['card']['basics'][f].replace(x, y)
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'); sk['exportedAt'] = now
    em = copy.deepcopy(sk); c = em['card']
    c['shell'].update(pageHtml='', hostCss=''); c['shell']['regex'] = dict(rules=[], folders=[]); c['basics'].update(prompt='', prefix='', suffix='')
    bins, cur, size = [], [], MAX - S.nbytes(sk)
    def close():
        nonlocal cur, size
        if cur: bins.append(cur)
        cur, size = [], MAX - S.nbytes(em) - 400
    for g, es in groups:
        tot = sum(b for _, _, b in es)
        if cur and (g in S.ERAS or (tot > size and g != '底卡') or (g.startswith('DLC') and not cur[-1][0].startswith('DLC'))): close()
        last = None
        for f, e, b in es:
            extra = 200 if f != last else 0; last = f
            if b + extra > size: close(); extra = 200
            cur.append((g, f, e)); size -= b + extra
    close()
    os.makedirs(out, exist_ok=True); assert not os.listdir(out), '出目录要是空的'
    lab = ['、'.join(collections.OrderedDict.fromkeys(g for g, _, _ in b)) for b in bins]; rows = []
    for i, b in enumerate(bins):
        same = [q for q in range(len(bins)) if lab[q] == lab[i]]; nm = lab[i].replace('DLC ', '')
        if 'DLC ' in lab[i]: nm = 'DLC_' + (nm if nm.count('、') < 3 else nm.split('、')[0] + '等%d包' % (nm.count('、') + 1))
        nm += '_%d' % (same.index(i) + 1) if len(same) > 1 else ''
        o = copy.deepcopy(sk if i == 0 else em)
        if i == 0: nm = '整卡'
        else:
            o['card']['title'] = o['card']['coverSeed'] = '奥尔德兰·世界书 %02d %s' % (i + 1, nm.replace('_', ' '))
            o['card']['intro'] = '奥尔德兰完整版世界书的第 %d 份，共 %d 份。' % (i + 1, len(bins))
        fs = collections.OrderedDict()
        for _, f, e in b: fs.setdefault(f, []).append(e)
        o['card']['lore'] = [dict(kind='folder', folder=dict(id=uid('f%d%s' % (i, f)), name=f, collapsed=i > 0, entries=es)) for f, es in fs.items()]
        fn = '%02d_%s.yanling.json' % (i + 1, nm)
        open(os.path.join(out, fn), 'w', encoding='utf-8', newline='').write(S.dumps(o))
        n = os.path.getsize(os.path.join(out, fn)); assert n < 2e6, fn
        rows.append((fn, len(b), n, lab[i]))
    back = [e for r in rows for f in json.load(open(os.path.join(out, r[0]), encoding='utf-8'))['card']['lore'] for e in f['folder']['entries']]
    assert len(back) == k and len({e['id'] for e in back}) == k
    texts = collections.Counter(e['contents'][0]['text'] for e in back)
    miss = [e for e in lb if e['contentMethod'] == 'single' and not texts[e['content']]]
    assert not miss
    nm_ = max(i for i, b in enumerate(bins) if not b[0][0].startswith('DLC')) + 1
    L = ['# 奥尔德兰完整版 %s，yanling 格式小包' % ver, '', '世界书原来 %d 条，六颗命运骰并成一条，现在 %d 条，拆成 %d 份，每份小于 2MB。' % (len(lb), k, len(rows)), '',
         '- 01 是整张卡：简介、介绍页、提示词、显示正则都在，用的是你从网站导出来的那一份。', '- 02 到 %02d 是本体剩下的世界书，%02d 往后是 DLC。这些份里只有世界书，别的都空着。' % (nm_, nm_ + 1), '',
         '| 文件 | 条数 | 大小 | 装了什么 |', '|---|---|---|---|'] + ['| %s | %d | %.2f MB | %s |' % (a, b, c / 1e6, d.replace('DLC ', '')) for a, b, c, d in rows]
    open(os.path.join(out, '00_说明.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
    z = out.rstrip('/\\') + '.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as f:
        for n in sorted(os.listdir(out)): f.write(os.path.join(out, n), n)
    print('\n'.join(L)); print('放宽的远距离', dict(WIDE)); print('最长触发', max(len(e['trigger']['expr']) for e in back), os.path.getsize(z) / 1e6)


if __name__ == '__main__':
    main()
