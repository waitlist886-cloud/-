#!/usr/bin/env python3
# 12-13 夜：来客的个人线改成跟卡里旅伴一样的「X之章【题】」，章改幕。跑过了别再跑。章名、题、各幕简介在 介绍_Sonnet/羁绊章.json。
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(os.path.join(H, '介绍_Sonnet', '羁绊章.json'), encoding='utf-8'))
for f in '甲乙丙丁':
    p = os.path.join(H, '条目', f + '.md'); s = open(p, encoding='utf-8').read()
    s = s.replace('章与章之间', '幕与幕之间').replace('推到哪一章就用哪一章。一轮至多推一幕，', '推到哪一幕就用哪一幕。一轮至多推一幕里的一步，').replace('一轮至多推一章', '一轮至多推一幕').replace('不推章', '不推幕')
    s = re.sub(r'第([一二三])章', r'第\1幕', s); s = s.replace('三章', '三幕').replace('那一章的坎', '那一幕的坎').replace('这一章照样', '这一幕照样')
    for n, v in C.items():
        m = s.find('\n## 羁绊：' + n + '\n')
        if m < 0: continue
        z = re.compile(r'^=== ', re.M).search(s, m + 5); z = z.start() if z else len(s); b = s[m:z]
        name = '%s【%s】' % (v['ch'], v['t'])
        b = re.sub(r'^题：《[^》]*》\n', '', b, flags=re.M); b = re.sub(r'^题：', '引言：', b, flags=re.M); b = re.sub(r'^羁绊名：《[^》]*》。', '引言：', b, flags=re.M)
        i = 0
        def head(q):
            global i
            t = v['a'][i][0]; old = q.group(2); assert t in old, (n, t, old)
            i += 1; tail = re.search(r'｜((?:启源|共鸣|灵格)[^\n]*)$', old)
            return '### 第%s幕【%s】%s' % ('一二三'[i - 1], t, '｜' + tail.group(1) if tail else '')
        b = re.sub(r'^(?:### )?第([一二三])幕([｜《][^\n]*)$', head, b, flags=re.M); assert i == 3, (n, i)
        a = b.index('【调用】'); e = b.index('\n', a); b = b[:e] + '\n' + name + '。一人一章，分三幕，照先后走。' + b[e:]
        s = s[:m] + b + s[z:]
        t = s.index('=== 羁绊：' + n + '\n触发：') + len('=== 羁绊：' + n + '\n触发：'); s = s[:t] + v['ch'] + '、' + s[t:]
        m = s.index('\n## 旅途同行：' + n + '\n'); z = s.index('\n=== ', m); b = s[m:z]
        b, c = re.subn(r'^羁绊剧情：[^\n]*$', '羁绊剧情：%s，见「羁绊：%s」。' % (name, n), b, flags=re.M); assert c == 1, (n, c)
        s = s[:m] + b + s[z:]
    open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('好')
