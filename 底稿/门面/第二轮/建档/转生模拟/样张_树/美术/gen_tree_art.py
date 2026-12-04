#!/usr/bin/env python3
# 前半生·一棵树（12-04）：出生地一处一张、养大人家一种一张小画，画法照沉浸人生那一批（gen_life_now.py，gen_art.py 的 PLATE，故事书小插图、剪纸色块）。
#   CODEX_HOME=C:/Users/waitl/.codex_b python -X utf8 底稿/门面/第二轮/建档/转生模拟/样张_树/美术/gen_tree_art.py [键… | all | places | orgs]
#   python -X utf8 …/gen_tree_art.py prep [--force]     只把原图处理成 webp（出图时每出一张也会顺手处理）
#   python -X utf8 …/gen_tree_art.py list               列出键，标出哪些还没出
#   WORKERS=3（默认）几张并着跑；REDO=键,键 先把这几张的原图挪进 _redo/ 再重出。
# 原图 底稿/状态栏/comfy/out/门面_前半生树/<键>.png（不进库），已有的跳过，断了重跑接着出。
# 成图 底稿/门面/小样_外壳/assets/bx/tplace_<出生地编号>.webp、torg_<人家编号>.webp（编号不带 o_），照 prep_art.py 的 lifenow_* 那样裁 3:2、横 540、q80。
# 场面是主会话照 树/料/<编号>.md 的「这一处」和人家那一句写的英文。1001 年是魔导和蒸汽的年月（ERA 照 gen_life_now.py），这个世界没有月亮。
import os
import random
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
JD = os.path.normpath(os.path.join(HERE, '..', '..', '..'))          # 底稿/门面/第二轮/建档
sys.path.insert(0, JD)
sys.dont_write_bytecode = True
import gen_art as G  # noqa: E402

ROOT = G.ROOT
OUT = os.path.join(G.COMFY, 'out', '门面_前半生树')
AS = os.path.join(ROOT, '底稿', '门面', '小样_外壳', 'assets', 'bx')
os.makedirs(OUT, exist_ok=True)

ERA = (" The world of this picture is a high-fantasy age of magitech and steam: gas lamps and electric lamps, steam trains, airships, brass instruments,"
       " a guild with a glowing brass disc, the mouth of a vast underground labyrinth. No moon in the sky (this world has no moon), stars only.")
# 试画时 ERA 那一句叫每张都长出井口、公会铜盘和一桌黄铜仪器，补一句只当时代的底色
ERA_NOTE = " These are only the flavour of the age where they fit: do not add a labyrinth mouth, a guild disc or brass instruments unless the scene above names them."
# 野外、林子、地底、海上这类地方，那一个时代的机器只在合适的时候露一点，不硬塞
WILD = " Machines of the age appear only where they belong in this scene, small and far away, or not at all."
# 离城远的地方（真龙的巢、精灵的林子和地底、兽耳的高原和草原……）：试画时洞里长出了列车和摩天轮，这几处干脆不提那个时代的机器
ERA_FAR = (" No moon in the sky (this world has no moon), stars only."
           " This place lies far from the cities and machines of the age: no trains, no airships, no steam engines, no gears, no brass instruments in this picture.")
# 试画时狼耳画成了狼头：兽耳是人的脸和身子，头顶一对兽耳、一条尾巴
BEAST = " Beast-eared folk are people with human faces and human bodies who have animal ears on top of the head and an animal tail; they are never animal-headed."
FEATHER = " Feather-crested folk are people with human faces and human bodies who have a crest of feathers in their hair and small folded wings on the back; they are never bird-headed."
# 试画时龙裔画成了蜥蜴头：龙裔照建档那张族牌，人的脸和身子，两只后掠的短角，颧骨和小臂上几片鳞
DRAGONBORN = (" Dragonborn are people with human faces and human bodies, two short swept-back horns on the head and a few scales along the cheekbones and forearms,"
              " sometimes a scaled tail; they are never lizard-headed or dragon-headed.")
# 试画时有一张自己画了一圈卡框
NOFRAME = (" The scene fills the whole picture edge to edge: no border, no card frame, no ornamental frame around it."
           " No crosses or other real-world religious symbols on spires, banners or robes; holy places here carry stars or a small flame instead.")
# 试画时赛壬画成了鱼尾人鱼：海族照建档那张族牌，人的腿，小臂和耳后有鳍褶、颈侧有鳃纹、身上几片鳞
MERFOLK = (" The sea-born folk have human legs and human faces, thin fin-like frills along the forearms and behind the ears, gill marks on the side of the neck"
           " and a few patches of scales; they never have fish tails.")
DRAGON = " The dragon is a heavy Western dragon with bat-like wings, swept-back horns and plated scales; no mane, no whiskers, no feathery fins."
FAR = {'lake', 'elf_sleep', 'elf_steps', 'elf_rootcleft', 'elf_treegate', 'elf_senxi', 'elf_yuelu', 'elf_lake', 'elf_archive', 'biqiong', 'linshi', 'elf_linling',
       'demon_ls_garden', 'bk_wolf_wind', 'bk_wolf_camp', 'bk_rare_path', 'bk_goat_spring', 'bk_bird_tower', 'bk_bird_kite', 'rockfold', 'shiyuan', 'bk_deer_marsh',
       'bk_deer_linling', 'bk_rabbit_vine', 'bk_dog_ferry', 'bk_dog_watch', 'bk_cat_tent', 'spine', 'dragonborn_warm', 'dragonborn_ink', 'merfolk_undercity',
       'merfolk_saltshore', 'halforc_rut', 'halfling_dome', 'hw_silverdeer',
       # 养大人家
       'nest', 'truedragon_oldcarver', 'truedragon_young', 'legend_pupil', 'notree', 'vow', 'bk_lion_cubs', 'bk_snow_post', 'bk_deer_send', 'bk_bear_store',
       'dragonborn_tracker', 'dragonborn_eggkeeper', 'elf_o_watch', 'elf_o_druid', 'elf_o_vow', 'elf_o_lamp', 'elf_o_half', 'merfolk_song', 'merfolk_boat',
       'hearer', 'salt', 'bees', 'halforc_tanner', 'halfling_brew', 'demon_o_escapee'}

