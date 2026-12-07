# 一轮里醒的条目全列出来（照插入顺序从大到小），带文件夹名，看装不下时哪一头会被砍。
# 用法：python -I -X utf8 wake_list.py <整卡.json> <Mod.json> <AI 回复样本.txt> [只列卡=1]
import sys, json, re

card = json.load(open(sys.argv[1], encoding='utf-8'))
mod = json.load(open(sys.argv[2], encoding='utf-8'))
ai = open(sys.argv[3], encoding='utf-8').read()
only_card = len(sys.argv) > 4
user = '我跟上去，看看棚口那边在查什么。'


def val(e):
    v = e.get('value') or ''
    if e.get('value_type') == 1:
        cs = e.get('value_configs') or []
        v = cs[0].get('value') or '' if cs else ''
    return v


def hit(e):
    reg = e.get('key_region') or 0
    scan = ([user] if reg & 2 else []) + ([ai] if reg & 4 else [])
    k = e.get('key') or ''
    if e.get('match_type') == 3:
        r = re.compile(k)
        return any(r.search(t) for t in scan)
    parts = [p for p in k.replace('_or_', '').split('@wb@') if p]
    return any(any(p in t for p in parts) for t in scan)


rows = []
for src, wb in (('卡', card['world_bk']), ('Mod', mod['world_book'])):
    for i, e in enumerate(wb):
        if hit(e):
            rows.append((int(e.get('sort') or 0), src, i, len(val(e)), e.get('group') or '', val(e)[:30].replace('\n', ' ')))
rows.sort(key=lambda r: -r[0])
acc = 0
for r in rows:
    acc += r[3]
    if only_card and r[1] != '卡':
        continue
    print('sort %5d %s#%-5d %6d 字 累计 %7d | %-16s | %s' % (r[0], r[1], r[2], r[3], acc, r[4][:16], r[5]))
print('合计', len(rows), '条', acc, '字；pre_pt', len(card.get('pre_pt') or ''), '后置词', len(card.get('posttxt') or ''))
