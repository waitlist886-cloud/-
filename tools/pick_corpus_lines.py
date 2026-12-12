#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""照一张行号表，把本机语料库里的几段摘成一份本机文件，给用户过目、挑了贴回对话（12-12）。

用法（仓库根上）：
    python -I -X utf8 tools/pick_corpus_lines.py [行号表.tsv] [--count]

行号表默认是 底稿/主提示词/译本锚定_12-12/指路_行号.tsv，一行一段，制表符隔开：
    编号  调子  档  来源  行号  名字  讲什么
  来源写 武器、圣遗物、书籍、主线、委托，对到 语料/ 下那五份带行号的文本。
  行号写 3058-3062，几截用逗号隔开（2376-2379,2381-2385），一行写 9340。
不带 --count：写出 语料/指路单_摘出_先补.md 和 语料/指路单_摘出_全部.md（语料/ 不进库），照调子排，每段带编号和来处。
带 --count：只印每段的字数和头尾几个字，核行号用，不写文件。

摘出来的是游戏原文，版权归米哈游，只留在本机。要放进卡里的提示词当示范，由用户自己挑了贴进对话。"""
import io, os, sys

SRC = {"武器": "语料/原神武器文本.md", "圣遗物": "语料/原神圣遗物文本.md",
       "书籍": "语料/原神书籍文本.md", "主线": "语料/原神魔神任务对白.md",
       "委托": "语料/原神委托任务对白.md"}
TONES = ["史诗", "冒险", "日常", "热血", "权谋", "温情", "悬疑", "阴郁", "民谣", "歌剧", "荒诞"]


def spans(spec):
    for r in spec.split(","):
        r = r.strip()
        if "-" in r:
            a, b = r.split("-")
            yield int(a), int(b)
        elif r:
            yield int(r), int(r)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    count = "--count" in sys.argv
    tsv = args[0] if args else "底稿/主提示词/译本锚定_12-12/指路_行号.tsv"
    files, rows = {}, []
    for ln in io.open(tsv, encoding="utf8").read().split("\n"):
        if not ln.strip() or ln.startswith("#"):
            continue
        c = ln.split("\t")
        if len(c) < 6 or c[0] == "编号":
            continue
        rows.append((c + [""])[:7])
    bad = 0
    out = {t: [] for t in TONES}
    for code, tone, tier, src, spec, name, what in rows:
        if src not in SRC or tone not in out:
            print("认不得的来源或调子：", code, src, tone); bad += 1; continue
        if src not in files:
            files[src] = io.open(SRC[src], encoding="utf8").read().split("\n")
        L = files[src]
        seg = []
        for a, b in spans(spec):
            if a < 1 or b > len(L) or a > b:
                print("行号出界：", code, spec); bad += 1; continue
            seg += [x for x in L[a - 1:b] if x.strip() and not x.startswith(("（简介：", "#"))]
        n = sum(len(x) for x in seg)
        if not seg:
            print("空的：", code, spec); bad += 1; continue
        if count:
            print("%s\t%s\t%s\t%s %s\t%d字\t%s…%s" % (code, tone, tier, src, spec, n, seg[0][:6], seg[-1][-5:]))
        out[tone].append((code, tier, src, spec, name, what, n, seg))
    if count:
        print("一共 %d 段，有问题的 %d" % (len(rows), bad))
        return
    for tag, keep in (("先补", lambda t: t == "先补"), ("全部", lambda t: True)):
        lines = ["# 指路单上的段落·%s（本机摘出，不进库）" % tag, "",
                 "照 %s 摘的。过一眼，把想放的那几段连编号一起贴进对话就行，不要的删掉或者不用管。" % tsv, ""]
        k = m = 0
        for t in TONES:
            rows_t = [x for x in out[t] if keep(x[1])]
            if not rows_t:
                continue
            lines += ["## " + t, ""]
            for code, tier, src, spec, name, what, n, seg in rows_t:
                lines += ["### %s｜%s（%s，%s文本第 %s 行，%d 字）" % (code, name, tier, src, spec, n), ""] + seg + [""]
                k += 1; m += n
        p = "语料/指路单_摘出_%s.md" % tag
        io.open(p, "w", encoding="utf8", newline="\n").write("\n".join(lines))
        print("写了 %s：%d 段，%d 字" % (p, k, m))
    print("有问题的 %d" % bad)


if __name__ == "__main__":
    main()