# ---------------- 出生地：一处一张 ----------------
P = {
    # 人类·晨曦
    'jy_baishi': "the white-stone imperial capital of the dawn empire: steep sloping streets of white stone and arcades climbing toward a pale palace on a high terrace above a wide river, gas lamps burning, a clock tower, a tram on a viaduct, tiny children sitting on a broad white stair looking down toward reed shacks far below on the riverbank.",
    'jy_reed': "the lower riverbank of a great white-stone imperial city: a crowded quarter of shacks made from rolled reed mats on stilts along the muddy shore, a steaming soup tent with an old knight's suit of armour hung on its pole, a row of carved stone tablets set into the embankment, barges on the river, the white city rising high on the far bank, children carrying rolled reed mats uphill.",
    'cx_farm': "golden wheat fields of a peaceful farming village in the heartland: a huge old clockwork plough-golem with a great wind-up key in its back walking slowly along a furrow, small children riding on its shoulders, a windmill and thatched cottages, a white city far away on the horizon.",
    'baiyuan': "a knightly city of pale stone towers: griffins resting and stretching their wings in tall open pens beside a wide tilting field with jousting lanes, young squires hurrying through the streets carrying armour and lances, plain pennants flying, a charging knight in the field.",
    'yuejing': "a kingdom built on a vast calm lake: slender white star towers rising straight out of the water, linked by arched bridges, mages on a tower top drawing threads of starlight down from the sky into a glowing sphere, small boats on mirror-still water reflecting the stars.",
    'gaolan': "a mountain city hung from rope bridges across a misty gorge: a sky port of tall mooring masts where airships dock and griffins rest on high perches, weather-vane boards and wind chimes on every house, clouds drifting below the bridges.",
    'lumei': "a city of roses: a round open-air duelling arena crowned with a ring of rose garlands, two fencers crossing slender rapiers tied with embroidered ribbons, rose petals drifting through the air, rose-covered houses and balconies crowded with tiny spectators.",
    'xingguan': "a holy city built in white tiers up a mountainside, a great stair rising to a bright temple with bell towers at the summit, bells swinging; in the lower town at its foot a long line of tiny pilgrims holding lamps waiting through the night.",
    'jinmie': "a dark imperial city: streets laid out like a chessboard paved with black volcanic glass that reflects red and blue electric lamps, electric trams with sparking wires, tall carved stone tablets of law at a crossroads, a great red-lit hall of contracts, factory chimneys under the stars.",
    # 阿卡迪亚
    'ak_ring': "the inner ring of a sleepless city around the mouth of a gigantic round pit that leads down into a labyrinth: huge lift platforms on chains going up and down, cranes and winches on the rim, lamps burning all night, a long wall beside the lifts covered with countless small blank plaques, adventurers coming and going.",
    'ak_alley': "a crooked grey back alley in the lower town of a great labyrinth city: narrow lanes, hanging laundry, hooded figures slipping into doorways, a hidden market of stalls selling glowing crystal fragments that hum with faint rings of sound, one gas lamp, steam rising from a grate.",
    'ak_shed': "the outer ring of a great labyrinth city: patchwork sheds and lean-tos under the city walls, a group of young trainees sitting around an old guide beside a little brazier while he sketches tunnels in the dirt with a stick, the faint glow of the pit and the lift cranes rising beyond the walls.",
    'wall': "a village at the foot of an enormous white stone wall that runs across the land from horizon to horizon, a bell house built into the wall high above with a great bronze bell, an empty old bell platform in the village square below, a sentry on the battlements, the sky darker on the far side of the wall.",
    'cangmai': "terraced wheat fields climbing a hillside in waves, windmills turning on the slope, narrow stone stairs between the terraces, a cottage at the edge of a forest, far mountains, a road winding between two distant realms.",
    'yinfan': "an outer harbour bustling at night: ship masts as dense as a forest, steamships with tall funnels, dock cranes, sailors and porters on the quays, a wide bay glinting silver under the stars.",
    'hedeng': "a small river town with one long street and a wooden bridge: at night many tiny floating candles in little wooden boats drift under the bridge downstream, families leaning over the rail to let them go, a high wooden platform with a bronze gong.",
    # 兽耳
    'lingwei': "a busy hillside market in honey-wine hills: rows of beehive sheds and cellar doors cut into the slope, stalls under bright awnings, fox-eared and rabbit-eared merchants with tails bargaining and clicking abacus beads, jars of honey and casks of mead stacked high.",
    'beastcamp': "a settlement of beast-eared folk outside the walls of a mountain city: round huts and hide tents hung with small bells, a wolf-eared host offering a small dish of salt to a guest at the gate, others leaning close to sniff in greeting, the city's sky port and airships on the cliffs above.",
    'shiyuan': "a lion-eared tribe's great camp on a wide golden grassland: big round hide tents with fringed mane-like edges, tall white stone markers on the horizon, warriors with lion ears and tufted tails beside their horses, children tumbling in the tall grass.",
    'rockfold': "an old village of goat-horned folk built under an overhanging cliff on a high windswept plateau: stone houses stacked against the rock, a mother holding a newborn up into the sunlight at the cliff edge while the village watches, mountain goats on the ledges.",
    'bk_cat_tent': "a caravan of cat-eared travelling merchants camped at night in the honey-wine hills: colourful striped tents raised on wagons, strings of bells on the wagon shafts, cat-eared folk with tails hanging lamps, a road splitting into many roads under the stars.",
    'bk_cat_rope': "the rooftops of a harbour's ropewalk district: long workshop roofs joined in a sea of tiles, coils of rope and drying lines, a cat-eared child leaping from roof to roof carrying a parcel faster than the people in the street below, ship masts beyond.",
    'bk_dog_ferry': "ferry crossings on broad rivers across a grassland of white standing stones: flat ferries poled by dog-eared ferrymen, one ferryman crouching on the bank sniffing the water, wooden landing piers with travellers and carts waiting.",
    'bk_dog_watch': "a wooden watchtower on a grassy hilltop at the edge of honey-wine hills, dog-eared scouts with spears changing guard and blowing whistles into the wind, unwalled villages and vineyards on the slopes below at dusk.",
    'bk_wolf_wind': "an old caravan post enclosed on three sides by towering wind-carved rock walls at the edge of a desert of great dunes, wolf-eared folk in desert cloaks, wind streaming through cracks in the rocks, a camel caravan arriving under the stars.",
    'bk_wolf_camp': "a winter camp of hunting bands crowded into a sheltered valley on a windswept plateau: hide tents and fires, wolf-eared children chasing each other in a little hunting formation, hunters returning with spears, snow-dusted peaks around.",
    'bk_fox_nine': "a waystation where one great road splits into nine roads fanning out across rolling hills, a tall bell pole beside the station gate hung with hundreds of small old bells ringing in the wind, fox-eared couriers arriving at a run.",
    'bk_rabbit_vine': "terraced vineyard slopes at harvest time: rows of grapevines, rabbit-eared villagers of all ages picking purple grapes into baskets, a wine press and cellar doors, a festive hillside.",
    'bk_rabbit_snow': "a snowy hillside town at dusk: skiers at the top, steaming hot spring pools halfway down, and at the foot a lively gaslit street of musicians and dancers, rabbit-eared dancers performing for a crowd.",
    'bk_deer_linling': "a timber camp-town at the edge of a primeval forest, wooden wind bells hanging from the treetops along the forest border, deer-eared folk with small antlers and travellers pausing at the line, the vast ancient forest dark and tall beyond.",
    'bk_deer_marsh': "a misty marshland of linked ponds and reeds: stilt huts of herb gatherers, strips of coloured cloth tied on the reeds marking the paths, deer-eared gatherers poling a flat boat and collecting herbs.",
    'bk_bear_valley': "a northern mining valley buried in deep snow up to the eaves: timber houses and granaries, a mine shaft head where a bear-eared rope keeper sits by a fire brazier holding the safety rope that goes down into the mine.",
    'bk_bird_tower': "a tall stone hawk-whistle tower on a high windy plateau, a feather-crested lookout on top blowing a whistle as great hawks spiral down to land on the perches, another tower far away on the horizon.",
    'bk_bird_kite': "a town on a high cliff where a gale rushes up through a gap in the rocks: at dawn every household flies a tall kite before opening its door, dozens of kites in the sky, feather-crested townsfolk holding the strings.",
    'bk_goat_spring': "a salt spring on a high pasture: a few families boiling brine in big shallow pans over fires, sacks of salt tied with knotted cords, goats grazing, a goat-horned child with a little bell tied on the wrist.",
    'bk_rare_path': "a narrow mountain path on the slopes of a great snowy range, stepping stones through early snow, a snow-leopard-eared courier with a message satchel leaping from stone to stone, far peaks and clouds.",
    # 魔族
    'horn': "a city of horned fire demons carved into a volcanic mountain: a round stone oath ring in a plaza where two horned figures push shoulder to shoulder while a crowd watches, glowing lava channels along the streets, heat shimmer and drifting embers.",
    'rose': "a demon garden city of crimson roses: a flower market of glass greenhouses and rose stalls on the surface, and cut away beneath it a network of lamplit underground root passages where servants, couriers and cloaked night doctors hurry.",
    'bone': "a necropolis city of the bone folk: neat streets lined with small tomb-houses each bearing a carved blank plaque, a great bell made of pale bone hanging in a tall tower, robed skeletal townsfolk going about their errands, pale lamps.",
    'dream': "a dreamlike city of mirrors: bridges of polished mirror over a still black lake, a clinic window where a dream physician tends a sleeping patient, people in the street whose shadows lag a little behind them, soft violet haze.",
    'wingtower': "an enormous black tower rising from a cliff, its sides covered with nests, ledges, balconies and wind sails, bat-winged night demons flying between the levels clipped to safety ropes, painted walkways, only a few lights.",
    'thunder': "an iron fortress-city under a storm: black iron walls and glowing forges, violet lightning crawling over the stone streets, bright white lines painted on the ground that people carefully stay behind, a tall prison keep in the centre.",
    'tide': "a blue castle of the deep-tide demons half sunk in the sea: towers and streets flooding with the tide, boats gliding where streets were, sea serpents and blue-maned sea horses in water stables, a great round tide dial on a tower showing only stylised waves and plain tick marks, no crescent and no moon symbol on it.",
    'demon_horncave': "warm rock caves carved inside a volcanic mountain, a busy grey market street running along their outer edge, horned fire-demon folk with faintly glowing skin, a public bathhouse with a pool of cool water steaming in the warm air.",
    'demon_rosefarm': "rows of identical small cottages outside long glass greenhouse belts full of roses, families tending flowers and rolling wine barrels, the air full of petals, a distant crimson palace on a hill.",
    'demon_bonecraft': "a street of bone-craft shops in a necropolis: bone-setters and bone-polishers with only carved blank plaques over the doors, a skeletal customer having a joint repaired at a workbench, neighbours leaning out of the windows to chat across the street.",
    'demon_sleepinn': "a quiet street of inns for sleeping, their hanging signs shaped like stars and clouds, weary adventurers with heavy packs walking in, soft violet light, mirror towers of a dreamlike city beyond.",
    'demon_lownest': "the lowest levels of a black winged tower in a cliff: nests in cliff cracks, painted yellow walkways passing the doorways, bat-winged demons with bandaged wings resting, others flying high above.",
    'demon_kin': "a quarter of family homes right outside the high wall of a thunder prison, families waiting at the great gate as one prisoner walks out free, violet lightning flickering in the clouds.",
    'demon_tidegarden': "a half-flooded garden of a sea castle at low tide: herb beds on wet terraces, serpent-tailed herbalists, a stable of sea beasts in a lagoon, boats moored along a dripping street.",
    'demon_ls_seal': "a quiet lane of old stone houses behind a royal quarter, two streets away from a great red-lit hall of contracts with a round window, an elder with long pointed ears whose eyes glow faintly in the shadow of a doorway.",
    'demon_ls_east': "a small half-timbered town in the eastern lands, an ordinary house where an elf-looking family lives quietly, neighbours chatting at the doorstep, a chapel spire and green fields.",
    'demon_ls_garden': "a nameless hidden garden deep in misty western mountains: terraces of strange flowers and herbs among pines, a lone gardener with pointed ears kneeling to plant, no path leading in.",
    # 精灵
    'biqiong': "an elven royal court growing up the trunk of a colossal ancient silver-barked tree: halls and galleries among its branches linked by woven walkways, soft globes of light, slender pointed-eared figures, a herd of softly glowing silver deer in a glade below.",
    'linshi': "a market at the edge of a forbidden elven forest: stalls and tents outside a great living gate of woven tree roots, elves selling bows and herbs, travellers bargaining, the forest path behind the gate fading into mist.",
    'elf_archive': "an archive inside an elven tree palace: shallow drawers of leaf scrolls in a great hollow of the trunk, a woven vine bridge beneath, an elf wiping resin from their fingertips before lifting a scroll.",
    'elf_sleep': "the edge of a sacred grove where ancient trees sleep: enormous roots like walls, no road signs, elves in green guarding a gate in the roots, a faint glow along the roots.",
    'elf_envoy': "a single young tree planted at the foot of a great city's second wall, a tent beneath it where an elven envoy lives, curious townsfolk passing by, the city's lift cranes in the distance.",
    'elf_lake': "a warm great lake in a forest at night: softly glowing leaf-boats drifting on the water, floating houses moored to tree roots, wood elves fishing from the roots.",
    'elf_bough': "the highest branches of a sea of forest bordering a high plateau: elven houses in the treetops, yaks grazing outside a boundary post, an airship passing over the canopy guided by an elf reading the wind.",
    'elf_linling': "a forest slope hung with a ring of wooden wind bells; when the wind rings them townsfolk stop talking; at the forest edge a gate of living roots, guarded by an elf.",
    'elf_senxi': "a clearing deep in an elven forest where a small village is allowed to live: at dawn, in morning mist, someone ringing a row of nine wooden bells one by one at the edge of the clearing.",
    'elf_yuelu': "a night market in the forest: lamplit stalls in a clearing, elves standing in the shadow beyond the light and reaching only their hands into the light to offer bows and potions, silver dew beads forming on the cloth.",
    'elf_steps': "a colossal cavern into which the roots of a giant forest hang down, a stone staircase carved spiralling down around a root, lit only by glowing mushrooms, dark elves on the top steps near a gate in the roots.",
    'elf_rootcleft': "deep among the roots of a giant silver tree underground: mushroom gardens glowing in the crevices, water dripping from roots into a well, dark elves tending mushrooms and mixing potions by mushroom light.",
    'elf_treegate': "doors grown into the root bases of giant trees in a deep forest, one door open for market day, dark elves and forest elves trading goods, root tunnels leading down into the earth.",
    'elf_atone': "a broad grand stair in a holy city of white stone: on one side a hospital with white candles, on the other a stern house of atonement, a line of dark-elf families queuing for work at a desk.",
    'elf_wax': "valleys below a holy city where great cauldrons boil wax over fires, white candles drying on racks, dark-elf families at work, their little houses glowing with white candles at night.",
    # 矮人
    'forge': "a dwarven underground metal city that breathes: a long street lined with giant turning gears, pistons and pipes venting white steam, apprentice workshops with glowing forges, short bearded dwarves carrying tools, lava light from below.",
    'dwarf_stair': "a vast staircase spiralling deep into a dwarven underground city, cold lamps that glow without flame hanging at intervals, a procession of dwarves carrying lamps of real fire down the stairs.",
    'dwarf_cliff': "stone houses on ledges beside a gigantic cliff of a thousand thundering waterfalls, dwarves signalling to each other with flags and hand bells, mist and spray everywhere.",
    'dwarf_duilu': "a long street over a mountain ridge, forges blazing on both sides facing each other, dwarves hammering on one side and humans on the other, sparks crossing the street.",
    'dwarf_rune': "a great stone council hall whose walls are carved with endless rows of abstract rune patterns, dwarven scribes carrying thick books, warm forge light from below.",
    'dwarf_well': "the deepest level of a dwarven city beside a river of molten lava: rope bridges glowing red in the heat, clan mine shafts each with its own carved gate, dwarven miners with lamps.",
    'dwarf_tiepu': "a mining town beneath a rust-coloured iron waterfall: wooden ore-washing troughs, a shift-bell tower, dwarven miners and adventurers lining up at a mine entrance.",
    'dwarf_xinghuan': "the outer ring of a magitech city of floating rings and spires: crowded workshops, gnome inventors with strange brass contraptions, a dwarf carving glowing runes into a metal plate.",
    # 龙裔、真龙
    'spine': "a dragonborn cliff village carved into the foot of a colossal snowy mountain range shaped like a sleeping dragon's spine: snowy stone stairs, a tall stone stele carved with vows, horned and scaled villagers, a child reciting before an elder.",
    'dragonborn_warm': "a warm valley below the snow line where hot springs send up white steam, cottages of retired dragonborn wall guards with horns and scales, children playing in the warm streams, frozen peaks all around.",
    'dragonborn_ink': "a mountain cliff struck by lightning more than any other, black-scaled dragonborn whose scales shimmer blue standing on a ledge as lightning strikes, a cliff village, roiling storm clouds.",
    'dragonborn_post': "a dragonborn outpost at the foot of the highest wall of a great city: a stone landing platform for dragons on its roof, empty and swept clean, one dragonborn sweeping it with a broom, the city spread below.",
    'dragonborn_grotto': "great stone grottoes beneath a mountain palace: homes carved inside the rock with warm lamps, dragonborn families, airships moored at the cave mouth.",
    'dragonborn_keep': "an old fortress on top of an immense white stone wall, a Western wyvern perched on the battlement, iron-grey scaled dragonborn keepers feeding it from a bucket.",
    'lake': "inside a vast wind-carved cavern under a mountain lake, the colossal sleeping flank of an ancient wind dragon king curling like a mountain range, gusts spiralling through the cavern, and among scattered old eggshells one small dragon egg cracking open with light.",
    # 半身人
    'halfling_dome': "a green hillside covered with round grassy domes of halfling burrow houses with round doors, each door hung with cart bells, beehives and vegetable gardens.",
    'halfling_xuezhen': "inns carved into caves around a steaming underground hot spring, low narrow cave doors, a big armoured adventurer taking off armour outside before ducking in, halflings serving.",
    'halfling_cart': "a great covered wagon on a southern highway, a long scroll ledger hanging inside, cart bells ringing in the wind, a halfling family riding inside among the cargo.",
    'halfling_depot': "a row of crowded warehouses inside a city wall, a big blackboard covered in chalk smudges at the door, halfling merchants weighing goods on scales.",
    'halfling_palace': "the lower floor of a vast palace kitchen: halfling scullions peeling vegetables and scrubbing pots, while on the upper gallery chefs plate a royal banquet.",
    'halfling_shengtang': "three white stone domed kitchens beside a holy temple, a huge copper cauldron over a sacred fire, halfling cooks ladling soup.",
    # 半兽人
    'halforc_gate': "a fortress town guarding a stone canyon, its huge old gate taken from somewhere else with abstract carvings on the lintel, tusked half-orcs coming and going.",
    'halforc_rut': "a stone valley floor with two ancient wagon ruts so deep they are taller than a person, half-orc children playing inside them, hide scrolls drying on racks.",
    'halforc_fort': "a dark fortress whose walls look like broken sword blades, an outer ring of barracks and armour repair workshops, half-orc auxiliaries at work.",
    'halforc_thunder': "the outer town of an iron thunder prison: barracks, a smithy street ringing with hammers, family homes, violet lightning crawling on the flagstones, white lines painted on the ground.",
    # 人类·东边
    'he_works': "the southern workshop district of a white imperial capital before dawn: forges glowing red and magic lamps, a steam whistle, a freight rail line running past apprentice dormitories, a cooling canal steaming.",
    'he_whitedeer': "a post station on a plains highway: medicine wagons and courier horses resting, and at night white deer walking in a line along the road lit by crystal lamps.",
    'he_bellvalley': "a valley with white stone quarries on one side and vineyards along a pilgrim road on the other, a small chapel bell tower ringing, quarrymen and singing pilgrims.",
    'he_silverlake': "a fishermen's street on the south shore of a silver lake: drying nets on wooden racks reaching right up to the back windows of a theatre and taverns, an astrology tower across the water.",
    'he_bailu': "a book fortress of layered tiers spiralling around an ancient tower, flocks of loose book pages flying back to the tower windows like birds, a lane of bookstalls and binderies below.",
    'he_dye': "a dyers' riverbank outside a rose city: drying racks hung with long silks in a few soft muted dye colours that stay gentle within the cool palette, the river tinted dusky blue in one stretch and faded rose in another, rose gardens.",
    'he_ironguard': "a military town beside flower fields and watchtowers: flower carts with iron-plated sides lining the street, ready to lock together into a barricade, an alarm bell tower.",
    # 人类·井那边
    'hw_wuling': "a post town on a cliff: dense morning fog up to the cliff's waist, an old stone platform hung with four bells, caravans emerging from the fog in the afternoon.",
    'hw_yunjie': "a mountain merchant street of stone stairs descending the slope, shops hung with wind chimes, a wind mages' guild with open doors, gliders soaring in the sky.",
    'hw_xuege': "a snowy city on a northern mountainside: ski slopes at the top, steaming hot spring pools halfway down, snow melting on warm roofs.",
    'hw_numvil': "a village of contract folk west of a boundary stele: plain identical houses each with a small blank plaque, soldiers' wheat fields an arrow's flight beyond, a great wall in the distance.",
    'hw_huilu': "a workshop town of furnaces lined along a river of ash, at night a great glowing orichalcum furnace burning dark gold like an eye, workers silhouetted.",
    'hw_zhaixing': "a fairground town in an old quarry pit: the empire's biggest wheel turning on the rim, an electric tram arriving, candy and fried dough stalls, crowds.",
    'hw_clock': "the noisiest district of a labyrinth city: a great clock tower whose round face has only plain tick marks and no numerals, a huge board of wooden tiles flipping over, guild halls and a court, crowds of adventurers.",
    'hw_upper': "a clean upper-ring street right next to the labyrinth pit: houses with glass windows, swept cobbles, well-dressed adventurers showing round seal medallions.",
    'hw_pilgrim': "an inn at a broken gate in a great white wall: warm yellow gas lamps on the east side, red and blue tube lights on the west side, pilgrims and old soldiers gathering.",
    'hw_bellvil': "a bell-founding village at the foot of mountains: molten bronze poured into a bell mould, a great alarm bell being hoisted, cold ghostly lights drifting far beyond a long wall.",
    'hw_silverdeer': "a village at the edge of a silver-leaved forest in autumn, a herd of glowing deer walking along an old road at night, an elven hunting ground beyond.",
    'hw_bluebay': "a fishing village on a bay with lighthouses on the headlands, ships passing, and at low tide an ancient stone road emerging from the water.",
    # 海族
    'barge': "a long cargo barge on a wide great canal, a crew of a dozen tending ropes, cargo bundles stamped with red seals, sea-born crewmen with fin frills, canal locks and towns on the banks.",
    'merfolk_saltshore': "salt pans on the south shore of a red salt inland sea, families of red-scaled sea folk raking salt, little boats paddling between the pans.",
    'merfolk_starbridge': "a stone bridge across the sea revealed at low tide between islands, starry dust glowing in its cracks all the way to a labyrinth island, a tide watcher knocking on the planks.",
    'merfolk_shipdoc': "a narrow street of ship doctors beside a fish market, sea-born apothecaries with fin frills mixing remedies, harbour masts beyond.",
    'merfolk_undercity': "the underwater half of a sea castle: flooded streets where doors and windows are swum through, blue phosphorescent light floating in the water, deep-sea folk swimming.",
    # 提夫林
    'tiefling_ash': "a grey market street in a volcanic horn city: a tiefling fire mage at a weapon modification stall with sparks flying, horned customers waiting.",
    'tiefling_navy': "a supply street outside a naval harbour behind three iron chain water-gates, warships moored, tiefling shipwrights and serpent-tailed helmsmen.",
    'tiefling_sand': "a long beach of black obsidian sand by a warm sea, a train emerging from barren hills, at the sunset bell crowds gathering to watch the sun sink into the sea.",
    # 别处
    'elsewhere': "an ordinary small market town of the age: a cobbled square with a fountain, a notice board, gas lamps, half-timbered houses, people of many kin going about their day, a steam train passing on a viaduct beyond.",
}

