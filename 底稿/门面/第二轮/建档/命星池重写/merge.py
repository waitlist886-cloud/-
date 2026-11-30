# 命星重写｜把成稿写回建档池。在仓库根上跑：
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池重写/merge.py            只报
#   python -I -X utf8 底稿/门面/第二轮/建档/命星池重写/merge.py --apply    写回 底稿/门面/小样_外壳/data/stars.json
# 来源：成稿/<活名>.json（Gemini 写的），交稿/样稿_定稿.md（样稿那十颗），收稿改动.json（主会话验收时动的）。
# 收稿改动.json：{"pick": {"<id>": 1 或 2}, "edit": {"<id>": {"name": …, "brief": …, "rare": …, "desc": …}}, "hold": ["<id>" 先不换的]}
# 做的事：换名字、描述、稀有度、正文；俗称并成真命星；Unique 添 holder、拿掉原来那句“这一纪还有一个人……”；出改名表。
# 重跑没关系：头一回会把洗之前的池子存成 改前_stars.json，往后都从它出发。
import json, os, re, sys, collections

sys.stdout.reconfigure(encoding='utf-8')
HERE = '底稿/门面/第二轮/建档/命星池重写/'
POOL = '底稿/门面/小样_外壳/data/stars.json'
BASE = HERE + '改前_stars.json'
NL = chr(10)
TAB = chr(9)
sys.path.insert(0, HERE)
import wash, holders, chk

BOOK = {'moon': '月银纪', 'strife': '纷争纪', 'bronze': '山铜纪', 'maze': '迷宫纪'}
# 生卒表里的名字跟对照表里的叫法对不上的，手指过去
WHO_FIX = {'影舞宗师夜魇·暮隐': '夜魇', '教皇塞拉芬·伊利亚': '塞拉芬', '深井绘界师奥尔文·凯德': '奥尔文', '重装大将麦格尼·石雷': '麦格尼',
           '残响缝星者米蕾卡·斯温': '米蕾卡', '尼伯莱茵': '阿蕾缇娅'}


def life_of(L, who):
    who = WHO_FIX.get(who, who)
    if who in L:
        return L[who]
    for k, v in L.items():
        if k.startswith(who) or who.startswith(k) or who.split('·')[0] == k.split('·')[0]:
            return v
    return None


def holder_of(L, who, book):
    recs = life_of(L, who)
    if not recs:
        return None
    b = min([r[1]['b'] for r in recs if 'b' in r[1]] or [0])
    d = max([r[1]['d'] for r in recs if r[1].get('d')] or [0])
    how = recs[-1][1].get('h', '')
    h = {'who': WHO_FIX.get(who, who).split('·')[0] if who in WHO_FIX else who, 'era': book}
    if b:
        h['b'] = b
    if d:
        h['d'] = d
    elif re.search('失踪|不详|不裁定', how):
        h['lost'] = 1
    return h


ART_RARE = {'Rare': '各地的学校、行会和军中都有人教，常见。',
            'Epic': '成体系的一卷，肯教的人少，几百年里学成的屈指可数。',
            'Legend': '一整门的传承，几千年里学全的出不了几个。',
            'Unique': '这一版从古至今只在一个人手里，往后也不会有第二个人学得到。'}


def norm(o, kind):
    """成稿里几样机械的毛病，收稿时统一掉。"""
    for k in ('brief', 'rare', 'desc'):
        if isinstance(o.get(k), str):
            o[k] = re.sub(r'CD ?(\d+) ?小时', r'CD \1h', o[k].strip()).replace('"', '').replace(NL, '')
    if kind == 'O' and o.get('_old') and '只改' not in o.get('why', '') and '半句' not in o.get('why', ''):
        o['desc'] = o['_old']['desc']          # 老池正文不许动，说明里没写改了哪半句的一律用原样
    if kind == 'O' and o.get('_old'):
        o['name'] = o['_old']['name']          # 老池的名字不许换（成稿里有把引号换成「」的）
    if kind != 'O':
        for k in ('brief', 'rare', 'desc'):          # 丈是中式的量词，换成步
            if isinstance(o.get(k), str):
                o[k] = re.sub(r'三十丈', '百步', o[k])
                # “息”当时间单位是古风的写法，换成平常的说法
                for x, y in (('三百息', '一刻钟'), ('一百息', '几分钟'), ('三十息', '半分钟'), ('十息', '十次呼吸'), ('三息', '三次呼吸'), ('一息', '一次呼吸')):
                    o[k] = re.sub('(?<![一二三四五六七八九十百千])' + x + '(?![尚之])', y, o[k])
                o[k] = re.sub(r'([一二三四五六七八九十百千万数几\d]+)丈', lambda m: m.group(1) + '步', o[k])
        for k in ('brief', 'rare', 'desc'):
            if isinstance(o.get(k), str):
                for x, y in (('后头', '后面'), ('前头', '前面'), ('头一回', '第一次'), ('身子', '身体'), ('照旧', '照常'), ('威压', '震慑'), ('清点', '点数'), ('账本', '文书'), ('账目', '数目'), ('记账', '记数'), ('时辰', '时刻'), ('核验', '查验'), ('军令', '号令'), ('百官', '群臣')):
                    o[k] = o[k].replace(x, y)
    if kind == 'T' and o.get('rare'):
        # 真命星那一批把原主人的“世界反应”接在稀有度句后头了，只留到“只此一人”为止
        m = re.match(r'^(.*?(?:不会(?:再)?有第二个|只有一人|只有一位))', o['rare'])
        if m:
            base = m.group(1)
            if '第二个' not in base:
                base += '，往后也不会有第二个'
            o['rare'] = base + '。'
    for k in ('brief', 'rare', 'desc'):
        if isinstance(o.get(k), str) and o[k] and o[k][-1] not in '。？':
            o[k] += '。'


