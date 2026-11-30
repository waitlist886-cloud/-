#!/usr/bin/env python3
# 11-30 月银纪 43 条主线扩写，Gemini 每条新起了一个上台的对手。这里写其中十六位人形对手的立绘资料，
# 一页一份 cast/<纪>/<页>r.json（照纷争纪 11-22 z1r 那一批的做法）。长相照正文，正文没写的照这一纪风尚和容貌口径补（备注见 说明.md）。
#   python -I -X utf8 底稿/立绘/月银纪对手_11-30/make_cast.py        写文件（重跑会覆盖这十四份）
import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CAST = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'cast')
R = "(on the viewer's left when he faces us)"
L = "(on the viewer's right when he faces us)"

P = []


def add(set_, page, **c):
    P.append((set_, page, c))


# ---------------- 月银纪史诗 ----------------
add('月银纪史诗', 'ge2r', name='科尔温', en='ge2r_corwin', src='月银纪史诗/第二歌_镜中石瞳.md:171', sex='m', tier='man',
    who=("Corwin, royal hunt-chief of the White Reef kingdom, a human man of about forty who looks barely past thirty (a Peak-rank hunter), the island king's sea-beast hunter who secretly wants the crown: "
         "about 185 cm, long-armed and broad-backed, a harpooner's build. Short dark-red hair, cropped close and pushed back by the sea wind. Sharp turquoise eyes, narrow and appraising. "
         "A clearly visible long pale scar slants through his RIGHT eyebrow from the brow down to the cheekbone, cutting a bare gap in the brow " + R + "; his left brow is unmarked. His RIGHT forearm is sheathed in a heavy black-iron vambrace with a glowing blue water-beast core set in it " + R + ". "
         "His weapon is the Tide-Splitter, a heavy war-spear forged from a ship's anchor: a long iron shaft with a broad anchor-fluke blade and a hooked back-spur. Fair skin, the cheekbones reddened by salt wind. "
         "No jewellery except the core vambrace, no glasses. A cold, ambitious, patient air of a man who waits on high rocks."),
    face=("FACE, as in the references: a hard, handsome man's face that looks about thirty, narrow sharp turquoise eyes under dark-red brows, a long pale scar slanting through the RIGHT eyebrow down to the cheekbone, leaving a clear bare gap in that brow " + R + ", the left brow whole; "
          "a straight nose, thin firm lips, a clean-shaven jaw; cheekbones reddened by sea wind; skin shadows a cool tone."),
    build='185 cm, long-armed and broad-backed: a deep chest, heavy shoulders, a lean waist, a spear-thrower\'s arms.',
    palette='dark red and black iron, sea-foam white, deep blue core-light, turquoise',
    casual=("The royal hunt-chief come ashore for a wedding feast: a sleeveless tunic of grey-white sealskin belted with a wide leather belt and a big bronze reef-shaped clasp, a short cloak of white sea-beast hide over the left shoulder, "
            "dark wool leggings bound with thongs, sealskin boots; the black-iron core vambrace on his right forearm glowing faint blue. He holds the anchor-forged Tide-Splitter spear upright in his left hand, its butt on the ground. A cold, measuring look."),
    private=("Alone on his hunting longship at night: the cloak off, a long-sleeved undyed wool tunic laced at the neck, the wide belt with a bone-handled knife, leggings and boots; the core vambrace still on his right forearm. "
             "He holds a small carved bone hunting token turning it in his fingers; a brooding, calculating look."),
    battle=("The White Reef hunt-chief at the kill, wearing the sea-beast he slew: a scale-shirt of overlapping blue-grey tide-serpent scales with a faint wet sheen, the serpent's fanged head worked into a hood thrown back on his shoulders, "
            "the white sea-beast hide cloak, the black-iron vambrace on the right forearm with its water-beast core blazing deep blue and seawater spray curling around it. "
            "He holds the heavy anchor-forged Tide-Splitter spear in both hands, angled down and forward, the anchor blade dripping with a ribbon of cold glowing seawater. Feet planted on wet rock; a ruthless, hungry look."),
    formal=("Before the island king: a long straight-cut tunic of sea-blue wool with a woven white wave border, a white sealskin mantle fastened with a big bronze reef clasp, a twisted bronze arm ring on the left arm, the core vambrace on the right forearm, "
            "polished sealskin boots. He stands straight with his hands loosely clasped in front, the spear absent; a correct, inscrutable look."),
    art=("A low-angle portrait from the chest up, Corwin standing on a high black reef with the sea behind, turquoise eyes looking down at the viewer, the scarred right brow catching the light. "
         "Cold blue light from the glowing core vambrace raised near his face on one side, grey storm light on the other, spray in the air. Foreground blur: a blood-soaked fishing bait-bone and the edge of the anchor blade."),
    gear='极境（约 LVL 110）｜富｜照常｜4档｜白礁国王庭猎首，万兽前照“穿着斩下的兽”写，一身潮鳞蛇鳞衫和白海兽皮斗篷，右臂蓝水曜核玄铁护臂，船锚改锻的裂潮重枪。')

