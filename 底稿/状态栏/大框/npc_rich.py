#!/usr/bin/env python3
# 同行页丰富化（12-03，方向稿 根目录 饰品负担与同行栏_方向稿.md）。眼下只是样张：没接进 make_rules_frame.py、make_css_frame.py，没进卡。
#   心声（§角色念｜心情｜心里话，替下 §角色话 的气泡）、状态行末尾的「身体」小牌、关系因果四栏换名（对主角、想做成、约定、最近变化，显示规则本来就通用）、
#   装备排在立绘两侧的槽位里（外层、饰品两层切换，悬停出小卡）、饰品层一条负担、私产画成格子。
#   python -I -X utf8 底稿/状态栏/大框/npc_rich.py mock <出目录>
#       拿现行成卡临时加规则和样式，出 <出目录>/卡.json、样式.css、样本.txt，再照末尾印的命令截图。
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
NL = chr(10)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
SCOPE ='.custom-styles .rili-markdown-renderer:has(.sz-hud)'

CSS = r'''
/* ---- 同行页丰富化（样张） ---- */
/* 心声：一只想事情的气泡，头上一枚心情的小牌 */
@R@ p.sz-npc-say.sz-think{padding:30px 16px 12px 18px;border-radius:18px;background:linear-gradient(140deg, color-mix(in srgb, #e9a6c4 13%, transparent), color-mix(in srgb, var(--fm-acc) 7%, transparent));box-shadow:inset 0 0 0 1px color-mix(in srgb, #e9a6c4 34%, transparent);font-size:14.5px}
@R@ p.sz-npc-say.sz-think::before{content:"心声";left:16px;top:9px;font-family:inherit;font-size:10.5px;line-height:1.4;letter-spacing:.2em;color:#e9a6c4}
@R@ p.sz-npc-say.sz-think::after{content:"";position:absolute;left:22px;bottom:-9px;width:9px;height:9px;border-radius:50%;background:color-mix(in srgb, #e9a6c4 30%, #14143a);box-shadow:-9px 8px 0 -2px color-mix(in srgb, #e9a6c4 24%, #14143a)}
@R@ p.sz-npc-say.sz-think>em{position:absolute;right:12px;top:7px;font-style:normal;font-family:var(--fm-sans, inherit);font-size:11px;line-height:19px;padding:0 9px;border-radius:10px;color:#f3c3d8;background:color-mix(in srgb, #e9a6c4 18%, transparent)}
/* 身体：状态小牌里添一种 */
@R@ .sz-cond>i[data-k="身体"]{--cc:#9fd3a6;flex-basis:100%}
@R@ :is(.sz-gr,.sz-ga) em:empty{display:none}
@R@ .b-i>b:empty{display:none}
@R@ .sz-ga[data-c="职业能力"]:is([data-q="专长"],[data-q="独有机制"]){--q:#e0a63c}
@R@ .sz-ga[data-c="职业能力"][data-q="被动"]{--q:#5fae7b}
@R@ .sz-ga[data-c="职业能力"][data-q="主动"]{--q:#4f8fd8}
/* 关系：新添三种小笺的颜色 */
@R@ .sz-rel[data-k*="对主角"]{--rc:#e9a6c4}
@R@ .sz-rel[data-k*="想做"]{--rc:#9fd3a6}
@R@ .sz-rel[data-k*="约定"]{--rc:#e5b45e}
/* 私产：格子 */
@R@ .sz-owns{display:grid;grid-template-columns:repeat(auto-fill,minmax(62px,1fr));gap:10px 8px}
@R@ .sz-own{flex-direction:column;gap:5px;padding:8px 4px 7px;border-radius:10px;text-align:center}
@R@ .sz-own .sz-ic{width:38px;height:38px}
@R@ .sz-own b{font-size:11px!important;line-height:1.35}
/* 负担条的样子（电脑上钉在立绘底下，手机上跟在饰品那一块后头） */
@R@ .sz-load{display:block;margin-top:10px}
@R@ .sz-load .sz-bar{--c:#c9a6e9;display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto 6px;align-items:center;column-gap:8px;row-gap:4px;font-size:12px;color:var(--fm-ink2)}
@R@ .sz-load .sz-bar>b{font-size:11.5px!important;font-weight:600!important;letter-spacing:.06em;white-space:nowrap;color:var(--fm-ink)!important}
@R@ .sz-load .sz-bar>em{justify-self:end;font-style:normal;font-variant-numeric:tabular-nums}
@R@ .sz-load .sz-bar .sz-trk{grid-column:1 / -1;height:6px}
@R@ .sz-load[data-o="吃力"] .sz-bar{--c:#e5b45e}
@R@ .sz-load:is([data-o="过载"],[data-o="撑裂"]) .sz-bar{--c:#e0755a}
@R@ .sz-load[data-o="吃力"]::after{content:"吃力：耐力和魔力回得慢"}
@R@ .sz-load[data-o="过载"]::after{content:"过载：每轮掉耐力，检定吃亏，污染在涨"}
@R@ .sz-load[data-o="撑裂"]::after{content:"撑裂：身体在受伤，随时有一件要迸开"}
@R@ .sz-load::after{display:block;margin-top:4px;font-size:11px;line-height:1.5;color:var(--c, var(--fm-ink2))}
@R@ .sz-load[data-o="吃力"]::after{color:#e5b45e}
@R@ .sz-load:is([data-o="过载"],[data-o="撑裂"])::after{color:#e0755a}
@R@ .sz-lay{display:none}
@media (min-width:901px){
  /* 装备：立绘两侧各四格，跟主角的人偶一个排法。装备、饰品两块叠在立绘那一格上，靠切换钮换层 */
  @R@ .sz-npc:not([data-walkon]) .sz-npc-b:has(.sz-nc[data-k="装备"]){grid-template-columns:304px minmax(0,1fr);column-gap:20px}
  @R@ .sz-npc-b:has(.sz-nc[data-k="装备"])>.sz-por{margin:0 56px}
  @R@ .sz-npc-b>.sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"]){display:block!important;grid-column:1;grid-row:1 / span 30;position:sticky;top:116px;align-self:start;margin:0;min-height:332px;pointer-events:none;animation:none}
  @R@ .sz-npc-b>.sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"])>.sz-ht{display:none}
  @R@ .sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"])>.sz-gears{grid-template-columns:46px 46px;grid-template-rows:repeat(4,66px);grid-auto-flow:column;justify-content:space-between;gap:6px 0}
  @R@ .sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"]) .sz-gr{position:relative;flex-direction:column;gap:3px;pointer-events:auto}
  @R@ .sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"]) .sz-gr>.sz-ic{width:46px;height:46px}
  /* 12-03 认不出名字的装备照部位给一个兜底图标（原来落到通用的皮包上）。不带 @R@ 前缀、整条包在 :where 里，权重低过 bag_icons 照名字认的 */
  :where(.sz-gr[data-s^="主手"]){--ix:0;--iy:0}
  :where(.sz-gr[data-s^="副手"]){--ix:7;--iy:0}
  :where(.sz-gr[data-s^="头"]){--ix:3;--iy:1}
  :where(.sz-gr:is([data-s^="上衣"],[data-s^="甲"])){--ix:1;--iy:1}
  :where(.sz-gr[data-s^="下装"]){--ix:7;--iy:1}
  :where(.sz-gr:is([data-s^="鞋"],[data-s^="足"])){--ix:5;--iy:1}
  :where(.sz-gr[data-s^="手套"]){--ix:4;--iy:1}
  :where(.sz-gr:is([data-s^="披挂"],[data-s^="外层"])){--ix:6;--iy:1}
  :where(.sz-gr:is([data-s^="内衣"],[data-s^="内裤"],[data-s^="袜"],[data-s^="内层"])){--ix:11;--iy:1}
  :where(.sz-nc[data-k="饰品"] .sz-gr){--ix:8;--iy:1}
  @R@ .sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"]) .sz-gr::after{content:attr(data-s);font-size:10.5px;line-height:1.2;letter-spacing:.06em;color:var(--fm-ink2);white-space:nowrap}
  @R@ .sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"]) .sz-gr>span{display:none;position:absolute;left:54px;top:-4px;z-index:9;width:214px;padding:10px 13px 11px;border-radius:10px;background:color-mix(in srgb, var(--fm-band, #12123a) 96%, #000);box-shadow:0 10px 26px rgb(0 0 0 / .55), inset 0 0 0 1px color-mix(in srgb, var(--q, var(--fm-acc)) 60%, transparent)}
  @R@ .sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"]) .sz-gr:nth-child(n+5)>span{left:auto;right:54px}
  @R@ .sz-nc:is([data-k="装备"],[data-k="饰品"],[data-k="内层"]) .sz-gr:hover>span{display:block}
  /* 换层：外层、饰品、内层三枚。钮在立绘底下；一枚没点就是外层 */
  @R@ .sz-lay{position:absolute;left:30px;right:30px;top:298px;display:flex;justify-content:center;pointer-events:auto;border-radius:12px}
  @R@ .sz-lay>label{position:relative;cursor:pointer;padding:2px 13px;font-size:11.5px;letter-spacing:.1em;color:var(--fm-ink2);box-shadow:inset 0 0 0 1px var(--fm-line)}
  @R@ .sz-lay>label:first-child{border-radius:12px 0 0 12px}
  @R@ .sz-lay>label:last-child{border-radius:0 12px 12px 0}
  @R@ .sz-lay>label::before{content:attr(data-l)}
  @R@ .sz-lay>label>input{position:absolute;opacity:0;pointer-events:none}
  @R@ .sz-lay>label:has(input:checked),@R@ .sz-lay:not(:has(input:checked))>label[data-l="外层"]{color:var(--fm-acc2);background:color-mix(in srgb, var(--fm-acc) 18%, transparent)}
  @R@ .sz-npc-b:not(:has(.sz-lay label[data-l="饰品"] input:checked))>.sz-nc[data-k="饰品"]{visibility:hidden}
  @R@ .sz-npc-b:not(:has(.sz-lay label[data-l="内层"] input:checked))>.sz-nc[data-k="内层"]{visibility:hidden}
  @R@ .sz-npc-b:has(.sz-lay label:not([data-l="外层"]) input:checked)>.sz-nc[data-k="装备"]>.sz-gears{visibility:hidden}
  /* 12-03 同上（gear3.py 那一段）：认“选中的是哪一层”的正面写法，跟上头两条“没选中就藏”并着用 */
  @R@ .sz-npc-b:has(.sz-lay label:not([data-l="饰品"]) input:checked)>.sz-nc[data-k="饰品"]{visibility:hidden!important}
  @R@ .sz-npc-b:has(.sz-lay label:not([data-l="内层"]) input:checked)>.sz-nc[data-k="内层"]{visibility:hidden!important}
  @R@ .sz-lay:has(label:not([data-l="外层"]) input:checked)>label[data-l="外层"]{color:var(--fm-ink2);background:none}
  /* 12-04 群里：“有些人居然不穿内层的”。骨架只在贴身衣物里有超凡款时才写内层那一行，多数人这一层是空的；空着的时候在钮底下补一句 */
  @R@ .sz-npc-b:not(:has(>.sz-nc[data-k="内层"])) .sz-lay:has(label[data-l="内层"] input:checked)::after,@R@ .sz-npc-b:not(:has(>.sz-nc[data-k="饰品"])) .sz-lay:has(label[data-l="饰品"] input:checked)::after{position:absolute;left:-30px;right:-30px;top:calc(100% + 10px);text-align:center;font-size:11.5px;line-height:1.6;letter-spacing:.06em;color:var(--fm-ink2);pointer-events:none}
  @R@ .sz-npc-b:not(:has(>.sz-nc[data-k="内层"])) .sz-lay:has(label[data-l="内层"] input:checked)::after{content:"贴身穿的是寻常衣物，没有带效果的"}
  @R@ .sz-npc-b:not(:has(>.sz-nc[data-k="饰品"])) .sz-lay:has(label[data-l="饰品"] input:checked)::after{content:"身上没有戴饰品"}
  /* 负担：饰品层底下一条 */
  @R@ .sz-load{position:absolute;left:0;right:0;top:330px;display:block;pointer-events:auto}
}
'''


