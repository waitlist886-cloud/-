# 12-03 早期器物改名（底稿/器物补全/改名/）：条目的正文和标题换成新名了，触发是底本带来的、还只认旧名。
# 这里照 别名.json（新名 → 旧名）给每一条带旧名的触发添上新名，旧名照留（老存档的背包和记忆里还是旧名字）：
#   寻常的词：旁边添一个换成新名的词；
#   正则：旧名那一处换成 (?:旧名|新名)。
# make_four_era_card.py 在 tide_tol 后头套。全卷都过一遍（器物的条目、提到它的人物条、目录条）。
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ALIAS = os.path.normpath(os.path.join(HERE, '..', '..', '器物补全', '改名', '别名.json'))


def alias():
    return json.load(open(ALIAS, encoding='utf-8')) if os.path.exists(ALIAS) else {}


def _fix(words, pairs):
    out, n = [], 0
    for w in words:
        extra = []
        for old, new in pairs:
            # 两头都补：底本带来的触发只有旧名，四纪源稿里提到它的条目（人物条、名器条）通换以后只有新名
            if (old in w) == (new in w):
                continue
            a, b = (old, new) if old in w else (new, old)
            n += 1
            if w.startswith('/'):
                w = w.replace(a, '(?:%s|%s)' % (a, b))
            else:
                extra.append(w.replace(a, b))
        out.append(w)
        out += [x for x in extra if x not in words and x not in out]
    return out, n


def apply(lorebook):
    """返回（改了几条，添了几处，哪些新名一条触发也没挂上）"""
    al = alias()
    pairs = sorted(((o, n) for n, o in al.items()), key=lambda kv: -len(kv[0]))
    ne = nw = 0
    seen = set()
    for e in lorebook:
        k = 0
        for key in ('triggerWords', 'blackListWords'):
            ws = e.get(key) or []
            if not ws:
                continue
            new, c = _fix(ws, pairs)
            if c:
                e[key] = new
                k += c
        if k:
            ne += 1
            nw += k
        for w in e.get('triggerWords') or []:
            for n in al:
                if n in w:
                    seen.add(n)
    return ne, nw, [n for n in al if n not in seen]
