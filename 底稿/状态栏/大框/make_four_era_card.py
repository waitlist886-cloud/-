#!/usr/bin/env python3
# 四纪大框（11-08）：以发布卡（线上那一张，修格式、内框、远讯、成年线、生日都在）为底，并进 v12 的四纪全卷，四纪的大框和图一起进卡。
# 用户 11-08：“以当前的底卡为基底（功能性与bug修复已到位），按照v12新增的内容补全为完整的四纪元大框，世界书到位后着手修改优化主提示词与底层驱动世界书适配四纪元，并安排美术资源入卡”
# 计划和定数见同目录 四纪大框_进卡计划.md。替换对不上就停。
# 用法（仓库根上）：python -I -X utf8 底稿/状态栏/大框/make_four_era_card.py <发布卡.json> <v12卡.json> <输出目录>
#   v12卡：python -I -X utf8 out/进卡_v12/tools/build_v12.py . . <目录> --fast 打的那一张
# 这一步以后的先后（css_cdn → make_thin → into_card → 11-24 起的 make_dlc 切 DLC → split_card → zip_cards）写在 四纪大框_进卡计划.md 第五节。
import copy
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import history_far as HF          # noqa: E402
import four_era_prompt as FP      # noqa: E402  主提示词、后置词、驱动条目四纪适配
import four_era_art as FA         # noqa: E402  图床地址、立绘、Boss 图
import preload as PL              # noqa: E402  11-08 底层推演加强：§预载 叫醒下一轮要用的条目
LIMIT = 3100000   # 12-13 特性底下添解释那一行多了一万字上下，放到 310 万（样式在图床上，这道线只防失控）。12-02 立绘认全名的核对（four_era_art.portrait_guard）添了十来万字，放到 300 万。11-30 主角立绘照身份兜底添了一百多组别名，过了 260 万，放到 280 万。 平台的样式格上限是 2097152；11-22 起样式整份挪上图床（css_cdn.py），卡的样式格只剩一行注释，这里的上限只是防样式失控。11-29 手机适配那一段加进来以后过了 2097152，放到这个数
OUTNAME = '奥尔德兰_四纪大框.json'


def read(*p):
    return open(os.path.join(*p), encoding='utf-8', newline='').read().replace('\r\n', '\n')


def once(s, a, b, what=''):
    assert s.count(a) == 1, ('对不上', what, s.count(a), a[:70])
    return s.replace(a, b)


pub_p, v12_p, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.load(open(pub_p, encoding='utf-8'))
V = json.load(open(v12_p, encoding='utf-8'))
S = json.load(open(os.path.join(ROOT, 'src', 'rili_v7.json'), encoding='utf-8'))
card = copy.deepcopy(P)
pr = card['prompt']
sl, pl, vl = S['prompt']['lorebook'], P['prompt']['lorebook'], V['prompt']['lorebook']
NB = len(sl)
assert len(pl) == NB and len(vl) > NB, (len(pl), len(vl))

# ---------------- 世界书 ----------------
lb = copy.deepcopy(vl)
# 1. 触发：发布卡添的词（层级｜X、§评定、§战斗、接档……）接上；两边改触发的条目不重叠
n_trig = 0
for i in range(NB):
    if pl[i]['triggerWords'] != sl[i]['triggerWords']:
        # 11-29q：base_triggers.SPECIAL 里带 add 的条目，v12 那一头已经把那几个词添上了（下面第 148 行这里还会再添一回），这种多出来的词不算 v12 改了触发
        _sp_add = __import__('base_triggers').SPECIAL.get(vl[i]['content'].split('\n', 1)[0].strip(), {}).get('add', [])
        assert [w for w in vl[i]['triggerWords'] if w not in _sp_add] == sl[i]['triggerWords'], ('v12 也改了这一条的触发', i)
        lb[i]['triggerWords'] = copy.deepcopy(pl[i]['triggerWords'])
        n_trig += 1
    # 别的设置发布卡没动过，照 v12（四纪的黑名单在这里）
    assert {k: v for k, v in pl[i].items() if k not in ('content', 'triggerWords')} == {k: v for k, v in sl[i].items() if k not in ('content', 'triggerWords')}, i
