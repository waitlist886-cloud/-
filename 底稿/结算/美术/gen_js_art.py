#!/usr/bin/env python3
# 12-07 模组「结算」的美术：题头的七枚徽画（战斗胜利、委托完成、探索所得、修行有成、位阶突破、休整、失利），成长和所得用的小图标两张拼图二十四格。
# 用户 12-07：“我现在想要做一个更加美观的‘结算’，也是做成dlc外载上去就行……各个方面的成长结算收获这些可以更加直观且美观，需要什么美术资源也是直接用codex跑就行。”
# 模组的脚本是 底稿/结算/js_mod.py。
#   CODEX_HOME=C:/Users/waitl/.codex_b python -X utf8 底稿/结算/美术/gen_js_art.py gen [键…]     出图（已有的不重出），原图在 底稿/状态栏/comfy/out/结算/
#   <ComfyUI 的 python> 底稿/结算/美术/gen_js_art.py bake                                       裁、抠底、切格，写 web/ 下的 webp 和 总览.jpg
#   python 底稿/状态栏/comfy/gh_img_up.py st10_js 底稿/状态栏/comfy/out/结算/web                   推图床（清单 out/图床/gh_st10_js.json，js_mod.py 读它）
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
COMFY = os.path.join(ROOT, '底稿', '状态栏', 'comfy')
sys.path.insert(0, COMFY)
sys.path.insert(0, os.path.join(ROOT, '底稿', '图标', 'tools'))
sys.stdout.reconfigure(encoding='utf-8')
OUT = os.path.join(COMFY, 'out', '结算')
WEB = os.path.join(OUT, 'web')
os.makedirs(WEB, exist_ok=True)

KEY_ART = ('Painted like the emblem illustration on the results screen of a high-end Japanese anime fantasy RPG: luminous, celebratory and elegant, '
           'soft painterly cel shading with crisp clean shapes, rich jewel colours and fine golden light. '
           'Square picture, aspect ratio 1:1. One emblem-like arrangement of objects, centered, filling about the middle two thirds of the picture. '
           'The background is a deep midnight indigo night sky, almost flat, with a soft warm golden radial glow directly behind the objects and a few tiny star sparkles; '
           'it gets darker and plainer toward all four edges, with nothing else in it. ')
NO = ('No people, no hands, no faces, no animals, no text, no letters, no numbers, no writing that can be read, no logo, no frame, no border, no watermark, no signature, no moon, no crescent shapes.')

# 七枚徽画，键就是文件名；js_mod.py 的 BANNERS 照题那一格的字挑
J = {
    'win': 'A round golden laurel wreath; inside it a knightly longsword and a wooden mage staff with a blue crystal are crossed; a small bright five-pointed star sits above the crossing; '
           'rays of warm golden light fan out behind the wreath; two ribbons of royal blue silk with gold trim curl out from the bottom of the wreath.',
    'quest': 'A parchment commission sheet, half unrolled, covered with faint tiny scribbles far too small to read, closed at the bottom by a round dark-red wax seal stamped with a star; '
             'a brass guild stamp with a wooden handle stands beside it, a white feather quill lies across it, and a small leather pouch has spilled a few gold coins; warm golden rim light.',
    'explore': 'An open iron-bound wooden treasure chest pouring soft golden light upward; beside it a brass compass, a rolled map tied with string and a small lit brass lantern; '
               'a few glowing pale-blue crystals lie around the chest.',
    'train': 'An open thick grimoire lying flat with a plain practice sword laid across its pages; above them a bright four-pointed golden star is rising, '
             'leaving a spiral trail of light, and small motes of light float upward from the pages.',
    'break': 'A large faceted crystal shell cracking open down the middle; from inside it a pair of wings made of pure golden-white light unfolds upward; '
             'crystal shards float around, and a thin ring of light expands outward behind everything.',
    'rest': 'A small campfire of three logs with a black iron kettle hanging over it; a rolled bedroll, a leaning sheathed sword and a tin mug sit beside it; '
            'warm orange firelight against the cool blue night, and the rising sparks turn into small stars.',
    'lose': 'A cracked round wooden shield with an iron rim leaning on a notched sword that is stuck upright in the ground; a torn royal blue banner hangs from the sword hilt; '
            'thin rain and a few dim embers on the ground; muted greys and blues, but one small clear white star still shines above the sword.',
}

