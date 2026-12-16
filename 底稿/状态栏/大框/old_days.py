# 12-16 两样，都从打好的世界书里现抽，不另写稿（make_four_era_card.py 在 relic_alias 以后套）：
#
# 一、主线年表（year_table）。玩家反馈：月银纪自由着过到 2899 年，“不空的水囊”叫不醒。四纪一百七十七条主线只认潮汐格里的名字和开局口令，
#   不认年份，要靠时段总纲末尾“这一段的主线”那一段告诉模型这一段有哪几条。祭火、万兽两段没有总纲，十五歌全在这个洞里，
#   别的总纲也只列了名字，没写哪一年。这里把那一段换成照年份排的表（年月地点从各条一幕的“开局”那一行取），祭火、万兽各补一条总纲。
#
# 二、旧事（old_days）。用户反馈：在迷宫纪碰到希尔妲，问她月银纪的人和事，条目叫黑名单和年份门挡着，她答不上来。
#   那些门是对的（档案里的麦伦是活人，不能进 1001 年的局），缺的是“过后再说起他”的那一份。这里给每位旅伴、每条主线各出一条短的：
#   是谁、后来怎样，只在玩家问到名字、或者往后的纪里回复写到他时醒。局里改过的照改过的。
import collections
import re

ERAS = ['月银纪', '纷争纪', '山铜纪', '迷宫纪']
# 往后的纪：回复底座上是这些，才算“过后”。每一纪的元年归前一纪
LATER = {'月银纪': r'纪元：(?:纷争纪|山铜纪|迷宫纪)', '纷争纪': r'纪元：(?:山铜纪(?!元年)|迷宫纪)',
         '山铜纪': r'纪元：迷宫纪(?!元年)', '迷宫纪': r'纪元：迷宫纪(?:100[1-9]|10[1-9]\d|1[1-9]\d\d)年'}
NOBASE = r'^(?![\s\S]*(?:纪元：|§底座|开局时段))'
WHO = '亲身经历过的照自己当时看见的讲，读过书、听过歌的知道个大概，旁人多半只听过名字。这一局改过的照改过的说。'
# 往后的纪还有同名的人（多半就是他自己活到了后世）：跟他说话不必回回带出来，问到从前才出
PAST = r'当年|从前|以前|过去|旧事|往事|记得|那时|那年|小时候|年轻时|历史|传说|后来|最后|结局|下场|怎么死|怎么样了|是谁|什么人|认得|认识|听说|讲讲|说说|打听|月银纪|纷争纪|山铜纪|前传'
title = lambda e: (e.get('content') or '').split('\n')[0].lstrip('# ').strip()


def _short(s, n):
    """照句号收到 n 个字以内，至少留一句"""
    out = ''
    for x in re.findall(r'[^。]+。?', s):
        if out and len(out) + len(x) > n:
            break
        out += x
    return out.strip()


def _open(L):
    """(纪, 潮汐格叫法) → 开局那一句（年月和地点）"""
    d = {}
    ts = {title(e) for e in L}
    for e in L:
        m = re.match(r'(月银纪|纷争纪|山铜纪|迷宫纪)·主线｜(.+)·一幕$', title(e))
        if not m and title(e) + '·一幕' not in ts:      # 没按幕拆的两条，开局写在主线条里
            m = re.match(r'(月银纪|纷争纪|山铜纪|迷宫纪)·主线｜([^·]+·[^·]+)$', title(e))
        if not m:
            continue
        k = re.search(r'^开局[：｜](.+)', e['content'], re.M)
        s = k.group(1) if k else ''
        y = re.search(r'(?:约)?(?:元|\d{1,5})年', s)
        if not y:
            raise SystemExit('主线年表：%s 的开局那一行没有年份' % title(e))
        s = s.split('。')[0]
        s = re.sub(r'^(?:月银纪|纷争纪|山铜纪|迷宫纪)', '', s)
        if len(s) > 44:
            s = '，'.join(x for x in _clip(s.split('，'), 44))
        d[(m.group(1), m.group(2))] = (9999999 if not y else 1 if '元' in y.group(0) else int(re.search(r'\d+', y.group(0)).group(0)), s)
    return d


def _clip(xs, n):
    out, k = [], 0
    for x in xs:
        if out and k + len(x) > n:
            break
        out.append(x)
        k += len(x) + 1
    return out


