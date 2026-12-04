# 12-05 这一轮新添的界面字交 Gemini 洗（用户：“界面文本在保持口径的情况下交给gemini洗一遍，你审核”）。
#   python -I -X utf8 洗稿/ui_1205.py cut      抽树那一页（tree_src.html）里还没洗过的界面字，加外壳（shell.js）这一轮新添的几句，写 重写/活/ui_1205.json
#   bash 洗稿/run_rw.sh 1 ui_1205             交 agy，成稿 重写/成稿/ui_1205.json
#   python -I -X utf8 洗稿/ui_1205.py recv     机器核（长短、标点、禁词、名词、${} 和引号）
#   python -I -X utf8 洗稿/ui_1205.py apply    树那一页的并进 界面字.json（mk_tree 出页面时套）；外壳那几句直接换进 shell.js（只换一字不差、正好一处的）
import io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
SHELL = os.path.normpath(os.path.join(TREE, '..', '..', '..', '..', '小样_外壳', 'shell.js'))
sys.path.insert(0, HERE)
import rewrite  # noqa: E402
JOB = os.path.join(rewrite.JOB, 'ui_1205.json')
OUT = os.path.join(rewrite.OUT, 'ui_1205.json')
UIF = rewrite.UIF
# 外壳这一轮新添的给玩家看的字（门口那张牌、她收下树时的话、铸印那一页的两栏、顶上那一枚）
SHELL_X = ['一棵树，长到十八岁', '那一棵树还在。回去看看，换一枝再交回来。',
           '挑魂，种进一片土，长出根、树干和两枚芽，六岁到十八岁每两年一枝，十八岁那天结果。长出来的替后面几步先填上，还能改。身穿的接到落脚那一处的老树上。',
           '这一棵我收下了。', '你的名字、样子、命星和命路都在这一页上。对一遍，哪一栏不合意就点回去改。', '这一页还缺一样，补上它，再往下走。',
           '回到那一棵树', '回到前半生那一棵树，换一枝再交回来', '从一粒种子长到十八岁，后面几步她照着先替你填上', '前半生 · 一棵树：回去换一枝', '那一棵树没有载下来（']
BAN = ['交给她']          # 界面字那张表里有一条把“交给她”整个换成“替我挑一个”，新字别带这三个字


def cut():
    done = set()
    for r in json.load(io.open(UIF, encoding='utf-8')):
        done.add(r['from']); done.add(r['to'])
    skills = set(re.findall(r"'([一-鿿]{2,6})'", re.search(r'const PSK = \{.*?\};', io.open(os.path.join(TREE, 'tree_src.html'), encoding='utf-8').read(), re.S).group(0)))
    def keep(x):          # 不交出去洗：代码注释、初心（照外壳 WISH 原样抄的，外壳认名字）、本事名
        w = x['w']
        if '//' in w and w.index('//') < w.find(x['x']):
            return False
        if 'out.push(' in w or 'treeCred' in w or '※' in x['x']:          # 凭证里的几行是给卡看的，栏名卡里认
            return False
        if 'WISHES' in w or w.lstrip().startswith("['") or x['x'] in skills:
            return False
        return True
    F = [x for x in rewrite.ui_frags() if x['x'] not in done and not any(x['x'] in d for d in done if len(x['x']) < 6) and keep(x)]
    src = io.open(SHELL, encoding='utf-8').read()
    for x in SHELL_X:
        if x in src:
            F.append({'k': 'sh_%02d' % len(F), 'x': x, 'w': '外壳 shell.js', 'shell': 1})
    for i, x in enumerate(F):
        x['k'] = 'u5_%03d' % i
    os.makedirs(os.path.dirname(JOB), exist_ok=True)
    io.open(JOB, 'w', encoding='utf-8').write(json.dumps(F, ensure_ascii=False, indent=1))
    print('这一轮的界面字 %d 段（外壳 %d 段）' % (len(F), sum(1 for x in F if x.get('shell'))))


def load_out():
    s = io.open(OUT, encoding='utf-8').read().strip()
    s = re.sub(r'^```(?:json)?\s*|\s*```$', '', s)
    o = json.loads(s)
    return {r['k']: r['to'] for r in (o if isinstance(o, list) else o.get('ui', o.get('items', [])))} if not isinstance(o, dict) or 'ui' in o or 'items' in o else o


def recv(apply=False):
    F = json.load(io.open(JOB, encoding='utf-8'))
    T = load_out()
    BANP = ['——', '—', '；', '…', '！', '...']
    BANW = rewrite.wash.BW if hasattr(rewrite.wash, 'BW') else []
    ok, bad = [], []
    for x in F:
        to = (T.get(x['k']) or '').strip()
        why = []
        if not to:
            why.append('没写')
        else:
            if len(to) > max(len(x['x']) * 1.6, len(x['x']) + 12):
                why.append('长了')
            for p in BANP:
                if p in re.sub(r'“[^”]*”', '', to) and p not in x['x']:
                    why.append('标点 ' + p)
            for w in BAN + list(BANW):
                if w and w in to and w not in x['x']:
                    why.append('禁词 ' + w)
            for k in ['命路', '命星', '六维', '誓心', '旅伴', '旧识', '地脉', '银白古树', '衔枝纪', '赐物', 'Special', 'Passive', 'LVL']:
                if k in x['x'] and k not in to:
                    why.append('丢了 ' + k)
            if x['x'].startswith('“') != to.startswith('“') or x['x'].endswith('”') != to.endswith('”'):
                why.append('引号的开合变了')
        (bad if why else ok).append((x, to, why))
        print(('✗ ' + '、'.join(why) if why else '  ') + ' ' + x['k'] + '｜' + x['x'][:60] + '\n     → ' + to[:80])
    print('能用 %d，要看 %d' % (len(ok), len(bad)))
    if not apply:
        return
    U = json.load(io.open(UIF, encoding='utf-8'))
    have = {r['from'] for r in U}
    sh = io.open(SHELL, encoding='utf-8').read()
    nt = ns = 0
    for x, to, why in ok:
        if x['x'] == to:
            continue
        if x.get('shell'):
            if sh.count(x['x']) == 1:
                sh = sh.replace(x['x'], to); ns += 1
        elif x['x'] not in have:
            U.append({'from': x['x'], 'to': to}); nt += 1
    io.open(UIF, 'w', encoding='utf-8').write(json.dumps(U, ensure_ascii=False, indent=1))
    io.open(SHELL, 'w', encoding='utf-8', newline='').write(sh)
    print('并进界面字.json %d 段，外壳换了 %d 句' % (nt, ns))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'cut':
        cut()
    elif a and a[0] == 'recv':
        recv()
    elif a and a[0] == 'apply':
        recv(apply=True)