add('月银纪史诗', 'ge4r', name='塔索斯', en='ge4r_tassos', src='月银纪史诗/第四歌_雷纹豹裘.md:133', sex='m', tier='burly',
    who=("Tassos, the king of Brokenhorn city on the northern edge of the dry plain, a human hero-rank warrior of about forty-five who looks about thirty-two, elder brother of a horse-master who fed living men to his horses: "
         "very tall and heavy, about 196 cm, thick-necked and huge in the shoulders. Dark-gold hair worn in several thick warrior braids bound with bronze rings. His RIGHT eye is blind: it has NO iris and NO pupil, the whole eye is clouded an opaque milky white like a pearl " + R + "; only his left eye has a harsh steel-blue iris. The two eyes clearly do not match. "
         "He wears an iron crown of twisted thorns with one empty core socket at the front where a beast-core was gouged out. His weapon is a long-hafted heavy hooked axe. "
         "Fair skin weathered red at the nose and cheeks by plains wind. No other jewellery, no glasses. A brutal, grudging, greedy air."),
    face=("FACE, as in the references: a heavy, broad man's face that looks about thirty-two, a square jaw with dark-gold stubble, the RIGHT eye blind, an opaque milky white with NO iris and NO pupil " + R + ", only the left eye a hard steel-blue with a pupil, the two eyes clearly unmatched; "
          "heavy dark-gold brows, a broken nose, a scornful mouth; skin shadows a warm tone."),
    build='196 cm, massive: a barrel chest, huge shoulders and arms, a thick waist, heavy legs; a giant of a warrior king.',
    palette='dark gold and red copper, rawhide brown, iron black, steel blue',
    casual=("The plains king at a horse fair: a straight-cut tunic of dark red wool, a wide leather belt with a bronze horse-head buckle, a heavy cloak of rough dun-coloured rift-beast hide over both shoulders fastened with a big bronze brooch, "
            "leather trousers bound with thongs, riding boots; the iron thorn crown with its empty core socket on his braided head. He rests the long hooked axe on his right shoulder with one hand. A cold, coveting sneer."),
    private=("In his tent at night: the cloak off, a long-sleeved undyed wool tunic open at the throat, the wide belt, trousers and boots, the thorn crown still on. He holds a horn cup of mare's milk in one big hand; a sullen, brooding look."),
    battle=("The Brokenhorn king riding to the kill, wearing beasts he slew: a red-copper half-armour (a breastplate and one pauldron on the left shoulder) over a scale shirt cut from rift-beast hide that still breathes a thin dust of ochre earth-light, "
            "a cloak of the rift-beast's dun hide with its horned skull as a shoulder-piece, iron bracers, the iron thorn crown on his head with its empty socket. "
            "He swings the long-hafted heavy hooked axe in both hands, its curved blade and back-hook trailing a crackle of brown earth-power. Feet wide, the blind white eye and the steel-blue eye both glaring; a savage roar."),
    formal=("As a king receiving tribute: a long straight-cut robe of dark red wool with a gold-thread border, a wide belt of bronze plaques, the rift-beast hide cloak, twisted gold arm rings on both upper arms, the iron thorn crown. "
            "He stands with both hands resting on the butt of the upright hooked axe in front of him; a proud, menacing look."),
    art=("A portrait from the chest up from slightly below, Tassos turning his head, the milky blind right eye and the steel-blue left eye both on the viewer, the empty socket of the thorn crown dark. "
         "Dusty red dawn light from one side, cold storm grey from the other, black threads of abyss whisper beginning to creep at the corner of his good eye. Foreground blur: a thundering leopard-pelt fringe and a cut rope."),
    gear='英雄（约 LVL 150）｜富｜照常｜5档｜旱原断角城的王，万兽前照穿着斩下的兽，赤铜半甲配裂地兽皮，缺核铁棘冠，长柄重钩斧。')

add('月银纪史诗', 'ge15r', name='兰沃', en='ge15r_lanvo', src='月银纪史诗/第十五歌_日冕之晨.md:124', sex='m', tier='man',
    who=("Lanvo, king of Ochre-Stone city in the north-west of the plain, a human hero-rank king of thirty-eight who looks about twenty-six, the only hero among eleven small kings: "
         "about 188 cm, broad-shouldered and powerful, a rider's build. Short dark-violet hair. Pale violet eyes with a cold glitter. A white scar on his LEFT brow bone, on the viewer's RIGHT side of the picture (his right brow, on the viewer's left, is unmarked); the scar is a short jagged streak of burnt white skin, NOT a symbol or a letter. "
         "He wears an iron crown set with a glowing violet thunder-lord beast-core that he slew alone ten years ago. His weapon is a long heavy halberd. Fair skin. "
         "No glasses, no earrings. A proud, impatient, dangerous air; the whisper of the abyss is loud in his ears."),
    face=("FACE, as in the references: a proud, handsome man's face of about twenty-six, pale violet eyes with a cold glitter under level dark-violet brows, a short jagged white burn scar across his LEFT brow bone; MIRROR CHECK: he faces us, so his left side is on the RIGHT half of the picture: the scar sits above the eye that is nearer the RIGHT edge of the image, and the brow nearer the LEFT edge of the image is clean and unmarked; the scar is plain burnt skin and NOT a symbol; "
          "a straight nose, a hard mouth, a clean-shaven jaw; skin shadows a cool tone."),
    build='188 cm, broad-shouldered and powerful: a deep chest, strong arms, a narrow waist, long legs.',
    palette='dark violet and ochre, storm grey, white lightning, black iron',
    casual=("The Ochre-Stone king on the move: a split riding tunic of ochre-dyed wool with the burnt-in sigil of a forked lightning bolt flickering on the chest, a cloak of storm-wolf hide with a faint purple lightning pattern, "
            "fastened at the shoulder with a cast bronze clasp, leather trousers and tall riding boots; the iron crown with the violet thunder core on his head. He holds the long heavy halberd upright in his right hand. An arrogant, impatient look."),
    private=("In his tent before dawn: the cloak and crown off, the crown held in his left hand, its violet core glowing; a long-sleeved undyed wool tunic laced at the neck, a wide belt, trousers and boots. A restless, haunted look."),
    battle=("The thunder king charging, no steel plate: a coat of overlapping boiled-leather and storm-wolf hide lamellar in ochre and grey, the hide still crawling with faint purple lightning, a storm-wolf pelt cloak, iron-studded bracers, "
            "the iron crown on his head with its violet thunder-lord core blazing and arcs of violet lightning leaping from it. He swings the long heavy halberd in both hands, violet lightning and fire wrapped along the blade. "
            "Feet wide, a fierce, contemptuous shout."),
    formal=("At the council of eleven kings: a long straight-cut robe of ochre wool with a band of purple lightning embroidery at the hem, a storm-wolf mantle, a wide belt of bronze plaques, the violet-cored iron crown. "
            "He stands with his chin raised, one hand on his belt and the other open as if demanding; a haughty look."),
    art=("A portrait from the chest up, Lanvo lifting the violet-cored iron crown with one hand above his head, the pale violet eyes fixed on the viewer, the white scar on his left brow bright. "
         "Violet lightning light from the core above, golden dawn light rising behind him. Foreground blur: a white boundary stone and a fallen golden crown."),
    gear='英雄（约 LVL 140）｜富｜照常｜5档｜西北赭石城的王，万兽后不写钢板甲，风暴狼皮皮甲配紫雷领主曜核铁冠，重戟。')

