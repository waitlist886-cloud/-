# 龙裔（12-04，子任务写的草稿，字往后交 Gemini 洗）。格式照 _example.py。
# 归这一份补的现成出生地：spine（龙眠天脊下的龙裔崖寨）。高岚城风铃空港 gaolan、阿卡迪亚三处是别的路补的，这里只在养大方式里认它们。

RACE = 'dragonborn'

PLACES = [
    ('dragonborn_warm', '霜眠群峰南麓的暖谷', '雪线底下一道冒白汽的暖谷，住着天脊不认的散裔，多半是墙上下来的人和他们的孩子。散裔不报鳞色，只报名字。', {'race': ['dragonborn']}, {'行猎': 1, '渊垒': 1}),
    ('dragonborn_ink', '天脊南麓·墨鳞的雷崖', '雷打得最勤的那一面山崖。墨鳞的孩子生下来鳞是灰的，十几岁一年一年黑下去，黑透了发蓝。', {'race': ['dragonborn']}, {'渊垒': 1, '惊弦': 1}),
    ('dragonborn_post', '阿卡迪亚·外环的龙裔驻点', '外环第二道墙最高处的墙根下。屋顶上那座给龙落脚的石台，龙一回也没落过，扫台的人照样天天扫。', {'race': ['dragonborn']}, {'天平': 1, '渊垒': 1}),
    ('dragonborn_grotto', '高岚城·王宫底下的石窟', '955 年北麓的龙裔村子坐三十七艘空艇撤下来，人领进了王宫底下的石窟。风铃照客待他们，不收他们的人头。', {'race': ['dragonborn']}, {'惊弦': 1, '悲悯': 1}),
    ('dragonborn_keep', '白石长垒的旧堡', '铁灰鳞一支在旧堡里养墙上的飞龙。老话说，铁灰鳞的人站在哪一段，那一段就不用再派人。', {'race': ['dragonborn']}, {'渊垒': 1, '千锤': 1}),
]

ORGS = [
    ('dragonborn_eggkeeper', '守卵人家的孩子', '家里每天念一段给卵听的话。那一枚卵早就不在了，话还在念，一句也不能断。', {'anyplace': ['spine', 'dragonborn_post', 'dragonborn_ink']},
     {'st': {'MIND': 2, 'FTH': 2}, 'sk': ['记忆'], 'mk': {'天平': 1}}, '那一段话，往后轮到我接着念', 2),
    ('dragonborn_tracker', '追鳞猎手的孩子', '家里的大人靠血里的感应追龙种。追的东西跟自己同源，这一点他们心里有数。', {'anyplace': ['spine', 'dragonborn_ink', 'dragonborn_warm']},
     {'st': {'DEX': 2, 'FTH': 2}, 'mk': {'行猎': 1}}, '父亲追过的那一头，他到今天不肯说追到了没有', 2),
    ('dragonborn_merc', '佣兵团营火边长大的', '父亲是团里的那一双竖瞳。团里的人说，有他在，夜里守营的人睡得稳些。',
     {'anyplace': ['dragonborn_warm', 'dragonborn_post', 'dragonborn_grotto', 'dragonborn_keep', 'ak_ring', 'ak_alley', 'ak_shed', 'gaolan']},
     {'st': {'STR': 2, 'VGR': 2}, 'sk': ['武器熟练度'], 'mk': {'诡刃': 1}}, '团长欠父亲一条命，团里人人记着这一笔', 2),
    ('dragonborn_flyer', '养墙上飞龙的人家', '铁灰鳞在旧堡里养墙上的飞龙，你家喂的是第三段垛口上那一头。', {'anyplace': ['dragonborn_keep']},
     {'st': {'VGR': 2, 'FTH': 2}, 'sk': ['畜牧'], 'mk': {'魔梭': 1}}, '它老了，往后谁来喂它', 1),
    ('dragonborn_cloak', '大斗篷底下的孩子', '龙相重得像幼年的飞龙。家里不敢让你上街，出门得披一件大斗篷。', {'race': ['dragonborn'], 'anysub': ['返祖']},
     {'st': {'STR': 2, 'VGR': 2}, 'mk': {'摧锋': 1}}, '有人把我认成过真龙的幼体，这件事迟早还会再来', 3),
]

OMENS = [
    ('怒时竖瞳', '跟人打架的时候眼睛一下竖了，打完在地上躺了一下午才爬起来。', {'沸血': 1}, 'body', {'race': ['dragonborn'], 'anysub': ['近人']}),
    ('火星喷嚏', '打喷嚏喷出火星，烧过一回窗帘。家里冬天点炉子先叫你。', {'熔心': 1}, 'fire', {'race': ['dragonborn'], 'anysub': ['鳞裔']}),
    ('小小龙威', '一发脾气，院子里的鸡全跑了，邻居家的狗钻到了床底下。', {'摧锋': 1}, 'body', {'race': ['dragonborn'], 'anysub': ['角翼裔']}),
    ('翼根发痒', '肩胛那两块骨头一到春天就痒，你在门框上蹭掉了一层漆。', {'惊弦': 1}, 'wind', {'race': ['dragonborn'], 'anysub': ['返祖']}),
]