# ---------------- 谁把你养大：一种一张 ----------------
O = {
    'plain': "an ordinary family home at supper time: a father coming home from work with his tools, a mother setting bowls on the table, children gathering around, a warm hearth, a window onto the evening street.",
    'legend': "a small child sitting on a doorstep at dusk beside a parent seen only as a tall cloaked silhouette whose shadow stretches over the hills into the shape of a giant warrior holding a great weapon, crowned with stars, the house itself humble.",
    'legend_pupil': "an ancient hero in a weathered cloak carrying a foundling child on their back through a snowy mountain pass, a great old sword strapped beside, footprints in the snow, a distant warm window.",
    'dolan': "an old wandering martial artist in a travelling coat staying the winter with a family, demonstrating a stance to a child in the snowy yard, his pack and staff leaning by the door.",
    'fallen': "a faded, nearly empty manor room: peeling wallpaper, one heirloom ornate sword left hanging on the wall, a child gazing up at it.",
    'knight_third': "a knight's manor yard: the eldest son receiving a sword from his father before the household, a younger child watching from behind a pillar holding a wooden sword.",
    'merchant': "a merchant house shop counter with brass scales and an abacus, crates and parcels, a child on a stool clicking abacus beads, a parent greeting travellers.",
    'guild_counter': "beneath the long brass counter of a grand adventurers' guild hall, a toddler taking first steps among boots, adventurers leaning on the counter, a stout dwarf clerk handing out forms, a glowing brass disc.",
    'list_wall': "a child standing before an enormous wall covered with countless small blank plaques beside a labyrinth pit, laying a small flower at the base, adventurers descending in lifts behind.",
    'well_found': "at the edge of a lift shaft beside the labyrinth pit, an adult picking up a small child, a walking staff lying beside the child, lift chains and lamps.",
    'orphanage': "a long dining table in an orphanage hall crowded with noisy laughing children of many kin, a matron serving stew, a window onto the city.",
    'crew': "an adventuring party's campfire: a young child in the middle surrounded by a warrior, a mage, an archer and a healer, each showing a skill, everyone laughing, packs and weapons around.",
    'saint': "inside a great cathedral, a small child standing in seven beams of light from seven tall windows, white-robed priests kneeling around.",
    'candle': "the lower town of a holy city at night: a child helping temple attendants carry a stretcher, a warm bowl of soup waiting at the back door of a hospital kitchen.",
    'contract': "a contract-folk quarter of a dark imperial city: a child with a small primer book hung on a string around the neck, a public school where children repair an electric lamp, trams outside.",
    'number': "a necropolis city: a child trimming a lamp wick for a robed skeletal neighbour and listening to the strokes of a great bone bell, small blank plaques on the tomb-houses.",
    'ring_edge': "a horned child crouching at the edge of a stone oath ring, watching a fighter get pushed out, stand up again and dust off, embers in the air.",
    'soup': "a soup tent on a riverbank steaming, an old knight's suit of armour hanging on the tent pole, an old knight ladling soup to a queue of poor children.",
    'plough': "a huge old clockwork plough-golem standing in a wheat field, a child riding on its shoulder, a parent winding its back with a big heirloom key.",
    'abacus': "a fox-eared merchant clicking an abacus at a market stall and slipping a coin into a small candy jar held by a fox-eared child.",
    'bees': "beehive sheds on a flowering hillside, beekeepers in veils gathering a swarm, a child watching the bees with a jar of honey.",
    'bells': "a courier family's relay on a long road: a runner with bells on the belt handing a message satchel to the next runner, who heard the bells from far away.",
    'salt': "the entrance of a beast-eared clan's tent: a child receiving a small dish of salt from a clan elder while the clan gathers around.",
    'notree': "a child outside a living gate of roots at the edge of an elven forest on a festival night, a glowing silver deer walking toward the child out of the trees, elves watching.",
    'vow': "a dragonborn child standing before a tall stone stele carved with vows in a snowy cliff village, reciting with a hand on the chest, elders listening.",
    'forgekin': "a dwarven forge: a child hammering scrap iron on a small anvil beside a big pile of hammered scrap, a parent at a great anvil working fine metal.",
    'shipboy': "a child standing sure-footed on the deck of a ship at sea, the family working the sails and ropes, a coastal town far away.",
    'wallvet': "inside a village home at the foot of a great wall: an old soldier's shield hanging above the hearth, a grandfather telling stories to a child.",
    'nothing': "a plain child sitting alone on a step while other children play with little sparks of magic, but above the lonely child two faint stars quietly shining.",
    'sickly': "a child in a bed in a white hospital ward surrounded by medicine bottles, healers who know the child well, a window.",
    'hearer': "a child kneeling with an ear pressed to the ground, faint glowing ripples and veins of light running underground, echoes visible as rings.",
    'twin': "two children of the same age standing back to back at a crossroads, one holding a sword and one holding a book, two roads diverging.",
    'nest': "a young dragon hatchling curled on the flank of a colossal sleeping dragon king in a windy cavern, a dragonborn visitor bringing a basket of fresh fish.",
    'bk_lion_cubs': "a heap of lion-eared children tumbling together in a winter camp tent, a great maned warrior chief sitting cross-legged combing a child's hair.",
    'bk_snow_post': "a mountain courier family's home in a snowy pass: a message satchel hanging on the wall with an old undelivered letter in its innermost pocket, a snow-leopard-eared parent packing for the road.",
    'bk_deer_send': "at the forest edge a deer-eared elder bidding farewell to a traveller setting off down the road, the family standing by holding a lamp.",
    'bk_rabbit_big': "a big crowded family supper of rabbit-eared folk: many children and elders around a long table, a big pot almost empty, a small child last in line holding an empty bowl.",
    'bk_bear_store': "a snow-covered granary in winter: a bear-eared family dozing by a hearth, one keeper awake guarding the granary door with a lamp.",
    'bk_fox_story': "a fox-eared storyteller at a campfire telling a tale to an enthralled crowd, pausing to drink with a hand held out for a coin, a fox-eared child beside.",
    'bk_wolf_tail': "a family of wolf-eared rescuers climbing out of the labyrinth pit carrying an injured adventurer on their backs, a child at the very rear of the line holding a lamp.",
    'bk_cat_street': "a narrow lively street where a cat-eared child eats at one doorway and naps at another, neighbours of many shops watching over.",
    'demon_o_patrol': "as an alarm sounds, the whole volcanic city flees toward the leeward side, while one horned father in heavy boots walks the other way toward a glowing fire-vein well, a child watching from a window.",
    'demon_o_rootfolk': "an underground root passage beneath a rose garden city: a father courier running with a sealed letter, a mother in a servant's apron carrying a tray, a child following with a lamp.",
    'demon_o_bonesmith': "inside a bone-setter's shop: a grandfather craftsman repairing a skeletal customer's arm, a child sweeping white bone dust with a broom.",
    'demon_o_ghosthorse': "a child with a ghostly warhorse of pale bone standing loyally beside, a tall memorial bell tower behind, a mother's cloak laid over the saddle.",
    'demon_o_innkeep': "the quiet hall of an inn for sleeping: a child stuffing cotton into the doorbell, travellers asleep in curtained alcoves, soft violet light.",
    'demon_o_redeem': "a family's small house right beside a tall prison wall crackling with violet lightning, a mother and child standing at the gate waiting.",
    'demon_o_stable': "a stable of sea beasts in a lagoon: a family training blue-maned sea horses, a child feeding one.",
    'demon_o_escapee': "an old grandmother with pointed ears and softly glowing eyes telling a child stories by a fire, a ruined altar far behind under storm clouds.",
    'demon_o_soldier': "a horned soldier father with a red stripe on his shoulder and an iron prosthetic arm saying goodbye to his child at the door, a contract scroll in hand.",
    'dragonborn_eggkeeper': "a dragonborn family in a cave home murmuring to an empty nest of soft furs where an egg once lay, a child listening.",
    'dragonborn_tracker': "a dragonborn hunter and child tracking through mountain woods, following faint glowing traces of a wyvern.",
    'dragonborn_merc': "a mercenary band's campfire at night, a dragonborn father with slit-pupil eyes keeping watch at the edge of the firelight, the band sleeping, a child by the fire.",
    'dragonborn_flyer': "on a great white wall battlement, a dragonborn family carrying a food bucket to a wyvern in its bay, the wyvern turning its head to greet them.",
    'dragonborn_cloak': "a child wrapped entirely in a big hooded cloak walking with a parent through a market, only a small wing tip and tail poking out.",
    'dwarf_lampkeep': "a dwarf family on a long underground stair trimming the wicks of cold lamps that glow without flame, a child carrying the oil can.",
    'dwarf_scribe': "a dwarven scribe family around a big table of thick ledger books, copying carefully, a child grinding ink, a discarded page on the floor.",
    'dwarf_noforge': "a young dwarf in a crowd of dwarves showing calloused hands instead of answering a question, a cold dark hearth behind.",
    'dwarf_cartfam': "mine carts on rails climbing out of a mountain gate, a dwarven family driving a cart, the child riding on top.",
    'dwarf_merc': "dwarven mercenaries guarding a rope platform on a cliff, one off duty leading a child by the hand to the mess hall.",
    'elf_o_watch': "an elven forest watch camp in the treetops, a child learning to balance on a branch, archers on lookout.",
    'elf_o_druid': "a druid circle of standing stones in the forest, wild beasts approaching on their own, an elf child with a fox.",
    'elf_o_vow': "an elf family with hands laid on a huge ancient root cracked long ago, sworn guardians, glowing patterns along the root.",
    'elf_o_lamp': "dark elves carrying mushroom-light lamps into the deep roots, one figure going further into the dark, the family singing softly to the roots.",
    'elf_o_half': "a half-elf child between two parents, an elf and a human: around the elf parent falling leaves hang still in the air, around the human parent the leaves fall normally.",
    'elf_o_gray': "a family on an underground stair whose eyes glow faintly in the dark, a white holy city above.",
    'halfling_ladle': "a caravan camp: a halfling family cooking in big pots over a fire for the whole caravan, travellers lining up with bowls.",
    'halfling_quill': "a halfling family in a hospital scriptorium trimming goose quills and writing records, a child sharpening quills, white candles on the shelves; no cross emblem and no banner with a symbol anywhere.",
    'halfling_long': "a long caravan of great covered wagons each drawn by a team of draught horses (no steam engine) on the highway, a halfling driver glancing at a pile of cargo to weigh it by eye, a child on the box seat.",
    'halfling_tentlamp': "a caravan wagon at night with a brass lamp holding a white candle on its front, wounded travellers carried under the lamp, a halfling family tending them.",
    'halfling_brew': "behind a halfling burrow house: an orchard, beehives and a cellar of mead barrels, a family waiting patiently.",
    'halforc_scroll': "a half-orc family keeping lineage records on scrolls of tanned hide in a smoky room, writing with a red-hot bone needle, a child watching.",
    'halforc_tanner': "tanning pits and drying racks of hides by a road, a half-orc family scraping hides, a child carrying water.",
    'halforc_aux': "a half-orc auxiliary family in fortress barracks, a line of supply wagons arriving with grain sacks.",
    'halforc_redeem': "a half-orc family moving into the outer town of an iron prison city with a cart of belongings, a relative in a labour gang walking by.",
    'halforc_porter': "half-orc porters carrying baskets of wheat down a long stone stair on terraced slopes, a child with a small basket.",
    'he_junhu': "a soldier's household: an old breastplate hanging by the hearth, a child polishing it until it shines like a mirror, a pickle crock weighted with an iron cannonball.",
    'he_proxy': "a duellist's home in a rose city: a wardrobe of white duelling shirts, a child sitting on a crate full of bandages and old gauntlets, the father fencing on a stage seen through the window.",
    'he_shadow': "on a lakeshore of mirror-still water, two parents roped together walking down a stone stair into a shimmering mirror mist, one holding up a lantern and watching the other, the other writing in a notebook as they go; up on the shore in a lit cottage window a child bent over a book, memorising.",
    'he_scribe': "a family of scribes around a long table copying books, grinding ink until it shines like a mirror, a child at the end of the table.",
    'he_atone': "a family living outside the wall of a holy court of atonement, the mother hauling stones inside, a child listening to the roll-call bell.",
    'he_medic': "a travelling medicine wagon of a temple healer on the road, herbs hanging, a child handing a bottle to the mother tending a wounded traveller.",
    'hw_air': "an airship workshop hangar: gnome and human craftspeople repairing an airship hull, a child among crystal cases, cables and wrenches.",
    'hw_conscript': "a human soldier father with a red stripe on his shoulder leaving home under contract, the family at the door, a train waiting.",
    'hw_lamp': "a father carrying a ladder to repair a street lamp at dusk in a dark imperial city, a mother at a railway signal box, a child holding the toolbox.",
    'hw_ropers': "rope-tying families at the edge of the labyrinth lift shaft, tying ropes for descending parties, a child learning knots.",
    'hw_bellhouse': "inside a bell house on a great wall: a great alarm bell with two ropes, one hanging on each side, a family keeping one rope, a child holding it.",
    'hw_redline': "a small knightly family in the hills: a young man returning from a year on the wall, binding a red thread around the fletching of an arrow.",
    'merfolk_conch': "a sea-born family's house with a white conch shell hanging by the door, an elder singing old songs, a boat on the shore.",
    'merfolk_boat': "a sea-born scaled family proudly repairing their own boat on the beach, every patched plank.",
    'merfolk_song': "a siren family of sea-born singers standing on the rocks of a narrow strait at dusk, singing with lifted arms so that a ribbon of glowing song guides a ship safely between the rocks.",
    'merfolk_diver': "a deep-sea work crew descending into an underwater ruin in brass diving suits, a child on the boat above waiting.",
    'merfolk_stable': "a tidal stable in an undersea city: blue-maned sea horses, a child humming to calm one.",
    'tiefling_o_wellborn': "a human family beside the labyrinth pit with a baby who has small horns, the parents surprised but loving.",
    'tiefling_o_artillery': "an artillery battery on a wall: a tiefling mother aiming a rail cannon, red stripes on her shoulders, her crew loading fastest.",
    'tiefling_o_tinker': "a tiefling fire mage father at a weapon tinkering stall, sparks flying, a child handing him tools.",
    'tiefling_o_shipwright': "a shipyard behind iron chain water-gates: a tiefling mother building a warship hull, a child carrying scrap wood.",
    'truedragon_oldcarver': "an old dragonborn carving marks on a cavern wall to record windless days, feeding fish to a dragon hatchling.",
    'truedragon_young': "a young apprentice and a dragon hatchling of similar size sitting together in a windy cavern, curious about each other.",
}

