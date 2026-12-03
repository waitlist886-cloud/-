#!/usr/bin/env python3
# 主角面板的装备三层（12-03，方向稿 根目录 饰品负担与同行栏_方向稿.md 第五节）：外层、饰品、内层。
#   外层八格：左列 头、上衣、下装、鞋，右列 主手、副手、手套、披挂。原来挤在外层的「饰品」「配饰」两格归进饰品层。
#   饰品层：外层八格、内层四格以外的部位都算饰品（项链、戒指、耳饰、腕饰……部位那一栏照类型写），一件一格，头八件排两侧，第九到十六件排里头两列。
#   内层：内衣、内裤、袜，跟外层一样写品阶、加成、特效。
#   旧存档（甲、外层、足那一套八格）照老摆法，不出切换。
# 眼下由 npc_rich.py 的样张调用（临时改成卡的规则、把样式接在后头）；正式接进卡时：
#   css3() 接进 make_css_frame.py，patch_doll 那两处改进 make_rules_frame.py 的 SLOTS 和 DOLL。
NL = chr(10)
KNOWN = ['头', '上衣', '下装', '鞋', '主手', '副手', '手套', '披挂', '内衣', '内裤', '袜', '内层', '甲', '外层', '足']
_KN = ','.join('[data-s="%s"]' % k for k in KNOWN)
ACC = '.sz-sl:not(:is(%s))' % _KN
_OLD = ':is([data-s="甲"],[data-s="外层"],[data-s="足"])'
LG = '@R@ .p-panel:has(.sz-sl%s)' % _OLD
NLG = '@R@ .p-panel:not(:has(.sz-sl%s))' % _OLD

CSS3 = r'''
/* ---- 主角面板：装备三层（外层、饰品、内层） ---- */
@R@ .sz-sk[data-s="手套"]{--ix:4;--iy:1}
.sz-sl:where([data-s^="手套"]){--ix:4;--iy:1}
@R@ .sz-sk[data-s="披挂"]{--ix:6;--iy:1}
.sz-sl:where([data-s^="披挂"]){--ix:6;--iy:1}
@NL@ [data-s^="手套"]{--x:1;--y:2}
@NL@ [data-s^="披挂"]{--x:1;--y:3}
@LG@ .sz-sk:is([data-s="手套"],[data-s="披挂"],.sz-ak),@LG@ .ly-acc{display:none!important}
@NL@ .sz-sk:is([data-s="饰品"],[data-s="配饰"]){display:none!important}
/* 饰品：一枚没点、点了外层或内层的时候不出；点了饰品，外层内层的格子收起来，人形淡下去 */
@NL@:not(:has(.ly-acc input:checked)) :is(@ACC@,.sz-ak){display:none!important}
@NL@:has(.ly-acc input:checked) :is(.sz-sk:not(.sz-ak),.sz-sl:is(@KNOWN@)){display:none!important}
@NL@:has(.ly-in input:checked) :is(.sz-sk,.sz-sl):is([data-s="手套"],[data-s="披挂"]){display:none!important}
@NL@:has(.ly-acc input:checked) .sz-doll-fig{opacity:.45}
@R@ .sz-ak{--ix:8;--iy:1}
@R@ .sz-ak>small{display:none}
/* 12-03 玩家（qz888555）：左上角那一格头、内衣、配饰的字叠在一起。本地 Chrome 和 WebKit 18 复现不出，对得上的病根是旧内核在单选钮被同组别的钮顶掉时
   不重算 :not(:has(… input:checked)) 这种“没选中就藏”的规则：看过饰品再回外层，饰品还留在左上角，内层的格子也没收回去。
   下面几条是同一件事的正面写法（认“眼下选中的是哪一层”，点哪个钮哪条就生效），跟上头那几条并着用。旧八格存档的切换钮是藏着的，点不到，不受影响。 */
@R@ .p-panel:has(.ly-out input:checked) :is(.sz-sk,.sz-sl):is([data-s="内衣"],[data-s="内裤"],[data-s="袜"]){display:none!important}
@R@ .p-panel:has(.ly-out input:checked) :is(@ACC@,.sz-ak){display:none!important}
@R@ .p-panel:has(.ly-in input:checked) :is(.sz-sk,.sz-sl):is([data-s="头"],[data-s="上衣"],[data-s="下装"],[data-s="鞋"],[data-s="主手"],[data-s="副手"],[data-s="手套"],[data-s="披挂"],[data-s="饰品"],[data-s="配饰"]){display:none!important}
@R@ .p-panel:has(.ly-in input:checked) :is(@ACC@,.sz-ak){display:none!important}
@R@ .p-panel:has(.ly-acc input:checked) :is(.sz-sk:not(.sz-ak),.sz-sl:is(@KNOWN@)){display:none!important}
@R@ .sz-ly:has(:is(.ly-acc,.ly-in) input:checked) .ly-out{background:none;box-shadow:none}
@R@ .sz-ly:has(:is(.ly-acc,.ly-in) input:checked) .ly-out b{color:var(--fm-ink2)!important}
/* 饰品认不出名字的时候照部位给一个兜底的图标。这两条不带 @R@ 前缀、用 :where 压低权重：照名字认出来的图标（bag_icons 那些不带前缀的规则）和旧存档饰品、配饰两格原来的图标照旧优先 */
.sz-sl:where(:not(:is(@KNOWN@))){--ix:8;--iy:1}
.sz-sl:where(:not(:is(@KNOWN@))):where([data-s*="链"],[data-s*="坠"],[data-s*="符"]){--ix:9;--iy:1}
'''


