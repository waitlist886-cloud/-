#!/usr/bin/env python3
# 此刻那一本的“别处来的人”（模组「异界来客」的角色页，12-13）：写 data/guests.json，出 assets/art|ps/k_*.webp。
#   <带 PIL 的 python> 底稿/门面/小样_此刻书/tools/guests.py
# 档案的身份、样子、装束、命星、台词从 底稿/异界来客/条目/ 抽，改了条目重跑；一句话、在哪碰上、个人线的题写在 G 里（主会话的草稿）。
# k_*.webp 不归 prep_assets.py 管：它的 spr 会删掉不在名单里的 ps，跑完它要再跑这一支。
import json, os, re, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..'); ROOT = os.path.normpath(os.path.join(B, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '异界来客'))
import yj_lore
SRC = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '图床_异界来客')
# 条目名, 键, 页上的名字, 从哪来, 一句话, 在哪碰上, 头一眼, 个人线三章
G = [
 ('佐藤和真', 'k_kazuma', '佐藤和真', '为美好的世界献上祝福！', '怕死，怕麻烦，满肚子歪主意。真到要命的时候，他一步也没跑。', '阿卡迪亚 · 回收广场', '他掏出一只手套，说这是从偷你的人那儿偷回来的。', '赔了一回／不亮灯的神殿／我也怕'),
 ('阿库娅', 'k_aqua', '阿库娅', '为美好的世界献上祝福！', '货真价实的水之女神，这边的天不认。信众暂时是零位，口气一点没小。', '阿卡迪亚 · 灰巷的公用井', '她刚把一口黑水井净化干净，正等着有人来夸。', '没人来／学人哭的墙／井道底下'),
 ('菜月昴', 'k_subaru', '菜月昴', 'Re：从零开始的异世界生活', '没工作，没钱，没地图，特别有精神。他偶尔会说，今晚别走那条巷子。', '阿卡迪亚 · 下城集市', '收摊的时候，他提着一只塑料袋，站在人堆里发愣。', '头一个早上／明晚的事／活着走完'),
 ('桐人', 'k_kirito', '桐人', '刀剑神域', '满脑子攻略的独行剑士。这里没有菜单，他就自己记。', '大迷宫 · 浅层采集区', '黑衣服的少年蹲在路口，想找一个不存在的菜单。', '三天前的图／第二把剑／留白'),
 ('空', 'k_sora', '空', 'NO GAME NO LIFE 游戏人生', '看人准得吓人，离开妹妹三步就说不出整句话。', '掷月城 · 玻璃宫', '他坐在一张没人肯坐的小桌后头，说先玩一局小的。', '押掉的戒指／出了城／两边都赢'),
 ('白', 'k_shiro', '白', 'NO GAME NO LIFE 游戏人生', '看过的东西一样也不忘。话很少，多半是说你算错了。', '掷月城 · 雷夜的喷泉边', '黑色小阳伞掉在地上，她抱着膝盖等哥哥。', '没见过的字／鉴定柜前的一下午／会炸的那一笔'),
 ('白厄', 'k_phainon', '白厄', '崩坏：星穹铁道', '哀丽秘榭的战士。这一回他只想当个冒险者，守好一块麦田。', '金穗平原 · 麦田', '他很有礼貌地，第五回向一个睡着的少年问路。', '收完这一季／未归板上的名字／第一份余火'),
 ('贝尔', 'k_bell', '贝尔·克朗尼', '在地下城寻求邂逅是否搞错了什么', '听着英雄故事长大的新人。他会记住你做过的事，第二天自己去练。', '大迷宫 · 浅层的暗河', '撤离灯快灭了，他握着最便宜的短刀，没有跑。', '再下去一回／末课／肯认他的书'),
 ('温迪', 'k_venti', '温迪', '原神', '拿诗换酒的吟游诗人，射箭也不错。哪一纪都碰得上，模样从来没变过。', '晚灯酒馆 · 靠门那张桌子', '他放下空杯子，问你想听哪一段。', '走了调的那一版／第九层的灯／唱回原样'),
 ('鲁迪', 'k_rudeus', '路迪乌斯', '无职转生', '认真，谨慎，有点怂。说错一句话，能检讨上半个钟头。', '旅印大厅 · 开印那天', '他在门口站了快一个钟头，手心里搓着一撮沙。', '热络的领队／回头／那天出门了'),
]


