#!/usr/bin/env python3
# 规则之书界面上的字（12-03）：一张表管，页面和数据都从这里取，改字不碰代码。
#   界面字.json            现行的字 {键: 字}。章的副题和介绍（chap.<章>.sub／.d）由 build_book.py 读进 index.json，别的写进 rulebook.js 的 TX 表。
#   原稿.json              头一版（Claude 写的，用户说有鱼味）连同每条用在哪、长短，是给 Gemini 的材料。
#   成稿_gemini.json       Gemini 重写的 {键: [字, 备选]}。
#   python -I -X utf8 apply_ui.py check [成稿]        核成稿：键齐不齐、花括号留没留、禁用标点和禁词、定了的名字、长短
#   python -I -X utf8 apply_ui.py take [成稿] [--alt 键,键…]   核过以后收进 界面字.json（--alt 的那几条取备选）
#   python -I -X utf8 apply_ui.py show                 现行的字和原稿并排印出来
#   python -I -X utf8 apply_ui.py apply                把 界面字.json 写进 rulebook.js（/*T<*/ 到 /*>T*/ 那一段），再重跑 build_book.py、sync.py copy
import io
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
JS = os.path.join(ROOT, '底稿', '门面', '共用', 'rulebook.js')
CUR = os.path.join(HERE, '界面字.json')
SRC = os.path.join(HERE, '原稿.json')
GEM = os.path.join(HERE, '成稿_gemini.json')
NL = chr(10)
FIXED = ['规则之书', '入门', '规矩', '深处', '世界', '纪元', '器物', '真相', '名词表', '剧透', '扩展', '速览']
BAN = ['——', '—', '；', '！', '!', '一丝', '一抹', '不禁', '仿佛', '宛如', '似乎', '值得注意', '总而言之', '小伙伴', 'AI', '模型', '提示词',
       '江湖', '宗门', '修为', '道友', '秘籍', '厄洛伽']
DOTS_OK = ('top.search', 'wait', 'e.loading')


def load(p):
    return json.load(open(p, encoding='utf-8'))


def limit(s):
    """“长短”那一栏里的上限字数（“十个字以内”“四到七个字”“两个字”）；读不出来就不核。"""
    cn = {'一': 1, '两': 2, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}

    def num(t):
        if not t:
            return None
        if t.isdigit():
            return int(t)
        v = 0
        if '十' in t:
            a, b = t.split('十')
            v = (cn.get(a, 1) if a else 1) * 10 + (cn.get(b, 0) if b else 0)
        else:
            v = cn.get(t)
        return v
    m = re.search(r'([一二两三四五六七八九十\d]+)个字以内', s)
    if m:
        return num(m.group(1))
    m = re.search(r'到([一二两三四五六七八九十\d]+)个字', s)
    if m:
        return num(m.group(1))
    m = re.fullmatch(r'([一二两三四五六七八九十\d]+)个字', s.strip())
    if m:
        return num(m.group(1))
    return None


def check(gem):
    src, probs = load(SRC), []
    for k in src:
        if k not in gem:
            probs.append((k, '漏了'))
    for k in gem:
        if k not in src:
            probs.append((k, '多出来的键'))
    for k, v in gem.items():
        if k not in src:
            continue
        if not (isinstance(v, list) and len(v) == 2 and isinstance(v[0], str)):
            probs.append((k, '格式不是 [字, 备选]'))
            continue
        old, where, lim = src[k]
        for which, t in (('', v[0]), ('备选', v[1] or '')):
            if not t:
                if not which:
                    probs.append((k, '空的'))
                continue
            for ph in re.findall(r'\{\w+\}', old):
                if ph not in t:
                    probs.append((k, which + '丢了 ' + ph))
            for ph in re.findall(r'\{\w+\}', t):
                if ph not in old:
                    probs.append((k, which + '多了 ' + ph))
            for b in BAN:
                if b in t:
                    probs.append((k, which + '禁字 ' + b))
            if ('……' in t or '...' in t or '…' in t) and k not in DOTS_OK:
                probs.append((k, which + '省略号'))
            n = limit(lim)
            body = re.sub(r'\{\w+\}', '', t)
            if n and len(body) > n + (2 if n >= 20 else 0):
                probs.append((k, which + '长了：%d 字，要 %s' % (len(body), lim)))
            for f in FIXED:
                if f in old and f not in t and k.split('.')[0] in ('e', 's', 'gate', 'chap') and f in ('剧透', '真相', '扩展'):
                    probs.append((k, which + '原稿里的“%s”没了' % f))
    return probs


def cmd_check(a):
    gem = load(a[0] if a else GEM)
    probs = check(gem)
    for k, p in probs:
        print('  ', k, '｜', p)
    print('条', len(gem), '问题', len(probs))
    return probs


def cmd_take(a):
    alt = []
    if '--alt' in a:
        i = a.index('--alt')
        alt = a[i + 1].split(',')
        a = a[:i] + a[i + 2:]
    gem = load(a[0] if a else GEM)
    src = load(SRC)
    cur = {k: v[0] for k, v in src.items()}
    if os.path.exists(CUR):
        cur.update(load(CUR))
    for k, v in gem.items():
        if k in src:
            cur[k] = v[1] if (k in alt and v[1]) else v[0]
    json.dump({k: cur[k] for k in src}, open(CUR, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('收进', CUR, len(cur), '条，取备选的', [k for k in alt if k in gem and gem[k][1]])


def cmd_show(a):
    src = load(SRC)
    cur = load(CUR) if os.path.exists(CUR) else {}
    gem = load(GEM) if os.path.exists(GEM) else {}
    for k, v in src.items():
        print('■', k, '（' + v[1][:30] + '）')
        print('   原：', v[0])
        if k in gem:
            print('   新：', gem[k][0])
            if gem[k][1]:
                print('   备：', gem[k][1])
        if k in cur and cur[k] != v[0] and (k not in gem or cur[k] != gem[k][0]):
            print('   现：', cur[k])


def cmd_apply(a):
    src = load(SRC)
    cur = {k: v[0] for k, v in src.items()}
    if os.path.exists(CUR):
        cur.update(load(CUR))
    tx = {k: v for k, v in cur.items() if not re.fullmatch(r'chap\.\w+\.(sub|d)', k)}
    s = io.open(JS, encoding='utf-8').read()
    m = re.search(r'/\*T<\*/.*?/\*>T\*/', s, re.S)
    if not m:
        raise SystemExit('rulebook.js 里没有 /*T<*/ … /*>T*/ 那一段')
    blk = '/*T<*/var TX = ' + json.dumps(tx, ensure_ascii=False, indent=1).replace(NL, NL + '  ') + ';/*>T*/'
    io.open(JS, 'w', encoding='utf-8', newline='').write(s[:m.start()] + blk + s[m.end():])
    print('rulebook.js 的字表', len(tx), '条')
    if '--only-js' in a:
        return
    subprocess.check_call([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, '..', 'build_book.py')])
    subprocess.check_call([sys.executable, '-X', 'utf8', os.path.join(ROOT, '底稿', '门面', '共用', 'sync.py')])


if __name__ == '__main__':
    a = sys.argv[1:]
    c = a[0] if a else 'show'
    {'check': cmd_check, 'take': cmd_take, 'show': cmd_show, 'apply': cmd_apply}[c](a[1:])
