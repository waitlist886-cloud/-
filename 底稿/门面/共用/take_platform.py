#!/usr/bin/env python3
# 把用户从日里平台导出的卡里“用户在平台上改的东西”收回仓库（11-29，用户：我把导出的卡放进了四纪大框文件夹里面，直接把新的修改并入覆盖吧）。
#
# 一张卡分两头：内容这一头（提示词三段、世界书、显示正则、样式格、介绍页、快捷指令）是仓库打出来的；
# 平台这一头（卡的 id、标题、简介、标签、封面背景、语言和几个开关、统计数）是用户在平台上定的。
# 原来每回打卡，平台这一头带的都是底本 11-08 那张老卡的，导进去就把用户改好的标题简介盖回去。
#
#   python -I -X utf8 底稿/门面/共用/take_platform.py <导出的卡.json> [<对照的卡.json>] [--apply]
# 不加 --apply 只报不写：先看一眼报出来的差别是不是“导出的卡比仓库新”，是了再加 --apply。
#   拿一份比仓库旧的导出来收，会把源稿里后来改的盖回去（主提示词每一处差别都印出来，看得出是哪一头多了字）。
# 做两件：
# 1. 平台这一头的字段原样写进 out/发布卡_四纪大框/封面/平台字段.json，打卡时 set_cover.py 照它写（空值也照写，导出是什么就是什么）。
# 2. 主提示词照 # 标题切回 底稿/状态栏/大框/主提示词/ 那八个文件（用户在平台上直接改了提示词的话）；前置词、后置词有改也写回。
#    世界书、显示正则、快捷指令、样式格、介绍页要是跟对照的卡不一样，只报出来，不自动收（那几样的源稿不在一处，要人看）。
# 收完重打卡，打完拿 vs_export.py <导出的卡> <成卡> 对一遍。
import difflib
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CONF = os.path.join(ROOT, 'out', '发布卡_四纪大框', '封面', '平台字段.json')
SRC = os.path.join(ROOT, '底稿', '状态栏', '大框', '主提示词')
CONTENT = ('prompt', 'assistantRegexReplace', 'injectStyles', 'introPage', 'options')


def read(p):
    return open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')


