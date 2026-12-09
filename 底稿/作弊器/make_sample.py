#!/usr/bin/env python3
# 作弊器的样本：拿 底稿/队友/样本_队友_立队.txt 那一条回复当底子（骰 1 3 11 18 4 9），底座添一格作弊，两行 §判 换成几种情形。
# 一条回复里几档掺着写只是为了一张图看全，真回复里一轮只有一档、至多两三行 §判。
#   python -I -X utf8 底稿/作弊器/make_sample.py   →  底稿/作弊器/样本_作弊器.txt、样本_作弊器_关.txt
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
BASE = os.path.join(ROOT, '底稿', '队友', '样本_队友_立队.txt')

LIN = '林恩·哀丽底斯 启源·初识 LVL 7'
LIN_X = 'STR 20、DEX 24、VGR 12、装备 灰羽测绘员的稳风铜戒·Rare↑'
J = [
    # 简版（应对方那一格不是人）：骰 1，顺风挪成坏一档
    '§判｜攀爬·重负急登裂口回廊｜' + LIN + '｜STR 20、VGR 12、状态 重负逾三十公斤↓｜裂口回廊上段陡阶 傍晚归队人流拥挤且石阶湿滑｜五五｜第一颗 1｜差一点〔顺风〕｜矿篓湿绳崩断前一把勾住，左肩擦着护栏过去，只蹭破一块皮',
    # 主角出手：骰 18 好一档，顺风挪成大成功
    '§判｜交涉·请次席作保批印立队｜' + LIN + '｜MIND 38、FTH 22、准备 记功簿三连优↑｜哈尔文·钉锤 极境·绝地 LVL 87｜MIND 140、老练↑｜不利｜第四颗 18｜大成功〔顺风〕｜哈尔文当场按下次席铁保印，另批了一张营火级的旅印预备单',
    # 冲着主角来：对方骰 11 照定，顺风让对方降一级
    '§判｜战斗·驮蜥甩尾横扫｜驮蜥·灰背 灵格·凝形 LVL 44｜STR 160、ATK 210↑、受惊↑｜' + LIN + '｜DEX 24、DV 38、重负↓｜五五｜第三颗 11｜擦中〔顺风〕｜尾鞭擦过林恩的背篓，扣 4 点 HP',
    # 保底：骰 3 坏一档，挪成照定
    '§判｜察觉·井喉风声里的异响｜' + LIN + '｜MIND 38、Skill 察觉 熟手↑｜井喉白雾 灵格·凝形 LVL 40｜DV 30、雾里视线差↑｜有利｜第二颗 3｜成了〔保底〕｜听出雾里第二道脚步声，提前把米娅拉到石柱后',
    # 必成：骰 4，挪成大成功
    '§判｜战斗·短刃刺击｜' + LIN + '｜' + LIN_X + '、ATK 46｜井鼠群首 启源·凝华 LVL 15｜PV 18、DV 22｜五五｜第五颗 4｜大成功〔必成〕｜一刺贯穿群首的前肩，鼠群四散',
    # 必败：骰 9，挪成大失手
    '§判｜潜行·绕过巡夜的守层人｜' + LIN + '｜DEX 24、Skill 潜行 生手｜守层人·瓦伦 英雄·铸史 LVL 130｜MIND 210、Skill 察觉 名匠↑｜稳｜第六颗 9｜大失手〔必败〕｜脚下踢翻空罐，守层人提着灯走了过来',
    # 没掷骰（六颗用完）：必成
    '§判｜交涉·跟摊主砍价｜' + LIN + '｜MIND 38｜摊主·佩特拉 启源·初识 LVL 3｜MIND 20｜五五｜无｜大成功〔必成〕｜摊主笑着抹掉零头，多塞了一包盐',
    # 队友的检定：作弊不管，照常写，不盖印
    '§判｜施术·水壁｜艾莉娅·罗森塔尔 启源·初识 LVL 7｜MANA 44、Skill 控制魔法 熟手↑｜井喉水柱 灵格·凝形 LVL 40｜STR 120｜五五｜第六颗 9｜成了｜水壁顶住水柱三息',
]


def main():
    s = io.open(BASE, encoding='utf-8').read()
    lines = s.split('\n')
    assert lines[0].startswith('§底座｜') and ' · 档位 ' in lines[0]
    jx = [i for i, ln in enumerate(lines) if ln.startswith('§判｜')]
    assert len(jx) == 2, jx
    on = list(lines)
    on[0] = on[0].replace(' · 档位 ', ' · 作弊 顺风 · 档位 ')
    on[jx[0]] = '\n\n'.join(J[:4])
    on[jx[1]] = '\n\n'.join(J[4:])
    io.open(os.path.join(HERE, '样本_作弊器.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(on))
    off = list(lines)
    off[0] = off[0].replace(' · 档位 ', ' · 作弊 关 · 档位 ')
    io.open(os.path.join(HERE, '样本_作弊器_关.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(off))
    print('写了 样本_作弊器.txt（%d 行 §判）、样本_作弊器_关.txt' % len(J))


if __name__ == '__main__':
    main()