# ---------------- 诸国期 ----------------
add('诸国期', 'zg1r', name='恩斯特', en='zg1r_ernst', src='诸国期/诸国期时段_一_晨祷.md:379', sex='m', tier='man',
    who=("Ernst, a survivor of the drowned Greyshore kingdom upriver, a human Peak-rank bone-binder of about sixty who looks about forty-two: "
         "about 182 cm, gaunt and stooped, long bony hands. Long lank dark moss-green hair tied loosely at the nape. His LEFT eye is bound over with a band of black-grey linen " + L + "; his right eye is a pale yellow-ochre, deep-set. "
         "On his back he carries a heavy black-iron bone-casket strapped like a reliquary. He leans on a crooked staff made of fused river bones, its head clutching half of a yellow-rock beast-lord core gone black and glossless with abyss taint. "
         "Pale, sallow skin. No jewellery, no glasses. A quiet, grieving, fanatical air of a man who speaks for the drowned dead."),
    face=("FACE, as in the references: a gaunt man's face that looks about forty-two, hollow cheeks, fine deep lines at the mouth, a band of black-grey linen bound over the LEFT eye " + L + ", "
          "the right eye pale yellow-ochre and deep-set; thin lips, a short unkempt stubble; skin shadows a cool, sallow tone."),
    build='182 cm, gaunt and stooped: narrow shoulders, long thin limbs, big bony hands.',
    palette='dull moss green, river-mud grey, bone white, black iron, yellow-ochre',
    casual=("A drowned kingdom's mourner on the lantern shore: a long belted robe of undyed coarse grey cloth, damp and mud-stained at the hem, a thick hooded wool cloak of faded moss green fastened with a bone pin, "
            "strings of small carved bone charms hung at his belt, wrapped leather shoes; the black-iron bone-casket strapped on his back. He leans on the crooked river-bone staff in his right hand. A sad, searching look."),
    private=("At his camp fire: the cloak off, a long-sleeved grey wool tunic laced at the neck, a rope belt, the bone-casket set down at his feet. He holds one small bleached finger-bone in his open palm and gazes at it; a tender, mournful look."),
    battle=("Calling up the drowned: the hooded moss-green cloak thrown back, a long coarse robe belted with river rope, a breast-crest of tarnished bronze in the shape of a drowned city's gate, the black-iron bone-casket open on his back with pale wisps of bone-light rising from it. "
            "He raises the crooked river-bone staff high in his right hand, the half yellow-rock core at its head flaring a sick ochre light ringed with glossless black abyss stain, pale river water and drifting bone shards swirling around him. "
            "A grim, exalted, merciless look."),
    formal=("As the last envoy of Greyshore: a long straight robe of undyed grey cloth with a faded moss-green over-robe, a cast bronze breast crest of a city gate on a cord, his hair combed and tied, the bone-casket on his back. "
            "He holds the bone staff upright beside him in his right hand; a dignified, bitter look."),
    art=("A portrait from the chest up in grey river mist, Ernst's single pale yellow-ochre eye looking at the viewer, the linen-bound left eye in shadow. "
         "Sick ochre light from the core of the bone staff below his face on one side, cold grey dawn on the other. Foreground blur: a grave-spade blade and a few drifting bone charms."),
    gear='极境（约 LVL 100）｜贫｜照常｜3档｜灰滩旧国遗民、缚骨人，不披甲，招牌是黑铁骨匣和嵌染渊黄岩领主残核的曲骨杖。')

add('诸国期', 'zg1r', name='马格努斯', en='zg1r_magnus', src='诸国期/诸国期时段_一_晨祷.md:549', sex='m', tier='burly',
    who=("Magnus, a northern hero of fifty-eight who once slew a migrating orange-ice beast lord alone and forged its core into his greatsword; the cold has frozen the marrow of his right side and his life is running out, so he looks older than a hero should, about forty-eight: "
         "very tall and heavy, about 194 cm, broad as a door. Short steel-blue hair, the RIGHT half gone frost-white " + R + ". Deep sapphire-blue eyes, the right one rimmed with frost. "
         "The RIGHT side of his face, neck and his whole right arm are crusted with a thin bluish-white frost and fine ice crystals " + R + ". His weapon is a huge greatsword with a glowing orange-ice beast-lord core set in the crossguard. "
         "Pale skin. No jewellery, no glasses. A grim, desperate, dying giant's air."),
    face=("FACE, as in the references: a heavy, lined man's face of about forty-eight, deep sapphire-blue eyes, the right one rimmed with frost; steel-blue brows, the right brow and the right side of the face and jaw crusted with thin bluish-white frost " + R + "; "
          "deep lines at the eyes and mouth, a short steel-blue beard white on the right side; skin shadows a cool tone."),
    build='194 cm, massive: a broad chest and back, huge shoulders, thick arms, the right arm stiff with frost.',
    palette='steel blue and frost white, orange-ice glow, dark bronze, grey fur',
    casual=("A dying northern hero on the road: a belted tunic of thick grey wool, a heavy cloak of white snow-bear fur over both shoulders fastened with a big bronze brooch, wool trousers wound with leather, fur-lined boots; "
            "a cast bronze breast crest of a snow mountain on a chain. He carries the huge orange-ice-cored greatsword over his left shoulder in its leather scabbard. A heavy, tired, stubborn look."),
    private=("Alone in the frozen camp: the fur cloak wrapped round his shoulders like a blanket, a long-sleeved wool tunic, trousers and boots, his frosted right arm bare and resting against his chest. He holds a small clay fire-pot in his left hand to warm it; a pained, haunted look."),
    battle=("The beast-slayer in the armour of his kill: heavy bronze-hide lamellar over mail, a great pauldron on the right shoulder carved from the orange-ice lord's horn and breathing white mist, the white snow-bear cloak, a crest of a snow mountain set with a faint core-light on the breast. "
            "He swings the huge greatsword in both hands, the orange-ice core in its guard blazing and a wave of pale frost sweeping off the blade, ice crystals cracking up his right arm. Feet planted; a desperate, roaring look."),
    formal=("As a hero received at a northern hall: a long straight robe of dark blue wool with a white snow pattern at the hem, the white bear-fur mantle, a broad belt with a bronze mountain clasp, the greatsword in its scabbard held upright in front of him with both hands on the pommel. A proud, weary look."),
    art=("A portrait from the chest up in falling snow, Magnus's sapphire eyes looking at the viewer, frost spreading across the right side of his face. "
         "Pale orange glow from the ice core of the greatsword on one side, cold blue night on the other. Foreground blur: white bone-spurs growing from frozen ground and an iron stake."),
    gear='英雄（未凝名，约 LVL 160，冻髓折寿）｜中｜照常｜5档｜北境独斩橙冰领主的英雄，橙冰曜核重剑，右半身青霜，照晨祷战装写兽甲。')

