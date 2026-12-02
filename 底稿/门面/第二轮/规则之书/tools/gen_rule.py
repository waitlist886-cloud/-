#!/usr/bin/env python3
# 规则之书的图（12-03）：入口那一本书、扉页主画、八张章题图、四十枚组徽（五张拼图，一张八枚）、两枚封印。
# 画风照牌桌那几张牌（金线、藏蓝、巴洛克卷草、四芒星、一处暖光），拿纷争纪那张牌和此刻那张牌当参考图。不画人。
# 走本机 Codex，用 ComfyUI 自带的 python 跑（要 scipy）：
#   <ComfyUI 的 python> -X utf8 gen_rule.py list            列出全部名字
#   <ComfyUI 的 python> -X utf8 gen_rule.py gen [名…]       出图（已有的不重出），先用 ~/.codex_b，撞了额度换 ~/.codex
#   <ComfyUI 的 python> -X utf8 gen_rule.py cut [名…]       裁、抠、切，转 webp 写进 底稿/门面/共用/assets/rule/
#   <ComfyUI 的 python> -X utf8 gen_rule.py sheet           拼总览图 ../截图/图总览.jpg
# 原图在 底稿/状态栏/comfy/out/规则之书/（不进库）。要整张重画：把那一张的 png 挪进 旧/ 再 gen。
# 组徽的次序就是 MEDS 的次序（一张八枚，四列两行）；页面照 assets/rule/meds.json 里的格号取图，改了 MEDS 要重切。
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '状态栏', 'comfy'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '图标', 'tools'))
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
OUT = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '规则之书')
DST = os.path.join(ROOT, '底稿', '门面', '共用', 'assets', 'rule')
SHOT = os.path.normpath(os.path.join(HERE, '..', '截图'))
SHELL = os.path.join(ROOT, '底稿', '门面', '小样_外壳', 'assets')
REFSRC = {'strife': os.path.join(SHELL, 'era_1.webp'), 'now': os.path.join(SHELL, 'now_card.webp')}
HOMES = ['C:/Users/waitl/.codex_b', 'C:/Users/waitl/.codex']

STYLE = ('Art style exactly like the attached reference pictures: an ornate tarot-card illustration for the title screen of a Japanese fantasy RPG. '
         'Flat layered painting with smooth soft gradients, a deep indigo and midnight-navy ground, fine pale-gold and ivory line work, baroque filigree scrollwork, '
         'tiny four-pointed stars, a soft inner glow, and one warm amber accent (a small flame or lantern light). Emblematic, calm and solemn, very clean. ')
NOPEOPLE = 'No people, no faces, no hands, no figures, no statues of people. '
NOTEXT = 'No text, no letters, no numbers, no runes that look like writing, no signature, no watermark. '
MAG = ('The background is one flat, solid, pure magenta colour (#FF00FF) filling the whole picture edge to edge: no gradient, no texture, no vignette, no cast shadow. '
       'The objects contain no magenta, pink or purple-red. ')
BAND = ('Wide landscape picture, aspect ratio 3:2. A panoramic frieze for a chapter heading. IMPORTANT composition: everything important sits inside the middle horizontal band '
        '(the central 45% of the picture height); the top quarter and the bottom quarter are plain deep indigo with only a few faint stars, because they will be cropped away. '
        'The main emblem group sits in the right half of the band. The left 40% of the band stays calm and dark, with only faint stars and thin filigree lines fading out, '
        'so that a title can be laid over it later. No frame border around the whole picture. ')

BANNERS = {
    'intro': 'Subject: an arched doorway of pale stone standing alone on a night road with its door open, warm lantern light spilling out of it, a brass lantern hanging from the arch, '
             'a winding path leading up to it, six small ivory dice lying at the threshold, a rolled map and a feathered quill beside them.',
    'rule': 'Subject: adventuring gear arranged like heraldry: at the centre a twenty-sided die inside a hexagonal six-pointed diagram of thin gold lines (a six-stat chart), '
            'flanked by a sword and a round shield, a potion flask, a coin purse, a small campfire and a compass.',
    'deep': 'Subject: a long stair climbing to an empty throne of pale stone under a crown of seven stars; behind the throne the huge coiled silhouette of a dragon wreathed in thin red-gold lightning; '
            'at the foot of the stair the ringed mouth of a vast round pit glowing faintly.',
    'world': 'Subject: a planet seen from space with two large continents facing each other across a narrow sea, and one tiny glowing round pit on the land bridge between them; '
             'above the planet one pale frost-white moon and a broken ring of faintly rainbow-tinted moon shards; seven thin pillars of light rising from the horizon.',
    'era': 'Subject: five tall arched panels standing side by side like stained-glass windows, each holding one emblem: a flame between two antlers; a white tower with a broken crown and spears; '
           'a sword planted in a standing stone beside a plough; a round descending pit with a lantern on a rope; an open door with light behind it. One thin gold thread runs through all five like a timeline.',
    'truth': 'Subject: a huge closed stone door sealed by seven round wax seals and two crossed chains, a faint ember-red glow leaking from the crack beneath it; above the door one closed eye drawn in gold line. '
             'Darker and quieter than usual, with deep violet-black shadows; the amber accent is replaced by that ember-red glow.',
    'relic': 'Subject: a vault of relics displayed on low pedestals under a row of small arches: a longbow, a broken greatsword, a ring, a small bell, a spinning wheel, a brass lantern, '
             'a crowned helm and a chalice, each with a thin halo of gold line behind it.',
    'gloss': 'Subject: an index desk: a row of hanging brass key-tags and ribbon bookmarks, a card-catalogue drawer half open with blank cards, a quill standing in an inkwell, '
             'a round magnifying lens, and an open book with blank pages.',
}

