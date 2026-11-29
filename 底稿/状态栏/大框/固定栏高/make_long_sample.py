# 造一条“玩了三百轮以后”的回复，只为看版面：记忆、背包、能力、见闻几段照格式撑长，别的行原样。
# 用法：python -I -X utf8 make_long_sample.py <底样本.txt> <输出.txt> [长期条数=43]
import sys

src, dst = sys.argv[1], sys.argv[2]
N_LONG = int(sys.argv[3]) if len(sys.argv) > 3 else 43
L = open(src, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
keep = [l for l in L if not l.startswith(('§记忆｜', '§物品｜', '§能力｜Passive', '§能力｜Active', '§能力｜Skill', '§能力｜职业能力'))]

PLACES = ['阿卡迪亚·外环棚区', '外围圈第三段', '大迷宫·第四层', '大迷宫·第九层安全层', '黑麦镇', '灰篷素材行', '旅印分会', '北闸货场']
PEOPLE = ['泽莉薇·罗克', '达林·范恩', '老车把式霍尔', '药剂师伊妲', '铁匠伯恩', '见习印柯莉']


def long_entry(n):
    a, b = PLACES[n % len(PLACES)], PLACES[(n + 3) % len(PLACES)]
    p, q = PEOPLE[n % len(PEOPLE)], PEOPLE[(n + 2) % len(PEOPLE)]
    d0, d1 = 3 + n * 2, 4 + n * 2
    return (f'§记忆｜长期｜[{n}]（1001-萌芽-第{d0}日 08:10 到 1001-萌芽-第{d1}日 21:40）{a} 到 {b} | 塞德里克·韦恩跟{p}接下第{n}张护送单，从{a}出发，'
            f'路上在第二处歇脚点遇上掘地鼠群，他举盾顶在车前挡了三轮冲撞，{p}趁机从侧面清掉了领头的两只，车把式的货一箱没丢。到了{b}以后照说好的三份平分，'
            f'每人拿到六十六便士，他把其中四十便士交给母亲添了一床冬被。{q}在卸货的时候提起下一旬还有一趟更远的活，要营火印才押得了，'
            f'他答应先把见习印的三张白边委托做完再谈。这一段里旧盾的盾面裂了一道缝，租金押的三十便士被扣了十便士，他跟库房的人讲明了缘由，对方记了一笔。')


out_mem = ['§记忆｜修正｜[FB-1] 称呼 | 把店主写成掌柜 | 禁用掌柜 | 写店主 | 全局 | 1001-萌芽-上旬五日 | 生效']
for n in range(1, 8):
    out_mem.append(f'§记忆｜短期｜[{n}]（1001-花信-中旬{n}日 0{n}:10–0{n}:55）{PLACES[n % len(PLACES)]} | 核心事件：塞德里克·韦恩向{PEOPLE[n % len(PEOPLE)]}问明下一趟护送的路线和押印的规矩 -> 对方答应午钟前给准话 -> 两边说定明早开印钟以后在北闸碰头')
for n in range(1, 7):
    out_mem.append(f'§记忆｜未结因果｜[承诺] {PEOPLE[n % len(PEOPLE)]} | 答应替他把第{n}封信捎到黑麦镇 | 下一趟出外围圈以前 | 信在背包里，还没动身 | 第{n}条长期')
out_mem += [long_entry(n) for n in range(1, N_LONG + 1)]
for n in range(1, 4):
    out_mem.append(f'§记忆｜核心｜[{n}]（1001-萌芽-上旬三日 08:10 到 1001-花信-上旬{n}日 20:00）阿卡迪亚·外环棚区 到 大迷宫·第九层安全层 | 塞德里克·韦恩从见习印做起，'
                   f'跟泽莉薇·罗克搭成固定的两人队，三十天里跑了十一趟外围护送，在第{n}趟护送里挡住了精英掘地鼠的冲锋，护住了整车货和同车的三个人，分会给他记了一笔功，'
                   f'旅印从见习升到营火。父母还住在棚区，他攒下了四索恩，离一间石头墙的屋子还差得远。这一段里他跟达林·范恩熟了起来，欠库房的十便士也还清了。')
for n in range(1, 15):
    out_mem.append(f'§记忆｜已完成｜支线：外围护送·第{n}趟 → 货一箱没丢，照约平分 → 66 便士、EXP +{300 + n * 20}')

KINDS = [('消耗', '口粮·0.4kg', '黑面包'), ('消耗', '药剂·0.2kg', '止血药膏'), ('材料', '素材·1.2kg', '掘地鼠的门齿'), ('材料', '矿石·2kg', '粗山铜矿'),
         ('贵重', '文书·0.05kg', '护送回执'), ('未装备', '盾·6kg', '旧木盾'), ('未装备', '短剑·1.1kg', '井口护卫的短剑'), ('不可丢弃', '身份·0.05kg', '见习旅印')]
RANK = ['Normal', 'Normal', 'Rare', 'Normal', 'Epic', 'Normal', 'Rare', 'Normal']
out_bag = []
for n in range(56):
    k, ty, nm = KINDS[n % len(KINDS)]
    out_bag.append(f'§物品｜{k}｜{nm}{"" if n < 8 else "·" + str(n // 8 + 1) + "号"}×{1 + n % 5}｜{RANK[(n * 3) % 8]}｜{ty}｜第{n + 1}样东西，路上攒下来的，留着总有用处')

out_ab = []
for n in range(1, 11):
    out_ab.append(f'§能力｜Passive｜井沿脚力·{n}｜{RANK[(n * 3) % 8]}｜负重行走 SP 消耗 −{5 + n}%｜背着重物走湿滑的陡阶不打滑，这是第{n}样练出来的本事')
for n in range(1, 13):
    out_ab.append(f'§能力｜Active｜举盾冲顶·{n}｜{RANK[(n * 5) % 8]}｜×{1 + n / 10:.1f}·SP {8 + n}·冷却 {n} 交锋｜顶着盾撞上去，撞开对方的架势，第{n}式')
SK = ['生手', '熟手', '匠人', '名匠', '宗匠']
for n in range(1, 17):
    out_ab.append(f'§能力｜Skill｜行当本事·{n}｜{SK[n % 5]}{"" if n % 5 == 4 else "·" + str(n * 6) + "%"}｜相关判定小幅提高｜跟车跑外围练出来的第{n}门本事' + ('' if n % 5 == 4 else '｜下一档 做得更稳、更快'))
for n in range(1, 7):
    out_ab.append(f'§能力｜职业能力｜盾卫的底子·{n}｜Rare｜被动·一阶｜站在最前头的人该会的第{n}样，PV +{n}')


def at(prefix):
    for i, l in enumerate(keep):
        if l.startswith(prefix):
            return i
    raise SystemExit(prefix)


i = at('§伟业｜')
keep[i:i] = out_ab
i = at('§背包｜')
keep[i:i] = out_bag
i = at('§预载｜') if any(l.startswith('§预载｜') for l in keep) else len(keep)
keep[i:i] = out_mem
txt = '\n'.join(keep)
open(dst, 'w', encoding='utf-8', newline='\n').write(txt)
mem = sum(len(l) for l in out_mem)
print(f'ok {dst}：全条 {len(txt)} 字，记忆 {mem} 字（长期 {N_LONG} 条），物品 {len(out_bag)} 行，能力添 {len(out_ab)} 行')