add('诸国期', 'zg2r', name='罗尔丹', en='zg2r_roldan', src='诸国期/诸国期时段_二_午祷上.md:357', sex='m', tier='man',
    who=("Roldan, an old Peak-rank dragon-scale hunter of fifty-odd who looks about forty, leader of the veteran hunters at the north gate of the salt market: "
         "about 184 cm, rangy and hard, long arms. Short sandy-blond hair and a clipped sandy-blond beard. Pale grey-blue eyes, narrowed like a hawk's. "
         "Three parallel frost-burn scars from a wyvern's claws run down his LEFT cheek " + L + ". Round his neck hangs a string of old dragon scales threaded on iron wire. "
         "His weapon is a heavy hooked spear with a glowing orange-ice beast-lord core set below the blade. Fair weather-beaten skin. No other jewellery, no glasses. A patient, cold, relentless hunter's air."),
    face=("FACE, as in the references: a lean, hard man's face of about forty, pale grey-blue eyes narrowed like a hawk's, three parallel pale frost-burn scars down the LEFT cheek " + L + "; "
          "crow's feet, a clipped sandy-blond beard; skin shadows a cool tone."),
    build='184 cm, rangy and hard: wiry shoulders, long strong arms, a lean waist.',
    palette='sandy blond and grey-white wyvern hide, orange-ice glow, dull iron, grey-blue',
    casual=("The salt-market hunt leader: a belted hardened-leather jerkin over a wool tunic, a long hooded cloak of grey-white wyvern hide, the string of old dragon scales on iron wire at his neck, leather trousers, high laced boots; "
            "a coil of salt-crusted iron net-rope at his hip. He holds the heavy hooked spear upright in his right hand. A cool, patient look."),
    private=("By the brazier at night: the wyvern cloak off, a long-sleeved wool tunic, the scale necklace, trousers and boots. He holds one dark dragon scale between his fingers turning it to the firelight; a quiet, unsentimental look."),
    battle=("The dragon hunter on the cliff: a coat of grey-white wyvern-hide scale over a hardened-leather jerkin, a gorget and vambraces of beast bone, the hooded wyvern cloak thrown back, the string of dragon scales at his neck, a coil of salt-iron chain at his belt. "
            "He drives the heavy hooked spear forward in both hands, the orange-ice core below the blade blazing and a sheet of white frost exploding from its point. Feet braced on snow; a cold, ruthless look."),
    formal=("Meeting the clan elders: a belted long tunic of madder-red wool, the wyvern-hide cloak fastened with a bronze brooch, the dragon-scale necklace, clean boots. He stands upright with the hooked spear planted beside him; a stern, unbending look."),
    art=("A portrait from the chest up on a snowy cliff edge, Roldan's pale grey-blue eyes looking at the viewer, the three frost scars on his left cheek sharp. "
         "Hard orange-white frost light from the spear core on one side, red dragon-fire glow from below on the other. Foreground blur: a rune-cut iron shield rim and dragon scales on wire."),
    gear='极境（约 LVL 110）｜中｜照常｜4档｜盐市北口猎鳞人老猎手，灰白飞龙皮，颈挂旧龙鳞，橙冰领主曜核重钩枪。')

add('诸国期', 'zg2r', name='鲁德格', en='zg2r_rudger', src='诸国期/诸国期时段_二_午祷上.md:441', sex='m', tier='burly',
    who=("Rudger, a former royal-city bounty hunt-chief turned bandit lord of the northern forest, a human at the top of Peak rank, about forty-five and looking about thirty-four: "
         "about 190 cm, thick and heavy, a slab of a man. Short swept-back deep bronze-gold hair, a stubbled jaw. Blood-orange eyes. "
         "A dragon's breath has burnt a mottled purple scar across his LEFT cheek and jaw " + L + ". His weapon is a huge single-edged chopping blade with a glowing red fire beast-core set at the root of the blade. "
         "Fair skin. No jewellery, no glasses. A savage, grudge-holding, greedy air."),
    face=("FACE, as in the references: a brutal, square man's face of about thirty-four, blood-orange eyes under heavy brows, a mottled purple burn scar across the LEFT cheek and jaw " + L + "; "
          "a broken nose, a stubbled jaw, a sneering mouth; skin shadows a warm tone."),
    build='190 cm, heavy and thick: a barrel chest, massive arms and shoulders, a thick waist.',
    palette='black iron and bronze gold, ember red, scorched purple, dirty brown leather',
    casual=("The forest bandit lord: an old black-iron scale shirt from the royal city's hunt, its crest scraped off, over a brown wool tunic, a hooded travelling cloak of dark wool, a wide studded belt, leather trousers and boots; "
            "the huge chopping blade rests on his right shoulder in his hand. A contemptuous grin."),
    private=("In the stockade at night: the scale shirt off, a long-sleeved dirty linen shirt open at the throat, the studded belt, trousers and boots. He holds a heavy clay jug in one hand; a surly, watchful look."),
    battle=("The bounty hunt-chief at war: a full coat of old black-iron scale armour with heavy pauldrons, leather straps and a dented gorget, iron bracers, the dark cloak thrown back, a dragon-hunter's iron chain hook at the belt. "
            "He raises the huge chopping blade in both hands, the red fire core at its root blazing and a wave of crimson fire roaring off the edge. Feet wide; a furious, bloodthirsty roar."),
    formal=("Wearing his old royal-city warrant: a belted long tunic of madder-red wool, the black-iron scale shirt polished over it, a hooded cloak fastened with a bronze brooch shaped like a hunting horn. He stands with the chopping blade planted point-down in front of him, both hands on the hilt; a hard, cocky look."),
    art=("A portrait from the chest up on a burning slope, Rudger's blood-orange eyes glaring at the viewer, the purple burn scar on his left cheek lit by fire. "
         "Crimson firelight from the blade core on one side, grey smoke on the other. Foreground blur: a broken iron chain and the tip of a falling torn banner."),
    gear='极境顶（约 LVL 118）｜中｜照常｜4档｜前王城悬赏重甲猎首，黑石旧铁鳞甲，嵌赤火曜核的重斩刀。')

