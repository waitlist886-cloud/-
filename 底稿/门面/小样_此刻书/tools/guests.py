#!/usr/bin/env python3
# 此刻那一本的“别处来的人”（模组「异界来客」的角色页，12-13）：写 data/guests.json，出 assets/art|ps/k_*.webp。
#   <带 PIL 的 python> 底稿/门面/小样_此刻书/tools/guests.py
# 页上的字在 底稿/异界来客/介绍_Sonnet/定稿.json（Sonnet 写、主会话收稿），命星的名字和稀有度跟 条目/ 核对；在哪碰上、个人线的题写在 G 里。
# k_*.webp 不归 prep_assets.py 管：它的 spr 会删掉不在名单里的 ps，跑完它要再跑这一支。
import json, os, re, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..'); ROOT = os.path.normpath(os.path.join(B, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '异界来客'))
import yj_lore
SRC = os.path.join(ROOT, '底稿', '状态栏', 'comfy', 'out', '图床_异界来客')
# 条目名, 键, 页上的名字, 从哪来, 在哪碰上, 个人线三章
G = [
 ('佐藤和真', 'k_kazuma', '佐藤和真', '为美好的世界献上祝福！', '阿卡迪亚 · 回收广场', '赔了一回／不亮灯的神殿／我也怕'),
 ('阿库娅', 'k_aqua', '阿库娅', '为美好的世界献上祝福！', '阿卡迪亚 · 灰巷的公用井', '没人来／学人哭的墙／井道底下'),
 ('菜月昴', 'k_subaru', '菜月昴', 'Re：从零开始的异世界生活', '阿卡迪亚 · 下城集市', '头一个早上／明晚的事／活着走完'),
 ('桐人', 'k_kirito', '桐人', '刀剑神域', '大迷宫 · 浅层采集区', '三天前的图／第二把剑／留白'),
 ('空', 'k_sora', '空', 'NO GAME NO LIFE 游戏人生', '掷月城 · 玻璃宫', '押掉的戒指／出了城／两边都赢'),
 ('白', 'k_shiro', '白', 'NO GAME NO LIFE 游戏人生', '掷月城 · 雷夜的喷泉边', '没见过的字／鉴定柜前的一下午／会炸的那一笔'),
 ('白厄', 'k_phainon', '白厄', '崩坏：星穹铁道', '金穗平原 · 麦田', '收完这一季／未归板上的名字／第一份余火'),
 ('贝尔', 'k_bell', '贝尔·克朗尼', '在地下城寻求邂逅是否搞错了什么', '大迷宫 · 浅层的暗河', '再下去一回／末课／肯认他的书'),
 ('温迪', 'k_venti', '温迪', '原神', '晚灯酒馆 · 靠门那张桌子', '走了调的那一版／第九层的灯／唱回原样'),
 ('鲁迪', 'k_rudeus', '路迪乌斯', '无职转生', '旅印大厅 · 开印那天', '热络的领队／回头／那天出门了'),
]


def main():
    E = {t: b for t, _, b in yj_lore.blocks()}
    T = json.load(open(os.path.join(ROOT, '底稿', '异界来客', '介绍_Sonnet', '定稿.json'), encoding='utf-8'))
    out = []
    for key, en, name, frm, at, arc in G:
        b = E['旅途同行：' + key]
        t = T[key]          # 页上的字：Sonnet 写、主会话收的 底稿/异界来客/介绍_Sonnet/定稿.json
        real = re.findall(r'^- (Special|Passive|Art)【([^】]+)】\s*\((\w+)\)', b, re.M)
        want = {(k, '说不出口的那一颗' if n == '死亡回归' else n, r) for k, n, r in real}
        assert {(q['k'], q['n'], q['r']) for q in t['stars']} == want, (key, want)     # 名字和稀有度照条目
        his = '她' if key in ('阿库娅', '白') else '他'
        pf = [['头一回碰上', at.replace(' · ', '，') + '。' + t['first']], ['样子', t['look']], ['性子', t['nature']],
              ['往后', t['grow']], [his + '自己的事', '三章。' + '，'.join('《%s》' % q for q in arc.split('／')) + '。'],
              [his + '说', '\n'.join('“%s”' % q for q in t['say'])]]
        if key == '菜月昴':
            pf.append(['剧透', '那一颗叫死亡回归。他会死，也会在上一回安稳睡下的地方醒来，记得的只有他一个人。', 1])
        if key == '温迪':
            pf.append(['剧透', '他是时之千风的一缕，神力封着，跟你一起从头练。只有真正要命的关头，他才会抬一下手。', 1])
        if key == '白厄':
            pf.append(['剧透', '他身子里装得下火。走到神陨荒漠，他能把没烧尽的余火一份一份收进来，替那片地方减一点苦。', 1])
        out.append({'n': name, 'key': en, 'at': {'now': '来客'}, 'from': frm, 'tag': t['tag'], 'who': t['who'], 'where': at, 'first': t['first'], 'bond': '', 'stars': t['stars'], 'pf': pf})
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
