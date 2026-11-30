# -*- coding: utf-8 -*-
"""收稿时手改：照 手改单.json（{编号: {"改": [[旧, 新], …], "说": "改了什么"}}）改 Gemini 那一条的新添行，写进 收稿/手改/<编号>.md，
说明并进 主会话看.json 的「改了」。旧串必须在新添的行里正好出现一次，原稿的行不许碰。在仓库根上跑：
  python -I -X utf8 底稿/补写_11-30/月银纪人物/收稿/fix.py
"""
import json, os, sys
sys.path.insert(0, '底稿/补写_11-30/月银纪人物')
sys.argv = ['x', 'none']
import pipe

D = pipe.D
fx = json.load(open(D + '/收稿/手改单.json', encoding='utf-8'))
look_p = D + '/收稿/主会话看.json'
look = json.load(open(look_p, encoding='utf-8')) if os.path.exists(look_p) else {}
J = json.load(open(D + '/单.json', encoding='utf-8'))
by = {x['id']: x for x in J['todo']}
for i, v in fx.items():
    x = by[i]
    g, _ = pipe.parse_reply(D + '/成稿/%s.md' % x['job'])
    new = g[i]
    orig = set(x['orig'].split('\n'))
    lines = new.split('\n')
    for old, rep in v['改']:
        hit = [k for k, l in enumerate(lines) if old in l and l not in orig]
        if len(hit) != 1 or lines[hit[0]].count(old) != 1:
            raise SystemExit('%s 对不上：%s（%d 处）' % (i, old, len(hit)))
        lines[hit[0]] = lines[hit[0]].replace(old, rep)
    pipe.wr(D + '/收稿/手改/%s.md' % i, '<<<条目 编号=%s>>>\n%s\n<<<完>>>\n' % (i, '\n'.join(lines)))
    look.setdefault(i, {})['改了'] = v['说']
    print('改好', i)
pipe.wr(look_p, json.dumps(look, ensure_ascii=False, indent=1))