add('诸国期', 'zg3r', name='吉斯兰·烬鬃', en='zg3r_ghislain', src='诸国期/诸国期时段_三_午祷下.md:208', sex='m', tier='man',
    who=("Ghislain Embermane, a human Peak-rank mercenary knight of about thirty-five who looks about twenty-eight, hired with bridge-toll silver to break the cart that crosses between two warring towns: "
         "about 186 cm, tall and athletic, a horseman's build. Dark-red hair worn long and tied back in a tail. Molten-gold eyes. An old fire-burn scar on his RIGHT cheek " + R + ". "
         "His weapon is a heavy war-halberd with a glowing red fire beast-core set where the blade meets the shaft. Fair skin. No jewellery, no glasses. A cold, mercenary, ruthless air."),
    face=("FACE, as in the references: a sharp, handsome man's face of about twenty-eight, molten-gold eyes under dark-red brows, a patch of old fire-burn scar on the RIGHT cheek " + R + "; "
          "a straight nose, thin lips, a clean-shaven jaw; skin shadows a warm tone."),
    build='186 cm, tall and athletic: broad shoulders, a lean waist, long strong legs.',
    palette='ember red and blackened steel, ruby, ash grey, molten gold',
    casual=("The hired knight on patrol: a deep ruby-red wool surcoat over mail, a wide sword belt with a gem-set buckle, a short ash-grey cloak fastened with a brooch set with a ruby, leather riding gloves, long riding boots. "
            "He holds the heavy fire-cored halberd upright in his right hand, butt on the ground. A cold, bored look."),
    private=("Off duty in a rented room: a long-sleeved pale linen shirt laced at the neck, a dark leather jerkin, trousers and boots, his hair loose. He weighs a small purse of silver in his left hand; an indifferent, calculating look."),
    battle=("The mercenary knight at full gallop's end: blackened steel plate over mail with an ember-red surcoat, its hem singed, a gorget and great pauldrons, gauntlets whose gem-set guards flare red, the ash-grey cloak blowing. "
            "He sweeps the heavy war-halberd in both hands, the red fire core blazing and a wall of fire and white steam rolling off the blade. Feet wide; a cold, killing look."),
    formal=("Signing his contract before a count: a long ruby-red wool surcoat with a gold-thread border over a fine dark tunic, the gem-buckled belt, the ruby brooch on a short cloak, polished boots. He stands with his gloved hands clasped behind his back; a polite, mercenary smile."),
    art=("A portrait from the chest up on a stone bridge in falling snow that turns to steam around him, Ghislain's molten-gold eyes looking at the viewer, the burn scar on his right cheek. "
         "Red firelight from the halberd core on one side, cold blue snowlight on the other. Foreground blur: a two-wheeled cart's wheel and a sealed cask."),
    gear='极境（约 LVL 105）｜中｜照常｜4档｜麦桥伯爵雇的极境雇兵骑士，午祷下的红宝石扣、黑钢板甲，嵌赤火极境兽曜核的重戟，骑烬鬃战马（设定图不画马）。')

add('诸国期', 'zg5r', name='凯尔卜·裂旗', en='zg5r_kerb', src='诸国期/诸国期时段_五_晚祷下.md:176', sex='m', tier='burly',
    who=("Kerb Bannerbreaker, a human hero-rank mercenary captain of about fifty who looks about thirty-five, weathered by twenty-six years of war in the basin; he has cut down twelve royal banners and wants only one great war to make his name: "
         "about 195 cm, huge and scarred, a heavy brawler's build. Dark burnt-orange hair worn in a short warrior's braid at the back, the sides shaved. Pale jade-green eyes. "
         "Many small old scars on his face, the worst a deep notch through the bridge of his nose. His weapon is a huge two-handed greatsword with a glowing red fire beast-lord core in the crossguard, carried on his back. "
         "Fair skin. No jewellery, no glasses. A fierce, battle-hungry, contemptuous air."),
    face=("FACE, as in the references: a hard, scarred man's face that looks about thirty-five, pale jade-green eyes under heavy brows, a deep old notch scar across the bridge of the nose and many small nicks; "
          "a short burnt-orange stubble, a fierce grin; skin shadows a warm tone."),
    build='195 cm, huge: a massive chest and shoulders, thick arms and neck, heavy legs.',
    palette='scorched black and burnt orange, red fire core, faded royal colours, jade',
    casual=("The mercenary captain in his camp: a scorched black brigandine over a mail shirt, a cloak stitched together from strips of twelve torn royal banners in faded colours, a wide belt with a red tooth-shaped company badge, heavy boots; "
            "the huge greatsword on his back, its hilt over his right shoulder. Arms folded across his chest; a mocking grin."),
    private=("In his tent: the armour off, a long-sleeved rough wool shirt open at the throat, the wide belt, trousers and boots. He holds a fist-sized red beast-core in his right hand, rolling it on his palm; a hungry, restless look."),
    battle=("The banner-breaker at war: full scorched-black heavy plate with deep sword-cuts, an oath-mark of his company glowing red on the breastplate, the banner-strip cloak, gauntlets. "
            "He swings the huge two-handed greatsword high, the red fire beast-lord core in its guard blazing and a torrent of crimson fire and white steam roaring off the blade. Feet wide; a wild, exultant roar."),
    formal=("Coming to claim his pay at the treaty hall: a deep lake-blue robe borrowed for the occasion over his black brigandine, the banner-strip cloak, a sash with the red tooth badge, the greatsword on his back. He stands with his thumbs hooked in his belt; an insolent look."),
    art=("A portrait from the chest up rising from a river of fire and steam at night, Kerb's pale jade eyes looking at the viewer, the notch scar on his nose. "
         "Crimson light from the greatsword core below his face on one side, dark lake-blue night on the other. Foreground blur: a hanging row of surrendered swords and a torn banner."),
    gear='英雄（约 LVL 150）｜中｜照常｜5档｜赤齿佣兵团的雇兵英雄，焦黑重甲，背嵌赤火领主曜核的双手巨剑，十二面王旗的碎布缝成披风（★）。')

add('诸国期', 'zg6r', name='哈特曼·铁辔', en='zg6r_hartmann', src='诸国期/诸国期时段_六_夜祷.md:335', sex='m', tier='man',
    who=("Hartmann Ironrein, nephew of the greybeard duke and captain of the mine-patrol heavy cavalry of the black-stone royal city, a human Peak-rank knight of about forty who looks about thirty-one: "
         "about 187 cm, square and solid, a heavy cavalryman's build. Dark honey-blond hair slicked straight back. Pale gold eyes, cold and level. "
         "An old pickaxe scar runs down his LEFT cheek " + L + ". He carries a pale-silver slave-binding stake and a length of iron chain; his weapon is a heavy cavalry lance. "
         "Fair skin. No jewellery but a signet ring of his house, no glasses. A cold, rule-bound, merciless air."),
    face=("FACE, as in the references: a hard, square man's face of about thirty-one, pale gold cold eyes under level brows, an old straight pickaxe scar down the LEFT cheek " + L + "; "
          "a straight nose, a thin unsmiling mouth, a clean-shaven jaw; skin shadows a cool tone."),
    build='187 cm, square and solid: broad chest and shoulders, thick arms, strong legs.',
    palette='bronze-copper and cold pale silver, black velvet, iron grey, pale gold',
    casual=("The mine-patrol captain in the city: a black velvet surcoat over a gilded breastplate, a chain of coin-weight silver across the chest, black riding gloves, dark trousers and tall boots; "
            "the pale-silver slave-binding stake hangs from his belt by a length of iron chain. His right hand rests on the stake; an indifferent, cold look."),
    private=("In his quarters: a long-sleeved black wool tunic with a high plain collar, a belt, trousers and soft boots. He holds a cup of wine in his gloved right hand, the house signet ring on it; a cool, watchful look."),
    battle=("The heavy cavalry captain at the charge: double-layered armour pressed from bronze-wolf hide over steel, every plate dusted with pale silver that flashes cold, a seven-ringed wall burnt on the chest, a great helm under his left arm, "
            "the pale-silver binding stake and iron chain at his hip. He levels a long heavy cavalry lance in his right hand, its tip flaring cold silver light. Feet planted; a merciless, unmoved look."),
    formal=("At the throne hall: a long black velvet robe with heavy gilded shoulder plates, the chain of coin-weight silver, the house signet ring, polished boots. He stands at attention with his gloved hands on the pommel of a sheathed sword; a proud, cold look."),
    art=("A portrait from the chest up on the white stone steps of a throne hall, Hartmann's pale gold eyes looking down at the viewer, the pickaxe scar on his left cheek. "
         "Cold white light of a binding-lock array rising behind him, warm throne-hall gold on one side. Foreground blur: a link of iron chain and a pale-silver stake."),
    gear='极境（约 LVL 100）｜富｜照常｜4档｜灰须公爵之侄、巡矿铁骑统领，双层掺月银铜皮狼重甲，月银缚奴桩与铁索，重骑枪。')