# 2. 正文：发布卡整条换过的两条照发布卡；改过几处的六条在 v12（洗过稿）的正文上再改一遍；超程铭刻添第 7 条
lb[5]['content'] = pl[5]['content']
lb[1396]['content'] = pl[1396]['content']
for i, edits in FP.DRIVER_EDITS.items():
    c = lb[i]['content']
    for what, a, b in edits:
        c = once(c, a, b, '#%d %s' % (i, what))
    lb[i]['content'] = c
assert lb[1385]['content'].startswith(HF.INSCRIBE_HEAD), lb[1385]['content'][:30]
lb[1385]['content'] = lb[1385]['content'].rstrip() + HF.INSCRIBE_ADD
# 成年线、生日那几十条 v12 本来就有（洗稿层），核一下
for i in range(NB):
    if pl[i]['content'] != sl[i]['content'] and i not in (5, 1396, 1385) and i not in FP.DRIVER_EDITS:
        if '生于' in pl[i]['content']:
            for m in re.findall(r'生于[^｜\n]{4,30}', pl[i]['content']):
                assert m in lb[i]['content'], ('生日对不上', i, m)
# 3. 四纪适配：驱动条目和四纪常驻
FP.adapt_lore(lb, NB)
# 4. 底层推演加强（11-08）：底卡只扫玩家的世界条目照丙改成两边扫（回复那一侧只认 §预载 那一行），两边扫的大城添一支预载；拿条目名写进预载模拟一遍
n_pre1, n_pre2 = PL.apply(lb, NB)
pre_checked, pre_miss, pre_leak = PL.simulate(lb, NB)
assert not pre_leak, ('预载出岔子', pre_leak[:5])
print('预载：只扫玩家改成两边扫', n_pre1, '条，两边扫的添一支预载', n_pre2, '条；核了', pre_checked, '条，条目名写进预载叫不醒的', len(pre_miss), '条（规则类照甲不动，单子写进 预载叫不醒.txt）')
pr['lorebook'] = lb
print('世界书', len(lb), '条（底卡', NB, '）；发布卡的触发接上', n_trig, '条')

# ---------------- 提示词 ----------------
pr['systemPrompt'] = FP.system(P['prompt']['systemPrompt'])
pr['rearPrompt'] = FP.rear(P['prompt']['rearPrompt'])

# ---------------- 介绍页：v12 的（年表、成年线），发布卡改的八处照套 ----------------
t = V['introPage']
src = read(HERE, 'make_pub_card.py')
blk = src[src.index("t = card['introPage']"):src.index("card['introPage'] = t")]
import ast   # noqa: E402
n_intro = 0
for node in ast.walk(ast.parse(blk)):
    if isinstance(node, ast.Call) and getattr(node.func, 'id', '') == 'once':
        t = once(t, node.args[1].value, node.args[2].value, '介绍页')
        n_intro += 1
assert n_intro == 8, n_intro
import pc_portrait as PC   # noqa: E402  11-10 主角立绘
card['introPage'] = PC.intro(FP.intro(t))

# ---------------- 显示正则：转换那一组 + 四纪的展开 ----------------
convert = json.loads(read(HERE, 'rules_convert.json'))
frame = json.loads(read(HERE, 'rules_frame.json'))
# 11-24：“稳”那几条的名目表添了 判、家业、宠（robust_rules.REC），底本发布卡里还是旧名目表，核对时换回旧的再比
import robust_rules as _RR0   # noqa: E402
# 11-29r：转换那一组添了「稳·提到的记录名」（推演里带反引号提到记录名的不当记录），底本发布卡里没有这一条，核对时先放一边
_conv_old = [r for r in convert if r.get('name') not in ('稳·提到的记录名', '稳·正文那一行写长了', '稳·正文那一行写长了·兜底', '稳·正文那一行写歪了', '稳·补正文那一行', '稳·命运骰改名', '稳·骰挪到环境后', '稳·骰印·对上', '稳·骰印·对不上', '稳·判对骰', '稳·正文句尾的骰注', '稳·正文里带数值的括号注', '稳·正文里的加粗', '稳·叙述里的破折号', '稳·正文里的【】')]   # 12-06 骰印三条          # 11-30 正文那一行写长了的两条，底本发布卡里也没有
assert all(P['assistantRegexReplace'][k]['regex'] == _conv_old[k]['regex'].replace(_RR0.REC, _RR0.REC_OLD) for k in range(len(_conv_old))), '转换那一组跟发布卡的不一样'
# 11-23 状态栏第三轮（用户回“按照倾向”）：“转”那一组一百三十二条是把老卡的旧 HTML 回复转成记录的，四纪大框是新卡，没有那样的对话，拿掉，
# 给检定演出、命星页、家业页腾显示正则的条数（日里上限五百）。“稳”那四十三条（模型写歪了的兜底）留着。
# 现有十六个样本拿掉前后展开出来一字不差（第三轮/check_drop_convert.mjs）。旧档转换、读档是玩家贴进来的字，不走显示正则，照旧能用。
convert = [r for r in convert if not (r.get('name') or '').startswith('转')]
rules = []
for r in convert + frame:
    r = dict(r)
    r.pop('name', None)
    rules.append(r)
