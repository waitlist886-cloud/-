#!/usr/bin/env python3
# 12-05 电脑端打字卡顿：测速台加两个开关，出两份样式格变体。
#   build_page.mjs 认 INJ（另一份样式格）、OUT（另一个页面文件名）；perf.mjs 的配置认 page（页面文件名）、dir（样式目录）。
#   inject_nowait.css：去掉平台等待动画那几条（带 [class*="round"]、:has(textarea, input, button …) 的整条规则）；inject_none.css：空的。
#   python -I -X utf8 tools/dryrun/mobile/mk_injvar.py
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def patch(p, pairs):
    s = io.open(p, encoding='utf-8').read()
    for a, b in pairs:
        if b in s:
            continue
        assert a in s, (p, a[:60])
        s = s.replace(a, b, 1)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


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
        i += 1
    return out


patch(os.path.join(HERE, 'build_page.mjs'), [
    ("const ownCss = scope(fs.readFileSync(path.join(here, 'inject.css'), 'utf8'));",
     "const ownCss = scope(fs.readFileSync(process.env.INJ || path.join(here, 'inject.css'), 'utf8'));          // 12-05 INJ=另一份样式格、OUT=另一个页面文件名"),
    ("fs.writeFileSync(path.join(here, 'page.html'), page);", "fs.writeFileSync(path.join(here, process.env.OUT || 'page.html'), page);"),
])
patch(os.path.join(HERE, 'perf.mjs'), [
    ("...(c.gate ? { gate: '1' } : {})", "...(c.gate ? { gate: '1' } : {}), ...(c.dir ? { dir: c.dir } : {})"),
    ("url: `http://127.0.0.1:${port}/page.html?${q}`", "url: `http://127.0.0.1:${port}/${c.page || 'page.html'}?${q}`"),
])
css = io.open(os.path.join(HERE, 'inject.css'), encoding='utf-8').read()
rs = split(css)
keep = [r for r in rs if '[class*="round' not in r and ':has(textarea, input, button' not in r]
print('样式格规则', len(rs), '去掉等待动画的', len(rs) - len(keep))
io.open(os.path.join(HERE, 'inject_nowait.css'), 'w', encoding='utf-8').write(''.join(keep))
io.open(os.path.join(HERE, 'inject_none.css'), 'w', encoding='utf-8').write('')
