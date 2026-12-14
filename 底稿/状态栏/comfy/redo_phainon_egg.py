# 白厄的彩蛋私服（用户 12-13 夜：他格外喜欢黄紫配色，私服追加一套黄色休闲上衣配紫色裤子）。照立绘常服格和头重画一个全身，纯绿底，后头抠掉。
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gpt_gen
D = os.path.join(HERE, 'out', '立绘_异界来客', 'k_phainon')
P = ('The first picture is the finished full-body sprite of a character from a Japanese RPG, the second is a close-up of his head, the third is his relaxed outfit. Draw the SAME young man again as one full-body standing sprite in the same hand: the same face, the same tousled layered silver-white hair with two strands sticking up at the crown, the same two-tone eyes (blue outside, gold inside), fair skin, very tall, broad-shouldered, the same brown leather choker with the small yellow sun emblem. '
     'ONLY the clothes are new, his proud, rather loud favourite for a day off in town: a bright sunflower-yellow casual button-up overshirt, short sleeves, worn open over a plain white top, soft and roomy, with a small wheat-ear embroidery on the chest pocket; vivid violet-purple loose trousers with the cuffs rolled once; a simple brown belt; brown leather sandals; a thin braided bracelet. No armour, no coat, no sword, no gloves. '
     'Pose: standing at ease, facing us, one hand holding up a small chipped old bronze cup he has just bought and is delighted with, the other hand on his hip; a wide, sunny, slightly smug smile. Both hands have five correct fingers. '
     'Thin crisp line art, flat clean cel colour with soft gradients, exactly the style and finish of the first picture. Full body from the hair to the toes inside the frame with a margin all round. Background: one perfectly flat, even, pure green #00FF00, no shadow on the ground, no green anywhere on the character. No text, no logo. Portrait picture, aspect ratio 2:3.')
gpt_gen.gen(os.path.join(D, 'egg'), P, refs=[os.path.join(D, f) for f in ('cell_casual.png', 'head.png', 'cell_private.png')], timeout=1200)