def year_table(L):
    op = _open(L)
    main = {}
    for e in L:
        m = re.match(r'(月银纪|纷争纪|山铜纪|迷宫纪)·主线｜(.+)$', title(e))
        if m and (m.group(1), m.group(2)) in op:
            q = re.search(r'^题：(.+)', e['content'], re.M)
            main[(m.group(1), m.group(2))] = (q.group(1).strip() if q and m.group(1) in ERAS[:2] else m.group(2).replace('·', '｜', 1))
    head = ('**这一段的主线，照年份排。** 底座摘要行底下那一格、见闻的在办和可接，说到主线照这里的名字写，后面接幕，括号里是潮汐格里的叫法。'
            '底座的年月走到哪一条前后两三年以内、这一局又还没走过它，就把它的动静放进见闻的预告和流言，写明在哪里、几月。'
            '玩家要等到下一件大事、问接下来会出什么事，照这张表挑最近的一条报给他，不另编。玩家人到了那里，或者事情找上了他，潮汐格就写那一条的一幕。'
            '前因叫玩家改掉了的，照改了的走。\n')
    line = lambda k: '- %s｜%s（%s）' % (op[k][1], main[k], k[1].split('·', 1)[1])
    used, n = set(), 0
    for e in L:
        m = re.match(r'(月银纪|纷争纪|山铜纪|迷宫纪)·时段｜', title(e))
        p = re.search(r'\*\*这一段的主线。\*\*[^\n]*', e.get('content') or '')
        if not (m and p):
            continue
        ks = [k for k in main if k[0] == m.group(1) and k not in used and '（%s）' % k[1].split('·', 1)[1] in p.group(0)]
        if len(ks) != p.group(0).count('（'):
            raise SystemExit('主线年表：%s 那一段 %d 条，认出 %d 条' % (title(e), p.group(0).count('（'), len(ks)))
        used |= set(ks)
        e['content'] = e['content'].replace(p.group(0), head + '\n'.join(line(k) for k in sorted(ks, key=lambda k: op[k][0])))
        n += 1
    # 祭火、万兽
    clock = [e for e in L if title(e) == '月银纪·纪元钟｜前六千年'][0]
    tpl = [e for e in L if title(e) == '月银纪·时段｜诸国·晨祷'][0]
    for seg, wx, say in (
            ('祭火', clock['triggerWords'][0], '月银纪头一千年。一堆火就是一处聚落，各处的来历和年景照纪元钟前六千年那一条写。这条主线以外的回合，潮汐格写祭火·自由。'),
            ('万兽', clock['triggerWords'][1], '约1000年到3000年。王国兴起又叫大兽一座座踏平，英雄靠斩兽铸名，年景和灾祸之兽照纪元钟前六千年那一条写。各段主线以外的回合，潮汐格写万兽·自由。')):
        if '· ' + seg not in wx and seg not in wx:
            raise SystemExit('主线年表：纪元钟里找不到%s那把钥匙' % seg)
        ks = sorted([k for k in main if k[0] == '月银纪' and k[1].startswith(seg + '·')], key=lambda k: op[k][0])
        used |= set(ks)
        e = dict(tpl)
        e['triggerWords'], e['blackListWords'] = [wx], []
        e['content'] = ('# 月银纪·时段｜%s\n【调用】底座的年份或者潮汐格落在%s的回合都用。\n%s\n\n%s%s\n## 裁定锁\n表上的年份是正史的默认年，前后的事照各条主线写。'
                        '往后的事不提前说破，只写眼下看得见的动静。' % (seg, seg, say, head, '\n'.join(line(k) for k in ks)))
        L.insert(L.index(tpl), e)
        n += 1
    left = set(main) - used
    if left:
        raise SystemExit('主线年表：没落到哪一段的 %s' % left)
    return n, len(used)


def _clean(s):
    return ''.join(x for x in re.findall(r'[^。]+。?', s) if not re.search(r'只给 ?AI|玩家|背景条|传奇条|条目|这一局', x))


