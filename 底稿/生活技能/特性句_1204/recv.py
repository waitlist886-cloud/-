# 收特性句（现行 成稿_定稿.json），核一遍，写成状态栏用的 底稿/状态栏/大框/trait_lines.json。
# python -I -X utf8 底稿/生活技能/特性句_1204/recv.py [--apply] [--show]
# 主会话收稿时改的句子写在同目录 收稿改动.json（{组: {键: 句子}}），盖在成稿上头，可重跑。
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '状态栏', '大框', 'trait_lines.json')
BAN = ['——', '—', '；', '…', '！', '：', '，', '。', '、', '?', '？', '!', ',', '.', ';', ':', '月亮', '月光', '新月', '满月', '一丝', '一抹', '不禁', '能量', '系统', '频率', '坐标',
       '威压', '修为', '时辰', '掌柜', '客栈', '丫头', '宗门', '师父', '江湖', '内力', '真气', '灵气', '仙', '量子', '熵', '功力', '丹', '道行']


LEAD = ['像', '如同', '好像', '仿佛', '犹如', '让', '使', '叫', '令', '给', '帮', '助', '替', '护', '能', '可以', '足以',
        '吃着', '吃起来', '尝着', '尝起来', '闻着', '闻起来', '看着', '看上去', '用着', '用起来', '拿着', '摸着']
SOFT = ['会', '有', '带着', '带有', '是']


def load(name):
    p = os.path.join(HERE, name)
    if not os.path.exists(p):
        return None
    s = io.open(p, encoding='utf-8-sig').read().strip()
    m = re.search(r'\{.*\}', s, re.S)          # 外头包了代码块记号的，只取大括号那一段
    return json.loads(m.group(0))


def main():
    keys = load('keys.json')
    # 现行的是 成稿_定稿.json：12-04 用户嫌 Gemini 慢，说“这种其实可以你来写的，注意口径就ok”，主会话照 活_二.md 那几条规矩写的。
    # 成稿_gemini.json 是 Gemini 的头一稿（偏长偏花，“让人、叫人、助人”轮着用），留着对照。
    got = load('成稿_定稿.json') or load('成稿_gemini.json')
    if got is None:
        print('成稿还没有')
        return 1
    print('用的是', '定稿' if load('成稿_定稿.json') else 'Gemini 头一稿')
    fix = load('收稿改动.json') or {}
    bad = 0
    out = {}
    soft = []
    for g, ks in keys.items():
        src = dict(got.get(g) or {})
        for k, v in (fix.get(g) or {}).items():
            assert k in ks, (g, k)
            src[k] = v
        miss = [k for k in ks if k not in src]
        extra = [k for k in src if k not in ks]
        if miss or extra:
            print('!!', g, '缺', miss, '多', extra)
            bad += len(miss)
        out[g] = {}
        seen = {}
        for k in ks:
            v = (src.get(k) or '').strip()
            e = []
            if not v.startswith('它'):
                e.append('不是“它”起头')
            cap = 12 if len(k.split('·')[-1]) >= 7 else 9          # 原词本身就长的放到十二个字，别的至多九个字
            if not 3 <= len(v) <= cap:
                e.append('长短 %d（至多 %d）' % (len(v), cap))
            e += ['带 ' + w for w in BAN if w in v]
            # 12-04 用户：“助词需要优化一下，比如它像，它让..”。“它”后头直接跟实义的谓语，这些虚字不许起头
            e += ['“它%s”起头' % w for w in LEAD if v[1:].startswith(w)]
            e += ['带 ' + w for w in ('让人', '使人', '叫人', '令人', '让你', '使你', '一样', '似的') if w in v]
            soft += [(g, k, v) for w in SOFT if v[1:].startswith(w)]
            if v in seen:
                e.append('跟 %s 一样' % seen[v])
            seen[v] = k
            if e:
                print('!!', g, k, '｜', v, '｜', '；'.join(e))
                bad += 1
            out[g][k] = v
        print(g, len(out[g]), '句', '（收稿改了 %d）' % len(fix.get(g) or {}) if fix.get(g) else '')
    # 句架子：同一种起头连着用了几回
    heads = {}
    for g in out:
        for v in out[g].values():
            heads[v[:3]] = heads.get(v[:3], 0) + 1
    print('起头三个字用得最多的', sorted(heads.items(), key=lambda x: -x[1])[:8])
    print('“会、有、带着、是”起头的（能不用就不用，人看一眼）', len(soft), '句：', '｜'.join(v for _, _, v in soft))
    print('有问题的', bad)
    if '--show' in sys.argv:
        for g, ks in keys.items():
            print('==', g)
            for k in ks:
                print('   %s\t%s' % (k, out[g][k]))
    if '--apply' in sys.argv:
        if bad:
            print('有问题，没写')
            return 1
        io.open(OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
        print('写了', os.path.normpath(OUT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