# ---------------- 萨尔维斯 ----------------
add('萨尔维斯', 'sa1r', name='奥特马尔', en='sa1r_ottmar', src='萨尔维斯/萨尔维斯时段_一_崛起上.md:1038', sex='m', tier='man',
    who=("Ottmar, Count of Blackhorn Keep, the strongest of the old northern nobles, a human hero-rank lord of forty-two who looks about thirty: "
         "about 189 cm, broad-shouldered and powerful, a heavy cavalryman. Short ash-gold hair already streaked with frost-white. Ice-blue eyes. An old ore-cut scar on his LEFT cheek " + L + ". "
         "He wears iron pauldrons shaped like black ram horns and a frost-wolf fur. His weapon is a cold-iron heavy halberd with a glowing frost-wolf lord core set at the blade. "
         "Fair skin. No jewellery but a house ring, no glasses. A proud, scheming, cold air."),
    face=("FACE, as in the references: a hard, handsome man's face of about thirty, ice-blue eyes under ash-gold brows, an old ore-cut scar on the LEFT cheek " + L + "; "
          "ash-gold hair streaked frost-white at the temples, a clean-shaven jaw; skin shadows a cool tone."),
    build='189 cm, broad-shouldered and powerful: a deep chest, strong arms, a rider\'s legs.',
    palette='black and ash gold, frost white, grey wolf fur, ice blue',
    casual=("The Blackhorn lord in his hall: a plain grey wool robe belted over a fitted dark tunic, a heavy frost-wolf fur cloak, the black ram-horn iron pauldron on his left shoulder, a black ram's-head house badge, riding boots. "
            "He holds the cold-iron heavy halberd upright in his right hand. A proud, calculating look."),
    private=("At night counting grain tallies: a long-sleeved dark wool tunic with a soft folded collar, a belt, trousers and soft boots, the wolf fur over his shoulders. He holds a heavy black-stone silver coin up between two fingers; a sly, cold look."),
    battle=("The northern count leading his three hundred heavy riders: armour pressed from copper-coloured wolf hide with scales dusted in pale silver that flashes cold, both pauldrons shaped like black ram horns, the frost-wolf fur cloak, "
            "a seven-ringed wall brand on the chest with the inmost ring scraped off. He swings the cold-iron heavy halberd in both hands, the frost-wolf core blazing and a wall of white frost erupting from the blade. Feet wide; an icy, arrogant look."),
    formal=("Before the new king: a long grey wool robe with the black ram's-head badge embroidered large on the chest, the frost-wolf fur mantle, a heavy belt with clasps, polished boots. He stands with his hands folded on his belt; a stiff, resentful look."),
    art=("A portrait from the chest up on a snowy mountain pass, Ottmar's ice-blue eyes looking at the viewer, frost-white streaks in his ash-gold hair, the black ram-horn pauldron. "
         "Cold blue-white frost light from the halberd core on one side, a grey storm sky on the other. Foreground blur: a torn black ram's-horn banner and falling snow."),
    gear='英雄（约 LVL 145）｜富｜照常｜5档｜黑角堡伯爵，黑公羊角铁肩甲、霜狼裘，嵌霜狼领主曜核的寒铁重戟，崛起上的铜皮狼甲。')

add('萨尔维斯', 'sa2r', name='维瑟留斯', en='sa2r_vesselius', src='萨尔维斯/萨尔维斯时段_二_崛起下.md:375', sex='m', tier='man',
    who=("Vesselius, the royal overseer sent from the capital to drive the eastern conquest, a human hero-rank battle-mage of about forty-five who looks about twenty-eight; he stands at the centre of the legion's great spell-ring: "
         "about 183 cm, slender and upright. Long raven blue-black hair tied back at the nape. Amethyst-violet eyes. "
         "The back of his RIGHT hand bears a snow-white burn scar from forcing the ring-light " + R + ". Several bone-silver spell-rings on his fingers. His weapon is a straight longsword. "
         "Fair, pale skin. No other jewellery, no glasses. A cold, zealous, ruthless air."),
    face=("FACE, as in the references: a cold, refined man's face of about twenty-eight, amethyst-violet eyes under fine dark brows, a straight nose, thin lips, a clean-shaven jaw; skin shadows a cool tone."),
    build='183 cm, slender and upright: square shoulders, a narrow waist, long limbs.',
    palette='white and gold, raven blue-black, bone silver, cold violet-white light',
    casual=("The royal overseer with the legion: a long white wool coat with polished brass fittings and the ring-of-fire and crossed-keys emblem appearing on the chest, a white-and-gold short cape, a belt with brass buckles, high boots; "
            "bone-silver rings on his fingers, the white scar on the back of his right hand showing. His right hand rests on the hilt of the longsword at his hip. A cold, impatient look."),
    private=("In his tent writing a letter: a long-sleeved white linen shirt with a soft folded collar, a dark waistcoat, trousers and boots. He holds a sealed letter in his left hand; a thin, scheming look."),
    battle=("The overseer at the heart of the great ring: white and gold plate of the new legions, a sun-wheel emblem on the chest catching spell-light, rune-cut bracers set with sealed beast-cores under brass caps, the white-and-gold cape, "
            "several small rings of cold white rune-light turning around him. He slashes the straight longsword in his right hand, a long blade of violet-white light trailing from it. Feet wide; a merciless look."),
    formal=("Trying on the golden crown before the court: a long white wool robe with gold embroidery and brass key-shaped clasps, a soft folded collar, a white-and-gold cape, the bone-silver rings. He stands with a sealed demolition writ held in both hands; a cold, triumphant look."),
    art=("A portrait from the chest up inside a vast ring of cold white spell-light, Vesselius's amethyst eyes looking at the viewer, a lock of raven hair across his brow. "
         "Violet-white light from his raised sword on one side, the gold of a sun-crowned city burning on the other. Foreground blur: a broken sun-wheel boundary stone and a white burn-scarred hand."),
    gear='英雄（约 LVL 140）｜富｜照常｜5档｜穹都派来的王室督阵官，崛起下的白金新军团甲，骸银环、封核护腕，直剑斩出紫白光刃。')

