#!/usr/bin/env python3
# 12-07 模组「演出」的美术：招式横幅的专属底图四十张（十七种前几纪的路子、二十三条命路），登场牌的五枚徽记。
# 玩家 qz888555：“这张卡做了那么多个命路，那么多的属性，就应该让每一个命路都有专属的战斗背景特效……不要重复”。
#   python -X utf8 底稿/演出/美术/gen_yc_art.py gen [键…]            出图（已有的不重出），原图在 底稿/状态栏/comfy/out/演出/
#   <ComfyUI 的 python> 底稿/演出/美术/gen_yc_art.py bake           底图裁成横条、徽记抠透明，写 web/ 下的 webp 和 总览_*.jpg
#   python 底稿/状态栏/comfy/gh_img_up.py st11_yc 底稿/状态栏/comfy/out/演出/web      推图床（清单 out/图床/gh_st11_yc.json，yc_mod.py 读它）
# 底图的画法：一张 3:2 的画，要紧的东西都在中间那一条里，左边四成是暗的（上头要压字），右边六成是这一路的东西。不画人。
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
COMFY = os.path.join(ROOT, '底稿', '状态栏', 'comfy')
sys.path.insert(0, COMFY)
sys.path.insert(0, os.path.join(ROOT, '底稿', '图标', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.stdout.reconfigure(encoding='utf-8')
import yc_paths as YP

OUT = os.path.join(COMFY, 'out', '演出')
WEB = os.path.join(OUT, 'web')
os.makedirs(WEB, exist_ok=True)

BG = ('Painted like the background of a skill cut-in from a high-end Japanese anime fantasy RPG: dramatic and luminous, painterly with crisp clean shapes, strong sense of motion, deep rich darks and glowing light. '
      'Draw one wide 3:2 landscape picture. Composition for a very wide banner: everything important sits in a horizontal band through the middle third of the picture height. '
      'The left 40 percent of the picture is dark, calm and almost empty, only deep shadow with a few faint drifting sparks, so that text can be laid over it; the subject fills the centre and the right. '
      'The subject: %s. The dominant colour of the light is %s. '
      'No people, no faces, no hands, no figures, no creatures, no text, no letters, no numbers, no symbols that can be read, no logo, no frame, no border, no watermark, no signature.')
EM = ('Square picture, aspect ratio 1:1. An emblem drawn like an embossed metal crest on the interface of a high-end Japanese fantasy RPG, centred, filling about three quarters of the picture, flat front view, '
      'bold simple shapes that stay readable at 32 pixels, crisp outline, a little inner glow. The emblem: %s. '
      'The background is one flat, solid, pure magenta colour (#FF00FF) filling the whole picture edge to edge: no gradient, no checkerboard, no texture, no vignette. '
      'The emblem itself contains no magenta, pink or purple-red. Any light stays on the emblem itself; no haze or halo spreading onto the background. '
      'No text, no letters, no frame, no border, no hands, no person, no ground, no cast shadow.')

J = {}
for k, _, col, what in YP.PATHS:
    J['bg_' + k] = BG % (what, col)
for k, what in YP.EMBLEMS:
    J['em_' + k] = EM % what


def gen(keys):
    import gpt_gen

    def one(k):
        try:
            return gpt_gen.gen(os.path.join(OUT, k), J[k])
        except Exception as x:
            return '没成：%s' % str(x)[:200]
    with ThreadPoolExecutor(4) as ex:
        for k, r in zip(keys, ex.map(one, keys)):
            print(k, r, flush=True)


def bake():
    from PIL import Image
    import gpt_generic as GG
    row, miss = [], []
    for k, _, _, _ in YP.PATHS:
        f = os.path.join(OUT, 'bg_%s.png' % k)
        if not os.path.exists(f):
            miss.append(k)
            continue
        im = Image.open(f).convert('RGB')
        W, H = im.size
        h = round(W / 4)                       # 裁成 4:1，取正中那一条
        top = (H - h) // 2
        im = im.crop((0, top, W, top + h)).resize((1200, 300), Image.LANCZOS)
        im.save(os.path.join(WEB, 'yc_bg_%s.webp' % k), 'WEBP', quality=74, method=6)
        row.append((k, im.resize((600, 150))))
    if row:
        cols = 2
        ov = Image.new('RGB', (cols * 620 + 20, (len(row) + 1) // cols * 170 + 20), (16, 15, 30))
        for i, (k, im) in enumerate(row):
            ov.paste(im, (20 + (i % cols) * 620, 20 + (i // cols) * 170))
        ov.save(os.path.join(OUT, '总览_底图.jpg'), quality=86)
    ems = []
    for k, _ in YP.EMBLEMS:
        f = os.path.join(OUT, 'em_%s.png' % k)
        if not os.path.exists(f):
            miss.append('em_' + k)
            continue
        im = GG.key(f)
        bb = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
        im = GG.fit(im.crop(bb), 192, 6)
        im.save(os.path.join(WEB, 'yc_em_%s.webp' % k), 'WEBP', quality=90, method=6)
        ems.append(im)
    if ems:
        ov = Image.new('RGB', (len(ems) * 212 + 20, 232), (24, 22, 44))
        for i, im in enumerate(ems):
            ov.paste(im, (20 + i * 212, 20), im)
        ov.save(os.path.join(OUT, '总览_徽记.jpg'), quality=88)
    tot = 0
    for nm in sorted(os.listdir(WEB)):
        tot += os.path.getsize(os.path.join(WEB, nm))
    print(len(os.listdir(WEB)), '个文件', tot // 1024, 'KB；还没有的：', miss or '无')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'gen'
    if cmd == 'gen':
        gen(sys.argv[2:] or list(J))
    elif cmd == 'bake':
        bake()
