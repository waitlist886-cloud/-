# 12-05 夜：照 safe-regex 2.1.1 的判法量显示正则（一条里量词至多 25 个，量词不许套量词；? 也算量词，(?:…)? 里头再带量词就算套）。
# 日里给模组、也给本体的显示正则套了这道检查，判成危险的整条不用、也不报（12-05b 底座那一条 27 个量词，平台上整条没了，头上只剩原样的底座）。
# 拿 Python 自带的正则解析器数，跟 node 的 safe-regex 逐条对过一样（12-05e、12-05 两版共 985 条，量词数、嵌套层数、判定都一样）（tools/dryrun/safe_regex_check.cjs 是 node 那一份）。
# 用法：python -I -X utf8 safe_regex_py.py <卡.json 或 规则数组.json> [--near 21]
#   make_four_era_card.py 打完卡会调 check_card()，有危险的就停。
import json, re, sys
try:
    import re._parser as sp
    import re._constants as sc
except ImportError:  # 3.10 以前
    import sre_parse as sp
    import sre_constants as sc

LIMIT = 25
_REP = {sc.MAX_REPEAT, sc.MIN_REPEAT}
if hasattr(sc, 'POSSESSIVE_REPEAT'):
    _REP.add(sc.POSSESSIVE_REPEAT)


def _walk(items, depth, st):
    for op, av in items:
        if op in _REP:
            st['n'] += 1
            st['h'] = max(st['h'], depth + 1)
            _walk(av[2], depth + 1, st)
        elif op == sc.SUBPATTERN:
            _walk(av[-1], depth, st)
        elif op == sc.BRANCH:
            for b in av[1]:
                _walk(b, depth, st)
        elif op in (sc.ASSERT, sc.ASSERT_NOT):
            _walk(av[1], depth, st)
        elif op == sc.GROUPREF_EXISTS:
            _walk(av[1], depth, st)
            if av[2]:
                _walk(av[2], depth, st)


def measure(js_regex):
    """js_regex 是 /…/flags 写法。回 (量词个数, 最深嵌套, 安全)"""
    m = re.match(r'^/([\s\S]*)/([a-z]*)$', js_regex)
    body = m.group(1)
    st = {'n': 0, 'h': 0}
    _walk(sp.parse(body), 0, st)
    return st['n'], st['h'], st['n'] <= LIMIT and st['h'] <= 1


def check_rules(rules, near=None):
    bad, close = [], []
    for i, r in enumerate(rules):
        try:
            n, h, ok = measure(r['regex'])
        except Exception as e:  # 解析不了的当危险报出来，人看一眼
            bad.append((i, r.get('name') or r['replaceString'][:30], '解析不了：%s' % e))
            continue
        if not ok:
            bad.append((i, r.get('name') or r['replaceString'][:30].replace('\n', ' '), '量词 %d 个，嵌套 %d 层' % (n, h)))
        elif near and n >= near:
            close.append((r.get('name') or '#%d' % i, n))
    return bad, close


def check_card(card):
    """打卡时调：本体显示正则有危险的，抛错"""
    bad, _ = check_rules(card.get('assistantRegexReplace') or [])
    if bad:
        msg = '\n'.join('  #%d %s：%s' % b for b in bad)
        raise SystemExit('显示正则过不了平台的 safe-regex 检查（一条至多 %d 个量词，量词不许套量词），平台上这几条会整条没了：\n%s' % (LIMIT, msg))


if __name__ == '__main__':
    a = json.load(open(sys.argv[1], encoding='utf-8'))
    rules = a if isinstance(a, list) else a.get('assistantRegexReplace') or []
    near = int(sys.argv[sys.argv.index('--near') + 1]) if '--near' in sys.argv else 21
    bad, close = check_rules(rules, near)
    for b in bad:
        print('危险 #%d %s：%s' % b)
    print('共 %d 条，危险 %d；%d 个量词以上的：%s' % (len(rules), len(bad), near, ' '.join('%s:%d' % c for c in close)))
    sys.exit(1 if bad else 0)