def css3():
    out = CSS3.replace('@ACC@', ACC).replace('@KNOWN@', _KN).replace('@NL@', NLG).replace('@LG@', LG)
    L = []
    for k in range(1, 17):
        col, row = (k - 1) // 4, (k - 1) % 4
        L.append('%s .sz-sl:nth-child(%d of %s){--x:%s;--y:%d}' % (NLG, k, ACC, [0, 1, .215, .785][col], row))
    for k in range(1, 9):
        L.append('%s .sz-ak[data-s="格%d"]{--x:%d;--y:%d}' % (NLG, k, (k - 1) // 4, (k - 1) % 4))
    return out + NL.join(L) + NL


def doll_more():
    """人偶模板里要添的占位格：手套、披挂两格，饰品层八个空格"""
    s = ''.join('<span class="sz-sk" data-s="%s"><i class="sz-ic"></i><small>%s</small></span>' % (x, x) for x in ('手套', '披挂'))
    return s + ''.join('<span class="sz-sk sz-ak" data-s="格%d"><i class="sz-ic"></i><small></small></span>' % n for n in range(1, 9))


LY_ACC = '<label class="ly-acc"><input type="radio" name="sz-ly"><b>饰品</b></label>'


def patch_doll(t):
    """t：带人偶模板的那条规则的替换串"""
    k = t.index('<span class="sz-ly">')
    t = t[:k] + doll_more() + t[k:]
    one = '<label class="ly-in">'
    assert t.count(one) == 1
    return t.replace(one, LY_ACC + one)


# ---- 样张用的主角那几行（新写法：只写戴着的，饰品一件一行，资源行带负担） ----
PANEL_NEW = '''§面板｜着装｜此刻状态(湿透，左袖有一道新口子)
§面板｜姿态｜挡在回廊正中｜半蹲沉肩，重心压在前脚｜双手持剑横在身前｜面向枪阵，身后两步是艾莉娅
§面板｜位阶｜LVL 38 共鸣·凝华｜EXP 8420/12000｜蓄势 64/100
§面板｜资源｜HP 412/560 MP 188/240 SP 96/180 架势 54/120｜饱食 62%｜负重 31/70 kg｜负担 10/7·过载｜伤 左臂轻伤｜污染 6%'''
GEAR_NEW = '''§装备｜主手｜霜纹长剑｜Rare｜长剑·×1.2·ATK+38｜剑脊上走着一道淡蓝的寒脉｜砍进甲缝时冻住一小片，敌人架势多掉一成
§装备｜副手｜旧圆盾｜Normal｜小盾·PV+4｜盾面三道新凹痕｜无
§装备｜上衣｜长垒旧式链甲｜Rare｜中甲·PV+24·耐久82%｜肩甲上还留着段城的编号｜无
§装备｜下装｜加厚旅行长裤｜Normal｜长裤｜深灰，膝头补过一块｜无
§装备｜鞋｜镶铁边的高筒旅靴｜Normal｜皮靴·PV+2｜靴尖包着铁｜无
§装备｜手套｜半指鹿皮手套｜Normal｜手套｜掌心磨得发亮｜无
§装备｜披挂｜深蓝长外套｜Normal｜外套｜翻领绣着褪色的鹿角｜无
§装备｜项链｜守夜人的怀表｜Epic｜饰品·MIND+6·占4｜停在三点一刻的银怀表，挂在旧银链上｜在死地里多撑一口气，SP 恢复 +10%
§装备｜戒指｜白鹿书堡的学徒戒｜Rare｜饰品·占2｜刻着半只鹿角的铜戒｜读过的书页记得牢一些
§装备｜戒指｜冬草指环｜Rare｜饰品·占2｜草茎编的，冬天也不枯｜手指不怕冻，握剑不打滑
§装备｜耳饰｜霜精灵的耳钉｜Rare｜饰品·占2｜一粒不化的冰｜寒气近身的时候耳根先凉
§装备｜腕饰｜队里发的红绳｜Normal｜饰品·不占｜四个人一人一根｜无
§装备｜内衣｜月银丝内衬｜Rare｜贴身衣·PV+3｜细得像水的银灰软衬｜挨第一下重击时替他卸掉一成
§装备｜袜｜羊毛袜｜Normal｜袜｜艾莉娅织的，一只长一只短｜无'''


def patch_sample(t):
    a1, a2 = t.index('§面板｜着装｜'), t.index('§面板｜六维｜')
    t = t[:a1] + PANEL_NEW + NL + t[a2:]
    g1, g2 = t.index('§装备｜主手｜'), t.index('§能力｜命星｜')
    return t[:g1] + GEAR_NEW + NL + t[g2:]