def css():
    import gear3
    return (CSS + gear3.css3()).replace('@R@', SCOPE)


def patch_rules(R):
    """R：成卡的 assistantRegexReplace。照规则的正则认位置，添三条、改三条。"""
    def find(pred):
        hit = [i for i, r in enumerate(R) if pred(r)]
        assert len(hit) == 1, hit
        return hit[0]

    def mk(rx, rep, name='同行·新'):
        return {'name': name, 'regex': rx, 'replaceString': rep, 'enabled': True, 'messageRole': 'assistant', 'applyMode': 'front-end'}
    for r in R:           # 认得的名目里添上 角色念（不然会被当成玩家自己加的模组，挪去扩展页）
        r['regex'] = r['regex'].replace('角色签|角色话', '角色签|角色念|角色话')
    i = find(lambda r: r['regex'].startswith('/§角色话｜'))
    R.insert(i, mk(r'/§角色念｜([^｜\n]{0,16})｜([^\n]+)/g', '<p class="sz-npc-say sz-think"><em>$1</em>$2</p>ⓔ', '角色念'))
    i = find(lambda r: r['regex'].startswith('/^§况 (伤|污染|异常|饮食|精神|环境)'))
    R[i]['regex'] = R[i]['regex'].replace('(伤|污染|异常|饮食|精神|环境)', '(伤|污染|异常|饮食|精神|环境|身体)')
    for r in R:           # 装备小件带上槽名
        if r['regex'].startswith('/^§装 ([^\\s\\n]{1,6}) ') and 'class="sz-it sz-gr"' in r['replaceString']:
            r['replaceString'] = r['replaceString'].replace('class="sz-it sz-gr"', 'class="sz-it sz-gr" data-s="$1"')
    i = find(lambda r: r['regex'].startswith('/§角色细｜装备｜'))
    R[i]['replaceString'] = R[i]['replaceString'].replace('<b class="sz-ht">装备</b>', '<b class="sz-ht">装备</b><span class="sz-lay"><label data-l="外层"><input type="radio" name="sz-nly"></label><label data-l="饰品"><input type="radio" name="sz-nly"></label><label data-l="内层"><input type="radio" name="sz-nly"></label></span>')
    BAR = '<span class="sz-bar ld" style="--v:$1;--m:$2"><b>负担</b><em>$1 / $2</em><span class="sz-trk"></span></span>'
    R.insert(i, mk(r'/§角色细｜饰品｜负担 (\d{1,4})\/(\d{1,4})(?:·(吃力|过载|撑裂))?｜([^\n]*)/g',
                   '<div class="sz-nc" data-t="行装" data-k="饰品"><b class="sz-ht">饰品</b><div class="sz-gears">ⓔ\n§装 $4ⓚ装\n</div><span class="sz-load" data-o="$3">' + BAR + '</span></div>ⓔ', '角色·饰品'))
    R.insert(i, mk(r'/§角色细｜内层｜([^\n]*)/g', '<div class="sz-nc" data-t="行装" data-k="内层"><b class="sz-ht">内层</b><div class="sz-gears">ⓔ\n§装 $1ⓚ装\n</div></div>ⓔ', '角色·内层'))
    import gear3            # 主角面板的三层
    dolls = [r for r in R if 'class="sz-doll"' in r['replaceString']]
    assert dolls
    for r in dolls:
        r['replaceString'] = gear3.patch_doll(r['replaceString'])
    return R