# 原来有沉浸人生那一张图的几处，排在最后
HAS_LIFENOW = ['jy_baishi', 'gaolan', 'xingguan', 'jinmie', 'ak_ring', 'cangmai', 'yinfan', 'hedeng']
WILD_PLACES = {'shiyuan', 'rockfold', 'bk_wolf_wind', 'bk_wolf_camp', 'bk_rabbit_vine', 'bk_deer_linling', 'bk_deer_marsh', 'bk_bear_valley', 'bk_bird_tower',
               'bk_bird_kite', 'bk_goat_spring', 'bk_rare_path', 'bk_dog_ferry', 'bk_dog_watch', 'bk_cat_tent', 'demon_ls_garden', 'biqiong', 'linshi', 'elf_archive',
               'elf_sleep', 'elf_lake', 'elf_linling', 'elf_senxi', 'elf_yuelu', 'elf_steps', 'elf_rootcleft', 'elf_treegate', 'dwarf_cliff', 'dwarf_well', 'spine',
               'dragonborn_warm', 'dragonborn_ink', 'lake', 'halfling_dome', 'halforc_rut', 'merfolk_saltshore', 'merfolk_starbridge', 'merfolk_undercity', 'hw_silverdeer',
               'he_whitedeer', 'he_bellvalley', 'cx_farm', 'tide', 'demon_tidegarden'}
