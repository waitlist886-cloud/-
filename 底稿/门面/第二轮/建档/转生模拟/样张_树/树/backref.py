# 回扣核对：一棵树里，每一片“走到它的每一条路都必经”的上游是哪几片（必经），哪些上游只在部分路上（可能不经过）。
# 牌面里回扣了前面某件事（某样东西、某句话、某个人），那件事必须在“必经”里；只在“可能不经过”里，就有路走过来接不上。
#   python -I -X utf8 树/backref.py <编号> [--slot 4,5] [--all]
#   默认只列第 3 到 5 格，且只列有“可能不经过”上游的片；--all 全列。
# 只算不带条件的枝（带条件的枝另走一回，也算进来，带条件的那一片标 *）。
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__ or '用法：backref.py <编号> [--slot 3,4,5] [--all]')
        return
    pid = args[0]
    slots = {3, 4, 5}
    show_all = '--all' in args
    if '--slot' in args:
        slots = {int(x) for x in args[args.index('--slot') + 1].split(',')}
    T = json.load(io.open(os.path.join(HERE, '成稿', pid + '.json'), encoding='utf-8'))
    N = T['nodes']
    by = {n['id']: n for n in N}
    # 父：from 里的树内编号
    par = {n['id']: [f for f in n.get('from', []) if f in by] for n in N}
    # 每一片：所有走到它的路上的上游并集（anc）和交集（dom）
    order = sorted(N, key=lambda n: n['slot'])
    anc, dom = {}, {}
    for n in order:
        ps = par[n['id']]
        if not ps:
            anc[n['id']] = set()
            dom[n['id']] = set()
            continue
        a = set()
        d = None
        for p in ps:
            pa = anc.get(p, set()) | {p}
            pd = dom.get(p, set()) | {p}
            a |= pa
            d = pd if d is None else (d & pd)
        anc[n['id']] = a
        dom[n['id']] = d or set()
    for n in order:
        if n['slot'] not in slots:
            continue
        maybe = anc[n['id']] - dom[n['id']]
        if not maybe and not show_all:
            continue
        mark = '*' if n.get('need') else ''
        print(f"\n【{n['slot']}·{n['id']}{mark}】{n['t']}：{n['d']}")
        if n.get('b'):
            print(f"   乙面：{n['b'].get('d', '')}")
        must = sorted(dom[n['id']], key=lambda x: by[x]['slot'])
        print('   必经：' + '、'.join(f"{by[x]['slot']}·{by[x]['t']}" for x in must) if must else '   必经：（没有）')
        mm = sorted(maybe, key=lambda x: (by[x]['slot'], x))
        print('   可能不经过：' + '、'.join(f"{by[x]['slot']}·{by[x]['t']}" for x in mm))


if __name__ == '__main__':
    main()