# 组徽：一行一枚（键、认它的层和组、画什么）。次序就是格号，别挪；要添接在末尾。
MEDS = [
    ('intro_first', '入门｜先看这里', 'a brass lantern hanging in an open doorway'),
    ('intro_switch', '入门｜开关', 'a row of five small levers on a panel, each set at a different height'),
    ('rule_char', '规矩｜角色', 'a hexagon radar chart with six points and a four-pointed star in the centre'),
    ('rule_act', '规矩｜做事', 'a twenty-sided die with a short sword laid behind it'),
    ('rule_grow', '规矩｜成长', 'a stair of five steps rising to a bright star'),
    ('rule_bond', '规矩｜人', 'two ribbons tied together in a knot around a small heart-shaped locket'),
    ('rule_item', '规矩｜东西', 'a coin purse spilling three coins beside a round potion flask'),
    ('rule_guild', '规矩｜委托、公会和迷宫', 'a notice board with three pinned blank papers and a round guild seal'),

    ('rule_road', '规矩｜路上和城里', 'a signpost with three arms at a fork in a road, a cart wheel leaning on it'),
    ('rule_home', '规矩｜家和家业', 'a small house with a lit hearth window and a banner on its roof'),
    ('rule_faith', '规矩｜信仰', 'an altar with one lit candle under a thin halo ring'),
    ('rule_craft', '规矩｜手艺', 'a cooking pot on a fire with a smith hammer and a sickle crossed behind it'),
    ('deep_legend', '深处｜传奇', 'a laurel wreath with a blank ribbon across it and one star above'),
    ('deep_epic', '深处｜史诗战', 'the huge horned skull of a beast with a tiny sword planted in front of it'),
    ('deep_divine', '深处｜神域', 'an empty throne between pillars with a small flame floating above the seat'),
    ('deep_dragon', '深处｜真龙', 'a dragon coiled in a ring with a bolt of lightning through the middle'),

    ('deep_omen', '深处｜十兆', 'a round dial with ten notches around a dark pit, a tide wave rising from the bottom'),
    ('world_planet', '世界｜这颗星球', 'a globe with two continents and a broken ring of moon shards around it'),
    ('world_magic', '世界｜以太与魔法', 'a magic circle with a staff standing in its centre'),
    ('world_tech', '世界｜科技', 'a toothed gear around a glowing crystal core with a puff of steam'),
    ('world_gods', '世界｜神', 'seven slender pillars in a row under seven small stars'),
    ('world_race', '世界｜种族', 'five tokens in a ring: a leaf, a curved horn, a feather, a hammer and a fish scale'),
    ('world_path', '世界｜命路', 'a star map of many small stars joined by branching lines like forked roads'),
    ('world_school', '世界｜流派', 'a sword and a rolled scroll crossed over a round training target'),

    ('world_maze', '世界｜迷宫', 'a spiral stair descending into a round pit with a lantern on a rope'),
    ('world_realm', '世界｜国与势力', 'two crowns facing each other above three small banners'),
    ('era_old', '纪元｜更早的三纪', 'a bird carrying a twig over a small pyre'),
    ('era_moon', '纪元｜月银纪', 'a flame between two antlers'),
    ('era_strife', '纪元｜纷争纪', 'a white tower with a broken crown above it'),
    ('era_bronze', '纪元｜山铜纪', 'a sword planted in a standing stone with a plough beside it'),
    ('era_maze', '纪元｜迷宫纪前传', 'a round well mouth with a hand-stamp seal mark above it'),
    ('truth_root', '真相｜世界的底', 'a closed eye under seven small round seals'),

    ('relic_moon', '器物｜月银纪', 'a longbow with a glowing ember at its grip'),
    ('relic_strife', '器物｜纷争纪', 'a ring and a small bell hanging from one cord'),
    ('relic_bronze', '器物｜山铜纪', 'a stirrup and a small portable brazier'),
    ('relic_maze', '器物｜迷宫纪', 'a closed helm with a bone flute crossed behind it'),
    ('relic_legend', '器物｜凡世至强与传奇', 'a crown resting on a folded mantle with a sword laid across'),
    ('gloss', '名词表', 'a quill and a hanging key-tag'),
    ('search', '检索', 'a round magnifying lens over a four-pointed star'),
    ('ext', '扩展包', 'a small book with a puzzle-piece shaped bookmark'),
]
PER = 8
SHEETS = ['meds_%d' % (i + 1) for i in range((len(MEDS) + PER - 1) // PER)]


def med_prompt(i):
    items = MEDS[i * PER:(i + 1) * PER]
    lines = ' '.join('%d. %s.' % (n + 1, it[2]) for n, it in enumerate(items))
    return (STYLE + 'Wide landscape picture, aspect ratio 3:2. Exactly eight round medallions arranged in a neat grid of 4 columns and 2 rows, evenly spaced with wide clear gaps between them, '
            'none touching, none overlapping, all exactly the same size. Each medallion is a flat deep-indigo disc with a thin double pale-gold ring border with a few tiny filigree notches; '
            'inside it one simple, bold emblem drawn in pale-gold and ivory line work with small flat fills and at most one small warm amber accent; the emblem must read clearly at a very small size. '
            'The eight emblems, in reading order (top row left to right, then bottom row left to right): ' + lines + ' '
            + MAG + NOPEOPLE + NOTEXT)


JOBS = {}
for k, v in BANNERS.items():
    JOBS['ban_' + k] = STYLE + BAND + v + ' ' + NOPEOPLE + NOTEXT
JOBS['hero'] = (STYLE + 'Wide landscape picture, aspect ratio 16:9. View from above at a slight angle of a dark wooden gaming table at night. At the centre lies one large open book with blank cream pages, '
                'a gold-edged deep-indigo leather binding and a red ribbon bookmark. Around it: a brass lantern with warm light, six ivory dice, a fan of tarot cards lying face down with gold filigree backs, '
                'a rolled map of two continents, a feathered quill, a few coins and a small round stamp seal. The outer edges of the picture fade into deep indigo with faint stars. ' + NOPEOPLE + NOTEXT)
JOBS['tome'] = (STYLE + 'Square picture. One closed thick book standing upright, seen from the front at a slight three-quarter angle, filling about 80% of the picture height. '
                'Deep indigo leather binding, pale-gold filigree corner pieces and a clasp; on the front cover a hexagon ring of thin gold lines with a four-pointed star in its centre and six tiny dots at the corners of the hexagon; '
                'a red ribbon bookmark hangs from the bottom of the pages. The cover carries no title. ' + MAG + NOPEOPLE + NOTEXT)
JOBS['seals'] = (STYLE + 'Wide landscape picture, aspect ratio 3:2. Exactly two separate objects side by side with a wide clear gap between them, same height. '
                 'Left: a round wax seal of dark crimson pressed on a short folded ivory ribbon, the seal stamped with a simple closed-eye emblem. '
                 'Right: an ornate antique padlock of dark iron and pale gold, with seven tiny round seals around its body and two short ends of chain hanging from its shackle. '
                 + MAG + NOPEOPLE + NOTEXT)
for i, s in enumerate(SHEETS):
    JOBS[s] = med_prompt(i)


def refs():
    from PIL import Image
    os.makedirs(os.path.join(OUT, 'ref'), exist_ok=True)
    out = []
    for k, src in REFSRC.items():
        dst = os.path.join(OUT, 'ref', k + '.png')
        if not os.path.exists(dst):
            Image.open(src).convert('RGB').save(dst)
        out.append(dst)
    return out


def hit_limit(log):
    try:
        t = open(log, encoding='utf-8', errors='replace').read().lower()
    except OSError:
        return False
    return 'usage_limit' in t or 'usage limit' in t or ' 429' in t


def gen(names):
    import gpt_gen
    os.makedirs(OUT, exist_ok=True)
    rf = refs()
    home = [0]

    def job(k):
        stem = os.path.join(OUT, k)
        if os.path.exists(stem + '.png'):
            return 'had'
        while home[0] < len(HOMES):
            h = HOMES[home[0]]
            try:
                return gpt_gen.gen(stem, JOBS[k], refs=rf, home=h)
            except Exception as x:
                if hit_limit(stem + '.log'):
                    if home[0] < len(HOMES) and HOMES[home[0]] == h:
                        print('== %s 撞了额度，换号' % h, flush=True)
                        home[0] += 1
                    continue
                return '没成：%s' % str(x)[:300]
        return '两个号都撞了额度，没开'

    with ThreadPoolExecutor(3) as ex:
        for k, res in zip(names, ex.map(job, names)):
            print(k, res, flush=True)


# ---------- 裁、抠、切 ----------
def save(im, name, q=84):
    os.makedirs(DST, exist_ok=True)
    p = os.path.join(DST, name + '.webp')
    im.save(p, quality=q, method=6)
    print(name, im.size, os.path.getsize(p) // 1024, 'KB')


def fit_w(im, w):
    from PIL import Image
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    return im


def parts(im, minpx=6000):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    a = np.array(im)[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=4))
    sizes = ndimage.sum_labels(np.ones_like(lab), lab, index=range(1, n + 1))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sizes[i] < minpx:
            continue
        m = (lab[sl] == i + 1)
        c = np.array(im.crop((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
        c[..., 3] = np.where(m, c[..., 3], 0)
        out.append(((sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2, Image.fromarray(c, 'RGBA')))
    return out


def square(im, side):
    from PIL import Image
    s = max(im.size)
    bg = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    bg.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    return bg.resize((side, side), Image.LANCZOS)


def cut(names):
    from PIL import Image
    from key_relic import key
    have = lambda n: os.path.exists(os.path.join(OUT, n + '.png'))
    todo = names or [n for n in JOBS if have(n)]
    med_done = False
    for n in todo:
        src = os.path.join(OUT, n + '.png')
        if not have(n):
            print(n, '没有原图')
            continue
        if n.startswith('ban_'):
            im = Image.open(src).convert('RGB')
            h = round(im.width / 2.5)                    # 题图裁成 5:2 的一条，取正当中（3:1 会切到拱顶的卷草）
            top = (im.height - h) // 2
            save(fit_w(im.crop((0, top, im.width, top + h)), 1600), n, q=80)
        elif n == 'hero':
            save(fit_w(Image.open(src).convert('RGB'), 1600), n, q=80)
        elif n == 'tome':
            save(square(key(src), 512), n, q=86)
        elif n == 'seals':
            ps = sorted(parts(key(src)), key=lambda t: t[1])
            print(n, '切出', len(ps), '块')
            for nm, p in zip(('seal_spoil', 'seal_truth'), ps):
                save(square(p[2], 256), nm, q=86)
        elif n.startswith('meds_'):
            med_done = True
    if med_done or not names:
        meds()


def meds():
    """五张拼图切成一枚一枚，拼成一张 8 列的图 meds.webp（一格 128），格号写 meds.json。"""
    from PIL import Image
    from key_relic import key
    CELL = 128
    rows = (len(MEDS) + 7) // 8
    out = Image.new('RGBA', (8 * CELL, rows * CELL), (0, 0, 0, 0))
    idx = {}
    for si, s in enumerate(SHEETS):
        src = os.path.join(OUT, s + '.png')
        items = MEDS[si * PER:(si + 1) * PER]
        if not os.path.exists(src):
            print(s, '没有原图，这一行空着')
            continue
        ps = parts(key(src))
        if len(ps) != len(items):
            print('!!', s, '切出', len(ps), '块，要', len(items), '块：这一张要重画或者人看')
        ys = sorted(p[0] for p in ps)
        mid = (ys[0] + ys[-1]) / 2 if ps else 0
        ps.sort(key=lambda t: (t[0] > mid, t[1]))       # 上一行在前，行里从左到右
        for j, (it, p) in enumerate(zip(items, ps)):
            g = si * PER + j
            out.paste(square(p[2], CELL), ((g % 8) * CELL, (g // 8) * CELL))
            idx[it[0]] = g
    save(out, 'meds', q=88)
    json.dump({'cell': CELL, 'cols': 8, 'rows': rows, 'at': idx, 'of': {it[1]: it[0] for it in MEDS}},
              open(os.path.join(DST, 'meds.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('meds.json', len(idx), '枚')


def sheet():
    from PIL import Image
    os.makedirs(SHOT, exist_ok=True)
    ims = []
    for n in JOBS:
        p = os.path.join(OUT, n + '.png')
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            im.thumbnail((640, 430))
            ims.append((n, im))
    cols = 4
    W, H = 650, 440
    out = Image.new('RGB', (cols * W, ((len(ims) + cols - 1) // cols) * H), (16, 18, 34))
    for i, (n, im) in enumerate(ims):
        out.paste(im, ((i % cols) * W + (W - im.width) // 2, (i // cols) * H + (H - im.height) // 2))
    p = os.path.join(SHOT, '图总览.jpg')
    out.save(p, quality=86)
    print(p, out.size, len(ims), '张')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'list':
        for n in JOBS:
            print(n, '有' if os.path.exists(os.path.join(OUT, n + '.png')) else '')
    elif a[0] == 'gen':
        gen(a[1:] or list(JOBS))
    elif a[0] == 'cut':
        cut(a[1:])
    elif a[0] == 'sheet':
        sheet()
