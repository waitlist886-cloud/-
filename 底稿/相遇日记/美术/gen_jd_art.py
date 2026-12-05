#!/usr/bin/env python3
# 12-05 夜 模组「相遇日记」的美术：题头横幅一张（裁成电脑、手机两种宽），日记里的小物件十二格（势力态度的七枚蜡封、人物、势力、好感、现状、因果五样栏目图标）。
# 用户：“相遇日记也更新一下吧，做好美化和正则的美术资源，适配一下现在的规则和风格，我发新dlc”。相遇日记是 9 月做的独立模组（Downloads/相遇日记MOD_修复版.json），
# 记人物关系网和势力关系网，这一回照现行的记录行重做，模组的脚本是 底稿/相遇日记/jd_mod.py。
#   CODEX_HOME=C:/Users/waitl/.codex_b python -X utf8 底稿/相遇日记/美术/gen_jd_art.py gen [键…]      出图（已有的不重出），原图在 底稿/状态栏/comfy/out/相遇日记/
#   <ComfyUI 的 python> 底稿/相遇日记/美术/gen_jd_art.py bake                                          裁、抠底、切格，写 web/ 下的 webp 和 总览.jpg
#   python 底稿/状态栏/comfy/gh_img_up.py st9_jd 底稿/状态栏/comfy/out/相遇日记/web                       推图床（清单 out/图床/gh_st9_jd.json，jd_mod.py 读它）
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
OUT = os.path.join(COMFY, 'out', '相遇日记')
WEB = os.path.join(OUT, 'web')
os.makedirs(WEB, exist_ok=True)

KEY_ART = ('Painted like a still-life illustration in a high-end Japanese anime fantasy RPG: warm, cosy and luminous, soft painterly cel shading with crisp clean shapes, '
           'rich but gentle colours, a feeling of fond memories of a long journey. ')
NO = ('No people, no hands, no faces, no animals, no text, no letters, no numbers, no writing that can be read, no logo, no frame, no border, no watermark, no signature.')
BAND = ('Composition for a wide banner: the important shapes sit in a horizontal band through the middle of the picture; '
        'the left third stays calm and darker, only the soft edge of the desk and a little warm bokeh, so that text can be laid over it. ')

J = {
    'banner': (KEY_ART + 'Draw one wide 3:2 landscape picture, seen from slightly above. On an old dark wooden writing desk lies a thick leather-bound travel journal, open in the middle, '
               'its cream pages covered with faint tiny scribbles far too small to read and small pencil sketches of landscapes, a tower and a flower. '
               'Tucked between and around the pages are keepsakes from many encounters: a pressed blue wildflower, a folded letter closed with a dark red wax seal, '
               'a ribbon of deep blue silk used as a bookmark, a small brass compass, a coin of pale silver, a feather quill resting in a little glass inkwell, '
               'a short length of red thread tied in a bow, and a few loose pages tied together with twine. '
               'Warm golden lamplight from the right mixes with cool blue moonlit window light from the upper left; tiny motes of light float in the air above the open book. '
               + BAND + NO, []),
}

# 十二格，次序就是格号，跟 jd_mod.py 的 ICON_IDX 对着（添格接在末尾）
ICONS = [
    ('敌对', 'a cracked dark crimson wax seal stamped with two crossed swords'),
    ('警戒', 'an amber orange wax seal stamped with one watchful open eye'),
    ('中立', 'a pale grey-silver wax seal stamped with a small balance scale'),
    ('认可', 'a sky-blue wax seal stamped with a single laurel sprig'),
    ('友善', 'a fresh spring-green wax seal stamped with a small two-leaf sprout'),
    ('尊敬', 'a royal violet wax seal stamped with a five-pointed star under a tiny crown'),
    ('盟友', 'a bright gold wax seal stamped with two clasped hands'),
    ('人物', 'an oval cameo locket of carved ivory on a gold rim, showing only a plain soft silhouette of a head and shoulders with no face details'),
    ('势力', 'a small swallow-tailed banner on a short gilded pole, deep blue cloth with a plain white star emblem'),
    ('好感', 'a heart-shaped rose quartz gem with a thin gold rim and a soft inner glow'),
    ('现状', 'a small round brass compass with a red needle'),
    ('因果', 'a short red thread tied in a single loose knot around a tiny brass ring'),
]


def icon_prompt():
    import gpt_generic as GG
    lst = ' '.join('%d. %s.' % (i + 1, look) for i, (_, look) in enumerate(ICONS))
    return (GG.STYLE + 'The theme of this sheet: keepsakes and wax seals from the travel journal of an adventurer who records everyone they have met; '
            'warm cream, brass, gold and deep jewel colours, friendly and nostalgic. ' + GG.GRID + 'The twelve objects, in order: ' + lst)


def gen(keys):
    import gpt_gen

    def one(k):
        try:
            if k == 'icons':
                return gpt_gen.gen(os.path.join(OUT, 'icons'), icon_prompt())
            p, refs = J[k]
            return gpt_gen.gen(os.path.join(OUT, k), p, refs=[os.path.join(OUT, r + '.png') for r in refs])
        except Exception as x:
            return '没成：%s' % str(x)[:200]
    with ThreadPoolExecutor(2) as ex:
        for k, r in zip(keys, ex.map(one, keys)):
            print(k, r, flush=True)


def bake():
    """横幅裁成 3:1（照中间那一条）出两种宽；图标切格成一张横条。"""
    from PIL import Image
    import gpt_generic as GG
    shots = []
    f = os.path.join(OUT, 'banner.png')
    if os.path.exists(f):
        im = Image.open(f).convert('RGB')
        W, H = im.size
        h = round(W / 3)
        top = max(0, min(H - h, round(H * 0.52 - h / 2)))
        im = im.crop((0, top, W, top + h))
        for w, q, tag in ((1440, 80, ''), (720, 76, '_m')):
            im.resize((w, round(w / 3)), Image.LANCZOS).save(os.path.join(WEB, 'jd_banner%s.webp' % tag), 'WEBP', quality=q, method=6)
        shots.append(im.resize((900, 300)))
    else:
        print('没有 banner')
    f = os.path.join(OUT, 'icons.png')
    if os.path.exists(f):
        parts, warn = GG.cut_sheet(f)
        for w in warn:
            print('图标', w)
        C = 64
        strip = Image.new('RGBA', (C * len(ICONS), C), (0, 0, 0, 0))
        for i, p in enumerate(parts):
            strip.alpha_composite(GG.fit(p, C, 5), (i * C, 0))
        strip.save(os.path.join(WEB, 'jd_icons.webp'), 'WEBP', quality=90, method=6)
        shots.append(strip)
    else:
        print('没有 icons')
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
        gen(sys.argv[2:] or ['banner', 'icons'])
    elif cmd == 'bake':
        bake()