SAMPLE_NEW = '''§角色｜艾莉娅·罗森塔尔｜人类 / 18 / 女｜立绘:艾莉娅
§角色签｜见习炎术士 ｜ 罗森塔尔家｜LVL 36｜共鸣·初成｜奥法协会｜同行
§角色念｜嘴硬，暗暗松了口气｜明明是我先看见那口钟的……算了，他挡在前面的样子还挺像回事。
§角色行｜容貌｜赤红长发束成高马尾 ｜ 金色 ｜ 158cm ｜ 左耳一枚小小的火纹耳坠 ｜ 魅力 惊艳·骄傲写在脸上，笑起来却还像个孩子
§角色行｜着装与姿态｜镶金边的短法袍 ｜ 站在你身后两步，抬手瞄着穹顶 ｜ 炎纹短杖 ｜ 袖口烧焦了一小块
§角色行｜状态｜HP 268/340 MP 142/420 SP 88/120 架势 60/80 ｜ 伤 无 ｜ 污染 2% ｜ 异常 魔力见底的头痛 ｜ 身体 爬了半天台阶腿发酸，早饭只啃了半块烤饼
§角色行｜此刻｜动作 蓄力中·炎断｜增益 焰心、火精灵之约｜减益 魔力见底的头痛
§角色行｜属性｜EXP 6120/10000｜STR 14(0/1400·潜100%)｜DEX 26(0/2600·潜100%)｜MANA 48(0/4800·潜100%)｜MIND 39(0/3900·潜100%)｜VGR 18(0/1800·潜100%)｜FTH 12(0/1200·潜100%)ATK 31 · MAG 62 · PV 18 · DV 29 ｜ 火抗高，怕水和寒
§角色行｜私产｜写满批注的魔导书、蜂蜜烤饼、止头痛的薄荷膏、家里的来信、备用发带、火绒盒、半瓶墨水 ｜ 索恩 210 便士 40
§角色行｜羁绊｜好感 Lv.5 并肩死地 42/60 ｜ 羁绊任务 姓氏的重量（进行中） ｜ 协战技 炎断
§角色行｜关系因果｜对主角：嘴上嫌他莽，心里已经肯把后背交给他了 ｜ 想做成：赶在家里来信催以前，靠自己拿下一枚风路旅印 ｜ 约定：答应过一起回一趟罗森塔尔家 ｜ 最近变化：第七层他替她挡过一刀，她到现在没道谢
§角色细｜装备｜主手 炎纹短杖〔Rare·法杖·×1.2〕：火系术式的消耗少一成 ｜ 头 火纹发带〔Normal·头饰〕 ｜ 上衣 协会制式短袍〔Rare·布衣·PV+6·90%〕：袖口烧焦了一小块 ｜ 下装 旅行短裙〔Normal·布衣〕 ｜ 鞋 软底短靴〔Normal·皮靴〕 ｜ 手套 导魔指套〔Rare·手套〕：咏唱时手不抖 ｜ 披挂 学徒短披肩〔Normal·披肩〕
§角色细｜饰品｜负担 6/5·吃力｜耳饰 火纹耳坠〔Rare·占1〕：火精灵愿意多听她一句 ｜ 项链 罗森塔尔家徽坠〔Rare·占1〕：家里人认得出她 ｜ 戒指 试炼之戒〔Epic·占2〕：MANA +2 ｜ 戒指 朋友送的铜戒〔Normal·不占〕 ｜ 腕饰 定魔手环〔Epic·占2〕：魔力见底时还能再挤出一发
§角色细｜内层｜内衣 月银魔纹蓄能内衫〔Rare·贴身衣〕：魔力见底的时候替她回一口 ｜ 袜 羊毛长袜〔Normal·袜〕
§角色细｜命星·能力｜焰心(Passive·Epic)：火系术式消耗-15% ｜ 炎线(Active·Rare)：一道细火，穿透
§角色细｜职业｜见习炎术士·Ⅰ ｜ 已评：第七层营地守夜
§角色细｜职业能力｜专长【细火】术式能收得很细，穿过盾缝和甲缝'''