def main(apply):
    if not os.path.exists(BASE):
        open(BASE, 'w', encoding='utf-8', newline=NL).write(open(POOL, encoding='utf-8').read())
    d = json.load(open(BASE, encoding='utf-8'))
    S = d['stars']
    by_id = {str(s['id']): s for s in S}
    by_name = {s['name']: s for s in S}
    T = wash.true_lines()
    L = holders.load_life()
    fix = {'pick': {}, 'edit': {}, 'hold': []}
    if os.path.exists(HERE + '收稿改动.json'):
        fix.update(json.load(open(HERE + '收稿改动.json', encoding='utf-8')))
    new = {}          # id -> {name, brief, rare, desc, how, type?, tier?}
    rep = collections.Counter()
    # 一、成稿
    jobs = open(HERE + '批/_活.txt', encoding='utf-8').read().split()
    for name in jobs:
        p = HERE + '成稿/%s.json' % name
        if not os.path.exists(p):
            rep['活没到'] += 1
            continue
        try:
            arr = wash.read_job(name, by_id, T)
        except Exception:
            rep['活读不了'] += 1
            continue
        seen = collections.Counter()
        for o in arr:
            sid = str(o.get('id'))
            seen[sid] += 1
            if sid in fix['hold']:
                continue
            if name[0] == 'U' and seen[sid] != int(fix['pick'].get(sid, 1)):
                continue
            o.update(fix['edit'].get(sid, {}))
            norm(o, name[0])
            bad = wash.check(o, o['_old'], name[0])
            if bad:
                rep['核不过没换'] += 1
                print('  核不过没换：%s｜%s｜%s' % (name, o.get('name'), '；'.join(bad)))
                continue
            new[sid] = {k: o[k] for k in ('name', 'brief', 'rare', 'desc', 'how')}
            if name[0] == 'T':
                new[sid]['type'], new[sid]['tier'] = o['_type'], o['_tier']
                new[sid]['true'] = o['name']
    # 二、样稿那十颗
    for star, lab, f in chk.parse(HERE + '交稿/样稿_定稿.md'):
        if star == '门楣肩胛' and lab != '候选甲':
            continue
        old = {'灰雨之冠': '领名之誓', '古井之心': '赊账记性'}.get(star, star)
        sid = str(by_name[old]['id'])
        new[sid] = {'name': f['名字'], 'brief': f['描述'], 'rare': f['稀有度'], 'desc': f['正文'],
                    'how': '只改格式' if star in ('雷鸣龙吼', '万根回响', '三门喊声', '灰雨之冠', '古井之心') else '整颗重写'}
        if star in ('灰雨之冠', '古井之心'):
            new[sid]['type'], new[sid]['tier'], new[sid]['true'] = chk.TIER[star][0], 'Unique', star
    # 三、主会话动的
    for sid, e in fix['edit'].items():
        if sid not in new:          # 成稿里没有、主会话整颗自己写的：照样核一遍
            o = dict(e, id=sid, _old=by_id[sid], _type=by_id[sid]['type'], _tier=by_id[sid]['tier'])
            o.setdefault('how', '整颗重写')
            norm(o, 'U')
            bad = wash.check(o, o['_old'], 'U')
            if bad:
                rep['核不过没换'] += 1
                print('  核不过没换：主会话写的｜%s｜%s' % (o.get('name'), '；'.join(bad)))
                continue
            new[sid] = {k: o[k] for k in ('name', 'brief', 'rare', 'desc', 'how')}
        else:
            new[sid].update(e)
    # 四、写回
    drop = set()
    renames = []
    for tn, v in T.items():          # 俗称并掉：留着的是成稿里用的那个 id，别的俗称条目拿掉
        keep = str(by_name[tn]['id']) if tn in by_name else None
        ids = [str(by_name[n]['id']) for n in v['folk'] if n in by_name]
        if keep is None:
            keep = next((i for i in ids if new.get(i, {}).get('true') == tn), None)
        if keep is None or keep not in new:
            continue
        tgt = by_id[keep]
        for i in ids:
            if i == keep:
                continue
            src = by_id[i]
            for k, e in src['eras'].items():          # 进池的年份取早的
                if isinstance(e, dict) and isinstance(tgt['eras'].get(k), dict) and e.get('from') is not None:
                    f0 = tgt['eras'][k].get('from')
                    tgt['eras'][k]['from'] = e['from'] if f0 is None else min(f0, e['from'])
                elif k not in tgt['eras']:
                    tgt['eras'][k] = e
            drop.add(i)
            renames.append((src['name'], tn, '俗称并进真命星'))
    out = []
    for s in S:
        sid = str(s['id'])
        if sid in drop:
            rep['并掉'] += 1
            continue
        n = new.get(sid)
        if n:
            if n.get('name') and n['name'] != s['name']:
                renames.append((s['name'], n['name'], '俗称换真名' if n.get('true') else n.get('how', '')))
                s['name'] = n['name']
            for k in ('brief', 'rare', 'desc', 'type', 'tier'):
                if n.get(k):
                    s[k] = n[k]
            rep[n.get('how', '改')] += 1
            if n.get('how') and n['how'] != '只改格式':          # 重写过的，各纪那句旧备注多半对不上了，拿掉
                for e in s['eras'].values():
                    if isinstance(e, dict) and e.get('note') and '带着这颗星' not in e['note']:
                        del e['note']
                        rep['拿掉旧备注'] += 1
        elif s.get('src') or True:
            rep['没动'] += 1
        # 手艺（Art、Active）是学来的，不是生来带的：稀有度那一句照档写这门手艺有多少人会（主会话定的四句）
        if s['type'] in ('Art', 'Active'):
            s['rare'] = ART_RARE.get(s['tier'], s.get('rare', ''))
        # Unique：原主人
        if s.get('src') and s['tier'] == 'Unique':
            who = ''
            for e in s['eras'].values():
                if isinstance(e, dict):
                    m = re.search('带着这颗星：([^，。]+)', e.get('note', ''))
                    if m:
                        who = m.group(1)
                        del e['note']
            tn = (n or {}).get('true') or (s['name'] if s['name'] in T else '')
            if tn and not who:
                who = T[tn]['who']
            book = str(s['id']).split('_')[1] if str(s['id']).startswith('c_') else ''
            h = holder_of(L, who, book) if who else None
            if h:
                s['holder'] = h
                rep['有持有者'] += 1
            else:
                rep['持有者没对上'] += 1
                print('  持有者没对上：', s['name'], who)
        out.append(s)
    names = collections.Counter(s['name'] for s in out)
    dup = [k for k, v in names.items() if v > 1]
    print(dict(rep))
    print('颗数', len(S), '→', len(out), '；重名', dup)
    print('各档', dict(collections.Counter((s['type'], s['tier']) for s in out if s['tier'] == 'Unique')))
    lines = ['旧名' + TAB + '新名' + TAB + '缘故'] + [TAB.join(r) for r in renames]
    open(HERE + '改名表.tsv', 'w', encoding='utf-8', newline=NL).write(NL.join(lines) + NL)
    print('改名', len(renames), '条 → 改名表.tsv')
    if apply:
        d['stars'] = out
        d['about'] = d['about'].rstrip() + '（11-30 命星重写：每颗添 brief 描述、rare 稀有度两句，正文收成“总述、被动、主动、限制”；俗称并成真命星；Unique 添 holder 原主人，b、d 是总纪年。见 第二轮/建档/命星池重写/。）' if '11-30 命星重写' not in d['about'] else d['about']
        open(POOL, 'w', encoding='utf-8', newline=NL).write(json.dumps(d, ensure_ascii=False, indent=1))
        print('写回了', POOL)


if __name__ == '__main__':
    main('--apply' in sys.argv)
