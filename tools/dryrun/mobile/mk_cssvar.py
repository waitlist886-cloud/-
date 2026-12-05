#!/usr/bin/env python3
# 12-05 电脑端打字卡顿：照选择器里的字样拿掉大样式里的几组规则，各出一个样式目录（文件名不变，perf.mjs 的 dir 认）。
#   python -I -X utf8 tools/dryrun/mobile/mk_cssvar.py
import io
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'css')
BIG = [f for f in os.listdir(SRC) if f.startswith('aldran_') and '_m_' not in f and '_por_' not in f][0]
VARS = {
    'css_noinput': lambda s: 'textarea:not(#conversation textarea)' in s,                              # 输入栏那一组全拿掉
    'css_nodock': lambda s: ':placeholder-shown):not(:has(textarea' in s,                              # 只拿掉收矮（--fm-dock）那几条
    'css_nodivhas': lambda s: ':has(textarea:not(#conversation textarea)):not(:has(#conversation))' in s,   # 只拿掉“每个 div 都要查一回”的那几条
}


def split(css):
    out, i, st, dep, q, par = [], 0, 0, 0, None, 0
    while i < len(css):
        ch = css[i]
        if q:
            if ch == chr(92):
                i += 1
            elif ch == q:
                q = None
        elif ch in ('"', "'"):
            q = ch
        elif css.startswith('/*', i):
            e = css.find('*/', i + 2)
            i = len(css) if e < 0 else e + 1
        elif ch == '(':
            par += 1
        elif ch == ')':
            par -= 1
        elif ch == '{' and not par:
            dep += 1
        elif ch == '}' and not par:
            dep -= 1
            if not dep:
                out.append(css[st:i + 1])
                st = i + 1
        elif ch == ';' and not dep and not par:
            out.append(css[st:i + 1])
            st = i + 1
        i += 1
    out.append(css[st:])
    return out


css = io.open(os.path.join(SRC, BIG), encoding='utf-8').read()
rs = split(css)
for d, drop in VARS.items():
    dd = os.path.join(HERE, d)
    os.makedirs(dd, exist_ok=True)
    for f in os.listdir(SRC):
        shutil.copyfile(os.path.join(SRC, f), os.path.join(dd, f))
    keep = [r for r in rs if not drop(r.split('{')[0])]
    io.open(os.path.join(dd, BIG), 'w', encoding='utf-8').write(''.join(keep))
    print(d, '拿掉', len(rs) - len(keep), '条')
