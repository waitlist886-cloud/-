#!/usr/bin/env python3
# 模组「异界来客」：十位别的作品来的旅伴，只在迷宫纪1001年以后（温迪哪一纪都在）。用户 12-12 起的点子，12-13 写完。
#   python -I -X utf8 底稿/异界来客/yj_mod.py [--push] [--local] [--ver 12-13]
# 世界书在 yj_lore.py（常驻）和 条目/*.md；立绘是图床 st12_yj（清单 comfy/out/图床/gh_st12_yj.json，资料 comfy/cast/异界来客/k.json，原图 out/立绘_异界来客/）。
# 显示正则一条：回复里有这十位的 data-portrait 才插立绘表的 link；立绘表照名字认，本体一个字不动。
import argparse, hashlib, json, os, re, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in ('外链样式', '大框'):
    sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', p))
sys.path.insert(0, HERE)
import yj_lore
import safe_regex_py
OUT = os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC')
CSSOUT = os.path.join(ROOT, '底稿', '状态栏', '外链样式', 'out')
MAN = os.path.join(HERE, 'yj_manifest.json')
KEY = {'k_kazuma': ['和真', '佐藤和真'], 'k_aqua': ['阿库娅'], 'k_subaru': ['昴', '菜月昴'], 'k_kirito': ['桐人', '桐谷和人'], 'k_sora': ['空'], 'k_shiro': ['白'],
       'k_phainon': ['白厄'], 'k_phainon_egg': ['白厄（黄紫）', '白厄(黄紫)'], 'k_bell': ['贝尔', '贝尔·克朗尼'], 'k_venti': ['温迪'], 'k_rudeus': ['鲁迪', '路迪乌斯', '路迪乌斯·格雷拉特']}


def css_text():
    U = {k: v['url'] for k, v in json.load(open(os.path.join(ROOT, '底稿/状态栏/comfy/out/图床/gh_st12_yj.json'), encoding='utf-8')).items()}
    L = ['/* 奥尔德兰·异界来客（模组）：十位的立绘，yj_mod.py 出的 */']
    for en, ns in KEY.items():
        src = {'por': en, 'face': en.replace('_egg', ''), 'art': en.replace('_egg', '')}      # 彩蛋私服只换衣着那一排，脸和艺术照还是他
        v = '--por:url("%s")!important;--init:none!important;--ot:block!important;--face:url("%s")!important;--art:url("%s")!important;--artsw:inline-flex!important' % tuple(U['%s_%s.webp' % (p, src[p])] for p in ('por', 'face', 'art'))
        L.append('.custom-styles .rili-markdown-renderer :is(.sz-npc,.sz-say,.sz-pfc,.jg-w):is(%s){%s}' % (','.join('[data-portrait="%s"]' % n for n in ns), v))
    return '\n'.join(L) + '\n'


def common_fn():
    L = [e.get('content') or '' for e in json.load(open(os.path.join(OUT, '..', '奥尔德兰_四纪大框_全本.json'), encoding='utf-8'))['prompt']['lorebook']]
    S = [open(p, encoding='utf-8', errors='replace').read() for p in glob.glob(os.path.join(ROOT, '底稿/状态栏/大框/样本_*.txt')) + glob.glob(os.path.join(ROOT, 'tools/dryrun/runs/*/*/*回复*.txt'))]
    print('样本回复', len(S))
    def f(w):
        return any(w in s for s in S) or sum(w in t for t in L) > 6 or len(w) < 2
    return f


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--push', action='store_true'); ap.add_argument('--local', action='store_true'); ap.add_argument('--ver', default='12-13')
    a = ap.parse_args()
    css = css_text().encode('utf-8')
    fn = 'aldran_yj_%s.css' % hashlib.sha256(css).hexdigest()[:12]
    open(os.path.join(CSSOUT, fn), 'wb').write(css)
    man = json.load(open(MAN, encoding='utf-8')) if os.path.exists(MAN) else {}
    if a.local:
        man[fn] = 'file:///' + os.path.join(CSSOUT, fn).replace('\\', '/')
    elif fn not in man:
        assert a.push, '样式还没推图床，带 --push'
        import css_cdn
        c = css_cdn.push({fn: css}); url = 'https://cdn.jsdelivr.net/gh/%s@%s/%s' % (css_cdn.REPO, c, fn)
        css_cdn.fetch_check(url, len(css)); man[fn] = url
        json.dump(man, open(MAN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ents, names, dropped = yj_lore.entries(common_fn())
    for e in ents:
        for t in e['triggerWords'] + e['blackListWords']:
            re.compile(t.strip('/'))
    allk = '|'.join(re.escape(n) for ns in KEY.values() for n in ns)
    rx = [{'enabled': True, 'applyMode': 'front-end', 'messageRole': 'assistant', 'regex': '/^(?=[\\s\\S]*?data-portrait="(?:%s)")/' % allk,
           'replaceString': '<link rel="stylesheet" data-aldran-yj href="%s">' % man[fn]}]
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': ents}, 'assistantRegexReplace': rx, 'injectStyles': '', 'voices': []}
    safe_regex_py.check_card(mod)
    p = os.path.join(OUT, '奥尔德兰模组_异界来客_%s.json' % ('本地测' if a.local else a.ver))
    json.dump(mod, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(ents), '条', sum(len(e['content']) for e in ents), '字', os.path.getsize(p) // 1024, 'KB', p)
    print('太常见、拿掉的触发：', '；'.join('%s｜%s' % x for x in dropped))
    for e in ents: print(e['content'].split('\n')[0], e['triggerWords'])


if __name__ == '__main__':
    main()
