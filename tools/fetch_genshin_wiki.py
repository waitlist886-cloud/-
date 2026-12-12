#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从哔哩哔哩原神 WIKI 取游戏内书籍和任务对白的文本，加进本机语料库
（12-12，用户说“追加一下语料，上wiki看一下书籍”“主线应该也可以”）。

用法（仓库根上）：
    python -I -X utf8 tools/fetch_genshin_wiki.py raw              取「分类:书籍」各页的原文，存 语料/books_raw.json
    python -I -X utf8 tools/fetch_genshin_wiki.py build            理成 语料/books.json 和 语料/原神书籍文本.md（不走网络）
    python -I -X utf8 tools/fetch_genshin_wiki.py qraw [分类名]     取任务页的原文，默认「魔神任务」，存 语料/quests_raw_<分类名>.json
    python -I -X utf8 tools/fetch_genshin_wiki.py qbuild [分类名]   理成 语料/原神<分类名>对白.md（不走网络）

wiki 上一个任务一页，对白完整、照次序、带选项和分支，比拆包数据那一份（skills/genshin-dialogue-voice 的
fetch_corpus.py，早期主线是断续的）好读。分类名还可以写 传说任务、世界任务 这类 wiki 上有的分类。
只用标准库。请求之间停几秒；B 站对频繁请求回 567 或 429，要等几分钟才解封，脚本会自己等了重试。
语料版权归米哈游，只在本地研读写法，语料/ 不进库，不要整段搬进作品，也不要外传。
做法照 skills/genshin-item-lore.skill 里的 fetch_corpus.py（同一个 wiki 接口）。"""
import html, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://wiki.biligame.com/ys/api.php"
UA = {"User-Agent": "Mozilla/5.0 (genshin books corpus; low-rate)"}
OUT = "语料"


def get(params):
    url = API + "?" + urllib.parse.urlencode(dict(params, format="json"))
    for attempt in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            wait = 90 * (attempt + 1) if e.code in (429, 567) else 5 * (attempt + 1)
            print("HTTP %s，%d 秒后重试（第 %d 次）" % (e.code, wait, attempt + 1), file=sys.stderr, flush=True)
            time.sleep(wait)
        except Exception as e:
            print("%s，重试（第 %d 次）" % (e, attempt + 1), file=sys.stderr, flush=True)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("请求失败，可能被限流，过一阵再跑：" + url[:120])


def list_titles(cat):
    titles, cont = [], {}
    while True:
        d = get(dict({"action": "query", "list": "categorymembers", "cmtitle": cat, "cmlimit": "500"}, **cont))
        titles += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d:
            return titles
        cont = d["continue"]
        time.sleep(4)


def fetch_pages(cat, path, step, pause):
    have = json.load(io.open(path, encoding="utf8")) if os.path.exists(path) else {}
    titles = list_titles("分类:" + cat)
    print("分类:%s %d 页，已有 %d" % (cat, len(titles), len(have)), file=sys.stderr, flush=True)
    todo = [t for t in titles if t not in have and not t.startswith(("分类:", "模板:", "文件:"))]
    for i in range(0, len(todo), step):
        time.sleep(pause)
        d = get({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                 "titles": "|".join(todo[i:i + step])})
        for pg in d["query"]["pages"].values():
            if "revisions" in pg:
                have[pg["title"]] = pg["revisions"][0]["slots"]["main"]["*"]
        json.dump(have, io.open(path, "w", encoding="utf8"), ensure_ascii=False)
        print("已取 %d/%d" % (min(i + step, len(todo)), len(todo)), file=sys.stderr, flush=True)
    print("原文 %d 页，%d 字" % (len(have), sum(len(v) for v in have.values())))


def raw():
    fetch_pages("书籍", os.path.join(OUT, "books_raw.json"), 25, 5)


def qraw(cat):
    fetch_pages(cat, os.path.join(OUT, "quests_raw_%s.json" % cat), 20, 6)


def clean(s):
    """把 wiki 标记还原成游戏里显示的纯文本。"""
    if not s:
        return ""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for _ in range(6):
        s2 = re.sub(r"\{\{颜色\|[^|{}]*\|([^{}]*)\}\}", r"\1", s)
        s2 = re.sub(r"\{\{黑幕\|([^|{}]*)(?:\|[^{}]*)?\}\}", r"\1", s2)
        s2 = re.sub(r"\{\{注音\|([^|{}]*)\|[^{}]*\}\}", r"\1", s2)
        s2 = re.sub(r"\{\{(?:图标|效果)\|([^|{}]*)(?:\|[^{}]*)?\}\}", r"\1", s2)
        if s2 == s:
            break
        s = s2
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:文件|File|分类|Category):[^\]]*\]\]", "", s)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"'''?", "", s)
    s = re.sub(r"<ruby>(.*?)<rp>.*?</ruby>", r"\1", s, flags=re.S)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<br\s*/?>[ \t]*\n?", "\n", s, flags=re.I)
    s = re.sub(r"</?(ul|li|span|div|font|big|center|s|small|b|i|p|poem|u|del|nowiki)[^>]*>", "", s, flags=re.I)
    s = html.unescape(s)
    s = re.sub(r"[ \t　]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def split_all(text, start):
    """从 start 处的模板起，返回（名字，各段参数的原样，模板结束的位置）。嵌套模板和内链里的竖线不拆。"""
    i, depth, link, buf, parts = start + 2, 1, 0, [], []
    closed = False
    while i < len(text):
        two = text[i:i + 2]
        if two == "{{":
            depth += 1; buf.append(two); i += 2; continue
        if two == "}}":
            depth -= 1
            if depth == 0:
                parts.append("".join(buf)); i += 2; closed = True; break
            buf.append(two); i += 2; continue
        if two == "[[":
            link += 1; buf.append(two); i += 2; continue
        if two == "]]":
            link -= 1; buf.append(two); i += 2; continue
        if text[i] == "|" and depth == 1 and link == 0:
            parts.append("".join(buf)); buf = []; i += 1; continue
        buf.append(text[i]); i += 1
    if not closed:
        parts.append("".join(buf))
    return (parts[0].strip() if parts else ""), parts[1:], i


def split_params(text, start):
    """书籍模板用：只要带名的参数，照头一个等号拆。"""
    name, parts, _ = split_all(text, start)
    params = {}
    for p in parts:
        if "=" in p:
            k, v = p.split("=", 1)
            params[k.strip()] = v.strip()
    return name, params


def templates(text):
    """页面里顶层的模板，一个一个给出（名字，参数）。"""
    i, depth, out = 0, 0, []
    while i < len(text):
        two = text[i:i + 2]
        if two == "{{":
            if depth == 0:
                out.append(split_params(text, i))
            depth += 1; i += 2; continue
        if two == "}}":
            depth = max(0, depth - 1); i += 2; continue
        i += 1
    return out


def build():
    have = json.load(io.open(os.path.join(OUT, "books_raw.json"), encoding="utf8"))
    books = []
    for title in sorted(have):
        w = have[title]
        vols, meta = [], {}
        for name, pr in templates(w):
            if name != "书籍":
                continue
            for k in pr:
                m = re.match(r"卷(\d+)内容$", k)
                if m:
                    t = clean(pr[k])
                    if len(t) >= 20:
                        vols.append({"卷": clean(pr.get("卷%s名" % m.group(1), "")),
                                     "述": clean(pr.get("卷%s描述" % m.group(1), "")), "文": t})
                elif not re.match(r"卷\d+", k) and len(pr[k]) < 200:
                    meta.setdefault(k, clean(pr[k]))
        books.append({"书名": title, "信息": meta, "卷": vols, "模板": [n for n, _ in templates(w)][:6]})
    json.dump(books, io.open(os.path.join(OUT, "books.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    lines = ["# 原神书籍文本（本机语料，不进库）", ""]
    for b in books:
        lines += ["## " + b["书名"], ""]
        info = "；".join("%s：%s" % (k, v) for k, v in b["信息"].items() if v)
        if info:
            lines += ["（" + info + "）", ""]
        for v in b["卷"]:
            if v["卷"]:
                lines += ["### " + v["卷"], ""]
            if v.get("述"):
                lines += ["（简介：" + v["述"].replace("\n", " ") + "）", ""]
            lines += v["文"].split("\n") + [""]
    io.open(os.path.join(OUT, "原神书籍文本.md"), "w", encoding="utf8", newline="\n").write("\n".join(lines))
    empty = [b["书名"] for b in books if not b["卷"]]
    print("书 %d 本，卷 %d，正文 %d 字；没认出正文的 %d 本：%s" % (
        len(books), sum(len(b["卷"]) for b in books), sum(len(v["文"]) for b in books for v in b["卷"]),
        len(empty), "、".join(empty[:30])))


# ---------------- 任务对白 ----------------

NAMED = re.compile(r"\s*([^=\[\]{}<>\n|：:*]{1,12}?)\s*=")
DROPPED = {}


def named_of(parts):
    pos, named = [], {}
    for p in parts:
        m = NAMED.match(p)
        if m:
            named[m.group(1).strip()] = p[m.end():].strip()
        else:
            pos.append(p.strip())
    return pos, named


def render(text):
    """把任务剧情里的模板展开成一行一行的文字。"""
    out, i = [], 0
    while True:
        j = text.find("{{", i)
        if j < 0:
            out.append(text[i:]); break
        out.append(text[i:j])
        name, parts, end = split_all(text, j)
        pos, named = named_of(parts)
        if name == "剧情选项":
            opts = [(k, v) for k, v in named.items() if re.match(r"选项\d+$", k)]
            rep = ["", "〔选项〕" + "／".join(render(v).strip() for _, v in opts)]
            for k, v in opts:
                br = named.get("剧情" + k[2:])
                if br:
                    for x in re.split(r"<br\s*/?>|\n", render(br)):
                        x = x.strip().lstrip("*:").strip()
                        if x:
                            rep.append("　（选%s）%s" % (k[2:], x))
            out.append("\n".join(rep) + "\n")
        elif name in ("折叠", "折叠框"):
            t = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", named.get("标题", ""))
            if "内容" in named:
                out.append("\n〔%s〕\n" % (render(t).strip() or "折叠") + render(named["内容"]) + "\n〔完〕\n")
            elif t:
                out.append("\n〔%s〕\n" % render(t).strip())
            else:
                out.append("\n")
        elif name == "#tag:tabber":
            # 分支：标签=内容，各支之间是 {{!}}-{{!}}
            for seg in re.split(r"\{\{!\}\}-\{\{!\}\}", "|".join(parts)):
                m = re.match(r"\s*([^=\n\[\]{}]{1,30}?)\s*=", seg)
                if m:
                    out.append("\n〔分支：%s〕\n" % m.group(1).strip() + render(seg[m.end():]) + "\n")
                else:
                    out.append("\n" + render(seg) + "\n")
        elif name == "人物对话":
            if len(pos) >= 3:
                out.append("\n*%s：%s\n" % (render(pos[1]).strip(), render(pos[2]).strip()))
        elif name == "颜色":
            out.append(render(pos[-1]) if pos else "")
        elif name in ("黑幕", "注音", "下注音", "图标", "效果"):
            out.append(render(pos[0]) if pos else "")
        elif name in ("任务描述", "PAGENAME", "提示消息", "提示", "折叠面板", "!") or name.startswith("#info"):
            out.append("")
        else:
            DROPPED[name] = DROPPED.get(name, 0) + 1
            out.append("")
        i = end
    return "".join(out)


CHAP = ["序章", "第一章", "第二章", "第三章", "第四章", "第五章", "第六章", "第七章", "间章", "空月之歌"]


def qbuild(cat):
    have = json.load(io.open(os.path.join(OUT, "quests_raw_%s.json" % cat), encoding="utf8"))
    items = []
    for title, w in have.items():
        w = re.sub(r"<!--.*?-->", "", w, flags=re.S)
        j = w.find("{{任务")
        if j < 0:
            continue
        name, parts, end = split_all(w, j)
        meta = {}
        for p in parts:
            if "=" in p:
                k, v = p.split("=", 1)
                meta[k.strip()] = v.strip()
        body = w[end:]
        k = body.find("任务剧情")
        if k >= 0:
            body = body[body.find("\n", k) + 1:]
        txt = render(body)
        txt = re.sub(r"\[\[(?:文件|File|分类|Category):[^\]]*\]\]", "", txt)
        txt = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", txt)
        txt = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", txt)
        txt = re.sub(r"'''?", "", txt)
        txt = re.sub(r"<ref[^>]*>.*?</ref>", "", txt, flags=re.S)
        txt = re.sub(r"<br\s*/?>", "\n", txt, flags=re.I)
        txt = re.sub(r"</?(ul|li|span|div|font|big|center|s|small|b|i|p|poem|u|del|nowiki)[^>]*>", "", txt, flags=re.I)
        txt = html.unescape(txt)
        lines = []
        for l in txt.split("\n"):
            l = l.strip()
            if not l:
                continue
            m = re.match(r"(=+)\s*(.*?)\s*=+$", l)
            if m:
                lines += ["", "### " + m.group(2), ""]
            elif l.startswith(("〔", "　（选")):
                lines.append(l)
            elif l.startswith("*"):
                lines.append(l.lstrip("*:").strip())
            elif l.startswith(":"):
                lines.append("〔注〕" + l.lstrip(":*").strip())
            else:
                lines.append(l)
        ser = [x.strip() for x in re.split(r"[,，、]", clean(meta.get("系列任务", ""))) if x.strip()]
        chap = ser[0] if ser else ""
        act = ser[1] if len(ser) > 1 else ""
        ver = clean(meta.get("所属版本", ""))
        vkey = tuple(int(x) for x in re.findall(r"\d+", ver)[:2]) or (99,)
        num = re.sub(r"\D", "", meta.get("任务编号", "")) or "99"
        ck = CHAP.index(chap) if chap in CHAP else len(CHAP)
        items.append(((ck, vkey, act, int(num), title), title, chap, act, num, ver,
                      clean(meta.get("任务地区", "")), clean(meta.get("出场人物", "")), lines))
    items.sort(key=lambda x: x[0])
    out = ["# 原神%s对白（取自哔哩哔哩原神 WIKI，本机语料，不进库）" % cat, "",
           "〔注〕开头的是 wiki 编者写的场面说明，不是游戏里的字；〔选项〕是旅行者的选项，用／隔开。", ""]
    for _, title, chap, act, num, ver, region, cast, lines in items:
        out += ["## %s%s｜%s %s（%s，%s）" % (chap, ("·" + act) if act else "", num, title, region, ver), ""]
        if cast:
            out += ["出场：" + cast, ""]
        out += lines + [""]
    io.open(os.path.join(OUT, "原神%s对白.md" % cat), "w", encoding="utf8", newline="\n").write("\n".join(out))
    n = sum(len(l) for it in items for l in it[-1])
    print("%s %d 个任务，%d 行，%d 字；丢掉没认的模板：%s" % (
        cat, len(items), len(out), n,
        "、".join("%s×%d" % kv for kv in sorted(DROPPED.items(), key=lambda kv: -kv[1])[:20])))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("raw", "build", "qraw", "qbuild"):
        sys.exit(__doc__)
    os.makedirs(OUT, exist_ok=True)
    cat = sys.argv[2] if len(sys.argv) > 2 else "魔神任务"
    {"raw": raw, "build": build, "qraw": lambda: qraw(cat), "qbuild": lambda: qbuild(cat)}[cmd]()
