#!/usr/bin/env python3
# 12-05 夜：1001 年地图页 141 处地标的介绍交 Claude API 照文风约束重写（群里玩家截图：灰岩驿镇那一段“长垒夜光映着灰岩坡地……”读着费劲；
# 用户：“或许可以同样的用文风约束去写一下地图上的地点介绍”）。文风约束跟大图书馆那一回一样取主提示词 07 的几节（api_wash.sec07），
# 材料取全本卡里标题带这一处名字、叫法的条目。原稿（map_data.json 的 d）当底子，事和数不变。
#   python -I -X utf8 底稿/地图/介绍洗稿/map_wash.py show <地名>          印拼出来的提示多长、带了哪几条材料
#   python -I -X utf8 底稿/地图/介绍洗稿/map_wash.py try <地名…>         直接发（不走批处理），写 试写/<地名>.md
#   python -I -X utf8 底稿/地图/介绍洗稿/map_wash.py batch build|submit|wait
#   python -I -X utf8 底稿/地图/介绍洗稿/map_wash.py check               机器核（篇幅、禁标点禁字、数字和专名丢没丢），写 日志/核对.tsv
#   python -I -X utf8 底稿/地图/介绍洗稿/map_wash.py apply               核过的写进 map_data.json 的 d（原稿存 原稿.json，可重跑）
import io
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'api'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '洗稿_图书馆'))
import api_wash as AW  # noqa: E402

MAPD = os.path.join(ROOT, '底稿', '状态栏', '大框', 'map_data.json')
ORIG = os.path.join(HERE, '原稿.json')
DONE = os.path.join(HERE, '成稿')
TRY = os.path.join(HERE, '试写')
LOG = os.path.join(HERE, '日志')
BATCH = os.path.join(LOG, 'batch.json')
MODEL = 'claude-opus-5-5'

RULES = '''# 你在做什么

日式西幻 JRPG 角色卡《奥尔德兰年代记》，玩家在迷宫纪 1001 年的局里点开状态栏的“大陆全图”，点地图上的一处地方，底下出一张小卡：地名、所属、等级、一段介绍。你要把其中一处的介绍重写一遍。

这段介绍是给玩家看的地方介绍，像 JRPG 里地图图鉴、旅行手册、原神和崩坏星穹铁道的地区介绍那样：读完知道这是什么地方、长什么样、来这里能做什么、为什么值得来一趟。口气明亮、亲切，带一点冒险前的兴奋，写给第一次点开、不认识这个世界的玩家。

玩家对原来这些介绍的反馈：读着费劲、云里雾里。所以这一遍要治的是：哑谜、冷笔（段尾一个又短又硬的句子装余韵、往小处收、拿一样东西顶替要说的话）、句子缺主语、一句里塞三件事、新名词不交代。

# 怎么写

- 两段，合计一百五十到二百五十个字，宁短勿长。第一段：这是什么地方，头一眼看见的奇景（大小、样子、声音、光），它在世界里是什么位置。第二段：冒险者和旅人来这里做什么、碰得上什么人和事、有什么规矩或好处，可以落在一个具体的人或一个习俗上。
- 一句只讲一件事，主语写出来。地名、势力、器物这些这个世界的名词照原样用，头一回出现顺手带半句它是什么（不换成白话解释）。
- 用第二人称“你”跟玩家说话可以，不要每句都“你”。
- 事实、数字、年份、等级、人名、地名、器物名照原稿和材料，不改不添。原稿里有的要紧事（这里出过什么事、有什么规矩、能做什么）尽量留下。不添原稿和材料里都没有的设定。
- 材料里标着“只给 AI”、真相、剧透、暗线的那一层，原稿里没写到的，一律不写。
- 不写成小说开场，不写某个无名的人在做什么当镜头；不写“仿佛、宛如”堆比喻；不拿“账、清点、记账”打比方。

# 卡面标点和禁字

- 不用 ——、—、；、…、！，不用分号，不用感叹号。冒号不用。
- 不写月相：新月、满月、残月、月牙、弦月、月亮、月光（这个世界的月不这么写）。
- 东方语感的字和中式口语、古文不用（爹、娘、俺、啥、咱、吾、汝、灶、庙、师父、徒弟、银子、铜钱、客栈、掌柜、时辰、丈、尺、寸、刻当时间单位、营寨……）。钱照这一纪写索恩、巴尔、便士。

# 交什么

只写重写好的介绍正文，两段之间空一行。不写标题、地名、说明，不用代码块，不加引号。
'''


