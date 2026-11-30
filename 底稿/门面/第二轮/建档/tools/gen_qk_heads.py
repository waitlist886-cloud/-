# 快速建档按纪换皮（11-30）：四纪各出一张“票面”，跟此刻那一张车票（此刻那一本的 ticket.webp）同一个版式：
# 上半截一幅版画、左边一枚圆章、下半截一块空白的签字栏，不带字。出图走本机 Codex（底稿/状态栏/comfy/gpt_gen.py）。
#   python -I -X utf8 底稿/门面/第二轮/建档/tools/gen_qk_heads.py [纪 …]      不写就四纪都出；已经有的跳过
# 原图写到 底稿/状态栏/comfy/out/快速建档票面/<纪>.png（不进库），挑好的再由 qk_assets.py 转成 小样_外壳/assets/qk/head_<纪>.webp。
import os, sys
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, '底稿/状态栏/comfy'))
from gpt_gen import gen

OUT = os.path.join(ROOT, '底稿/状态栏/comfy/out/快速建档票面')
TICKET = os.path.join(ROOT, '底稿/门面/小样_此刻书/assets/ticket.webp')
EMB = os.path.join(ROOT, '底稿/门面/共用/assets/ui/emblem_%s.webp')

COMMON = ('Landscape card, exactly the same overall layout and proportions as the first reference image (a vintage ornate ticket): '
          'a rich decorative illustration filling the upper half, a round medallion on the left, ornate decorative border all around, '
          'and in the lower half one large EMPTY cartouche panel with two thin ruled writing lines. Follow its layout only, not its subject, colors or train. '
          'The second reference image is the crest to use inside the round medallion. '
          'Absolutely no text, no letters, no numbers, no signature anywhere. Western high-fantasy JRPG world, highly detailed, elegant, flat front view, the card fills the whole image.')

HEADS = {
    'maze': ('An official adventurers guild registration form from a fantasy guild city, printed in deep violet and sepia ink on cream paper, banknote engraving style with fine guilloche patterns. '
             'Upper illustration: a vast cliff-ringed abyss with stone stairs spiralling down into mist and tiny lantern lights, a great well-gate and a clock tower at the rim. '
             'Ruled frame lines like an official form, a row of small empty numbered-looking boxes along the top edge (left empty), three punched binder holes along the left margin.'),
    'bronze': ('A stone stele ink rubbing on black paper, white relief lines, the look of a temple rubbing of a carved monument. '
               'Upper illustration: relief carving of a field of tall stone steles beside a broken fortress gate in grey rain, a sword standing in stone, shields of mercenary bands. '
               'Border of chiselled interlocking knot-work. The lower cartouche is a smooth blank carved panel with two incised lines. Uneven ink-rubbing texture.'),
    'strife': ('An old military register page on aged parchment, sepia and dark red ink, copperplate engraving style. '
               'Upper illustration: an endless great defensive wall crossing mountain ridges, watchtowers with banners, beacon fires at dusk, rows of tower shields and spears on the battlements. '
               'The round medallion is a deep red wax seal. Laurel and crossed spear ornaments, guilloche border.'),
    'moon': ('A primeval carved wooden tablet with a tanned hide stretched in it, from an age of fire and great beasts, warm firelit browns and charcoal. '
             'Upper illustration: pyrography (burned-in) drawing of hunters gathered around one great bonfire under the night sky, huge horned beasts on the snowy horizon, antlers and claws. There is NO moon and no crescent anywhere: the night sky has only stars and a faint aurora (this world has no moon). '
             'The round medallion is a branded mark burned into the wood. Border of carved knot-work and beast teeth, charcoal smudges, scorched edges.'),
}


def main(which):
    os.makedirs(OUT, exist_ok=True)
    for e in which:
        stem = os.path.join(OUT, e)
        if os.path.exists(stem + '.png'):
            print('已有，跳过', e)
            continue
        print('出图', e, flush=True)
        try:
            got = gen(stem, HEADS[e] + ' ' + COMMON, refs=[TICKET, EMB % e])
            print('  ', got)
        except Exception as ex:
            print('  没出来', e, ex)


if __name__ == '__main__':
    main(sys.argv[1:] or ['maze', 'bronze', 'strife', 'moon'])
