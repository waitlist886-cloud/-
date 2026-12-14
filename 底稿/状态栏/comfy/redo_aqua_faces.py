# 阿库娅的九格表情：用户 12-13 定的，立绘和艺术照用初版，表情差分照动画的颜艺画（参考是用户给的三张动画截图）。
# 格子的次序不能动（状态栏照格号取：平静 微笑 大笑 / 坚定 生气 难过 / 惊讶 害羞 吃痛）。
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gpt_cast as G, gpt_gen, gpt_sheet
D = os.path.join(HERE, 'out', '立绘_异界来客', 'k_aqua')
F = gpt_sheet.FACES
i, j = F.index('Top row, left to right:'), F.index('Transparent background')
P = (F[:i].replace('The attached pictures show this character, full figure and a close-up of the head:', 'The FIRST attached picture shows this character in full figure, the SECOND a close-up of her head:')
     + 'The LAST THREE attached pictures are references ONLY for the range and exaggeration of her expressions: she is a comedy heroine famous for her rubber face. Study how far the eyes, pupils, brows, mouth and cheeks deform there, and push these nine expressions just as far; take neither their drawing style nor their costume. '
     'Hair, ornament, clothes, head size and camera angle stay the same in all nine cells; the face itself is free to deform like in those references. Each cell must read at a glance even when very small. '
     'Top row, left to right: 1) calm: the perfect composed goddess, pretty, eyes open, mouth closed, the one straight face on the sheet; '
     '2) smug smile: cat-like curled closed mouth, chin up, eyebrows raised, half-closed self-satisfied eyes; '
     '3) laughing: eyes squeezed shut into happy arcs, a huge wide-open laughing mouth, flushed cheeks. '
     'Middle row, left to right: 4) determined: puffed cheeks, small pressed wobbly mouth, brows drawn down, a stubborn glare; '
     '5) furious: shouting with a huge jagged open mouth, eyes turned to white triangles with tiny pupils, a vein mark on the forehead, red in the face; '
     '6) bawling: an enormous wavy open crying mouth, fat tears streaming from swimming wobbly eyes, a runny nose, brows in an upturned arch. '
     'Bottom row, left to right: 7) shocked: eyes huge round and white with pinpoint ringed irises, the jaw dropped impossibly wide and long, the upper half of the face turned blue; '
     '8) embarrassed: simple round dot-like eyes looking away, a tiny wavy mouth, the whole face bright pink, a sweat drop; '
     '9) hurt: both eyes squeezed shut into > < shapes, a big wailing mouth, little tears at the corners. '
     + F[j:])
gpt_gen.gen(os.path.join(D, 'faces'), P, refs=[os.path.join(D, 'cell_casual.png'), os.path.join(D, 'head.png')] + [os.path.join(G.REF, 'old', 'k_aqua_faces_%s.png' % x) for x in 'abc'], timeout=1200)
