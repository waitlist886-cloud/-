#!/usr/bin/env python3
# 12-05 模组「千风原」的美术：题头横幅（平常、肃穆两张）、风羽徽记、一根羽叶、板块图标十二格。
# 千风原照卡里的神国写：一片没有尽头的高草，没有一堵墙、一道门，风从四面来（风之璐璐薇的神域栏）。
#   CODEX_HOME=C:/Users/waitl/.codex_b python -X utf8 底稿/传讯板/美术/gen_qf_art.py gen [键…]     出图（已有的不重出），原图在 底稿/状态栏/comfy/out/千风原/
#   <ComfyUI 的 python> 底稿/传讯板/美术/gen_qf_art.py bake                                     抠底、裁、切格，写 web/ 下的 webp 和 总览.jpg
#   python 底稿/状态栏/comfy/gh_img_up.py st8_qf 底稿/状态栏/comfy/out/千风原/web                   推图床（地址写 out/图床/gh_st8_qf.json，qf_mod.py 读它）
# 肃穆那一张拿平常那一张当参考图，要等它出完。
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
OUT = os.path.join(COMFY, 'out', '千风原')
WEB = os.path.join(OUT, 'web')
os.makedirs(WEB, exist_ok=True)

KEY_ART = ('Painted like the title-screen key art of a high-end Japanese anime fantasy RPG: luminous and airy, soft painterly cel shading with crisp clean shapes, '
           'glowing light, rich but gentle colours, a feeling of vast open space and of motion. ')
NO = ('No people, no animals, no buildings, no ruins, no walls, no gates, no roads, no floating islands, no mountains in front, '
      'no text, no letters, no runes that can be read, no logo, no frame, no border, no watermark, no signature.')
PLAIN = ('The divine realm of the goddess of the wind: a boundless plain of tall silver-green grass with no wall, no gate, no road and no building anywhere, '
         'stretching to a horizon that never ends. ')
FEATHER_PAGE = ('Just right of centre, one single enormous pale feather floats upright in the air above the grass like a page, translucent as fine parchment and softly glowing; '
                'its broad vane is covered with countless tiny faint lines and dots like distant handwriting far too small to read, and little motes of light drift off its edge into the wind. ')
BAND = ('Composition for a wide banner: the important shapes sit in a horizontal band through the middle of the picture; the top quarter is open sky and the bottom fifth is grass; '
        'the left third stays calm and open, only grass and a few drifting feathers, so that text can be laid over it. ')
MAGENTA = ('The background is one flat, solid, pure magenta colour (#FF00FF) filling the whole picture edge to edge: no gradient, no checkerboard, no texture, no vignette. '
           'The object itself contains no magenta, pink or purple-red. Any light stays on the object itself; no haze or halo spreading onto the background. '
           'No text, no letters, no frame, no border, no hands, no person, no ground, no cast shadow.')

J = {
    'banner': (KEY_ART + 'Draw one wide 3:2 landscape picture. ' + PLAIN +
               'Wind blows from every direction at once: the grass is combed into great swirling waves, and countless small white and pale grey feathers ride the wind '
               'in long sweeping ribbons that curve and cross through the air like rivers in the sky. ' + FEATHER_PAGE +
               'A big bright summer sky, towering white clouds, sunlight from the upper left, pale gold glints on the feathers and on the tips of the grass. ' + BAND + NO, []),
    'banner_mute': (KEY_ART + 'Draw one wide 3:2 landscape picture of the same place as the attached picture, with the same composition and the same giant floating feather-page, '
                    'but in a time of mourning. ' + PLAIN +
                    'A heavy overcast dusk: low grey clouds, a cold blue-grey and silver palette with only a thin band of faint warm light at the horizon. '
                    'The wind is weak and broken: the grass lies in long low still waves, and only a few feathers drift slowly and low. '
                    'The great feather-page glows faintly, and many of its tiny lines of writing have gone dark. '
                    'Far away near the grass, a few small warm points of light float like candle flames carried in the wind. '
                    'Solemn, quiet and tender, not frightening: no skulls, no blood, no ruins. ' + BAND + NO, ['banner']),
    'seal': ('Square picture, aspect ratio 1:1. An emblem drawn like a gold foil stamp on the interface of a high-end Japanese fantasy RPG: a perfect circular seal, '
             'centred, filling about three quarters of the picture. Inside the ring, one long elegant feather curves on the diagonal, '
             'wrapped by three thin swirling streams of wind that sweep around it and close into the ring. '
             'Pale gold metal with warm cream highlights and a thin dark bronze outline, flat front view, very simple bold shapes that stay readable at 24 pixels. ' + MAGENTA, []),
    'feather': ('Square picture, aspect ratio 1:1. Stylized anime fantasy RPG item art: one single long feather lying on the diagonal from the lower left to the upper right, '
                'the whole feather inside the picture with empty margin all around. It is pale grey-white with a faint silver sheen and softly glowing edges; '
                'its vane is faintly patterned with tiny delicate lines like handwriting far too small to read; two or three tiny motes of light near the tip. ' + MAGENTA, []),
}