SP = {'anyplace': ['spine']}
IN = {'anyplace': ['dragonborn_ink']}
WA = {'anyplace': ['dragonborn_warm']}
PO = {'anyplace': ['dragonborn_post']}
GR = {'anyplace': ['dragonborn_grotto']}
KE = {'anyplace': ['dragonborn_keep']}
ALLP = ['p_spine', 'p_dragonborn_warm', 'p_dragonborn_ink', 'p_dragonborn_post', 'p_dragonborn_grotto', 'p_dragonborn_keep']

LEAVES = [
    # ---- 龙眠天脊下的崖寨（spine，现成的：背自家那一段鳞誓 vow_recite、下雪阶的那一天 snow_step） ----
    ('dragonborn_s_strings', '往赫尔曼的尾甲上系彩绳', '他坐着的时候，村里的小孩踮着脚往他尾甲上系。颈下那一片谁也不碰，这是大人教的。', [0, 2], SP, ['p_spine'], {'FTH': 2, 'VGR': 2}, [], {'熔心': 1},
     {'who': '赫尔曼·赤鳞（天脊上尾甲系满彩绳的那位传奇）'}),
    ('dragonborn_s_goat', '天脊的孩子叫它垫脚的', '踏云岩羚认常给它舔盐的那只手。“跟紧了。它踩过的地方只等你三口气。”', [0, 2], SP, ['p_spine'], {'DEX': 2, 'FTH': 2}, ['畜牧'], {'魔梭': 1}, {}),
    ('dragonborn_s_stele', '在碑林里找自家那一段', '承誓卫那几段刻得深，雪填不满。你家那一段刻得浅，你拿手指描了一遍。', [0, 2], SP, ['p_spine', 'vow_recite'], {'MIND': 2, 'FTH': 2}, ['识字'], {'渊垒': 1}, {}),
    ('dragonborn_s_vow3', '背到第三年的冬天', '有几家的那一段要背三年，你家是其中一家。背齐的那一夜，你一个人在碑前站了很久。', [1, 3], SP, ['vow_recite', 'dragonborn_s_stele'], {'MIND': 4}, ['记忆'], {'渊垒': 1}, {'xp': 2}),
    ('dragonborn_s_goatclimb', '跟着垫脚的上了一回崖', '野的要你自己跟着它上一回崖，中间不往下看。你没往下看。', [1, 4], SP, ['dragonborn_s_goat'], {'DEX': 4}, [], {'行猎': 1}, {}),
    ('dragonborn_s_gate', '看守门者站班', '落闩插在脚边的雪里，人不动，剑也不动。你学着站，站到腿麻。', [1, 3], SP, ['dragonborn_s_stele', 'vow_recite', 'dragonborn_s_strings'], {'VGR': 4}, [], {'渊垒': 1, '摧锋': 1}, {}),
    ('dragonborn_s_burn', '学燃鳞者把火含住', '风雪天里，燃鳞者盔底下那半张脸一直冒白气。你学着把火含在嘴里，呛得直流眼泪。', [1, 3], SP, ['dragonborn_s_strings', 'dragonborn_s_stele'], {'VGR': 2, 'MANA': 2}, [], {'熔心': 1, '沸血': 1}, {}),
    ('dragonborn_s_festival', '金穗月的鳞誓祭', '山上的氏族在雪阶上续一回誓。你跟着大人把手按在插鳞石背面，石头是凉的。', [1, 4], SP, ['dragonborn_s_stele', 'vow_recite'], {'FTH': 4}, ['信仰'], {'渊垒': 1}, {}),
    ('dragonborn_s_shed', '替大人把蜕鳞送到炉边', '一把落闩要烧掉四代人的蜕鳞，不新打，只重铸。那一袋鳞，比你想的轻。', [2, 4], SP, ['dragonborn_s_gate', 'dragonborn_s_burn'], {'STR': 2, 'FTH': 2}, ['锻造'], {'千锤': 1}, {}),
    ('dragonborn_s_trial', '在风雪祭台下看逆鳞试炼', '“不看你的血有多浓，看你敢不敢走进去，走不走得出来。”晚回来一天的人，氏族不认。', [2, 4], SP, ['dragonborn_s_gate', 'dragonborn_s_burn', 'dragonborn_s_vow3'],
     {'VGR': 2, 'FTH': 2}, [], {'渊垒': 1}, {'xp': 2}),
    ('dragonborn_s_mine', '借一口热气', '赤鳞的矿工下矿道以前，先摸一摸赫尔曼坐过的那块石头。你也摸了，是热的。', [2, 5], SP, ['dragonborn_s_strings', 'dragonborn_s_burn'], {'VGR': 2, 'STR': 2}, ['采矿'], {'熔心': 1}, {}),
    ('dragonborn_s_wingless', '无翼的孩子也收进试炼', '赫尔曼要把无翼的和血弱的孩子也收进试炼，族里议了好些年。大人们吵的时候，你在门外从头听到了尾。', [3, 5], SP, ['dragonborn_s_trial', 'dragonborn_s_strings'],
     {'MIND': 2, 'FTH': 2}, [], {'断罪': 1}, {'ox': 'G'}),
    ('dragonborn_s_lin', '雪原上来的高个子姑娘', '在霜巨人当中长大的龙裔女孩，跟你同年。她先辨风，再看路，说话像报数。', [3, 5], SP, ['dragonborn_s_festival', 'dragonborn_s_goatclimb'], {'DEX': 2, 'MIND': 2}, [], {'行猎': 1},
     {'who': '莱茵娜（在霜巨人当中长大的龙裔，跟你同年）'}),
    ('dragonborn_s_crystal', '跟收晶的人讲价', '一袋龙晶倒在秤盘上，收晶的人还价。大人把袋子收起来说，那就换粮。你学会了这一招。', [3, 5], SP, ['dragonborn_s_mine', 'dragonborn_s_festival', 'dragonborn_s_shed'],
     {'MIND': 4}, ['鉴定'], {'天平': 1}, {}),
    ('dragonborn_s_downhill', '山下的人先看你的竖瞳', '下了雪阶，山下的人先看你的竖瞳，再看你的鳞。你学会了先笑一下。', [4, 5], SP, ['snow_step'], {'FTH': 2, 'MIND': 2}, ['交涉'], {'天平': 1}, {}),
    ('dragonborn_s_quit', '那几个不站的', '每一代都有几个不站的，没人追杀，碑上不再往下刻。其中一个下山以前，把木剑留给了你。', [3, 5], SP, ['dragonborn_s_gate', 'dragonborn_s_vow3'],
     {'DEX': 2, 'STR': 2}, ['武器熟练度'], {'天平': 1}, {'ox': 'C', 'hook': '他下山以前跟我说的那句话，我没告诉家里'}),

    # ---- 墨鳞的雷崖 ----
    ('dragonborn_i_gray', '生下来鳞是灰的', '别家的孩子笑你的鳞像炉灰。母亲说，等着，墨鳞的孩子都是这么过来的。', [0, 2], IN, ['p_dragonborn_ink'], {'VGR': 4}, [], {'渊垒': 1}, {}),
    ('dragonborn_i_count', '打雷的夜里数雷', '雷打得最勤的那一面崖。你跟兄弟姐妹比谁数得清一夜落了几道，数到天亮。', [0, 2], IN, ['p_dragonborn_ink'], {'MIND': 2, 'FTH': 2}, [], {'惊弦': 1}, {}),
    ('dragonborn_i_rod', '扛引雷的铁杆', '崖顶插着一排引雷的铁杆，锈一根换一根。你扛得动的头一根，只有你一半高。', [1, 3], IN, ['dragonborn_i_count', 'dragonborn_i_gray'], {'STR': 4}, [], {'千锤': 1}, {}),
    ('dragonborn_i_near', '雷落在三步外', '石头炸开，碎屑打在脸上。你没跑，头发竖了一夜，手心麻了三天。', [1, 3], IN, ['dragonborn_i_count'], {'MANA': 2, 'VGR': 2}, [], {'极光': 1}, {'xp': 2}),
    ('dragonborn_i_darken', '手背上的鳞一夜黑了一片', '你对着水盆看了半天，没告诉任何人。第二天一早，全家都知道了。', [2, 4], IN, ['dragonborn_i_gray', 'dragonborn_i_near'], {'VGR': 2, 'FTH': 2}, [], {'渊垒': 1}, {}),
    ('dragonborn_i_uncut', '插鳞石背面没凿的那一道', '族里有个下山去阿卡迪亚的人，再没回来，他的刻痕一直没凿。大人说，鳞誓祭那一月，他在那边朝天脊站着。', [2, 4], IN, ['dragonborn_i_gray', 'dragonborn_i_rod'],
     {'FTH': 4}, [], {'渊垒': 1}, {}),
    ('dragonborn_i_shield', '举一面木盾挨雨', '墨鳞出过举盾的人。你举的头一面是木头的，在崖口挨了一下午的雨，手没放下来。', [2, 4], IN, ['dragonborn_i_rod', 'dragonborn_i_near'], {'VGR': 2, 'STR': 2}, ['武器熟练度'], {'渊垒': 1}, {}),
    ('dragonborn_i_cloud', '看得出哪一片云要落雷', '大人出门以前先问你一句。你说今天别上崖顶，那一天谁也没上去。', [3, 5], IN, ['dragonborn_i_near', 'dragonborn_i_count', 'dragonborn_i_darken'],
     {'MIND': 4}, ['发现隐藏'], {'惊弦': 1}, {'ox': 'G'}),
    ('dragonborn_i_shelter', '雷季守崖口', '雷季山下有人上来避雷，族里轮着守崖口。轮到你的那一夜，上来了一家三口。', [3, 5], IN, ['dragonborn_i_shield', 'dragonborn_i_uncut'], {'VGR': 2, 'FTH': 2}, [], {'渊垒': 1, '悲悯': 1}, {'ox': 'G'}),
    ('dragonborn_i_black', '鳞黑透了的那一年', '鳞从手背黑到了肩头，光一照发蓝。那一年的鳞誓祭，族里的老人看了你一眼，点了点头。', [4, 5], IN, ['dragonborn_i_darken', 'dragonborn_i_uncut'], {'VGR': 2, 'MIND': 2}, [], {'渊垒': 1}, {'xp': 2}),

    # ---- 暖谷（天脊不认的散裔） ----
    ('dragonborn_w_steam', '光着脚在暖石上跑', '谷里一年到头冒白汽，雪落下来先化一半。你冬天也不穿鞋。', [0, 2], WA, ['p_dragonborn_warm'], {'VGR': 4}, [], {'行猎': 1}, {}),
    ('dragonborn_w_name', '散裔只报一个名字', '山上的孩子报鳞色当姓，你只报一个名字。你问父亲为什么，他说，名字是自己的。', [0, 2], WA, ['p_dragonborn_warm'], {'FTH': 2, 'MIND': 2}, [], {'天平': 1}, {}),
    ('dragonborn_w_wallfolk', '听墙上下来的人讲长垒', '谷里多半是墙上下来的人和他们的孩子。隔壁的老兵讲长垒，一讲就是一个冬天。', [0, 3], WA, ['p_dragonborn_warm'], {'MIND': 2, 'VGR': 2}, [], {'渊垒': 1}, {}),
    ('dragonborn_w_hood', '学会压低兜帽', '下山去集上，大人教你把兜帽压低，竖瞳往里藏。你压得太低，撞上了一根门柱。', [1, 3], WA, ['dragonborn_w_name', 'dragonborn_w_steam'], {'DEX': 4}, ['隐匿'], {'诡刃': 1}, {}),
    ('dragonborn_w_hunt', '跟谷里的猎队守雪坑', '暖谷的人自己找吃的。你跟着猎队趴在雪坑边，守到手冻僵，守到了一只雪兔。', [1, 4], WA, ['dragonborn_w_steam', 'dragonborn_w_wallfolk'], {'DEX': 2, 'VGR': 2}, ['采集'], {'行猎': 1}, {}),
    ('dragonborn_w_spring', '替大人看泉眼', '谷底的泉眼烫得煮得熟蛋。哪一天汽少了，你跑回去报，大人就去堵石缝。', [2, 4], WA, ['dragonborn_w_steam', 'dragonborn_w_hunt'], {'MIND': 2, 'VGR': 2}, ['料理'], {'鼎镬': 1}, {}),
    ('dragonborn_w_ask', '问路过的赤鳞认不认', '你问一个路过的赤鳞，要是你过了逆鳞试炼，氏族认不认你。他想了一下，说先去考，晚回来一天都不行。', [2, 4], WA, ['dragonborn_w_name', 'dragonborn_w_hood'],
     {'FTH': 2, 'VGR': 2}, [], {'渊垒': 1}, {'xp': 2}),
    ('dragonborn_w_wallgo', '跟着去长垒做活', '谷里的大人去长垒的巡礼旅店做活，带上了你。墙外飘着成片的蓝色战魂，你头一夜没睡着。', [3, 5], WA, ['dragonborn_w_wallfolk', 'dragonborn_w_hunt'],
     {'VGR': 2, 'FTH': 2}, ['旅行'], {'渊垒': 1}, {'xp': 2}),
    ('dragonborn_w_merc', '佣兵团来谷里招人', '“团里有一双竖瞳，夜里守营的人睡得稳些。”谷里比你大的几个跟着走了，你站在谷口送。', [3, 5], WA, ['dragonborn_w_hunt', 'dragonborn_w_hood'],
     {'STR': 2, 'DEX': 2}, [], {'诡刃': 1, '行猎': 1}, {}),
    ('dragonborn_w_salt', '一袋好盐换不来一头垫脚的', '一袋好盐加一句龙裔认的保，才换得来一头踏云岩羚。你没有保人，只换回了盐。', [3, 5], WA, ['dragonborn_w_ask', 'dragonborn_w_spring'],
     {'MIND': 2, 'FTH': 2}, ['交涉'], {'天平': 1}, {'hook': '天脊不认我，连一头岩羚都不肯卖给我'}),

    # ---- 阿卡迪亚外环的龙裔驻点 ----
    ('dragonborn_p_sweep', '屋顶上扫石台', '石台是给龙落脚的，龙一回也没落过。你问扫台的人哪一年会来，他说，扫着就是了。', [0, 3], PO, ['p_dragonborn_post'], {'FTH': 4}, [], {'天平': 1}, {}),
    ('dragonborn_p_wellview', '从墙根下数升降井', '外环第二道墙最高处看得见升降井一上一下。你数过一天上来几趟，没回来的那几趟你也数了。', [0, 2], PO, ['p_dragonborn_post'], {'MIND': 2, 'FTH': 2}, [], {'悲悯': 1}, {}),
    ('dragonborn_p_which', '“你是哪一支的鳞”', '驻点上的大人见了新来的龙裔，头一句先问这个。你也学着问，问到一个散裔，他把兜帽拉得更低了。', [1, 3], PO, ['dragonborn_p_sweep', 'dragonborn_p_wellview'],
     {'MIND': 2, 'FTH': 2}, ['交涉'], {'天平': 1}, {}),
    ('dragonborn_p_eggword', '屋里念给卵听的那一段话', '驻点是守卵人起的头。屋里的老人每天念一段给卵听的话，屋里一枚卵也没有。', [1, 4], PO, ['dragonborn_p_sweep'], {'MIND': 2, 'FTH': 2}, ['记忆'], {'天平': 1}, {}),
    ('dragonborn_p_hall', '在旅印大厅门口数人', '十八岁的人一个一个进去按印。你坐在台阶上，数他们出来的时候哭了几个。', [2, 4], PO, ['dragonborn_p_wellview', 'dragonborn_p_which'], {'FTH': 2, 'MIND': 2}, [], {'悲悯': 1}, {}),
    ('dragonborn_p_snap', '摔碗的那一下', '散裔在酒馆角落吃饭，兜帽一直没摘。有人在他背后摔了一只碗，他回头那一下，竖光收得比谁都快。你练了一个月。', [2, 4], PO, ['dragonborn_p_which'],
     {'DEX': 4}, [], {'诡刃': 1}, {}),
    ('dragonborn_p_carry', '给常来的小队背行囊', '没记名，不下井，只背到升降井口。队长说你背得稳，龙裔的孩子都背得稳。', [4, 5], PO, ['dragonborn_p_hall', 'dragonborn_p_eggword', 'dragonborn_p_snap'],
     {'STR': 2, 'VGR': 2}, ['旅行'], {'渊垒': 1}, {'xp': 2}),
    ('dragonborn_p_mapman', '地图室里抄图的老传奇', '总会的地图室里坐着一位墨鳞的老人，右臂抬不起来，拿左手抄图。你隔着门看了他一下午。', [3, 5], PO, ['dragonborn_p_hall', 'dragonborn_p_eggword'],
     {'FTH': 2, 'MIND': 2}, ['识字'], {'渊垒': 1}, {'who': '肯特·墨鳞（总会地图室里抄图的老传奇）'}),
    ('dragonborn_p_stone', '补石台缺的那一角', '一冬的雪压裂了石台一角。大人们吵了三天修不修，最后是你和扫台的人一块一块补上的。', [3, 5], PO, ['dragonborn_p_sweep', 'dragonborn_p_eggword'],
     {'STR': 2, 'DEX': 2}, ['石工'], {'千锤': 1}, {'ox': 'G'}),

    # ---- 高岚城王宫底下的石窟（955 年北麓撤下来的人家） ----
    ('dragonborn_g_ships', '三十七艘船的故事', '955 年北麓的村子撤下来，三十七艘空艇落在高岚城的泊架上。祖母每年讲一遍，船的数一回也没讲错。', [0, 2], GR, ['p_dragonborn_grotto'], {'FTH': 2, 'MIND': 2}, [], {'悲悯': 1}, {}),
    ('dragonborn_g_bells', '听窟顶的风铃认风', '石窟顶上开着气口，风一过，满窟的铃一齐响。你听铃认风，比空港的孩子还准。', [0, 2], GR, ['p_dragonborn_grotto'], {'MIND': 2, 'DEX': 2}, [], {'惊弦': 1}, {}),
    ('dragonborn_g_guest', '王宫底下的客人', '风铃不收你们的人头，照客待。入冬王宫的人送一车柴下来，你帮着码进窟里最深的那一间。', [1, 3], GR, ['dragonborn_g_ships', 'dragonborn_g_bells'], {'STR': 2, 'FTH': 2}, [], {'天平': 1}, {}),
    ('dragonborn_g_riders', '天天去泊架看空艇骑手', '那一年是一个风铃的骑手一刀一刀切开乱流，把船队推出了山脊。你想看清他们是怎么切风的。', [1, 4], GR, ['dragonborn_g_ships', 'dragonborn_g_bells'], {'DEX': 4}, [], {'惊弦': 1}, {}),
    ('dragonborn_g_glider', '趴在滑翔翼棚外头', '鹰哨军校的高空训练，外来的人付钱就能上。你没有钱，在棚外趴了一个夏天，把每一根绳都看熟了。', [2, 4], GR, ['dragonborn_g_riders', 'dragonborn_g_bells'],
     {'DEX': 2, 'MIND': 2}, [], {'惊弦': 1}, {}),
    ('dragonborn_g_song', '北麓的老歌', '窟里的老人唱北麓村子的歌，唱的是坠龙航线底下的雪。你唱给空港的孩子听，他们没听懂。', [2, 4], GR, ['dragonborn_g_ships', 'dragonborn_g_guest'], {'FTH': 4}, ['音乐'], {'悲悯': 1}, {}),
    ('dragonborn_g_north', '偷偷搭上往北的货艇', '大人们说北麓回不去了。你搭上一条往北的货艇，在半路叫人认出来，送了回来。', [3, 5], GR, ['dragonborn_g_song', 'dragonborn_g_riders'],
     {'DEX': 2, 'VGR': 2}, ['旅行'], {'行猎': 1}, {'ox': 'C', 'xp': 2, 'hook': '北麓那个村子还在不在，我想自己去看一眼'}),
    ('dragonborn_g_refuge', '暴风夜里的高地避难所', '遇到暴风，高地避难所对所有人开放，这是这座城最碰不得的底线。那一夜你站在门口替人领路。', [3, 5], GR, ['dragonborn_g_guest', 'dragonborn_g_song'],
     {'VGR': 2, 'FTH': 2}, [], {'渊垒': 1, '悲悯': 1}, {'ox': 'G'}),
    ('dragonborn_g_post', '替信使公所跑了一季的信', '兽耳信使家族的公所缺人手。你个子高，腿长，跑得不比他们慢。', [3, 5], GR, ['dragonborn_g_glider', 'dragonborn_g_guest'], {'DEX': 4}, ['旅行'], {'行猎': 1}, {}),

    # ---- 白石长垒的旧堡（铁灰鳞） ----
    ('dragonborn_k_dragon', '垛口上蹲着一头铁灰的飞龙', '守墙的人从它尾巴边上走过去，它眼皮也不抬。你头一回走过去，它抬了一下。', [0, 2], KE, ['p_dragonborn_keep'], {'FTH': 2, 'VGR': 2}, [], {'魔梭': 1}, {}),
    ('dragonborn_k_stand', '学大人站垛口', '重心压在前脚，肩放平。“铁灰鳞的人站在哪一段，那一段就不用再派人。”', [0, 3], KE, ['p_dragonborn_keep'], {'VGR': 4}, [], {'渊垒': 1}, {}),
    ('dragonborn_k_whistle', '吹破了三回音的铁哨', '养墙上飞龙的人吹铁哨叫它下来吃食。你的哨子吹破了三回音，它才肯下来一回。', [1, 3], KE, ['dragonborn_k_dragon'], {'DEX': 2, 'FTH': 2}, ['畜牧'], {'魔梭': 1}, {}),
    ('dragonborn_k_oil', '给重甲上油', '铁灰鳞惯穿重甲守城。甲片要一片一片上油，你擦完一身，天黑了。', [1, 4], KE, ['dragonborn_k_stand', 'dragonborn_k_dragon'], {'STR': 2, 'VGR': 2}, [], {'渊垒': 1}, {}),
    ('dragonborn_k_pilgrim', '停战纪念日的断门', '那一天断门敞开，两国的人在同一天走到碑前。你在碑脚下看见有人留了一只旧水壶。', [2, 4], KE, ['dragonborn_k_stand', 'dragonborn_k_oil'], {'FTH': 2, 'MIND': 2}, [], {'悲悯': 1}, {}),
    ('dragonborn_k_alarm', '警报钟一响', '“警报钟一响，双方先一起活下来，别的事留到以后再说。”你头一回听见它响，跟着大人跑上了墙。', [2, 4], KE, ['dragonborn_k_stand', 'dragonborn_k_whistle'],
     {'VGR': 2, 'DEX': 2}, [], {'渊垒': 1}, {'xp': 2}),
    ('dragonborn_k_nod', '墙那一边的人也点头', '墙那一边的兵隔着垛口跟你父亲点头。你问为什么，他说，铁灰鳞的人不骗人，也骗不了人。', [3, 5], KE, ['dragonborn_k_pilgrim', 'dragonborn_k_alarm'],
     {'MIND': 2, 'FTH': 2}, [], {'铁律': 1}, {'ox': 'L'}),
    ('dragonborn_k_forge', '修墙的矮人让你抡锤', '矮人最愿意收铁灰鳞的学徒。来修墙的矮人让你抡了一下午的锤，晚饭多给了你一块肉。', [3, 5], KE, ['dragonborn_k_oil', 'dragonborn_k_alarm'], {'STR': 4}, ['锻造'], {'千锤': 1}, {}),
    ('dragonborn_k_touch', '飞龙肯让你摸它的颈', '它低下头，你摸到鳞缝里的热。养龙的大人说，它认你了，可别骑。', [3, 5], KE, ['dragonborn_k_whistle', 'dragonborn_k_dragon'], {'FTH': 2, 'VGR': 2}, [], {'魔梭': 1}, {'xp': 2}),

    # ---- 养大方式自己的叶子 ----
    ('dragonborn_e_first', '学念头一句', '大人说，这一段话要念多久就念多久，中间不停。你念到第三句就睡着了。', [0, 2], {'anyorg': ['dragonborn_eggkeeper']}, ['o_dragonborn_eggkeeper'],
     {'MIND': 2, 'FTH': 2}, ['记忆'], {'天平': 1}, {}),
    ('dragonborn_e_throat', '一只旧护喉', '守卵人手上什么都不拿，身上只有一只护喉，天脊的冷会把嗓子冻裂。家里给了你一只旧的。', [2, 4], {'anyorg': ['dragonborn_eggkeeper']}, ['dragonborn_e_first'],
     {'VGR': 2, 'FTH': 2}, [], {'天平': 1}, {}),
    ('dragonborn_e_whole', '一口气念完整段', '从天黑念到天亮，中间一回也没停。念完的时候，你不知道是念给谁听的。', [4, 5], {'anyorg': ['dragonborn_eggkeeper']}, ['dragonborn_e_throat'],
     {'MIND': 2, 'FTH': 2}, [], {'天平': 1, '悲悯': 1}, {'xp': 2}),
    ('dragonborn_t_neck', '后颈的鳞先竖起来', '一头飞龙从山脊上飞过，你后颈的鳞先竖了起来，比大人还早半口气。', [0, 3], {'anyorg': ['dragonborn_tracker']}, ['o_dragonborn_tracker'], {'FTH': 2, 'DEX': 2}, [], {'行猎': 1}, {}),
    ('dragonborn_t_follow', '跟着追了一回', '追的是一头伤了翼的飞龙，追到它的巢边就停了。父亲说，伤成这样的，不追。', [2, 4], {'anyorg': ['dragonborn_tracker']}, ['dragonborn_t_neck'],
     {'DEX': 2, 'VGR': 2}, ['发现隐藏'], {'行猎': 1}, {'ox': 'G'}),
    ('dragonborn_t_blind', '站在柱子看不见的那一侧', '追鳞猎手不站在柱边。柱边那几个是站给人看的，他们防的是不打算叫人看见的那些。', [3, 5], {'anyorg': ['dragonborn_tracker']}, ['dragonborn_t_follow', 'dragonborn_t_neck'],
     {'DEX': 2, 'MIND': 2}, [], {'行猎': 1, '诡刃': 1}, {}),
    ('dragonborn_m_fire', '替守营的人添柴', '你睁着一双竖瞳坐在营火边，守营的人靠着你打了个盹。', [0, 2], {'anyorg': ['dragonborn_merc']}, ['o_dragonborn_merc'], {'VGR': 2, 'FTH': 2}, [], {'渊垒': 1}, {}),
    ('dragonborn_m_price', '看团长跟雇主谈价', '雇主压价，团长不还嘴，只把你父亲叫到桌边坐着。雇主看了一眼他的竖瞳，加了两成。', [2, 4], {'anyorg': ['dragonborn_merc']}, ['dragonborn_m_fire'],
     {'MIND': 4}, ['交涉'], {'天平': 1}, {}),
    ('dragonborn_m_road', '跟团跑了一趟护车', '没记名，只管喂马看车。夜里有人摸过来，你先看见了。', [3, 5], {'anyorg': ['dragonborn_merc']}, ['dragonborn_m_price', 'dragonborn_m_fire'],
     {'DEX': 2, 'VGR': 2}, ['旅行'], {'诡刃': 1, '行猎': 1}, {'xp': 2}),
    ('dragonborn_f_feed', '天不亮去喂它', '一桶生肉拎到垛口，它先闻你的手，再闻桶。', [0, 3], {'anyorg': ['dragonborn_flyer']}, ['o_dragonborn_flyer'], {'STR': 2, 'FTH': 2}, ['畜牧'], {'魔梭': 1}, {}),
    ('dragonborn_f_ill', '它病了的那一冬', '它不肯吃，你在垛口睡了七夜，把手塞在它翼底下取暖。', [2, 4], {'anyorg': ['dragonborn_flyer']}, ['dragonborn_f_feed'], {'FTH': 2, 'VGR': 2}, [], {'魔梭': 1, '悲悯': 1},
     {'b': {'t': '它没熬过那一冬', 'st': {'FTH': 4}, 'mk': {'悲悯': 1}, 'hook': '第三段垛口空了，家里再没养过别的'}}),
    ('dragonborn_f_scale', '它蜕下来最大的一片鳞', '你在它常卧的垛口底下捡到一片蜕鳞，最大的那一片。父亲说，往后护在胸口。', [3, 5], {'anyorg': ['dragonborn_flyer']}, ['dragonborn_f_ill', 'dragonborn_f_feed'],
     {'VGR': 2, 'MIND': 2}, [], {'渊垒': 1}, {'hook': '胸口那一片鳞是它的'}),
    ('dragonborn_c_room', '在屋里学收翼', '窗子开得高，你够不着。你在屋里学会了收翼，翼尖还是常把灯打翻。', [0, 2], {'anyorg': ['dragonborn_cloak']}, ['o_dragonborn_cloak'], {'DEX': 2, 'VGR': 2}, [], {'渊垒': 1}, {}),
    ('dragonborn_c_mistaken', '被人认成了真龙的幼体', '过路的人看见你斗篷底下的翼，跑去城里报信。第二天来了三拨人，父亲一拨一拨解释。', [2, 4], {'anyorg': ['dragonborn_cloak']}, ['dragonborn_c_room'],
     {'MIND': 2, 'FTH': 2}, [], {'天平': 1}, {'xp': 2, 'hook': '那三拨人里，有一拨留下了一张没署名的条子'}),
    ('dragonborn_c_out', '头一回不披斗篷出门', '你挑了一个下雪的早上，翼收到最紧，走到了集上。没有人跑，有一个孩子问你冷不冷。', [4, 5], {'anyorg': ['dragonborn_cloak']}, ['dragonborn_c_mistaken', 'dragonborn_c_room'],
     {'STR': 2, 'FTH': 2}, [], {'摧锋': 1}, {'ox': 'C'}),

    # ---- 哪一处都长得出来的（照四类血脉） ----
    ('dragonborn_x_sky', '天上过一头飞龙', '龙裔的大人都停下手里的活，抬头看了一会儿。你也停下来看，看到它飞没了。', [0, 2], {'race': ['dragonborn']}, ALLP, {'FTH': 2, 'MIND': 2}, [], {'惊弦': 1}, {}),
    ('dragonborn_x_spark', '打个嗝冒出一团火', '晾着的被子燎了个洞。母亲没骂你，先摸了摸你的喉咙，说吐息来得早。', [1, 3], {'race': ['dragonborn'], 'anysub': ['鳞裔', '角翼裔', '返祖']}, ['dragonborn_x_sky'],
     {'MANA': 2, 'VGR': 2}, [], {'熔心': 1}, {}),
    ('dragonborn_x_ears', '把头发留长盖住耳后', '你多出来的只有一双竖瞳和耳后几片细鳞。进了城，你把头发留长，盖住耳后。', [1, 3], {'race': ['dragonborn'], 'anysub': ['近人']}, ['dragonborn_x_sky'],
     {'DEX': 2, 'MIND': 2}, [], {'诡刃': 1}, {}),
    ('dragonborn_x_eat', '一顿吃三个大人的饭', '吃完就睡，睡醒又饿。邻居说你家养了一头小龙。', [1, 3], {'race': ['dragonborn'], 'anysub': ['角翼裔', '返祖']}, ['dragonborn_x_sky'], {'STR': 2, 'VGR': 2}, [], {'沸血': 1}, {}),
    ('dragonborn_x_kneel', '蹲下来跟小孩子说话', '寻常人跟你说话，眼睛看着你的肩膀。你学会了先蹲下来，跟小孩子说话不让他们仰头。', [3, 5], {'race': ['dragonborn'], 'anysub': ['角翼裔', '返祖']}, ['dragonborn_x_eat', 'dragonborn_x_spark'],
     {'FTH': 2, 'MIND': 2}, ['交涉'], {'天平': 1}, {'ox': 'G'}),
    ('dragonborn_x_gold', '正午浮出来的金鳞', '正午的日头底下，你眉骨和心口浮出几片金鳞，别的时候看不见。那一年天脊来了人，圣堂也来了人。', [2, 4], {'race': ['dragonborn']}, ['dragonborn_x_sky', 'dragonborn_x_spark', 'dragonborn_x_ears'],
     {'FTH': 2, 'MANA': 2}, [], {'断罪': 1, '极光': 1}, {'xp': 2, 'fl': ['dragonborn_gold'], 'hook': '天脊和圣堂都给我立了一页'}),
    ('dragonborn_x_noon', '正午不出门', '金鳞一露，街上的人就围上来。你把要办的事都挪到了早上和傍晚。', [3, 5], {'race': ['dragonborn'], 'fl': ['dragonborn_gold']}, ['dragonborn_x_gold'],
     {'MIND': 2, 'DEX': 2}, [], {'断罪': 1}, {}),
]

