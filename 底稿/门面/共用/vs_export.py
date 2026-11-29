#!/usr/bin/env python3
# 打好的卡跟用户从平台导出的卡逐项对：差的应该只有这一回仓库里新添的。
# 11-29b：take_platform.py 把导出的卡里平台那一头和提示词收回来、重打以后，拿这一支看有没有盖掉用户的东西、有没有带出没打算改的。
#   那一回就是从“有一条的扫描深度从 2 变成了 3”看出 1001 年的门写松了（别纪的凭证把它叫醒，tide_tol 顺手给它加了深度）。
#   python -I -X utf8 底稿/门面/共用/vs_export.py <导出的卡.json> <成卡.json>
import difflib
import json
import sys

CONTENT = ('prompt', 'assistantRegexReplace', 'injectStyles', 'introPage', 'options')


def head(e):
    for line in (e.get('content') or '').split('\n'):
        if line.strip():
            return line.strip()[:36]
    return '〈空〉'


def main():
    ex = json.load(open(sys.argv[1], encoding='utf-8'))
    me = json.load(open(sys.argv[2], encoding='utf-8'))
    print('== 平台那一头（顶层字段）')
    bad = [k for k in sorted(set(ex) | set(me)) if k not in CONTENT and ex.get(k, '〈无〉') != me.get(k, '〈无〉')]
    print('  不一样的：', bad or '没有，跟导出的卡一样')
    print('== 提示词三段')
    for key, name in (('systemPrompt', '主提示词'), ('headPrompt', '前置词'), ('rearPrompt', '后置词')):
        a, b = ex['prompt'].get(key) or '', me['prompt'].get(key) or ''
        if a == b:
            print('  %s 一样（%d 字）' % (name, len(a)))
            continue
        ops = [(t, a[i1:i2], b[j1:j2]) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if t != 'equal']
        print('  %s：导出 %d 字，成卡 %d 字，差 %d 处' % (name, len(a), len(b), len(ops)))
        for t, x, y in ops[:20]:
            print('    %s｜导出〔%s〕→ 成卡〔%s〕' % (t, x[:160], y[:160]))
    print('== 世界书')
    le, lm = ex['prompt']['lorebook'], me['prompt']['lorebook']
    print('  条数：导出 %d，成卡 %d' % (len(le), len(lm)))
    dc, dt, other = [], {}, {}
    for i, (x, y) in enumerate(zip(le, lm)):
        if (x.get('content') or '') != (y.get('content') or '') or x.get('contents') != y.get('contents'):
            dc.append(i)
        a, b = x.get('triggerWords') or [], y.get('triggerWords') or []
        if a != b:
            gone = [w for w in a if w not in b]
            new = [w for w in b if w not in a]
            dt.setdefault((tuple(w[:90] for w in gone), tuple(w[:90] for w in new)), []).append(i)
        for k in sorted(set(x) | set(y)):
            if k not in ('content', 'contents', 'triggerWords') and x.get(k) != y.get(k):
                other.setdefault(k, []).append((i, x.get(k), y.get(k)))
    print('  正文不一样的 %d 条：' % len(dc), [(i, head(lm[i])) for i in dc[:10]])
    print('  触发不一样的 %d 条，分 %d 种改法：' % (sum(len(v) for v in dt.values()), len(dt)))
    for (gone, new), ids in sorted(dt.items(), key=lambda kv: -len(kv[1])):
        print('    %d 条（例 #%d %s）' % (len(ids), ids[0], head(lm[ids[0]])))
        for w in gone:
            print('       去 ', w)
        for w in new:
            print('       添 ', w)
    if other:
        print('  别的设置不一样的：')
        for k, v in other.items():
            print('    %s %d 条：' % (k, len(v)), [(i, head(lm[i]), a, b) for i, a, b in v[:8]])
    else:
        print('  别的设置（深度、范围、优先级、黑名单……）都一样')
    for i in range(min(len(le), len(lm)), len(lm)):
        print('  成卡多出来的 #%d %s' % (i, head(lm[i])))
    for i in range(min(len(le), len(lm)), len(le)):
        print('  导出的卡多出来的 #%d %s' % (i, head(le[i])))
    print('== 显示正则')
    re_, rm = ex.get('assistantRegexReplace') or [], me.get('assistantRegexReplace') or []
    dr = [i for i, (x, y) in enumerate(zip(re_, rm)) if x != y]
    print('  条数：导出 %d，成卡 %d；不一样的 %d 条：' % (len(re_), len(rm), len(dr)), [(i, rm[i]['regex'][:24]) for i in dr[:6]])
    print('== 快捷指令')
    oe = [(i['label'], i['value']) for i in ex['options']['items']]
    om = [(i['label'], i['value']) for i in me['options']['items']]
    print('  导出 %d 个，成卡 %d 个；成卡多的：' % (len(oe), len(om)), [x[0] for x in om if x not in oe], '；导出多的：', [x[0] for x in oe if x not in om])
    print('== 样式格', '一样' if ex.get('injectStyles') == me.get('injectStyles') else '不一样（样式挪图床以后只有一行注释，里头的提交号每回打卡会变）',
          '｜介绍页', '一样' if ex.get('introPage') == me.get('introPage') else '不一样')


if __name__ == '__main__':
    main()