def show_diff(old, new, indent='    '):
    """源稿 → 导出的卡，一处一行。"""
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if t != 'equal':
            print('%s%s｜源稿〔%s〕→ 导出〔%s〕' % (indent, {'insert': '导出多', 'delete': '源稿多', 'replace': '改'}[t],
                                             old[i1:i2][:120].replace('\n', '⏎'), new[j1:j2][:120].replace('\n', '⏎')))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    apply = '--apply' in sys.argv[1:]
    ex = json.load(open(args[0], encoding='utf-8'))
    ref = json.load(open(args[1], encoding='utf-8')) if len(args) > 1 else None
    if not apply:
        print('（只报不写；看过差别，要收就加 --apply）')

    # 一、平台那一头
    plat = {k: v for k, v in ex.items() if k not in CONTENT}
    conf = {'_说明': '用户在日里平台上定的那一头（卡的 id、标题、简介、标签、封面背景、开关、统计数），take_platform.py 从平台导出的卡里收的，'
            '打卡时 set_cover.py 原样写进卡。要改标题简介：在平台上改完导出一份，再跑一遍 take_platform.py；或者直接改这里。',
            '_来自': os.path.basename(args[0]), '_导出时间': ex.get('updatedAt')}
    conf.update(plat)
    old_conf = json.load(open(CONF, encoding='utf-8')) if os.path.exists(CONF) else {}
    if old_conf.get('_导出时间') and ex.get('updatedAt') and str(ex['updatedAt']) < str(old_conf['_导出时间']):
        print('提醒：这份导出（%s）比上一回收的（%s）还旧' % (ex['updatedAt'], old_conf['_导出时间']))
    ch = [k for k in plat if k not in old_conf or old_conf[k] != plat[k]] + [k for k in old_conf if not k.startswith('_') and k not in plat]
    print('平台字段 %d 个，跟 %s 里记的比，%s' % (len(plat), os.path.relpath(CONF, ROOT), ('不一样的 ' + '、'.join(ch)) if ch else '一样'))
    print('  标题：', plat.get('title'))
    print('  简介 %d 字；标签 %s' % (len(plat.get('description') or ''), '、'.join(t['tag']['name'] for t in plat.get('cardsTags') or [])))
    print('  封面：', plat.get('cover'), '｜背景：', plat.get('background'))
    if apply and (ch or not old_conf):
        os.makedirs(os.path.dirname(CONF), exist_ok=True)
        json.dump(conf, open(CONF, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
        print('  写了')

    # 二、主提示词切回八个文件
    sp = ex['prompt']['systemPrompt'].replace('\r\n', '\n')
    files = sorted(glob.glob(os.path.join(SRC, '[0-9][0-9]_*.md')))
    heads = [read(f).split('\n', 1)[0] for f in files]
    pos = []
    for h in heads:
        m = [x.start() for x in re.finditer(r'(?m)^' + re.escape(h) + r'$', sp)]
        assert len(m) == 1, ('主提示词里找不到这一节的标题，或者不止一处', h, len(m))
        pos.append(m[0])
    assert pos == sorted(pos) and pos[0] == 0, ('各节的次序跟源稿不一样', pos)
    changed = []
    for i, f in enumerate(files):
        part = sp[pos[i]:pos[i + 1] if i + 1 < len(files) else len(sp)]
        old = read(f)
        if part != old:
            changed.append(os.path.basename(f))
            print('主提示词 %s 不一样：' % os.path.basename(f))
            show_diff(old, part)
            if apply:
                open(f, 'w', encoding='utf-8', newline='\n').write(part)
    print('主提示词：' + ((('收了 ' if apply else '不一样的 ') + '、'.join(changed)) if changed else '跟源稿一样'))
    for name, key, strip in (('前置词.md', 'headPrompt', False), ('后置词.md', 'rearPrompt', True)):
        new = (ex['prompt'].get(key) or '').replace('\r\n', '\n')
        old = read(os.path.join(SRC, name))
        if old.rstrip('\n') != new.rstrip('\n'):
            print(name, '不一样：')
            show_diff(old.rstrip('\n'), new.rstrip('\n'))
            if apply:
                open(os.path.join(SRC, name), 'w', encoding='utf-8', newline='\n').write(new.rstrip('\n') + '\n' + ('' if strip else '\n'))
                print('  收了')
        else:
            print(name, '跟源稿一样')

    # 三、别的只报
    if ref:
        body = lambda e: (e.get('content') or '') + ''.join(x.get('content', '') for x in (e.get('contents') or []))
        le, lo = ex['prompt']['lorebook'], ref['prompt']['lorebook']
        n = sum(1 for a, b in zip(le, lo) if body(a) != body(b) or any(a.get(k) != b.get(k) for k in (
            'triggerWords', 'blackListWords', 'triggerRange', 'impactRange', 'scanDepth', 'priority', 'probability', 'enabled', 'folder')))
        same_rx = [(r['regex'], r['replaceString']) for r in ex.get('assistantRegexReplace') or []] == [(r['regex'], r['replaceString']) for r in ref.get('assistantRegexReplace') or []]
        print('对照：世界书 %d／%d 条，照位置不一样的 %d 条；显示正则 %s；快捷指令 %s；样式格 %s；介绍页 %s（这几样只报不收，细目用 vs_export.py 看）' % (
            len(le), len(lo), n + abs(len(le) - len(lo)), '一样' if same_rx else '不一样',
            '一样' if ex.get('options') == ref.get('options') else '不一样', '一样' if ex.get('injectStyles') == ref.get('injectStyles') else '不一样',
            '一样' if ex.get('introPage') == ref.get('introPage') else '不一样'))


if __name__ == '__main__':
    main()
