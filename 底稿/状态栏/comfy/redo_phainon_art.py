# 白厄的艺术照：用户 12-13 说照他最早（11-05）发的那张卡面重绘。第一张参考是卡面，后两张是我们的立绘和头。
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gpt_cast as G, gpt_gen
D = os.path.join(HERE, 'out', '立绘_异界来客', 'k_phainon')
P = ('Redraw the FIRST attached picture as a new illustration of the same character, staying close to its composition, camera, light and mood. The SECOND picture is his full sprite and the THIRD a close-up of his head in our set: take the costume details from them. '
     'A tight close-up portrait of a tall young man with tousled white hair: the camera tilted, the head large, bowed a little and turned three-quarters toward the lower right, the face in the right half of the frame, the crown of the head cut off by the top edge. His eyes look down sidelong at the viewer from under the fringe, luminous sky-blue irises with a pale gold ring around the pupil. A small, quiet, closed-mouth smile: gentle, a little tired, steady. '
     'Light: pale warm-white light strikes the hair, ear and neck on the left side; the rest of the hair and the whole face lie in a clear cool blue shadow, with crisp hard-edged shadow shapes; the eyes glow in that shadow. Hair in big clean pointed locks, warm white in the light and steel blue in the shade. '
     'Costume: the high open collar of the dark-brown coat edged in pale gold, the brown leather choker with the small sun emblem, a leather strap crossing the chest, a hint of the white-gold pauldron at the lower left corner. '
     'Foreground: large out-of-focus flowers drift across the left side, dark navy ones at the top and glowing icy blue-white ones at the middle left and bottom. Background: soft deep blue. '
     'Thin crisp line art in a darker tint of each local colour, flat clean cel colour with smooth soft gradients, in the hand of the first picture. The face is drawn correctly and handsome, both eyes matching. No text, no logo, no frame, no crescent shapes. Portrait picture, aspect ratio 2:3.')
gpt_gen.gen(os.path.join(D, 'art'), P, refs=[os.path.join(G.CARD_REF, 'baie.png'), os.path.join(D, 'cell_casual.png'), os.path.join(D, 'head.png')], timeout=1200)