add('萨尔维斯', 'sa3r', name='埃格纳修斯', en='sa3r_egnatius', src='萨尔维斯/萨尔维斯时段_三_帝国.md:126', sex='m', tier='man',
    who=("Egnatius, chief archmage of the Mirror-Lake vault under the sky-city, keeper of its sample halls and furnace locks, a human hero-rank mage of about seventy who looks about thirty-seven: "
         "about 182 cm, tall and lean. Long dark-gold hair tied back at the nape. Amethyst eyes behind a single round crystal monocle on his LEFT eye " + L + ". "
         "On his RIGHT hand three rings set with yellow-rock crystal clusters that glow " + R + ", and a small silver vial hanging at his LEFT wrist. Pale skin. "
         "No other jewellery. A brilliant, cold, obsessive scholar's air."),
    face=("FACE, as in the references: a sharp, intelligent man's face of about thirty-seven, amethyst eyes, a single round crystal monocle over the LEFT eye " + L + ", fine dark-gold brows, faint lines at the eye corners, a thin smile, a clean-shaven jaw; skin shadows a cool tone."),
    build='182 cm, tall and lean: narrow shoulders, long arms and fingers.',
    palette='ivory white and dark gold, bone-silver glow, mercury silver, yellow-rock amber, amethyst',
    casual=("The vault archmage at the sky-city: a long robe of white satin with a ring-shaped collar and key-shaped clasps down the front, a deep amber over-mantle, bone-silver thread glowing faint cold white at the cuffs, "
            "the three yellow-rock crystal rings on his right hand and the silver vial at his left wrist. He holds a small round mirror of liquid mercury floating above his left palm. A cool, superior look."),
    private=("In his vault study: a long-sleeved ivory linen shirt with a soft collar, a dark waistcoat, trousers and soft shoes, sleeves rolled to the elbow, the monocle on. He holds a glass sample tube up to the light in his right hand; an absorbed, eager look."),
    battle=("The archmage working the great mirror: the white satin robe with its ring collar, a short white mantle with heavy bone-silver embroidery glowing cold white, three small rings of rune-light turning around him, "
            "the yellow-rock rings on his right hand blazing amber. He raises his right hand high, a huge round mirror of liquid mercury spreading in the air behind him and rippling with reflected water. Feet planted; a cold, intent look."),
    formal=("At the emperor's banquet seated at the head of the academy: a floor-length white satin robe with a stiff ring-shaped collar and a deep amber sash, key-shaped clasps, heavy bone-silver embroidery, the monocle, the crystal rings. "
            "He stands holding a glass goblet in his left hand; a smooth, false smile."),
    art=("A portrait from the chest up in a dark vault, Egnatius's amethyst eyes looking at the viewer through the crystal monocle, molten rock-fire reflected in it. "
         "Amber light from the yellow-rock rings on his raised right hand on one side, cold white bone-silver light on the other. Foreground blur: a heavy glowing bone-silver chain and a small silver vial of golden ash."),
    gear='英雄（约 LVL 150）｜富｜不披甲｜4档｜镜湖地宫首席大魔导，帝国的白缎与骸银，水银巨镜、黄岩晶簇指环、单片水晶镜片。')

add('萨尔维斯', 'sa4r', name='赛弗林·赤砾', en='sa4r_severin', src='萨尔维斯/萨尔维斯时段_四_魔族之世.md:101', sex='m', tier='man',
    who=("Severin Redgravel, former border commander and lord of the ruined Redgravel estate, a human hero-rank warrior of about fifty who looks about thirty; two years ago a twisted miracle burned his estate and killed his wife and children, and he blames the horned: "
         "about 186 cm, lean and hard, a long-armed spearman. Short pale-gold hair. Crimson eyes. His whole RIGHT arm, from hand to shoulder, is covered in smooth white burn scar like glazed porcelain " + R + ". "
         "His weapon is a pale-silver spear with a ring of fire around its blade. Fair skin. No jewellery, no glasses. A grieving, implacable, burning air."),
    face=("FACE, as in the references: a gaunt, handsome man's face of about thirty, crimson eyes with dark shadows under them, short pale-gold hair and brows, a hard grieving mouth, a clean-shaven jaw; skin shadows a cool tone."),
    build='186 cm, lean and hard: wiry shoulders, long arms, the right arm smooth with white burn scar.',
    palette='pale gold and ash grey, ember red, white porcelain scar, pale silver, crimson',
    casual=("The hunter of the unregistered: a fine dyed wool coat of ash grey closed with clasps and a sash, a high-collared grey travelling cloak, dark trousers and boots, a leather leash wound round his left hand; "
            "his scarred right arm bare from the elbow, the sleeve cut away. He holds the fire-ringed pale-silver spear upright in his right hand. A grim, burning look."),
    private=("At his estate's ruins: a long-sleeved black linen shirt, the right sleeve rolled to show the white scar, a belt, trousers and boots. He holds a small charred wooden child's toy in his scarred right hand; a hollow, grieving look."),
    battle=("The former border commander at the hunt: grey legion plate with the crest scraped off, the bone-silver lines on it glowing cold white, a red-lined ash-grey cloak, a single pale-silver vambrace on the left arm, his porcelain-scarred right arm bare. "
            "He thrusts the pale-silver spear in both hands, the ring of fire around its blade bursting into a white-red flame that tears the air. Feet wide; a merciless, grieving fury."),
    formal=("Receiving the governor's writ: a long almost colourless white satin coat with a ring-shaped collar and key-shaped clasps, a grey sash, the right sleeve pinned back over the scar, polished boots. He holds a rolled writ with a red seal in his left hand; a cold, controlled look."),
    art=("A portrait from the chest up against a burning reed-marsh at night, Severin's crimson eyes looking at the viewer, his porcelain-scarred right hand gripping the spear shaft. "
         "Red-white flame from the fire-ringed spear on one side, cold white tower-light on the other. Foreground blur: a charred wooden registry tag and the iron muzzle of a fire-maned hound."),
    gear='英雄（约 LVL 140）｜富｜照常｜5档｜前边防统领，刮了徽的灰军团甲，火环月银枪，右臂白瓷烧疤，牵火鬃猎犬（设定图不画狗）。')