NOTES = '''出处：底卡 #494 龙裔社会、#542 龙裔四类（含四门种族专长）、飞龙十支里的铁龙（巢在白石长垒的旧堡、矮人最愿意收的学徒、两块大陆都不受审查）、苍银（守卵人）、金龙（正午显出来的金鳞，天脊审查、圣堂立案）；成卡〈流派·龙裔〉（鳞誓碑林、落闩、燃鳞者半张脸冒白气、守卵人的护喉、追鳞猎手站在柱子看不见的一侧、不站的人碑上不再往下刻）、〈迷宫纪·国史｜天脊的龙裔与真龙〉和〈迷宫纪·律法与官｜天脊的龙裔与真龙〉（报鳞色、散裔只报名字、墨鳞的灰鳞、暖谷、外环驻点和空石台、肯特的刻痕没凿、955 年三十七艘空艇和王宫底下的石窟、赫尔曼推鳞誓祭收无翼的孩子、逆鳞试炼晚回来不认、插鳞石）、凡世至强赫尔曼·赤鳞（尾甲上的彩绳、颈下那一片不碰、矿工摸他坐过的石头借热气）、肯特·墨鳞旅伴条（812 年以后右臂废了在地图室抄图、墨鳞的鳞黑得发蓝）、任务人物莱茵娜（983 年生，霜巨人养大，先辨风再看路）、魔宠图鉴踏云岩羚（垫脚的、只等你三口气、一袋好盐加一句龙裔认的保）、城区分层白碑长垒（停战纪念日断门敞开、碑脚下留东西、警报钟那一句、墙外的蓝色战魂）、高岚城城区分层（高地避难所、鹰哨军校滑翔翼棚、兽耳信使公所）。
新起的 ★：
1. 暖谷、墨鳞的雷崖、外环龙裔驻点、高岚城王宫底下的石窟、白石长垒的旧堡这五处在 983 到 1001 年还住着龙裔（前传那两条写到 970 年，往后的对照里写了暖谷、散裔、驻点和铁灰鳞，石窟那一批人 955 年以后住到几时卡里没写）。
2. 石窟顶上的风铃、入冬王宫送一车柴。墨鳞崖顶插着一排引雷的铁杆。驻点石台一冬压裂一角、孩子帮着补。
3. 三种养大方式：追鳞猎手的孩子、佣兵团营火边长大的（“团里有一双竖瞳，夜里守营的人睡得稳些”原是前传国史里的叙述，这里借成招人的话）、养墙上飞龙的人家（第三段垛口、铁哨，铁哨是照前传芬雅·灰鳞带的那一只推的）。守卵人家念的是“早就没有卵的那一段话”（流派·龙裔原话）。返祖的大斗篷那一家照底卡“容易被错认成真龙幼体”写，叶子里只写被认错、不写成真龙幼体。
4. 鳞誓祭上见过莱茵娜，只写认识。她来不来鳞誓祭卡里没写。
5. 前传的两个场面挪到 1001 年前后用：跟收晶的人讲价（那就换粮）、暖谷的孩子问路过的赤鳞认不认。
6. 一个不站的人下山以前把木剑留给你。金鳞那一片叶子给了记号 dragonborn_gold，接一片正午不出门。
7. 四颗小毛病照四类的种族专长写成孩子的样子（底卡专长名潜龙之血、龙鳞之护、龙威与吐息、近龙之躯没有拿来当名字，免得跟建档的种族专长重了）。
拿不准：逆鳞试炼几岁考卡里没写，又因为十八岁以前不就职，叶子里孩子只在风雪祭台下看，不考。赫尔曼推的那一件 1000 年议成什么样照这一局，叶子只写孩子在门外听。赤鳞是赫尔曼的氏族，叶子里的赤鳞都是别人，没把玩家落进赤鳞。肯特只隔着门看，不写交集。凯娜（984 年龙骑少女）这一份没写到，她在龙墓一带，这几处出生地挨不上。'''