# 两张拼图，各十二格，次序就是格号，跟 js_mod.py 的 IX 对着（添格接在末尾另起一张）
ICONS_A = [
    ('经验', 'a bright golden four-pointed star gem with one tiny spark orbiting it'),
    ('升级', 'a golden arrow pointing straight up with a pair of small white feathered wings at its base'),
    ('STR', 'a short heavy steel war hammer with a red leather grip'),
    ('DEX', 'a green leather boot with a small white feathered wing at the ankle'),
    ('MANA', 'a teardrop-shaped clear crystal with a bright blue flame burning inside it'),
    ('MIND', 'a thin silver circlet set with one pale cyan gem cut in the shape of an open eye'),
    ('VGR', 'a sturdy round wooden shield with an iron rim and an amber-orange leaf emblem in the middle'),
    ('FTH', 'a small golden hand-bell with a white glowing ring of light floating above it'),
    ('技能', 'an open blue book with a brass gear resting on its pages'),
    ('技艺', 'a slender silver sword wrapped in a spiral ribbon of golden light'),
    ('习得', 'a rolled parchment scroll tied with a blue ribbon, its edge glowing softly'),
    ('心得', 'a white feather quill whose golden nib gives off one bright spark'),
]
ICONS_B = [
    ('印记', 'a round bronze signet seal stamp with a wooden handle, a star engraved on its face'),
    ('称号', 'a small golden laurel crown'),
    ('好感', 'a warm coral-red heart-shaped gem with a thin gold rim and a soft inner glow'),
    ('名声', 'a gold medal disc embossed with a star, hanging from a short royal blue ribbon'),
    ('钱', 'a small stack of gold coins with two silver coins leaning against it'),
    ('阅历', 'a folded travel map with a red dotted route drawn on it and a small brass compass lying on top'),
    ('失去', 'an empty cracked glass potion vial lying on its side with its cork beside it'),
    ('获得', 'a small open treasure chest of dark wood and brass, glowing gold inside'),
    ('突破', 'a blue crystal cracked down the middle with golden light bursting out of the crack'),
    ('委托', 'a small parchment notice with one corner curled and a dark-red wax seal at the bottom, covered with faint scribbles too small to read'),
    ('休整', 'a tiny campfire of three logs with an orange flame'),
    ('战斗', 'two crossed steel swords behind a small round blue shield with a gold rim'),
]


def icon_prompt(icons):
    import gpt_generic as GG
    lst = ' '.join('%d. %s.' % (i + 1, look) for i, (_, look) in enumerate(icons))
    return (GG.STYLE + 'The theme of this sheet: the small reward and growth icons of an adventurer\'s results screen; '
            'gold, royal blue, steel and warm jewel colours, bright and rewarding. ' + GG.GRID + 'The twelve objects, in order: ' + lst)


def gen(keys):
    import gpt_gen

    def one(k):
        try:
            if k == 'icons_a':
                return gpt_gen.gen(os.path.join(OUT, k), icon_prompt(ICONS_A))
            if k == 'icons_b':
                return gpt_gen.gen(os.path.join(OUT, k), icon_prompt(ICONS_B))
            return gpt_gen.gen(os.path.join(OUT, k), KEY_ART + J[k] + ' ' + NO)
        except Exception as x:
            return '没成：%s' % str(x)[:200]
    with ThreadPoolExecutor(3) as ex:
        for k, r in zip(keys, ex.map(one, keys)):
            print(k, r, flush=True)


def bake():
    """徽画缩成 512 方图；图标两张切格拼成一张横条（二十四格，64 一格）。"""
    from PIL import Image
    import gpt_generic as GG
    shots = []
    row = []
    for k in J:
        f = os.path.join(OUT, k + '.png')
        if not os.path.exists(f):
            print('没有', k)
            continue
        im = Image.open(f).convert('RGB')
        s = min(im.size)
        im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((512, 512), Image.LANCZOS)
        im.save(os.path.join(WEB, 'js_%s.webp' % k), 'WEBP', quality=82, method=6)
        row.append(im.resize((200, 200)))
    if row:
        r = Image.new('RGB', (200 * len(row), 200), (20, 18, 51))
        for i, im in enumerate(row):
            r.paste(im, (i * 200, 0))
        shots.append(r)
    C = 64
    n = len(ICONS_A) + len(ICONS_B)
    strip = Image.new('RGBA', (C * n, C), (0, 0, 0, 0))
    ok = False
    for off, k in ((0, 'icons_a'), (len(ICONS_A), 'icons_b')):
        f = os.path.join(OUT, k + '.png')
        if not os.path.exists(f):
            print('没有', k)
            continue
        parts, warn = GG.cut_sheet(f)
        for w in warn:
            print(k, w)
        for i, p in enumerate(parts):
            strip.alpha_composite(GG.fit(p, C, 6), ((off + i) * C, 0))
        ok = True
    if ok:
        strip.save(os.path.join(WEB, 'js_icons.webp'), 'WEBP', quality=90, method=6)
        shots.append(strip)
    if shots:
        Wd = max(s.width for s in shots) + 40
        Hd = sum(s.height + 20 for s in shots) + 20
        ov = Image.new('RGB', (Wd, Hd), (24, 22, 44))
        y = 20
        for s in shots:
            if s.mode == 'RGBA':
                ov.paste(s, (20, y), s)
            else:
                ov.paste(s, (20, y))
            y += s.height + 20
        ov.save(os.path.join(OUT, '总览.jpg'), quality=88)
    for nm in sorted(os.listdir(WEB)):
        print(nm, os.path.getsize(os.path.join(WEB, nm)) // 1024, 'KB')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'gen'
    if cmd == 'gen':
        gen(sys.argv[2:] or list(J) + ['icons_a', 'icons_b'])
    elif cmd == 'bake':
        bake()
