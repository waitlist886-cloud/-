"""12-08d：把「叙事者」一节和跟着改的句子写进主提示词源稿（底稿/状态栏/大框/主提示词/）。
  python -I -X utf8 底稿/主提示词/文风_12-08/apply_narrator.py [--write]
句子照 mk_trial.py 的 OPEN07_OLD、SYS、REAR（试改时对着卡换的那一套，进卡前添了钟点和分支取向两处），
叙事者一节照 gemini/成稿_定稿.md。每一处原句在源稿里要正好出现一回；新句已经在、旧句不在的跳过，可以重跑。
不加 --write 只报。
"""
import importlib.util
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
SRC = os.path.join(ROOT, '底稿', '状态栏', '大框', '主提示词')
SYS_FILES = ['01_角色声明.md', '05_输出驱动_骨架.md', '06_正文输出档位.md', '07_正文怎么写.md']


def load_mt():
    spec = importlib.util.spec_from_file_location('mk_trial', os.path.join(HERE, 'mk_trial.py'))
    mt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mt)
    return mt


def rd(p):
    return io.open(p, encoding='utf-8').read()


def apply(texts, pairs, where):
    done = skip = 0
    for old, new in pairs:
        if any(new in t for t in texts.values()):      # 新句已经在（有几处新句是在旧句后头接半句，先认新句）
            skip += 1
            continue
        hits = [f for f, t in texts.items() if old in t]
        if len(hits) == 1 and texts[hits[0]].count(old) == 1:
            texts[hits[0]] = texts[hits[0]].replace(old, new)
            done += 1
        else:
            sys.exit('%s 对不上（%s）：%s' % (where, '、'.join(hits) or '哪一份都没有', old[:40]))
    return done, skip


def main():
    write = '--write' in sys.argv
    mt = load_mt()
    sec = rd(os.path.join(HERE, 'gemini', '成稿_定稿.md')).strip()
    assert sec.startswith('## 叙事者')
    texts = {f: rd(os.path.join(SRC, f)) for f in SYS_FILES}
    before = {f: len(t) for f, t in texts.items()}
    d1, s1 = apply(texts, [(mt.OPEN07_OLD, '# 正文怎么写\n' + sec + '\n')] + mt.SYS, '主提示词')
    rear = {'后置词.md': rd(os.path.join(SRC, '后置词.md'))}
    rb = len(rear['后置词.md'])
    d2, s2 = apply(rear, mt.REAR, '后置词')
    print('主提示词换了 %d 处、跳过 %d 处；后置词换了 %d 处、跳过 %d 处' % (d1, s1, d2, s2))
    for f in SYS_FILES:
        print('  %s %d → %d 字' % (f, before[f], len(texts[f])))
    print('  后置词.md %d → %d 字' % (rb, len(rear['后置词.md'])))
    if write:
        for f, t in list(texts.items()) + list(rear.items()):
            io.open(os.path.join(SRC, f), 'w', encoding='utf-8', newline='\n').write(t)
        print('写好了')


if __name__ == '__main__':
    main()
