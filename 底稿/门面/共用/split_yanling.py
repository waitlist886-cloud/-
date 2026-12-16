#!/usr/bin/env python3
# 完整版转成言灵（yanlingcraft.com，kind yanling.play.card）的导入文件（12-16）。
#   python -X utf8 底稿/门面/共用/split_yanling.py <全本.json> <DLC目录> <DLC版本> <网站导出的 .yanling.json> <出目录>
# 那边的规矩（读它公开的前端代码，和拿 01 号包导进导出对出来的）：
#   导入是整张覆盖，没有追加，所以不拆包，出几份大小不同的整张卡，试出保存的上限在哪；
#   一个文件夹至多 200 条、名字 30 字，顶层至多 500 项，触发一串至多 2000 字，简介 300 字，介绍页 30 万字，样式 60 万字；
#   触发词拿逗号隔开，/正则/ 里的逗号认得；加权抽一条 = 互斥组（groups 加 contents.groupId）；优先级没有，先后照条目的次序；
#   回复里的 <link> 会被拿掉、介绍页不能联网，所以外链的样式和门面用不上：介绍页换成简式建档那一页，状态栏的样式还没搬。
import collections, copy, datetime, glob, json, os, sys, uuid, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lite_page
import split_card as S

uid = lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL, 'aldran/' + s))


def conv(e, i):
    if any(w.endswith('展对') for w in e['triggerWords']):      # 12-13 那一版里被顿号切成两半的一条，接回去
        t = e['triggerWords']; q = next(j for j, w in enumerate(t) if w.endswith('展对'))
        e = dict(e, triggerWords=t[:q] + [t[q] + '、' + t[q + 1]] + t[q + 2:])
    p = e['probability']
    cs = [(x['content'], x['probability']) for x in e['contents']] if e['contentMethod'] == 'weighted' else [(e['content'], 100)]
    tot = sum(w for _, w in cs); groups, contents = [], []
    grouped = len(cs) > 1 or p < 100
    for k, (t, w) in enumerate(cs):
        c = dict(id=uid('c%d.%d' % (i, k)), text=t, inject='retrieval', maxTriggers=0)
        if grouped:
            g = uid('g%d.%d' % (i, k)); v = round(p * w / tot, 4)
            groups.append(dict(id=g, name='内容 %d' % (k + 1), weight=v)); c['groupId'] = g
        contents.append(c)
    if grouped and p < 100:
        groups.append(dict(id=uid('g%d.x' % i), name='未触发', weight=100 - p))
    r = dict(id=uid('e%d' % i), title='', memo='', enabled=e['enabled'],
             trigger=dict(scan=e['triggerRange'], expr=', '.join(e['triggerWords']), logic=e['triggerWordsType'],
                          blacklist=', '.join(e['blackListWords']), blacklistLogic=e['blackListWordsType'], scanDepth=e['scanDepth']),
             groups=groups, contents=contents)
    assert len(r['trigger']['expr']) <= 2000 and len(r['trigger']['blacklist']) <= 2000, e['triggerWords'][:1]
    assert len(groups) <= 100 and len(contents) <= 200 and all(len(c['text']) <= 50000 for c in contents)
    return r


def intro():
    h = lite_page.lite_html()
    a = "window.parent.postMessage({ type: 'rili-set-input', value: c.text }, '*');"
    assert h.count(a) == 1
    h = h.replace(a, "window.parent.postMessage({ type: 'yanling:send', text: c.text }, '*');")
    h = h.replace('点“填进输入框”再发送', '点“送出去，开始”').replace('填进输入框', '送出去，开始')
    for x, y in (('填进去了，点一下发送。输入框里没有的话，点“复制”再粘贴。', '送出去了。对话里没有动静的话，点“复制”，自己粘贴再发送。'),
                 ('<button type="button" class="o" id="again">', '<button type="button" class="o" id="again" hidden style="display:none">')):
        assert h.count(x) == 1, x
        h = h.replace(x, y)
    assert len(h) < 300000
    return h


def main():
    src, dlc, ver, web, out = sys.argv[1:6]
    lb = json.load(open(src, encoding='utf-8'))['prompt']['lorebook']
    W = json.load(open(web, encoding='utf-8'))
    assert W['kind'] == 'yanling.play.card' and W['version'] == 1
    own = set()
    for f in glob.glob(os.path.join(dlc, '奥尔德兰DLC_*_%s.json' % ver)):
        own |= {S.norm(e) for e in json.load(open(f, encoding='utf-8'))['prompt']['lorebook']}
    G = collections.OrderedDict((g, []) for g in ['底卡'] + S.ERAS + ['DLC'])
    for e in lb:
        G['DLC' if S.norm(e) in own else S.group_of(e)].append(e)
    G['底卡'].sort(key=lambda e: 0 if e['folder'].startswith('92·') else 1)     # 命运骰和开关排最前，最小的那份也带着
    order = [(g, e['folder'], conv(e, i)) for i, (g, e) in enumerate((g, e) for g, es in G.items() for e in es)]
    assert len(order) == len(lb)
    sk = copy.deepcopy(W); c = sk['card']; c['lore'] = []; c['shell']['pageHtml'] = intro()
    sk['exportedAt'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    nb = len([1 for g, _, _ in order if g == '底卡'])
    def upto(limit):
        n, s = 0, S.nbytes(sk) + 3000
        for _, _, e in order:
            s += S.nbytes(e) + 3
            if s > limit: break
            n += 1
        return n
    plan = [('A_试存2MB', upto(1.95e6)), ('B_试存4MB', upto(3.95e6)), ('C_通用底卡全部', nb), ('D_完整版', len(order))]
    os.makedirs(out, exist_ok=True); assert not os.listdir(out), '出目录要是空的'
    rows = []
    for name, n in plan:
        fs = collections.OrderedDict()
        for _, f, e in order[:n]: fs.setdefault(f, []).append(e)
        o = copy.deepcopy(sk)
        for f, es in fs.items():
            for k in range(0, len(es), 200):
                nm = f[:26] + ('·%d' % (k // 200 + 1) if len(es) > 200 else '')
                o['card']['lore'].append(dict(kind='folder', folder=dict(id=uid('f%s%d' % (f, k)), name=nm, collapsed=True, entries=es[k:k + 200])))
        L = o['card']['lore']; assert len(L) <= 500 and all(len(x['folder']['entries']) <= 200 and len(x['folder']['name']) <= 30 for x in L)
        assert sum(len(x['folder']['entries']) for x in L) == n
        fn = name + '.yanling.json'
        open(os.path.join(out, fn), 'w', encoding='utf-8', newline='').write(S.dumps(o))
        rows.append((fn, n, os.path.getsize(os.path.join(out, fn)) / 1e6, len(L)))
    z = out.rstrip('/\\') + '.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as f:
        for n in sorted(os.listdir(out)): f.write(os.path.join(out, n), n)
    for r in rows: print('%s %d 条 %.2f MB 文件夹 %d' % r)
    print(z, os.path.getsize(z) / 1e6, '简介', len(c['intro']), '标题', len(c['title']), '样式', len(c['shell'].get('hostCss') or ''), '介绍页', len(c['shell']['pageHtml']))


if __name__ == '__main__':
    main()