add('萨尔维斯', 'sa5r', name='阿维图斯', en='sa5r_avitus', src='萨尔维斯/萨尔维斯时段_五_末年上.md:81', sex='m', tier='man',
    who=("Avitus, the demon-catching commander at the eastern foot of the black-stone highland, an old human hero-rank legion veteran of about a hundred and fifty who looks about sixty, kept by the western mine estates: "
         "about 185 cm, tall, gaunt and still powerful. Long white hair bound back with a band of purple copper. His LEFT eye is a prosthetic of dark-red beast-core set in the socket, glowing red " + L + ", and it is shown like that in EVERY outfit and every picture; his right eye is a cold deep blue. Ordinary rounded human ears, NOT pointed. "
         "His weapon is a halberd inscribed with bloodline-judgement runes and hung with cut-off demon horns. Pale, lined skin. No other jewellery, no glasses. A cold, greedy, pitiless old soldier's air."),
    face=("FACE, as in the references: a gaunt old man's face of about sixty, deep lines at the eyes and mouth, the LEFT eye a dark-red glowing beast-core prosthetic " + L + ", the right eye a cold deep blue, white brows, a clean-shaven hard jaw; skin shadows a cool tone."),
    build='185 cm, tall and gaunt but broad-shouldered: long powerful arms, a straight old soldier\'s back.',
    palette='dark silver and faded legion grey, purple copper, dark red core, bone silver',
    casual=("The demon-catcher on the cliff road: faded grey legion plate under an estate-coloured over-robe of dark purple, the house arms of the western estates embroidered in bone-silver thread, a dark-silver cloak sewn with rows of small cut-off demon horns, boots; "
            "the purple-copper band in his white hair. He holds the horn-hung runed halberd upright in his right hand. A cold, contemptuous look."),
    private=("In his cliff-top post: a long-sleeved dark grey wool tunic, a belt, trousers and boots, the white hair loose behind the copper band. He holds a plain brown leather-bound ledger with a blank cover open in his left hand; a cold, greedy look."),
    battle=("The old hero casting the bloodline-binding: worn grey legion plate with its crest gone dull, the bone-silver rune lines on it relit dark red, the horn-sewn dark-silver cloak flaring, a bone-silver binding stake strapped at his hip. "
            "He raises the runed halberd in both hands, the bloodline runes and the cut horns blazing dark red, chains of red and cold silver light lashing out from it, the core in his left eye flaring. Feet wide; a ruthless look."),
    formal=("Received by the western estate lords: a long dark purple over-robe with a ring-shaped collar and key-shaped clasps, the estate arms in bone-silver thread, the horn-sewn cloak, the copper band in his hair. He stands with both hands resting on the butt of the upright halberd; a proud, mercenary look."),
    art=("A portrait from the chest up on a cliff at night, Avitus's dark-red core eye glowing and his deep blue right eye looking at the viewer, white hair blowing. "
         "Dark red light from the core eye and halberd on one side, cold silver light on the other. Foreground blur: a broken demon horn and a bone-silver stake."),
    gear='英雄（约 LVL 160）｜富｜照常｜5档｜西境捕魔统领、旧将，末年上的褪色军团甲配私庄色外袍，断角铭戟，左眼暗红曜核义眼，缀满断角的暗银披风。')

add('萨尔维斯', 'sa6r', name='德西姆斯', en='sa6r_decimus', src='萨尔维斯/萨尔维斯时段_六_末年下.md:272', sex='m', tier='man',
    who=("Decimus, head of the noble house of the floating Red Falcon terrace above the capital's upper city, a human hero at the crowned top of hero rank, about sixty, who looks about thirty-six; once commander of the western border army, he slew a beast lord: "
         "about 188 cm, broad-shouldered and tall, a heavy lancer. Short tawny dark-gold hair swept back like ruffled feathers. Sharp vermilion eyes like a falcon's. A thin old scar across the bridge of his nose. "
         "His weapon is a rune-cut heavy knight's lance called the Falcon's Beak. Fair skin. No jewellery but a falcon signet ring, no glasses. A cold, suspicious, ruthless air."),
    face=("FACE, as in the references: a hard, aquiline man's face of about thirty-six, sharp vermilion falcon eyes under straight brows, a thin old scar across the bridge of the nose, a hawk nose, thin lips, a clean-shaven jaw; skin shadows a cool tone."),
    build='188 cm, broad-shouldered and tall: a deep chest, strong arms, long legs.',
    palette='white satin and near-black wine red, bone silver, falcon red, vermilion',
    casual=("The Red Falcon lord on his terrace: a floor-length white satin coat with a stiff ring-shaped collar and key-shaped clasps, near-black wine-red lining and overgown, a red falcon crest embroidered in heavy bone-silver thread on the chest, black gloves, boots. "
            "He holds the rune-cut heavy lance upright in his right hand. A cold, suspicious look."),
    private=("In his study over the city: a long-sleeved ivory shirt with a soft collar, a near-black wine-red waistcoat, trousers and soft boots. He holds a heavy bone-silver ingot in his right hand weighing it; a calculating, anxious look."),
    battle=("The Red Falcon lord at war: ceremonial white plate engraved with a ring of fire and two crossed keys under a near-black wine-red surcoat with the red falcon crest, wing-shaped pauldrons, heavy bone-silver embroidery glowing cold white, several rings of rune-light around him. "
            "He thrusts the rune-cut heavy lance forward, its runes blazing red-gold and a falcon-shaped burst of fire flaring from its point. Feet wide; a cold, ruthless look."),
    formal=("At the final banquet: a floor-length white satin robe with a stiff ring-shaped collar, near-black wine-red overgown, heavy cold-silver embroidery of falcons, key-shaped clasps, the falcon signet ring. He stands with a glass goblet in his gloved right hand; a cool, contemptuous smile."),
    art=("A portrait from the chest up at the edge of a floating stone terrace, Decimus's vermilion eyes looking down at the viewer, the city's cold white lights far below. "
         "Red-gold fire light from the lance runes on one side, cold white tower light on the other. Foreground blur: a severed bridge chain and a red falcon feather."),
    gear='英雄（冠名档，约 LVL 190）｜极富｜照常｜5档｜赤隼台家主，末年下的白板甲与近黑酒红，符文重骑枪赤隼之喙。')


def main():
    files = {}
    for s, p, c in P:
        files.setdefault((s, p), []).append(c)
    for (s, p), lst in files.items():
        path = os.path.join(CAST, s, p + '.json')
        json.dump(lst, open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
        print('写了', os.path.relpath(path, ROOT), len(lst), '位')


if __name__ == '__main__':
    main()
