#!/usr/bin/env python3
# 器物故事洗稿的改前改后对照（12-03）：挑几件，拿洗稿以前那一个提交的底卡洗稿跟现在的比。
#   python -I -X utf8 底稿/器物补全/mk_compare.py [提交]      默认 HEAD（成稿换进源稿、还没提交的时候跑）
import glob
import io
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NL = chr(10)
BASE = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'
PICK = [(945, '群星余一（Epic，单件）'), (955, '夜路的尽头（Legend，单件）'), (988, '让夜铃（Epic，单件）')]


def blocks(s):
    out = {}
    for m in re.finditer(r'(?m)^## #(\d+) [^\n]*$', s):
        j = s.find(NL + '## #', m.end())
        out[int(m.group(1))] = s[m.start(): j if j > 0 else len(s)]
    return out


def body(b):
    t = re.search(r'````\n([\s\S]*?)\n````', b).group(1)
    i = t.find(NL + '## ')
    j = t.find(NL + '## 使用规则')
    return t[i:j].strip()


new, old = {}, {}
for p in glob.glob(os.path.join(ROOT, '底卡洗稿', '*.md')):
    new.update(blocks(io.open(p, encoding='utf-8').read().replace(chr(13), '')))
    rel = '底卡洗稿/' + os.path.basename(p)
    try:
        h = subprocess.check_output(['git', 'show', BASE + ':' + rel], cwd=ROOT).decode('utf-8').replace(chr(13), '')
    except Exception:
        continue
    old.update(blocks(h))
out = ['# 器物故事洗稿：改前改后对照（三件）', '',
       '字是 Gemini 照原神武器和圣遗物故事的写法重写的，事情、人、年份、要紧的原话没动。每件末尾是新添的“完整档”“特性”两行。',
       '全部 88 件都是这个路子，不对味可以整批退回。', '']
for num, lab in PICK:
    out += ['## ' + lab, '', '### 改前', '', body(old[num]), '', '### 改后', '', body(new[num]), '', '---', '']
p = os.path.join(ROOT, '底稿', '器物补全', '对照_洗稿改前改后.md')
io.open(p, 'w', encoding='utf-8', newline=NL).write(NL.join(out))
print(p, len(NL.join(out)))