# 板块图标：一张 4×3，次序就是格号，跟 qf_mod.py 的 BOARDS 对着
ICONS = [
    ('交易', 'a small brass balance scale with a gold coin on each pan'),
    ('军情', 'two crossed spears in front of a small round iron shield'),
    ('求助', 'a brass signal horn with a red cloth tassel, a few small sound sparks coming out of its mouth'),
    ('寻人', 'an old brass hand lantern with a warm amber flame inside'),
    ('杂谈', 'two small rounded speech balloons cut from folded cream paper, one overlapping the other'),
    ('情报', 'a folded letter closed with a dark red wax seal, a small white feather tucked under its ribbon'),
    ('争鸣', 'two white quill pens crossed like swords, a few ink drops flying'),
    ('告示', 'a polished brass hand bell with a short dark wooden handle'),
    ('组队', 'a small swallow-tailed guild pennant on a short pole, sky-blue cloth with a white wing emblem'),
    ('悬赏', 'a parchment notice pinned by a small dagger, a little leather coin pouch hanging below it'),
    ('念', 'a single white candle with a small calm flame and a few drips of wax'),
    ('学问', 'an open old book with a red ribbon bookmark'),
]


def icon_prompt():
    import gpt_generic as GG
    lst = ' '.join('%d. %s.' % (i + 1, look) for i, (_, look) in enumerate(ICONS))
    return (GG.STYLE + 'The theme of this sheet: the little board signs of a magical message board carried by the wind; soft sky blue, cream, brass and warm gold, light and friendly. '
            + GG.GRID + 'The twelve objects, in order: ' + lst)


def gen(keys):
    import gpt_gen
    jobs = [k for k in keys if k != 'banner_mute'] + [k for k in keys if k == 'banner_mute']

    def one(k):
        try:
            if k == 'icons':
                return gpt_gen.gen(os.path.join(OUT, 'icons'), icon_prompt())
            p, refs = J[k]
            return gpt_gen.gen(os.path.join(OUT, k), p, refs=[os.path.join(OUT, r + '.png') for r in refs])
        except Exception as x:
            return '没成：%s' % str(x)[:200]
    first = [k for k in jobs if k != 'banner_mute']
    with ThreadPoolExecutor(3) as ex:
        for k, r in zip(first, ex.map(one, first)):
            print(k, r, flush=True)
    if 'banner_mute' in jobs:
        print('banner_mute', one('banner_mute'), flush=True)


def bake():
    """横幅裁成 3:1（照中间那一条）出两种宽；徽记、羽叶抠透明；图标切格成一张横条。"""
    from PIL import Image
    import gpt_generic as GG
    shots = []
    for k in ('banner', 'banner_mute'):
        f = os.path.join(OUT, k + '.png')
        if not os.path.exists(f):
            print('没有', k)
            continue
        im = Image.open(f).convert('RGB')
        W, H = im.size
        h = round(W / 3)
        top = max(0, min(H - h, round(H * 0.60 - h / 2)))   # 留从羽叶中段到地平线那一条（地平线在七成五上下）
        im = im.crop((0, top, W, top + h))
        for w, q, tag in ((1440, 78, ''), (720, 74, '_m')):
            im.resize((w, round(w / 3)), Image.LANCZOS).save(os.path.join(WEB, 'qf_%s%s.webp' % (k, tag)), 'WEBP', quality=q, method=6)
        shots.append(im.resize((900, 300)))
    for k, size in (('seal', 96), ('feather', 320)):
        f = os.path.join(OUT, k + '.png')
        if not os.path.exists(f):
            print('没有', k)
            continue
        im = GG.key(f)
        bb = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
        im = im.crop(bb)
        GG.fit(im, size, 4 if k == 'seal' else 10).save(os.path.join(WEB, 'qf_%s.webp' % k), 'WEBP', quality=88, method=6)
        shots.append(GG.fit(im, 300, 20).convert('RGBA'))
    f = os.path.join(OUT, 'icons.png')
    if os.path.exists(f):
        parts, warn = GG.cut_sheet(f)
        for w in warn:
            print('图标', w)
        C = 64
        strip = Image.new('RGBA', (C * len(ICONS), C), (0, 0, 0, 0))
        for i, p in enumerate(parts):
            strip.alpha_composite(GG.fit(p, C, 6), (i * C, 0))
        strip.save(os.path.join(WEB, 'qf_icons.webp'), 'WEBP', quality=90, method=6)
        shots.append(strip.resize((C * len(ICONS) // 2 * 2, C)))
    # 总览：深底上排一遍，看抠得干不干净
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
    for n in sorted(os.listdir(WEB)):
        print(n, os.path.getsize(os.path.join(WEB, n)) // 1024, 'KB')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'gen'
    if cmd == 'gen':
        gen(sys.argv[2:] or ['banner', 'seal', 'feather', 'icons', 'banner_mute'])
    elif cmd == 'bake':
        bake()
