#!/usr/bin/env python3
# 12-01 手机端方向稿「甲」的探针：回复里插的 <link rel=stylesheet> 带 media 属性，平台留不留、手机和电脑上各认不认。
# 手机端方向稿 底稿/状态栏/手机端_方向稿.md 第四节甲。测完删卡。
#   python -I -X utf8 probe_media.py push     写 ext_media/ 的几份小样式，推图床 probe_media 分支，清单 ext_media_manifest.json
#   python -I -X utf8 probe_media.py card     打探针卡 out/探针_12-01/奥尔德兰_屏宽样式探针_12-01.json
# 每一行一块色，红「没生效」，绿「通」。行后头写着手机上、电脑上各该是什么颜色。
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
EXT = os.path.join(HERE, 'ext_media')
MAN = os.path.join(HERE, 'ext_media_manifest.json')
REPO = 'waitlist886-cloud/aldran-img'
BRANCH = 'probe_media'

ok = lambda c: '.%s .no{display:none!important}.%s .ok{display:inline!important}.%s{background:#1f6b3a!important}' % (c, c, c)          # 跟 11-21 那一张一样不带作用域（外链进来的样式平台不改写）
NARROW = '(max-width:639px)'
WIDE = '(min-width:640px)'
NARROW2 = '(max-width:639px),(max-height:520px)'

FILES = {
    'm1.css': ok('m1'),                                  # link 带 media 窄
    'm2.css': ok('m2'),                                  # link 带 media 宽
    'm3.css': '@media %s{%s}' % (NARROW, ok('m3')),      # link 不带，样式里包 @media 窄
    'm4.css': '@media %s{%s}' % (WIDE, ok('m4')),        # link 不带，样式里包 @media 宽
    'm5.css': ok('m5'),                                  # link 带 media 窄或矮（横屏手机）
    'm0.css': ok('m0'),                                  # 对照：link 不带 media
}

ROWS = [
    ('c1', '这台设备算窄屏（回复里内嵌样式判的，对照）', '手机绿，电脑红'),
    ('c2', '这台设备算宽屏（回复里内嵌样式判的，对照）', '手机红，电脑绿'),
    ('m0', '外链样式，不带屏宽条件（对照）', '都绿'),
    ('m1', '外链样式，link 写了 media 只给窄屏', '手机绿，电脑红'),
    ('m2', '外链样式，link 写了 media 只给宽屏', '手机红，电脑绿'),
    ('m3', '外链样式，屏宽条件写在样式里头（窄）', '手机绿，电脑红'),
    ('m4', '外链样式，屏宽条件写在样式里头（宽）', '手机红，电脑绿'),
    ('m5', '外链样式，link 写了 media 窄屏或矮屏', '手机竖着绿、横过来也绿，电脑红'),
]


def git(cwd, *a):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise RuntimeError('git %s 失败：%s' % (' '.join(a[:2]), (r.stderr or r.stdout).strip()[-400:]))
    return r.stdout.strip()


