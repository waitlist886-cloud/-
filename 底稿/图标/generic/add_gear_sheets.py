#!/usr/bin/env python3
# 12-03 装备三层补的四张图标（头与披挂、身与手足、饰品、内层与超凡款，四十八格）：接在 sheets.json 末尾。可重跑（已有的张不重添）。
#   python -I -X utf8 底稿/图标/generic/add_gear_sheets.py
# 起因：三层装备栏铺开以后，发带、短裙、指套、披肩这类认不出名字的装备都落在通用的皮包图标上（用户 12-03 问要不要补，答要补，用户回“两个都做吧”）。
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, 'sheets.json')


def it(name, words, look):
    return {'name': name, 'words': words, 'look': look}


NEW = {
    'q1': {'title': '装备·头与披挂', 'cat': '装备', 'note': '外层的头和披挂两格里常见的款式，末一格是抗以太风的披风',
           'theme': 'All twelve are pieces of adventurer clothing for the head and shoulders, shown as single neatly arranged garments with no body inside: bright storybook-fantasy colours, clean cloth folds, small metal fittings.',
           'items': [
               it('发带', '发带、头带、束发带、缎带', 'a hair ribbon tied in a neat bow, crimson silk with a thin gold edge and two trailing ends'),
               it('兜帽', '兜帽、风帽、头巾', 'a soft travelling hood with a short shoulder cape, teal cloth with a leather drawstring'),
               it('尖顶帽', '尖顶帽、尖帽、巫师帽、法师帽', 'a tall pointed wizard hat with a wide floppy brim and a small star-shaped brass buckle, deep blue felt'),
               it('头环', '头环、额冠、发箍、头冠', 'a slender silver circlet for the brow with one small blue gem set at the front'),
               it('羽饰帽', '羽饰帽、羽帽、猎帽、软帽', 'a green feathered hunter cap with a turned-up brim and one long striped pheasant feather'),
               it('面罩', '面罩、面具、面纱、半面具', 'a half face mask of dark leather with brass rivets, two eye slits and two thin straps'),
               it('披肩', '披肩、坎肩、肩披、短披肩', 'a short shoulder capelet, cream wool with a scalloped hem and a round bronze clasp at the throat'),
               it('围巾', '围巾、领巾、颈巾', 'a long knitted scarf loosely coiled, warm orange with two pale stripes and tasselled ends'),
               it('长外套', '长外套、大衣、风衣、外衣', 'a long travelling coat laid open, navy blue with a turned collar, brass buttons and embroidered cuffs'),
               it('短斗篷', '短斗篷、半披风、短披风', 'a hip-length half cloak hung from one shoulder, forest green with a silver leaf-shaped brooch'),
               it('肩甲', '肩甲、护肩、肩铠', 'a single layered steel shoulder guard with leather straps and a small engraved crest'),
               it('抗以太披风', '抗以太披风、以太披风、抗以太、避风披风', 'a heavy hooded cloak woven with faintly glowing pale-blue thread in a fine net pattern, storm-grey cloth, a round crystal clasp, a soft shimmer along the hem as if turning aside a wind'),
           ]},
    'q2': {'title': '装备·身与手足', 'cat': '装备', 'note': '下装、手套、鞋三格里常见的款式',
           'theme': 'All twelve are pieces of adventurer clothing and light armour for the legs, hands and feet, shown as single neatly arranged items with no body inside: bright storybook-fantasy colours, clean folds, leather and steel fittings.',
           'items': [
               it('短裙', '短裙、裙子、百褶裙、裙', 'a short pleated skirt, deep red with a gold hem band and a small side buckle'),
               it('长裙', '长裙、连衣裙、礼裙、长袍裙', 'a long flowing skirt, pale lilac with layered ruffles and a ribbon sash at the waist'),
               it('长裤', '长裤、马裤、旅行裤', 'a pair of sturdy travelling trousers, grey-brown cloth with knee patches and a leather belt'),
               it('短裤', '短裤、束脚短裤', 'a pair of knee-length adventurer shorts, tan canvas with two side pockets and cuffed hems'),
               it('裙甲', '裙甲、腰甲、战裙', 'a battle skirt of overlapping steel plates on blue cloth, hung from a studded belt'),
               it('腿甲', '腿甲、胫甲、护腿、护膝', 'a pair of steel leg greaves with knee caps and leather buckled straps'),
               it('指套', '指套、露指手套、半指手套', 'a pair of fingerless gloves, dark leather with a small glowing rune stitched on the back of each hand'),
               it('护腕', '护腕、护臂、臂甲', 'a pair of leather bracers laced along the inside, each with a riveted bronze plate'),
               it('手甲', '手甲、铁手套、拳套', 'a pair of articulated steel gauntlets with segmented fingers and flared cuffs'),
               it('便鞋', '便鞋、布鞋、软鞋、平底鞋', 'a pair of soft low shoes, brown suede with a single strap and a small brass buckle'),
               it('凉鞋', '凉鞋、绑带鞋、草鞋', 'a pair of strappy leather sandals with cork soles and ankle ties'),
               it('绑腿', '绑腿、裹腿、护胫', 'a pair of cloth leg wraps wound in neat spirals, off-white linen with leather ties'),
           ]},
    'q3': {'title': '装备·饰品', 'cat': '饰品', 'note': '饰品层里常见的款式（戒指、项链、耳坠、手镯原来就有）',
           'theme': 'All twelve are small pieces of fantasy jewellery and personal accessories, each a single object: polished gold, silver and brass, a few small bright gems, fine engraving, a tiny inner sparkle on the gems.',
           'items': [
               it('印章戒', '印章戒、印戒、徽戒、学徒戒', 'a heavy gold signet ring with a flat oval face engraved with a tiny stag antler crest'),
               it('耳钉', '耳钉、耳针', 'a pair of tiny stud earrings, each a single pale ice-blue crystal in a silver claw setting'),
               it('胸针', '胸针、领针、别针', 'an oval brooch with a pin, a green enamel leaf in a gold rim'),
               it('发夹', '发夹、发卡、发饰、发梳', 'an ornate hair clip shaped like a small silver wing with three seed pearls'),
               it('额饰', '额饰、额链、眉心坠', 'a forehead chain ornament: a fine gold chain with a teardrop red gem that hangs at the brow'),
               it('脚环', '脚环、脚链、踝环', 'an ankle bracelet of small linked silver bells and one blue bead'),
               it('徽章', '徽章、纹章、勋章、家徽', 'a round enamelled badge with a shield crest, blue and gold, on a short ribbon'),
               it('怀表', '怀表、表', 'an open silver pocket watch on a short chain, white dial, ornate hands, engraved lid'),
               it('护符', '护符、符牌、圣徽、辟邪符', 'a protective amulet: a flat bronze disc engraved with a seven-pointed star, hung on a leather cord'),
               it('念珠', '念珠、祷珠、数珠', 'a loop of smooth wooden prayer beads with one larger white bead and a small tassel'),
               it('手绳', '手绳、红绳、编绳、腕绳', 'a braided red cord bracelet with a simple knot and one tiny brass bead'),
               it('单片镜', '单片镜、眼镜、镜片、目镜', 'a monocle with a thin gold rim and a fine chain'),
           ]},
    'q4': {'title': '装备·内层与超凡款', 'cat': '装备', 'note': '内层三格里常见的款式，后六格是带魔纹的超凡贴身装备',
           'theme': 'All twelve are folded or neatly laid-out undergarments and close-fitting layers shown purely as clothing items with no body inside, modest and practical. The first six are plain linen and wool. The last six are enchanted versions with fine glowing thread patterns.',
           'items': [
               it('内衫', '内衫、衬衣、底衫、内衬', 'a neatly folded plain linen undershirt, off-white, with a short row of small buttons'),
               it('衬裙', '衬裙、内裙', 'a simple white cotton petticoat with a lace-trimmed hem, laid flat'),
               it('束腰', '束腰、胸衣、紧身衣', 'a laced waist cincher of brown leather with brass eyelets, standing upright'),
               it('衬裤', '衬裤、内裤、短衬裤', 'a pair of folded plain linen under-shorts with a drawstring waist'),
               it('长袜', '长袜、过膝袜、长筒袜', 'a pair of long knitted stockings laid side by side, dark grey with a ribbed top'),
               it('短袜', '短袜、羊毛袜、袜子', 'a pair of thick short wool socks, cream with a red band, one folded over the other'),
               it('魔纹内衫', '魔纹内衫、蓄能内衫、月银内衬、魔纹内衬、附魔内衫', 'a folded silvery undershirt of fine moon-silver thread with softly glowing pale-blue rune lines along the seams'),
               it('符文绷带', '符文绷带、缠手带、缠带', 'a neat roll of white cloth hand wraps with a line of small glowing golden runes printed along the strip'),
               it('魔纹束腰', '魔纹束腰、蓄魔束腰、附魔束腰', 'a laced waist cincher of dark indigo silk with glowing teal sigils embroidered in a ring'),
               it('圣纹衬衣', '圣纹衬衣、祝福内衬、圣纹内衫', 'a folded white under-tunic with a softly glowing golden sun emblem embroidered on the chest'),
               it('贴身锁子衫', '锁子衫、贴身锁子甲、内甲、鳞内甲', 'a folded fine chainmail undershirt of tiny bright steel rings with a leather-bound collar'),
               it('星纱长袜', '星纱长袜、魔纹长袜、附魔长袜', 'a pair of long sheer dark-blue stockings scattered with tiny glowing star specks, laid side by side'),
           ]},
}

d = json.load(io.open(P, encoding='utf-8'))
add = [k for k in NEW if k not in d]
for k in add:
    assert len(NEW[k]['items']) == 12, k
    d[k] = NEW[k]
io.open(P, 'w', encoding='utf-8', newline=chr(10)).write(json.dumps(d, ensure_ascii=False, indent=1))
print('添了', add, '；现在', len(d), '张')
