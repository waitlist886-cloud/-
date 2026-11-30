#!/usr/bin/env python3
# 11-30 月银纪主线新起的六头兽：图鉴「主线对手」用的单张原画。照 gpt_floor.py（此刻那一本楼层主）那一套画法，
# 换成本目录的 beasts.json，图出在 底稿/状态栏/comfy/out/门面_月银纪对手/<id>.png（不进库）。用法跟 gpt_floor.py 一样：
#   <ComfyUI 的 python> -I -X utf8 底稿/立绘/月银纪对手_11-30/gen_beasts.py --loop | --dry id… | --left | --ok id… | --redo id… | --hold id…
# comp=near（铁颚这种只比人高一截的兽）不用 MJ_COMP 的“巨物压满画面”，换成近景同地平线的那一句。
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMFY = os.path.normpath(os.path.join(HERE, '..', '..', '状态栏', 'comfy'))
sys.path.insert(0, COMFY)
sys.dont_write_bytecode = True
import json  # noqa: E402
import re  # noqa: E402
import gpt_floor as F  # noqa: E402

E = F.E
F.PROMPTS = os.path.join(HERE, 'beasts.json')
F.OUT = os.path.join(COMFY, 'out', '门面_月银纪对手')
F.BAK = os.path.join(F.OUT, '备选')
F.REVIEW = os.path.join(F.OUT, 'review.json')
F.REV = os.path.join(F.OUT, 'rev.json')
NEAR = ('Composition and SCALE: the beast is a big animal, a little taller than a person at the shoulder, about the size of a large horse, NOT a colossus. '
        'It stands in the middle distance on the same ground as the people, shown whole from nose to tail; the people in the foreground, seen from behind, are nearer to the camera and look about as large as it. '
        'The menace comes from its pose, its eyes, the dark and the pack behind it. ')
AGE = (' This is the far past of the world, an age of beasts and the first kings, long before any empire: no plate armour, no steel machines, no towers of glass, '
       'people wear furs, hides, wool and simple bronze or iron, and their magic is cold white fire and glowing beast-cores.')


def load():
    data = json.load(open(F.PROMPTS, encoding='utf-8'))
    jobs, order = {}, []
    for b in data['beasts']:
        for p in b['phases']:
            key = b['id'] if len(b['phases']) == 1 else '%s_%d' % (b['id'], p['no'])
            comp = NEAR if b.get('comp') == 'near' else E.MJ_COMP
            text = (E.MJ_TEXT + E.HEAVY_MJ + comp + b['design'] + ' ' + p['prompt'] + E.END + E.WEST + E.FACE_JRPG + F.GUARD + AGE
                    + ((' ' + p['fix']) if p.get('fix') else '') + ((' ' + b['fix']) if b.get('fix') else ''))
            jobs[key] = dict(text=text, refs=list(E.MJ_REFS[:1]) if b.get('comp') == 'near' else list(E.MJ_REFS), prev=None, no=p['no'])
            order.append(key)
    return jobs, order


F.load = load

if __name__ == '__main__':
    sys.argv = [os.path.join(COMFY, 'gpt_floor.py')] + sys.argv[1:]
    os.makedirs(F.OUT, exist_ok=True)
    src = open(os.path.join(COMFY, 'gpt_floor.py'), encoding='utf-8').read()
    main = src[src.index("if __name__ == '__main__':"):]
    exec(compile(main.replace("if __name__ == '__main__':", 'if True:', 1), 'gpt_floor_main', 'exec'), F.__dict__)
