#!/usr/bin/env python3
# 更新日记（12-07）：把 日记.md 转成门面要读的 共用/data/changelog.json。
#   python -I -X utf8 底稿/门面/更新日记/build_log.py           写 json
#   python -I -X utf8 底稿/门面/更新日记/build_log.py --check   只核、不写
# 日记.md 的写法：一天一节「## 2026-12-07」，节里一条一行「- 〔标签〕一句话」，标签只认 TAGS 那五个。
# 只有“（待填）”的那一节跳过。行里漏进内部的词（BAN）就报出来、停下不写。
# 写完再跑 共用/sync.py copy，拷进外壳的 common/ 才看得到。
import io
import json
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '日记.md')
OUT = os.path.normpath(os.path.join(HERE, '..', '共用', 'data', 'changelog.json'))
TAGS = ['本体', '模组', '门面', '立绘', '修复']
BAN = ['正则', 'safe-regex', '脚本', '图床', '指针', '子任务', 'Gemini', 'Claude', '洗稿', '打卡', '提交', '.json', '.py', '.md',
       '方向稿', '探针', '风月', '源稿', '复刻台']


def parse(text):
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    days, cur, probs = [], None, []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('# '):
            continue
        m = re.match(r'^##\s+(\d{4})-(\d{2})-(\d{2})\s*$', line)
        if m:
            cur = {'d': '%s-%s-%s' % m.groups(), 'items': [], 'todo': False}
            days.append(cur)
            continue
        if cur is None:
            probs.append('第 %d 行在头一个日期前头：%s' % (n, line))
            continue
        if line in ('（待填）', '(待填)'):
            cur['todo'] = True
            continue
        m = re.match(r'^[-*]\s*〔([^〕]+)〕\s*(.+)$', line)
        if not m:
            probs.append('第 %d 行认不出（要写成「- 〔标签〕一句话」）：%s' % (n, line))
            continue
        tag, s = m.group(1), m.group(2).strip()
        if tag not in TAGS:
            probs.append('第 %d 行标签“%s”不在 %s 里' % (n, tag, '、'.join(TAGS)))
            continue
        for w in BAN:
            if w.lower() in s.lower():
                probs.append('第 %d 行带着内部的词“%s”：%s' % (n, w, s[:40]))
        cur['items'].append({'t': tag, 's': s})
    out = []
    seen = set()
    for d in days:
        if d['d'] in seen:
            probs.append('日期 %s 写了两节' % d['d'])
        seen.add(d['d'])
        if not d['items']:
            continue          # 只有“（待填）”或者空着的那一天不出
        out.append({'d': d['d'], 'items': d['items']})
    out.sort(key=lambda x: x['d'], reverse=True)
    return out, probs


def main():
    days, probs = parse(open(SRC, encoding='utf-8').read())
    n = sum(len(d['items']) for d in days)
    print('%d 天，%d 条' % (len(days), n))
    for d in days:
        cnt = {}
        for it in d['items']:
            cnt[it['t']] = cnt.get(it['t'], 0) + 1
        print('  %s  %d 条  %s' % (d['d'], len(d['items']), ' '.join('%s%d' % (t, cnt[t]) for t in TAGS if t in cnt)))
    for p in probs:
        print('  ✗ ' + p)
    if probs:
        print('有 %d 处不对，没写。' % len(probs))
        sys.exit(1)
    if '--check' in sys.argv:
        return
    data = {'tags': TAGS, 'since': '2026-11-28', 'latest': days[0]['d'] if days else '', 'days': days}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('写了 %s（%d 字节）' % (OUT, os.path.getsize(OUT)))


if __name__ == '__main__':
    main()