# 认纪元：日期写歪了、哪一纪都没认出来的，算迷宫纪（发布卡那一条的意思），排在认纪元那几条后头
k = max(i for i, r in enumerate(rules) if '<i class="sz-era era-' in r['replaceString']) + 1
maze = next(r for r in rules if '<i class="sz-era era-maze"' in r['replaceString'])
rules.insert(k, dict(maze, regex='/(<summary class="sz-head">)(?!<i class="sz-era)/',
                     replaceString=re.sub(r' data-y="[^"]*"', ' data-y=""', maze['replaceString'])))
# 12-04 立绘表按纪拆开（外链样式/css_cdn.py 文件头）：纪的记号在 <summary> 里头，样式要认它只能靠 :has；这里把它再抄一枚放在状态栏前头，
# 跟各页同级，一纪一份的立绘样式拿「记号 ~ 各页」认，不用 :has。排在认纪元那几条和上头兜底那一条后头
rules.insert(k + 1, dict(maze, regex='/(<details class="sz-hud"[^>]*>)(?=<summary class="sz-head"><i class="sz-era (era-[a-z]+)" data-y="([^"]*)")/',
                         replaceString='<div class="sz-eram $2" data-y="$3"></div>$1'))
rules = FA.rules(rules)
card['assistantRegexReplace'] = rules
assert len(rules) <= 500, len(rules)

# ---------------- 样式：底卡原来的样式（旧对话要用）＋四纪大框，图走图床 ----------------
st = P['injectStyles']
old = st[:st.index('/* ==== 大框')]
css = FA.css(read(HERE, 'frame.css'))
assert '__ART__' not in css, re.findall(r'__ART__/[^"]*', css)[:5]
# 11-10 清样式：底卡原来那一段里认旧 HTML 状态栏（arc-* 那一套）和介绍页类名的样式，旧回复都经转换那一组变成新的了，用不上，删掉（old_css_trim.py）
import old_css_trim as OT   # noqa: E402
pc_css = '\n'.join(PC.css_lines())
old, n_old, c_old = OT.for_card(old, rules, css + '\n' + pc_css)
print('底卡原来的样式删了 %d 条（%d 字），留 %d 字' % (n_old, c_old, len(old)))
card['injectStyles'] = old.rstrip() + '\n' + css + '\n' + pc_css
assert len(card['injectStyles']) <= LIMIT, len(card['injectStyles'])

# ---------------- 快捷键、更新说明 ----------------
card['options'] = FP.options(P['options'])
card['changelog'] = FP.CHANGELOG + P['changelog']
card['changelog'] = card['changelog'][:2048]

