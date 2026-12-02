#!/usr/bin/env python3
# 沉浸人生·迷宫纪1001年（11-30）：五层前半生一个选项一张小画，画法照前半生八章那一套（gen_art.py 的 PLATE，故事书小插图、剪纸色块）。
#   CODEX_HOME=C:/Users/waitl/.codex_b python 底稿/门面/第二轮/建档/沉浸人生/gen_life_now.py [键… | all]
# 原图 底稿/状态栏/comfy/out/门面_建档/lifenow_<层>_<id>.png（不进库），已有的跳过；webp 照 prep_art.py 处理。
# 场面照 成稿_1001.json 里每一项的 t、d 写的英文（主会话写）。1001 年是魔导和蒸汽的年月：煤气灯、电灯、列车、空艇、公会的铜盘、大迷宫的井口。
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.dont_write_bytecode = True
import gen_art as G  # noqa: E402

ERA = (" The world of this picture is a high-fantasy age of magitech and steam: gas lamps and electric lamps, steam trains, airships, brass instruments,"
       " a guild with a glowing brass disc, the mouth of a vast underground labyrinth. No moon in the sky (this world has no moon), stars only.")
S = {
    'birth_arcadia': "a vast city ringing the mouth of a huge round pit that leads down into a labyrinth, lift winches and cranes on its rim, a faint ring of light hanging above the pit; a tiny house on a sloping street two lanes from a big guild hall.",
    'birth_jinyuan': "an imperial capital of white stone, a sloping street lined with gas lamps burning all night, a clock tower, small puffs of steam from vents; a tiny lit window in a lower street.",
    'birth_jinmie': "a dark imperial city whose streets are paved with volcanic glass reflecting red and blue electric lamps, tall carved stone tablets of contracts at a street corner, windows bright as day at night.",
    'birth_xingguan': "a holy city at the foot of a mountain where seven pilgrim roads meet, golden morning mist, a great stair rising up the slope with bells; tiny pilgrims bowing in the lower town.",
    'birth_gaolan': "a mountain city hung from hundreds of rope bridges across a misty gorge, an airship docking at a sky port, many small wind chimes along the bridges, clouds below.",
    'birth_yinfan': "an outer harbour at night, ship masts as dense as a forest, steamships with tall funnels, a wide bay glinting silver under stars, dock cranes.",
    'birth_hedeng': "a small river town with one long street and a wooden bridge, on the river many tiny floating candles in little wooden boats drifting under the bridge at night.",
    'birth_cangmai': "terraced wheat fields climbing a hillside in waves, windmills turning on the slope, a cottage at the edge of a forest, far mountains, distant eyes of a beast in the dark trees.",
    'home_adventurer_kin': "inside a home, two old worn round medallions hanging on a peg behind the door, a hand-drawn map on the supper table, two parent silhouettes pointing at it, a small child listening.",
    'home_artificer_kin': "a cluttered workshop table covered with opened brass crystal cores and coils of copper wire, a dial gauge, a small child handing a pair of tweezers up to a parent.",
    'home_dock_labor': "a freight yard beside a railway platform, porters carrying sacks and hauling ropes, a small child helping carry a light bundle, a steam engine waiting.",
    'home_inn_family': "the ground floor of a small inn, a big stew pot on the hearth, travellers with swords and packs resting at the tables, a child carrying bowls.",
    'home_healer_kin': "an apothecary house with bundles of herbs drying under the eaves, a mortar on the counter, a knock at the door at midnight, a child grinding salve.",
    'home_fallen_house': "an old manor where only one side wing still stands, a faded family crest painted on the wall, a child at a desk practising writing with a dip pen, a stern elder silhouette.",
    'child_guild_counter': "a small child on tiptoe holding the brass edge of a guild counter, watching a young adult press a hand onto a round brass disc that lights up with lines of golden marks.",
    'child_ride_roof': "a child leaping off the tail of a freight car of a steam train amid clouds of white steam on a platform, a uniformed conductor blowing a whistle and running after.",
    'child_tend_wounded': "a child at night holding a basin of hot water beside the bed of a bandaged adventurer, a candle on the stool, rolls of clean bandage.",
    'child_stray_echo': "a child in a dark sealed cellar following a cat, a broken crystal shard on the floor glowing softly and humming, faint rings of sound around it.",
    'child_alley_brawl': "a child with a wooden stick chasing two bigger children down a crooked lane, a few coins scattered on the cobbles, laundry lines overhead.",
    'child_hidden_coin': "a child sitting as lookout beside a second-hand stall in a narrow alley, watching the boots of a passing patrol, a coin held up to the eye.",
    'youth_porter_dive': "a youth carrying coils of rope and a sketch map, following a small party of adventurers down a stone stair into a vast underground labyrinth lit by their lamps.",
    'youth_academy_year': "a youth at night in an academy tower room taking apart a magic lamp on a desk, through the window the spires of an academy, practice ropes and bandages on a shelf.",
    'youth_back_alley': "a youth running across rooftops at night with a sealed letter, slipping toward a hidden door in a wall, a patrol lantern far below.",
    'youth_outskirt_hunt': "a youth with a bow at the edge of a forest beside a village, setting a tripwire near a small fire, an older ranger silhouette, eyes of beasts in the dark trees.",
    'youth_forge_bench': "a youth hammering a breastplate at a forge, a stout bearded dwarf smith watching with a mug of ale, sparks flying.",
    'youth_pilgrim_road': "a caravan of pilgrim wagons on a road toward a mountain holy city, at the evening bell a youth leading a song among the travellers, a sick traveller resting on a wagon.",
    # 12-03 补的七项（教会、骑士家、商户人家；成稿_补_12-02.json）
    'home_church_kin': "inside a small stone chapel house, tall silver candlesticks on a table, a bell rope hanging by the door, shelves of books and an inkwell, a small child polishing a candlestick beside two robed parent silhouettes.",
    'home_knight_house': "a modest stone manor courtyard, a shield-shaped family crest carved above the door, two war horses in a small stable, a child practising with a wooden sword at a training post, a suit of armour on a stand.",
    'home_merchant_house': "a merchant shop on a main street with a bright glass shop window, crates and sealed parcels, a brass scale on the counter, a child counting coins beside a parent bent over a ledger under a gas lamp.",
    'child_choir_bell': "inside a tall chapel under a stained glass window, a child in a stiff white surplice holding a candle and singing at the front of a small choir, a great bell swinging in the tower above.",
    'child_tutor_banquet': "a grand evening banquet hall lit by gas chandeliers, a child in a stiff-collared formal suit bowing politely beside an adult, long tables, guests in formal dress with medals, seen from the back of the hall.",
    'youth_sanctuary_novice': "a quiet infirmary ward at night inside a white stone sanctuary, rows of simple beds, a youth in a plain white linen robe washing a bandage in a basin by candlelight, an older healer watching.",
    'youth_knight_squire': "a camp at the edge of a road at night, a youth squire holding a large shield keeping watch by a small fire, a knight's rune-engraved armour on a stand, a war horse tethered nearby, stars above.",
    'depart_first_step': "a youth standing before the open doors of a great guild hall, inside on a counter a round brass disc waiting, morning light.",
    'depart_fresh_seal': "a youth holding up a new shining round medallion in front of a notice board covered with pinned quest papers.",
    'depart_worn_seal': "a seasoned traveller on a long road with a worn round medallion at the waist, a distant steam train crossing the plain, a labyrinth city on the horizon.",
    'depart_veteran_lead': "a small party of adventurers standing behind their young leader at the door of a guild branch, the clerk inside waving in recognition.",
}
J = {('lifenow_' + k): (G.PLATE + v + ERA, G.PLATE_REF) for k, v in S.items()}


def one(key):
    prompt, refs = J[key]
    if os.path.exists(os.path.join(G.OUT, key + '.png')):
        print('已有', key, flush=True)
        return
    try:
        r = refs() if callable(refs) else refs
        print('好了', key, G.gen(os.path.join(G.OUT, key), prompt + G.CARD_STYLE + G.F.WEST_PLAIN + G.F.CLEAN + G.NOFACE, refs=r), flush=True)
    except Exception as e:
        print('失败', key, str(e)[:300], flush=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    keys = list(J) if args == ['all'] else [k for k in args if k in J]
    if not keys:
        print('键：', ' '.join(J))
        sys.exit(0)
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', '2'))) as ex:
        list(ex.map(one, keys))
