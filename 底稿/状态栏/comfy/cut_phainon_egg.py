# 白厄彩蛋私服：绿底抠掉，照私服格的身高摆进 640×960，拼一排 por_k_phainon_egg.webp（四格里私服换成这一身）。
import os, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'out', '立绘_异界来客', 'k_phainon')
im = np.array(Image.open(os.path.join(D, 'egg.png')).convert('RGBA')).astype(float)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
if im[0, 0, 3] > 200:
    m = g - np.maximum(r, b); a = np.clip(1 - (m - 24) / 110, 0, 1)
    im[..., 1] = np.minimum(g, np.maximum(r, b) + 4 * (a > .99))          # 边上的绿压回去
    im[..., 3] = a * 255
o = Image.fromarray(im.clip(0, 255).astype('uint8'), 'RGBA')
o = o.crop(o.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
c = Image.new('RGBA', (640, 960), (0, 0, 0, 0)); s = min(936 / o.height, 630 / o.width)
o = o.resize((round(o.width * s), round(o.height * s)), Image.LANCZOS); c.alpha_composite(o, ((640 - o.width) // 2, 960 - o.height - 4)); c.save(os.path.join(D, 'cell_egg.png'))
row = Image.new('RGBA', (2560, 960), (0, 0, 0, 0))
for i, n in enumerate(('casual', 'egg', 'battle', 'formal')): row.alpha_composite(Image.open(os.path.join(D, 'cell_%s.png' % n)).convert('RGBA').resize((640, 960), Image.LANCZOS), (i * 640, 0))
row.save(os.path.join(H, 'out', '图床_异界来客', 'por_k_phainon_egg.webp'), 'WEBP', quality=86, method=6)
v = Image.new('RGB', (1920, 960), (40, 44, 74)); v.paste(c, (0, 0), c); p = Image.open(os.path.join(D, 'cell_casual.png')).convert('RGBA'); v.paste(p, (640, 0), p); v.paste((235, 235, 240), (1280, 0, 1920, 960)); v.paste(c, (1280, 0), c); v.save(os.path.join(D, 'egg_look.jpg'), quality=90)