def rd(p):
    return io.open(p, encoding='utf-8').read()


def lands():
    src = ORIG if os.path.exists(ORIG) else MAPD
    return json.load(io.open(src, encoding='utf-8'))['lands']


MAT_CAP = 16000
SEC_CAP = 5000


def material(l):
    """全本卡里标题带这一处名字、叫法的条目（名字长的先），至多 MAT_CAP 字"""
    names = [l['n']] + [s for s in l['n'].split('·') if len(s) >= 2] + l.get('keys', []) + l.get('high', [])
    names = [n for n in dict.fromkeys(names) if len(n) >= 2]
    names.sort(key=len, reverse=True)
    out, used, seen = [], 0, set()
    for n in names:
        for title, body in AW.card_entries():
            if n in title and title not in seen:
                seen.add(title)
                b = body[:SEC_CAP]
                if used + len(b) > MAT_CAP:
                    continue
                out.append(b)
                used += len(b)
    return out


def system():
    return RULES + '\n\n# 卡里正文的文风约束（照着写）\n\n' + AW.sec07()


def user(l):
    mats = material(l)
    head = '地名：%s\n所属：%s\n等级：%s\n\n原稿：\n%s\n' % (l['n'], l['r'], l['lv'], l['d'].strip())
    return head + '\n材料（卡里跟这一处相干的条目，只拿来对事实）：\n\n' + '\n\n---\n\n'.join(mats), len(mats)


def params(l):
    u, _ = user(l)
    return {'model': MODEL, 'max_tokens': 16000, 'system': system(), 'messages': [{'role': 'user', 'content': u}],
            'thinking': {'type': 'adaptive'}, 'output_config': {'effort': 'high'}}


def by_name(ns):
    L = {l['n']: l for l in lands()}
    out = []
    for n in ns:
        hit = [l for k, l in L.items() if n == k] or [l for k, l in L.items() if n in k]
        if not hit:
            raise SystemExit('没有这一处：' + n)
        out.append(hit[0])
    return out


BAN_P = ['——', '—', '；', '…', '！', '：']
BAN_W = ['新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '爹', '娘', '俺', '啥', '咱', '灶', '庙', '师父', '徒弟', '银子', '铜钱', '客栈', '掌柜', '时辰',
         '一丝', '一抹', '不禁', '仿佛', '宛如', '登记', '清点', '账']


def check_one(l, t):
    probs = []
    n = len(re.sub(r'\s', '', t))
    if n < 110 or n > 300:
        probs.append('字数%d' % n)
    for b in BAN_P:
        if b in t:
            probs.append('标点' + b)
    for b in BAN_W:
        if b in t and b not in l['d']:
            probs.append('词' + b)
    for num in set(re.findall(r'\d+', l['d'] + l['lv'])):
        if num in l['d'] and num not in t:
            probs.append('丢数' + num)
    for num in set(re.findall(r'\d+', t)):
        if num not in l['d'] and num not in l['lv']:
            probs.append('添数' + num)
    if t.count('\n\n') != 1:
        probs.append('段数%d' % (t.count('\n\n') + 1))
    return probs