def cmd_mock(out):
    os.makedirs(out, exist_ok=True)
    card = json.load(io.open(os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框.json'), encoding='utf-8'))
    patch_rules(card['assistantRegexReplace'])
    for r in card['assistantRegexReplace']:
        re.compile(r['regex'][1:r['regex'].rindex('/')])
    json.dump(card, io.open(os.path.join(out, '卡.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    base = sorted(p for p in os.listdir(os.path.join(ROOT, '底稿', '状态栏', '外链样式', 'out')) if p.startswith('aldran_') and not p.startswith('aldran_m_') and not p.startswith('aldran_map'))
    link = [r['replaceString'] for r in card['assistantRegexReplace'] if 'aldran_' in r['replaceString'] and 'stylesheet' in r['replaceString']][-1]
    name = re.search(r'aldran_[0-9a-f]{8,}\.css', link).group(0)
    assert name in base, name
    s = io.open(os.path.join(ROOT, '底稿', '状态栏', '外链样式', 'out', name), encoding='utf-8').read()
    io.open(os.path.join(out, '样式.css'), 'w', encoding='utf-8', newline=NL).write(s + NL + css())
    t = io.open(os.path.join(HERE, '样本_队友浮栏_战斗.txt'), encoding='utf-8').read().replace(chr(13), '')
    i = t.index('§角色｜艾莉娅·罗森塔尔')
    j = t.index('§角色｜洛恩·维斯特')
    import gear3
    io.open(os.path.join(out, '样本.txt'), 'w', encoding='utf-8', newline=NL).write(gear3.patch_sample(t[:i] + SAMPLE_NEW + NL + t[j:]))
    print('规则', len(card['assistantRegexReplace']), '条；样式', name)
    print('node tools/dryrun/render.mjs %s/样本.txt %s/图 card=%s/卡.json css=%s/样式.css tabs=party' % (out, out, out, out))


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'mock':
        cmd_mock(sys.argv[2])
    else:
        print(__doc__ or '用法见文件开头')