WILD_ORGS = {'legend_pupil', 'notree', 'vow', 'nest', 'bk_lion_cubs', 'bk_snow_post', 'bk_deer_send', 'bk_bear_store', 'bk_fox_story', 'dragonborn_tracker', 'dragonborn_eggkeeper',
             'elf_o_watch', 'elf_o_druid', 'elf_o_vow', 'elf_o_lamp', 'elf_o_half', 'halfling_brew', 'halforc_tanner', 'merfolk_boat', 'merfolk_song', 'merfolk_conch',
             'truedragon_oldcarver', 'truedragon_young', 'bees', 'salt', 'shipboy', 'twin', 'hearer', 'nothing', 'legend', 'dolan', 'abacus', 'demon_o_stable'}

def scene(k, v, wild):
    era = ERA_FAR if k in FAR else ERA + ERA_NOTE + (WILD if wild else '')
    extra = (NOFRAME + (BEAST if '-eared' in v else '') + (FEATHER if 'feather-crested' in v else '')
             + (DRAGONBORN if 'dragonborn' in v and k != 'dragonborn_cloak' else '')
             + (MERFOLK if any(w in v for w in ('sea-born', 'siren', 'sea folk', 'deep-sea folk')) else '') +(DRAGON if 'dragon king' in v or 'dragon hatchling' in v or 'dragon egg' in v else ''))
    return G.PLATE + v + era + extra