def main():
    sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
    a = sys.argv[1:]
    for d in (DONE, TRY, LOG):
        os.makedirs(d, exist_ok=True)
    if a[0] == 'show':
        for l in by_name(a[1:]):
            u, k = user(l)
            print(l['n'], '材料 %d 条｜系统 %d 字｜用户 %d 字' % (k, len(system()), len(u)))
    elif a[0] == 'try':
        cost = 0
        for l in by_name(a[1:]):
            p = params(l)
            r = AW.call(MODEL, p['system'], p['messages'][0]['content'])
            u = r.get('usage', {})
            pr = AW.PRICE[MODEL]
            cost += (u.get('input_tokens', 0) * pr[0] + u.get('output_tokens', 0) * pr[1]) / 1e6
            t = ''.join(c.get('text', '') for c in r['content'] if c.get('type') == 'text').strip()
            io.open(os.path.join(TRY, l['n'] + '.md'), 'w', encoding='utf-8').write('# %s\n\n## 原稿\n\n%s\n\n## 重写\n\n%s\n' % (l['n'], l['d'].strip(), t))
            print('==', l['n'], check_one(l, t))
            print(t)
        print('合计约 $%.2f（直发价）' % cost)
    elif a[0] == 'batch':
        import review_batch as rb
        L = lands()
        if a[1] in ('build', 'submit'):
            todo = [l for l in L if not os.path.exists(os.path.join(DONE, l['n'] + '.md'))]
            print('要写 %d 处｜请求合计约 %d 字' % (len(todo), sum(len(user(l)[0]) for l in todo[:5]) * len(todo) // max(1, min(5, len(todo)))))
            if a[1] == 'submit' and todo:
                reqs = [{'custom_id': 'm_%d' % i, 'params': params(l)} for i, l in enumerate(todo)]
                d = json.loads(rb.call(rb.API, {'requests': reqs}))
                json.dump({'id': d['id'], 'names': [l['n'] for l in todo]}, io.open(BATCH, 'w', encoding='utf-8'), ensure_ascii=False)
                print('交上去了：', d['id'], d.get('processing_status'))
        elif a[1] == 'wait':
            b = json.load(io.open(BATCH, encoding='utf-8'))
            for _ in range(1440):
                d = json.loads(rb.call(rb.API + '/' + b['id']))
                print(time.strftime('%H:%M'), d.get('processing_status'), d.get('request_counts'), flush=True)
                if d.get('processing_status') == 'ended':
                    break
                time.sleep(60)
            cost = 0.0
            pr = AW.PRICE[MODEL]
            for line in rb.call(d['results_url']).splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                name = b['names'][int(r['custom_id'].split('_')[1])]
                res = r['result']
                if res['type'] != 'succeeded':
                    print('！%s 没成：%s' % (name, json.dumps(res, ensure_ascii=False)[:200]))
                    continue
                msg = res['message']
                u = msg.get('usage', {})
                cost += (u.get('input_tokens', 0) * pr[0] + u.get('output_tokens', 0) * pr[1]) / 1e6 / 2
                if msg.get('stop_reason') != 'end_turn':
                    print('！%s 停在 %s' % (name, msg.get('stop_reason')))
                    continue
                t = ''.join(c.get('text', '') for c in msg['content'] if c.get('type') == 'text').strip()
                io.open(os.path.join(DONE, name + '.md'), 'w', encoding='utf-8').write(t + '\n')
            print('合计约 $%.2f（批处理价）' % cost)
    elif a[0] == 'check':
        rows, bad = [], 0
        for l in lands():
            f = os.path.join(DONE, l['n'] + '.md')
            if not os.path.exists(f):
                rows.append([l['n'], '没写'])
                continue
            p = check_one(l, rd(f).strip())
            bad += bool(p)
            rows.append([l['n'], '、'.join(p)])
        io.open(os.path.join(LOG, '核对.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(r) for r in rows) + '\n')
        for r in rows:
            if r[1]:
                print(r[0], r[1])
        print('共 %d 处，有问题 %d' % (len(rows), bad))
    elif a[0] == 'apply':
        d = json.load(io.open(MAPD, encoding='utf-8'))
        if not os.path.exists(ORIG):
            json.dump(d, io.open(ORIG, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        orig = {l['n']: l['d'] for l in json.load(io.open(ORIG, encoding='utf-8'))['lands']}
        n = 0
        skip = set(a[1:])
        for l in d['lands']:
            f = os.path.join(DONE, l['n'] + '.md')
            if l['n'] in skip or not os.path.exists(f):
                l['d'] = orig[l['n']]
                continue
            t = rd(f).strip()
            ll = dict(l, d=orig[l['n']])
            if any(not p.startswith('字数') for p in check_one(ll, t)):
                l['d'] = orig[l['n']]
                print('留原稿：', l['n'], check_one(ll, t))
                continue
            l['d'] = t
            n += 1
        json.dump(d, io.open(MAPD, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('换了 %d 处' % n)


if __name__ == '__main__':
    main()