def main():
    E = {t: b for t, _, b in yj_lore.blocks()}
    out = []
    for key, en, name, frm, who, at, first, arc in G:
        b = E['旅途同行：' + key]
        f = lambda h: (re.search(r'^%s：(.*)$' % h, b, re.M) or [None, ''])[1].strip()
        star = re.findall(r'(Special|Passive|Art)【([^】]+)】\s*\((\w+)\)', b)
        say = re.search(r'台词样例：(.*)', b).group(1).split('／')
        first3 = [s for s in say if '偷' not in s][:3]
        body = (re.search(r'\*\*性格底色：(.*?)\*\*', b) or [None, ''])[1].replace('他是真高兴', '他真高兴')
        pf = [['头一回碰上', at.replace(' · ', '，') + '。' + first], ['样子', f('外貌')], ['穿戴', f('装束')], ['性子', body],
              ['命星', '　'.join('%s · %s · %s' % s for s in star if s[1] != '死亡回归') + ('　Special · 说不出口的那一颗 · Unique' if key == '菜月昴' else '')],
              ['他自己的事' if key not in ('阿库娅', '白') else '她自己的事', '三章。' + '，'.join('《%s》' % a for a in arc.split('／')) + '。'],
              ['他说' if key not in ('阿库娅', '白') else '她说', '\n'.join(first3)]]
        if key == '菜月昴':
            pf.append(['剧透', '那一颗叫死亡回归。他会死，也会在上一回安稳睡下的地方醒来，记得的只有他一个人。', 1])
        if key == '温迪':
            pf.append(['剧透', '他是时之千风的一缕，神力封着，跟你一起从头练。只有真正要命的关头，他才会抬一下手。', 1])
        if key == '白厄':
            pf.append(['剧透', '他身子里装得下火。走到神陨荒漠，他能把没烧尽的余火一份一份收进来，替那片地方减一点苦。', 1])
        for q in pf:          # 页上不露底、不带给模型看的话
            for o, n2 in (('最大的长处是一边叫苦一边硬扛。死多少回都爬得起来，爬起来先问别人吃饭没有。', '最大的长处是一边叫苦一边硬扛，摔多少回都爬得起来，爬起来先问别人吃饭没有。'), ('运动服，配色照立绘。', '运动服。'), ('青色运动服', '绿色运动服')):
                q[1] = q[1].replace(o, n2)
        assert '死多少' not in str(pf) and '照立绘' not in str(pf), key
        assert all(p[1] for p in pf), key
        out.append({'n': name, 'key': en, 'at': {'now': '来客'}, 'from': frm, 'who': who, 'where': at, 'first': first, 'bond': '', 'pf': pf})
        for sub, size in (('art', (600, 900)),):
            im = Image.open(os.path.join(SRC, 'art_%s.webp' % en)).convert('RGB')
            w, h = im.size; nw = min(w, h * 2 // 3); nh = nw * 3 // 2
            im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, nh)).resize(size, Image.LANCZOS).save(os.path.join(B, 'assets', 'art', en + '.webp'), 'WEBP', quality=86, method=6)
        row, face = (Image.open(os.path.join(SRC, '%s_%s.webp' % (p, en))).convert('RGBA') for p in ('por', 'face'))
        s = Image.new('RGBA', (2560, 1216), (0, 0, 0, 0)); s.paste(row, (0, 0))
        for i in range(9):
            s.paste(face.crop((i % 3 * 256, i // 3 * 256, i % 3 * 256 + 256, i // 3 * 256 + 256)), (i * 256, 960))
        s.save(os.path.join(B, 'assets', 'ps', en + '.webp'), 'WEBP', quality=86, method=6)
    json.dump({'people': out}, open(os.path.join(B, 'data', 'guests.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print(len(out), '位', [p['n'] for p in out])


main()