def push():
    os.makedirs(EXT, exist_ok=True)
    for f, s in FILES.items():
        open(os.path.join(EXT, f), 'w', encoding='utf-8', newline='\n').write(s + '\n')
    tmp = tempfile.mkdtemp(prefix='ghprobe_media_')
    try:
        git(tmp, 'init', '-q')
        git(tmp, 'checkout', '-q', '-b', BRANCH)
        for f in FILES:
            shutil.copy2(os.path.join(EXT, f), os.path.join(tmp, f))
        open(os.path.join(tmp, '.gitattributes'), 'w', newline='\n').write('* -text\n')
        git(tmp, 'add', '-A')
        git(tmp, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', 'probe_media：屏宽样式探针的测试桩')
        commit = git(tmp, 'rev-parse', 'HEAD')
        git(tmp, 'push', '-q', 'https://github.com/%s.git' % REPO, 'HEAD:refs/heads/%s' % BRANCH)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    man = {'repo': REPO, 'branch': BRANCH, 'commit': commit, 'path': '/gh/%s@%s/' % (REPO, commit)}
    json.dump(man, open(MAN, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('推好了', commit)


def row(c, label, want):
    return ('<div class="t %s" style="margin:4px 0;padding:8px 12px;border-radius:6px;background:#7a2222;color:#fff;font:15px/1.5 system-ui,sans-serif">'
            '%s　<b><span class="no">没生效</span><span class="ok" style="display:none">通</span></b>'
            '<div style="font-size:12px;opacity:.8">该是：%s</div></div>') % (c, label, want)


def card():
    man = json.load(open(MAN, encoding='utf-8'))
    U = lambda f: 'https://cdn.jsdelivr.net%s%s' % (man['path'], f)
    links = ('<link rel="stylesheet" href="%s">' % U('m0.css')
             + '<link rel="stylesheet" media="%s" href="%s">' % (NARROW, U('m1.css'))
             + '<link rel="stylesheet" media="%s" href="%s">' % (WIDE, U('m2.css'))
             + '<link rel="stylesheet" href="%s">' % U('m3.css')
             + '<link rel="stylesheet" href="%s">' % U('m4.css')
             + '<link rel="stylesheet" media="%s" href="%s">' % (NARROW2, U('m5.css')))
    inline = '<style>@media %s{%s}@media %s{%s}</style>' % (NARROW, ok('c1'), WIDE, ok('c2'))
    panel = (links + inline + '<div style="margin:8px 0;padding:10px;border:1px solid #666;border-radius:8px">'
             + '<div style="font:bold 16px system-ui,sans-serif;margin-bottom:6px">屏宽样式探针 12-01</div>'
             + ''.join(row(c, l, w) for c, l, w in ROWS) + '</div>')
    rules = [{'enabled': True, 'applyMode': 'all', 'messageRole': 'assistant', 'regex': '/〔屏宽探针〕/g', 'replaceString': panel}]
    intro = '''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:18px;font:15px/1.8 system-ui,sans-serif;background:#16181d;color:#e8e4da">
<h2 style="margin:0 0 10px">屏宽样式探针 12-01</h2>
<p>这张卡不讲故事，只测一件事：回复里载的样式能不能按屏宽分开，手机只载手机那一份、电脑只载电脑那一份。测完删掉就行。</p>
<ol>
<li>开一局，发一句「测」。回复里是八行色块，红的写「没生效」，绿的写「通」，每行底下写着手机上、电脑上各该是什么颜色。</li>
<li>手机竖着截一张，横过来再截一张。</li>
<li>电脑上开同一局截一张。</li>
</ol>
<p>头两行是对照，告诉你这台设备算窄屏还是宽屏。要紧的是 m1、m2 两行：手机上 m1 绿、m2 红，电脑上反过来，就说明带条件的链接平台留下了。要是两行在哪都是绿的，就是平台把条件拿掉了，那就看 m3、m4 两行（退路）。</p>
<button style="margin-top:12px;padding:10px 18px;font-size:15px;border-radius:8px;border:0;background:#c9a45c;color:#1a1408"
 onclick="window.parent.postMessage({type:'rili-set-input', value:'测'},'*')">填入「测」</button>
</body></html>'''
    c = {
        'title': '奥尔德兰屏宽样式探针_12-01',
        'description': '测平台用的小卡，不讲故事：回复里的外链样式能不能按屏宽分手机、电脑两份。测完删。',
        'language': 'zh', 'containsNSFW': False, 'publicAccess': False, 'isAnonymous': False, 'enableSafeguard': False,
        'prompt': {'systemPrompt': '每一轮只输出下面一行，一个字也不多：\n〔屏宽探针〕', 'headPrompt': '', 'rearPrompt': '', 'suggestionsPrompt': '', 'lorebook': []},
        'assistantRegexReplace': rules,
        'injectStyles': '/* 屏宽探针：卡的样式格空着，全靠回复里的链接 */',
        'introPage': intro,
        'enableMemorySchema': False,
        'options': {'items': [{'order': 0, 'label': '测', 'type': 'SET-INPUT', 'value': '测'}]},
        'cardsTags': [], 'cardsVoices': [],
    }
    out = os.path.join(ROOT, 'out', '探针_12-01', '奥尔德兰_屏宽样式探针_12-01.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(c, open(out, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('写了', out, os.path.getsize(out), '字节')


if __name__ == '__main__':
    {'push': push, 'card': card}[sys.argv[1]]()