def old_days(L):
    """旧事条目，返回新条目的列表"""
    people = collections.OrderedDict()
    titles_later = collections.defaultdict(set)      # 纪 → 往后各纪条目标题里出现的字
    for e in L:
        f = e.get('folder') or ''
        m = re.match(r'(4[67]|51)·(月银纪|纷争纪|山铜纪|迷宫纪)', f)
        k = ERAS.index(m.group(2)) if m else (4 if re.match(r'\d+·', f) and not re.match(r'(?:4\d|5\d|6\d)·', f) else None)
        if k is not None:
            for j in range(k):
                titles_later[ERAS[j]].add(title(e))
        m = re.match(r'旅途同行：(.+?)（(月银纪|纷争纪|山铜纪|迷宫纪)', title(e))
        if not m:
            continue
        c = e['content']
        b = re.search(r'## 正史里的下场\n(.+)', c)
        a = re.search(r'^身份：(.+)', c, re.M)
        y = re.search(r'生于((?:月银纪|纷争纪|山铜纪|迷宫纪|葬火纪)(?:前)?\d+年)', c)
        if a and b:
            people.setdefault((m.group(2), m.group(1).split('·')[0]), []).append((a.group(1), b.group(1), y.group(1) if y else '', m.group(1)))
    base = [e['content'] for e in L if not re.match(r'(?:4\d|5\d|6\d)·', e.get('folder') or '') and e.get('content')]
    tpl = [e for e in L if title(e).startswith('旅途同行：')][0]
    out, skip = [], []

    homo = []

    def add(head_, body, names, era, reply, past=False):
        e = dict(tpl)
        alt = '|'.join(sorted(names, key=len, reverse=True))
        ws = ['/%s%s[\\s\\S]*(?:%s)/' % (NOBASE, '(?=[\\s\\S]*(?:%s))' % PAST if past else '', alt)]
        if reply:
            ws.append('/^(?=[\\s\\S]*%s)[\\s\\S]*(?:%s)/' % (LATER[era], alt))
        e.update(content='# 旧事｜%s\n%s' % (head_, body), triggerWords=ws, triggerWordsType='OR', blackListWords=[], scanDepth=2,
                 triggerRange=['user', 'assistant'], folder='80·往事｜%s' % era)
        for w in ws:
            re.compile(w[1:-1])
        out.append(e)

    for (era, nm), xs in people.items():
        a, b, y, full = xs[0][0], xs[-1][1], xs[0][2], xs[-1][3]
        b = _clean(b)
        if not b:
            continue
        common = sum(nm in c for c in base)
        later = any(nm in t for t in titles_later[era])
        names = [re.escape(nm)]
        if later:
            names = [re.escape(nm)]
        elif len(nm) < 2 or common >= 12:
            names = ['%s[^。\\n]{0,12}%s' % (era, re.escape(nm))]
            skip.append('%s·%s（底卡里 %d 条有这个字）' % (era, nm, common))
        if later:
            homo.append('%s·%s' % (era, nm))
        add('%s（%s的人%s）' % (full, era, '，生于' + y if y else ''),
            '【调用】过了他那时候，有人问起%s的从前时用。他本人在场、正过着那几年的回合不用。\n是谁：%s\n后来：%s\n%s' % (nm, _short(_clean(a), 80), _short(b, 260), WHO),
            names, era, not later and names[0] == re.escape(nm), past=later)
    n_people = len(out)
    op = _open(L)
    tok = collections.defaultdict(set)      # 纪 → 地名、兽名、势力名
    later_t = {k: '\n'.join(v) for k, v in titles_later.items()}
    for e in L:
        m = re.match(r'4[3458]·(月银纪|纷争纪|山铜纪|迷宫纪)', e.get('folder') or '')
        if m and '｜' in title(e):
            for s in re.split(r'[，、｜]', title(e).split('｜', 1)[1]):
                s = re.sub(r'（.*?）', '', s).strip()
                if 2 <= len(s) <= 6 and not re.search(r'[的与和在是]|总则|规则|对手', s):
                    tok[m.group(1)].add(s)
    acts = collections.defaultdict(str)
    for e in L:
        m = re.match(r'(月银纪|纷争纪|山铜纪|迷宫纪)·主线｜([^·]+·[^·]+)', title(e))
        if m:
            acts[(m.group(1), m.group(2))] += e['content']
    basetxt = '\n'.join(base)
    ev = []
    for e in L:
        m = re.match(r'(月银纪|纷争纪|山铜纪|迷宫纪)·主线｜(.+)$', title(e))
        if not (m and (m.group(1), m.group(2)) in op):
            continue
        era, tide = m.groups()
        s = re.search(r'^默认收束[：｜](.+)', e['content'], re.M)
        if not s:
            skip.append('没有默认收束 %s %s' % (era, tide))
            continue
        nm = tide.split('·', 1)[1]
        q = re.search(r'^题：(.+?)｜(.+)', e['content'], re.M)
        names = [re.escape(nm) if len(nm) >= 4 or len(nm) == 3 and nm not in basetxt or nm == '焚原' else '%s[^。\\n]{0,12}%s' % (era, re.escape(nm))]
        if q and era in ERAS[:2]:
            names.append(re.escape(q.group(2)))
        pl = [x for x in tok[era] if acts[(era, tide)].count(x) >= 3 and x not in basetxt
              and sum(v.count(x) >= 1 for k, v in acts.items() if k != (era, tide)) <= 1]
        names += [re.escape(x) for x in sorted(pl)]
        ev.append((era, tide, pl))
        add('%s（%s，%s）' % (nm, era, op[(era, tide)][1]),
            '【调用】过了那一年，有人问起这件事时用。正在走这一段的回合不用。\n后来：%s\n%s' % (_short(_clean(s.group(1)), 420), WHO),
            names, era, False)
    return out, n_people, skip, ev, homo


def apply(L):
    n, k = year_table(L)
    new, p, skip, ev, homo = old_days(L)
    L.extend(new)
    return '主线年表 %d 段、%d 条主线；旧事 %d 条（人 %d、事 %d），%.0f 万字，要带纪名才醒的 %d，往后的纪还有同名的 %d' % (
        n, k, len(new), p, len(new) - p, sum(len(e['content']) for e in new) / 1e4, len(skip), len(homo))


if __name__ == '__main__':
    import json
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    L = d['prompt']['lorebook']
    print(apply(L))
    json.dump(d, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