os.makedirs(outdir, exist_ok=True)
with open(os.path.join(outdir, '预载叫不醒.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('# 底卡两边扫的条目，拿条目名写进一行 §预载 叫不醒的（多半是题目写成一句话的规则条，照方向稿丙不动）\n')
    for i, fd, t in pre_miss:
        f.write('#%d\t%s\t%s\n' % (i, fd, t))
# 底卡触发修订（base_triggers.py，含 name_paren 那七十八条；用户 11-08“一起改”）。v12 打包时已经套过，这里再套一回只是兜底，正常改 0 条
import base_triggers as BT  # noqa: E402
_bt = BT.apply(card['prompt']['lorebook'], NB)
print('底卡触发修订（v12 里已经改过的不算）：「名（」%d 条，深度 1 改 2 的 %d 条，深度 0 改 1 的 %d 条，守住的词 %d 个，防抢话开关 %d 条' % (len(_bt['名（']), len(_bt['深度1改2']), len(_bt['深度0改1']), len(_bt['守住的词']), len(_bt['防抢话开关'])))
# 11-10 照《命定之诗》对照加的功能（features_1110.py）：命运骰、种子、三个开关、几节提示词、存读档两条、菜单。新条目接在世界书末尾
import features_1110 as FT  # noqa: E402
_nf = FT.apply(card, four=True)
card['options'] = PC.options(card['options'])   # 11-10 输入框菜单添「主角立绘」
print('11-10 新功能：新条目 %d 条，菜单 %d 项' % (_nf, len(card['options']['items'])))
# 11-12 玩家反馈那一轮（fix_1112.py、mod_page.py）：迷雾、人不围着主角转、好感知情才记和上限、推演的要知做和不在场、远讯、文风、MOD 的扩展页。
# 新条目三份（底卡新条目/ 日用器物、知识变现、领地）由下面 GE.apply_1001_new 照旧收，挡别纪
import fix_1112 as FX      # noqa: E402
import mod_page as MP      # noqa: E402
_fx = FX.apply(card, four=True)
_mp = MP.apply_rules(card['assistantRegexReplace'])
rules = card['assistantRegexReplace']
assert len(rules) <= 500, len(rules)
card['injectStyles'] = card['injectStyles'].rstrip() + '\n' + MP.css(MP.L_PUB, MP.R_PUB) + '\n'
assert MP.L_PUB + ':has(.t-news input:checked) .p-news{display:block}' in card['injectStyles'], '扩展页的样式前缀跟这一张对不上'
print('11-12 修复：世界书改 %d 处，显示规则添 %d 改 %d' % ((_fx,) + _mp))
# 11-10 基本算式（用户回“甲，其余也都按倾向来”）：通用两条（说话咏唱与动作、价钱怎么算），1001 年的路程和产业挡别纪接上，四纪主要地点添「从这里出发」
import general_entries as GE  # noqa: E402
import route_blocks as RB     # noqa: E402
_g = GE.apply_general(card)
_n1 = GE.apply_1001_new(card)
_rb, _rbm = RB.apply(card['prompt']['lorebook'], NB)
assert not _rbm, ('从这里出发对不上条目', _rbm[:5])
print('11-10 基本算式：通用条目 %d 条，1001 年路程产业 %d 条（同时满足1001年以后的底座），从这里出发 %d 处' % (_g, _n1, _rb))
# 11-10 夜 骨骼补完：骰表/*.md 的加权骰表（路上、天气、差事、迷宫馈赠），触发在 dice_tables.py 里配
import dice_tables as DT      # noqa: E402
_dt = DT.apply(card)
print('11-10 骰表：%d 张，接了 %d 条加权条目' % _dt)
# 11-10 主线按幕拆（split_acts.py，用户：“主线按幕拆吧”）：一条主线拆成骨架和各段，潮汐格写到哪一段叫醒哪一段，新条目接在末尾。最后一步套，前面按下标找条目的模块不受影响
import split_acts as SA  # noqa: E402
_sa = SA.apply(card['prompt']['lorebook'])
_sp, _ns, _nc = SA.simulate(card['prompt']['lorebook'])
assert not _sp, ('主线按幕拆模拟出岔子', _sp[:5])
assert not _sa['没拆'], ('有主线拆不了', _sa['没拆'])
_mid = sorted(_sa['每轮多半'])[len(_sa['每轮多半']) // 2]
_mid0 = sorted(_sa['每轮原来'])[len(_sa['每轮原来']) // 2]
print('主线按幕拆：%d 条主线，新添段 %d 条（世界书 %d 条）；一轮醒的主线字数中位 %d → %d（骨架加最大一段）；模拟 %d 段 %d 条骨架，问题 0' % (
    _sa['拆了'], _sa['新条目'], len(card['prompt']['lorebook']), _mid0, _mid, _ns, _nc))
# 11-17 机械瘦身（slim_card.py，用户回“就做1吧”）：时段钥匙里抄的开局口令拿掉（凭证头一行带年份，外壳 shell.js 跟着改了），认旧 HTML 状态栏的锚拿掉。
# 拿四本书每一条主线的凭证、自己报年份的几个年份、回复里的底座、1001 年的凭证，比改前改后醒的条目
import slim_card as SC  # noqa: E402
_lb0 = copy.deepcopy(card['prompt']['lorebook'])
_sl = SC.apply(card['prompt']['lorebook'])
_sp2, _, _ = SA.simulate(card['prompt']['lorebook'])
assert not _sp2, ('瘦身以后主线按幕拆的模拟出岔子', _sp2[:5])
_rep = SC.check(_lb0, card['prompt']['lorebook'], ROOT)
_bad = [x for x in _rep['lost'] + _rep['mixed_lost'] if x[2] != '黑名单挡年份']
assert not _bad and not _rep['reply_diff'], ('瘦身以后叫不醒', _bad[:8], _rep['reply_diff'][:3])
print('11-17 瘦身：改 %d 条，触发省 %.2fMB，黑名单省 %.2fMB；核了 %d 种凭证，少醒 %d 处都是凭证带上年份以后黑名单挡下的（那一年还没有的东西），多醒 %d 处，回复里的底座醒的一样' % (
    _sl['条目'], _sl['触发字节'] / 1048576, _sl['黑名单字节'] / 1048576, _rep['cases'], len(_rep['lost']), _rep['gained']))
del _lb0
# 11-25 本地干跑修，底卡侧那一半（gate_1125.py；报告 tools/dryrun/报告_11-25.md 第 2、3、7、18 条，备注 底稿/收尾_11-25/干跑修/目录条与底卡侧.md）：
# 战斗栏、伤害公式、委托那一组添预载钥匙，战斗栏和伤害公式另认玩家动兵器的话；底卡写 1001 年的条目照表补挡别纪（建档页整份凭证里的套话漏过的那几条，
# 加委托、势力、城、自然地理四组在前三纪整组挡）；种族那一组在凭证里只认【二·种族胎骨】那一节；1001 年老凭证叫醒旅印权限表；
# make_index.py 出的目录条里 1001 年那几条的触发照 1001 年常驻改。末了拿凭证和回复底座把别纪头一轮里还醒着的底卡侧条目列进 别纪头一轮_底卡.txt，
# 再对一遍卡里的目录条是不是过期了（过期只提醒，不停）。
import gate_1125 as G25  # noqa: E402
_g25 = G25.apply(card['prompt']['lorebook'], NB, ROOT, outdir)
print('11-25 干跑修（底卡侧）：预载钥匙 %s；别纪的门补了 %d 条；种族只认胎骨那一节 %d 条；1001 老凭证添一支 %d 条；1001 年的目录条 %d 条；'
      '别纪头一轮里还醒着的底卡侧条目 %d 条，其中没分过类的 %d 条（单子在 别纪头一轮_底卡.txt）' % (
          '、'.join('%s %d' % kv for kv in _g25['预载'].items()), _g25['别纪的门'], _g25['种族只认胎骨那一节'], _g25['1001老凭证'], _g25['1001目录条'],
          _g25['别纪头一轮还醒'], _g25['没分过类']))
# 11-26 玩家反馈（月银纪祭火，主线和旅伴从第三轮起叫不醒）：模型把潮汐格写成「祭火·第一堆火一幕」，漏了主线名后头那个点。
# 触发、黑名单里紧跟名字的「·」放宽成「· 或 X幕、幕间、收束」（tide_tol.py）
import tide_tol as TT  # noqa: E402
print('11-26 头一轮叫醒这一条主线的旅伴：%d 条主线、%d 条旅伴添了开局时段' % TT.opening_companions(card['prompt']['lorebook']))
print('11-26 潮汐格漏点也认：改了 %d 条、%d 处' % TT.apply(card['prompt']['lorebook']))
print('11-26 入局两轮：建档那一层扫描深度提到 3 的 %d 条；若娜瓦那一条认凭证' % TT.ruju(card['prompt']['lorebook'], ROOT))
# 12-03 早期器物改名：正文和标题是新名，底本带来的触发只认旧名，照 别名.json 两个名字都认（relic_alias.py）
import relic_alias as RA  # noqa: E402
_ra = RA.apply(card['prompt']['lorebook'])
assert not _ra[2], ('改了名的器物有新名一条触发也没挂上', _ra[2])

# 12-16 玩家反馈：自由着过到 2899 年，主线没人提醒；在往后的纪问老传奇从前的人和事，条目叫年份门挡着（old_days.py）
import old_days as OD  # noqa: E402
print('12-16 ' + OD.apply(card['prompt']['lorebook']))
print('12-03 器物改名：%d 条的触发添了新名，%d 处' % _ra[:2])
_n_idx, _idx_miss, _idx_diff = _g25['目录条']
print('目录条：卡里 %d 条%s' % (_n_idx, '，跟这张卡现在该出的一样' if not (_idx_miss or _idx_diff) else
                         '；过期了，拿这张卡重跑 底稿/DLC/tools/make_index.py 再打一回（少了 %d 条：%s；不一样 %d 条：%s）' % (
                             len(_idx_miss), '、'.join(_idx_miss[:6]), len(_idx_diff), '、'.join(_idx_diff[:6]))))
# 11-23 主提示词重写第一段（prompt_stage1.py，用户回“都照倾向”）：主提示词里只属于迷宫纪 1001 年的世界硬锚、手边的东西、名录，
# 原文搬进新开的「迷宫纪·常驻｜这一局在迷宫纪1001年」，主提示词留四纪通用的。主提示词前头几步都套完了才切，所以放最后
# 11-23 第二、三段（用户回“直接做第二第三吧”）：四纪大框的主提示词、后置词、1001 年的常驻改读自己的源稿 主提示词/（prompt_src.py），
# 上面各步在底本上改出来的主提示词和后置词不再进卡，存一份在输出目录当对照（主提示词_流水线.txt、后置词_流水线.txt）。
# 往后改四纪大框的主提示词改 主提示词/ 下的文件；四份四纪常驻在这里补三句（路、立绘、地点）
import prompt_src as PSRC  # noqa: E402
_ps = PSRC.apply(card, SC.cases(ROOT))
for _n, _t in zip(('主提示词_流水线.txt', '后置词_流水线.txt'), _ps['流水线']):
    with open(os.path.join(outdir, _n), 'w', encoding='utf-8', newline='\n') as f:
        f.write(_t)
print('11-23 主提示词读源稿（%d 节）：主提示词 %d → %d 字，后置词 %d → %d 字，1001 常驻 %d 字，四份四纪常驻各添 %s 字；核了 %d 种凭证和回复，1001 常驻只在 1001 年的局里醒' % (
    (_ps['节'],) + _ps['主提示词'] + _ps['后置词'] + (_ps['常驻1001'], '、'.join(str(v) for v in _ps['四纪常驻添'].values()), _ps['核'])))
print('11-28 前置词读源稿：%d → %d 字；输出模板补 %d 处' % (_ps['前置词'] + (_ps['输出模板改'],)))
if _ps['提醒']:
    print(_ps['提醒'])
# 12-05 夜：平台给本体的显示正则也套 safe-regex 那道检查（一条至多 25 个量词、量词不许套量词，? 也算），过不了的整条不用、不报。
# 12-05b 底座那一条添了「成长」到 27 个量词，平台上整条没了，头上只剩原样的底座，本地复刻台照旧拆得开，查了一夜。这里拦住
import safe_regex_py as SRX  # noqa: E402
SRX.check_card(card)
print('12-05 显示正则 %d 条都过 safe-regex（一条至多 %d 个量词、量词不套量词）' % (len(rules), SRX.LIMIT))
path = os.path.join(outdir, OUTNAME)
with open(path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(card, f, ensure_ascii=False, separators=(',', ':'))
print('ok', path, os.path.getsize(path) // 1024, 'KB；正则', len(rules), '条；样式', len(card['injectStyles']), '字；主提示词', len(pr['systemPrompt']), '字')
