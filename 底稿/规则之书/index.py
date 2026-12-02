#!/usr/bin/env python3
# 12-03 规则之书·只做索引的那三块（人、主线支线、命星、羁绊）：不交 Gemini，从标题和头几行抽名字和一句话。
#   python -I -X utf8 底稿/规则之书/index.py        写 索引/人.tsv、主线.tsv、命星.tsv、羁绊.tsv，印各类几条和认不出的标题样式
# 列：纪、名字、别名、一句、类、序号、文件夹。同一纪同名的并成一行（旅伴条和背景条、按幕拆开的主线）。
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scan  # noqa: E402

OUT = os.path.join(HERE, '索引')
NL = chr(10)


def line_of(text, *labels):
    """头一行以某个标签起头的，取冒号后头的头一句"""
    for l in text.split(NL):
        s = l.strip().lstrip('-').strip()
        for lab in labels:
            if s.startswith(lab):
                v = s[len(lab):].lstrip('：:').strip()
                return first(v)
    return ''


def first(v, n=60):
    m = re.match(r'[^。]{4,%d}。' % n, v)
    return (m.group(0) if m else v[:n]).strip()


def era_of(e):
    if e['era'] != '通用':
        return e['era']
    return '迷宫纪1001'


SKIP_WORDS = ('总则', '总览', '索引', '目录', '规则', '协议', '总纲', '名录', '写法', '模板', '说明', '运行')


def person(e):
    t, x = e['title'], e['text']
    if any(w in t for w in SKIP_WORDS) or t.startswith('旅途同行·背景') or t.startswith('遗物'):
        return None
    m = re.match(r'旅途同行：([^（｜]+)', t)
    if m:
        return m.group(1).strip(), '', line_of(x, '身份'), '旅伴'
    m = re.match(r'任务人物：(.+)', t)
    if m:
        return m.group(1).strip(), '', line_of(x, '底色', '锚定'), '人物'
    m = re.match(r'凡世至强：(.+?) · ([^（]+)', t)
    if m:
        return m.group(2).strip(), m.group(1).strip(), line_of(x, '势力/地点', '位阶与职责', '是谁'), '传奇'
    m = re.match(r'(?:\S+·)?人物｜([^（]+)', t)
    if m:
        parts = re.split('[，,]', m.group(1).strip())
        return parts[0], '｜'.join(parts[1:]), line_of(x, '是谁', '身份'), '人物'
    m = re.match(r'(.+)（人物）$', t)
    if m:
        parts = re.split('[，,]', m.group(1))
        # 名字多半是最后一段带“·”的，或者头一段；别的几段当别名
        name = next((p for p in parts if '·' in p), parts[-1] if len(parts) > 1 and len(parts[-1]) <= 8 else parts[0])
        return name, '｜'.join(p for p in parts if p != name), line_of(x, '是谁', '身份'), '人物'
    m = re.match(r'【([^】]+)】', t)
    if m and e['kind'] == '人物羁绊剧情':
        return None
    return False


def quest(e):
    t, x = e['title'], e['text']
    if any(w in t for w in SKIP_WORDS):
        return None
    m = re.match(r'(?:\S+?)·(主线|支线|委托)｜(.+)', t)
    if m:
        name = re.sub(r'·(?:[一二三四五六]幕|幕间[一二三]?|收束|开局|序幕|终幕)$', '', m.group(2).strip())
        return name, '', line_of(x, '题') or first(next((l for l in x.split(NL)[1:] if l.strip() and not l.startswith('【')), '')), m.group(1)
    m = re.match(r'(主城活事件|地方聚落支线|高危探索主线|地区活事件)｜([^：]+)：《?([^》]+)》?', t)
    if m:
        return m.group(3).strip(), m.group(2).strip(), line_of(x, '大体方向', '钩子', '开局') or '', m.group(1)
    return False


def star(e):
    t, x = e['title'], e['text']
    if '目录' in t:
        return None
    m = re.match(r'(.+?) \((Special|Passive|Art|Active|Ability) \| (\w+)\)', t)
    if m:
        name = m.group(1).strip()
        body = [l.strip() for l in x.split(NL)[1:] if l.strip() and not l.startswith('【调用】') and not l.startswith('- ')]
        one = first(re.sub(r'^【[^】]+】', '', body[0])) if body else ''
        return name, '%s·%s' % (m.group(2), m.group(3)), one, '命星'
    m = re.match(r'(Special|Passive|Art) (\w+)｜(.+)', t)
    if m:
        return m.group(3).strip(), '%s·%s' % (m.group(1), m.group(2)), '', '命星'
    return False


def bond(e):
    t, x = e['title'], e['text']
    if '目录' in t or any(w in t for w in SKIP_WORDS):
        return None
    m = re.match(r'\S+?·羁绊｜(.+)', t)
    if m:
        who = re.search(r'^【([^】]+)】', x.split(NL, 2)[-1] if NL in x else '', re.M)
        return m.group(1).strip(), who.group(1) if who else '', line_of(x, '声口') or '', '羁绊'
    return None if e['kind'] == '人物羁绊剧情' else False


ROUTE = [
    ('人', person, ['旅伴', '人物', '传奇', '凡世至强与传奇', '人物与旅途同行', '任务与本地人物']),
    ('主线', quest, ['时段主线', '支线', '主城三幕主线', '高危区域探索主线', '地区五幕主线', '地方聚落支线', '委托']),
    ('命星', star, ['命星', '命星与天赋｜Art', '命星与天赋｜Passive', '命星与天赋｜Special', '命星与天赋｜Ability']),
    ('羁绊', bond, ['羁绊', '人物羁绊剧情']),
]


def main():
    es = scan.entries()
    os.makedirs(OUT, exist_ok=True)
    for name, fn, kinds in ROUTE:
        rows = collections.OrderedDict()
        unk = collections.Counter()
        skip = 0
        for e in es:
            if e['kind'] not in kinds:
                continue
            r = fn(e)
            if r is None:
                skip += 1
                continue
            if r is False:
                unk[re.sub(r'[一-鿿A-Za-z0-9·]+', 'X', e['title'])[:24]] += 1
                continue
            nm, alias, one, cls = r
            key = (era_of(e), nm)
            if key in rows:
                old = rows[key]
                if not old[3] and one:
                    old[3] = one
                if alias and alias not in old[2]:
                    old[2] = (old[2] + '｜' + alias).strip('｜')
                continue
            rows[key] = [key[0], nm, alias, one.replace(chr(9), ' '), cls, e['i'], e['folder']]
        with open(os.path.join(OUT, name + '.tsv'), 'w', encoding='utf-8', newline=NL) as w:
            w.write('纪\t名字\t别名\t一句\t类\t序号\t文件夹' + NL)
            for r in rows.values():
                w.write(chr(9).join(str(v) for v in r) + NL)
        blank = sum(1 for r in rows.values() if not r[3])
        print('%-4s %5d 行（没抽到一句的 %d），跳过的总则目录 %d，认不出的 %d %s' % (name, len(rows), blank, skip, sum(unk.values()), dict(unk.most_common(6))))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