J = {}
for k in P:
    J['tplace_' + k] = scene(k, P[k], k in WILD_PLACES)
for k, v in O.items():
    J['torg_' + k] = scene(k, v, k in WILD_ORGS)
# 有沉浸人生图的那几处挪到养大人家后头
_late = ['tplace_' + k for k in HAS_LIFENOW]
J = {k: J[k] for k in [k for k in J if k not in _late] + _late}


def webp(key, force=False):
    """照 prep_art.py 的 card(k, 540, ratio=2/3, q=80)：裁 3:2，横 540。"""
    from PIL import Image
    src = os.path.join(OUT, key + '.png')
    dst = os.path.join(AS, key + '.webp')
    if not os.path.exists(src) or (os.path.exists(dst) and not force and os.path.getmtime(dst) >= os.path.getmtime(src)):
        return False
    im = Image.open(src).convert('RGB')
    W, H = im.size
    ratio = 2 / 3
    th = min(H, round(W * ratio))
    tw = round(th / ratio)
    im = im.crop(((W - tw) // 2, (H - th) // 2, (W - tw) // 2 + tw, (H - th) // 2 + th)).resize((540, 360), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=80, method=6)
    return True


def one(key):
    prompt = J[key]
    stem = os.path.join(OUT, key)
    if os.path.exists(stem + '.png'):
        webp(key)
        print('已有', key, flush=True)
        return True
    for n in range(4):
        t0 = time.time()
        try:
            r = G.PLATE_REF()
            G.gen(stem, prompt + G.CARD_STYLE + G.F.WEST_PLAIN + G.F.CLEAN + G.NOFACE, refs=r)
            webp(key, force=True)
            # Codex 偶尔多画一张，只留头一张
            for extra in [stem + '_%d.png' % i for i in range(2, 6)]:
                if os.path.exists(extra):
                    os.makedirs(os.path.join(OUT, '_extra'), exist_ok=True)
                    shutil.move(extra, os.path.join(OUT, '_extra', os.path.basename(extra)))
            print('好了', key, '%ds' % (time.time() - t0), flush=True)
            return True
        except Exception as e:
            msg = str(e)[:200]
            log = stem + '.log'
            tail = open(log, encoding='utf-8', errors='replace').read()[-600:] if os.path.exists(log) else ''
            limited = any(w in tail.lower() for w in ('usage limit', 'rate limit', 'quota', '429', 'too many'))
            wait = (600 if limited else 30) * (n + 1) + random.randint(0, 30)
            print('失败', key, '第%d回' % (n + 1), msg, '额度' if limited else '', '等%ds' % wait, flush=True)
            time.sleep(wait)
    return False


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['list']:
        miss = [k for k in J if not os.path.exists(os.path.join(OUT, k + '.png'))]
        print('一共', len(J), '还没出', len(miss))
        print(' '.join(miss))
        sys.exit(0)
    if args[:1] == ['prep']:
        n = sum(webp(k, force='--force' in args) for k in J)
        print('webp', n)
        sys.exit(0)
    if args == ['all']:
        keys = list(J)
    elif args == ['places']:
        keys = [k for k in J if k.startswith('tplace_')]
    elif args == ['orgs']:
        keys = [k for k in J if k.startswith('torg_')]
    else:
        keys = [k for k in args if k in J]
    for k in [x for x in os.environ.get('REDO', '').split(',') if x in J]:
        p = os.path.join(OUT, k + '.png')
        if os.path.exists(p):
            os.makedirs(os.path.join(OUT, '_redo'), exist_ok=True)
            shutil.move(p, os.path.join(OUT, '_redo', '%s_%d.png' % (k, int(time.time()))))
    if not keys:
        print('键：', ' '.join(J))
        sys.exit(0)
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', '3'))) as ex:
        res = list(ex.map(one, keys))
    print('这一回', len(keys), '张，成', sum(bool(r) for r in res), '张', flush=True)
