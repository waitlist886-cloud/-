# 出给用户读的改前改后：同一场仗里同一下，各份回复怎么写的。
#   python -I -X utf8 mk_cmp.py <仓库根> <输出.md> [收东西那一轮的回复.txt]
import io, os, re, sys

ROOT, OUT = sys.argv[1], sys.argv[2]
LOOT = sys.argv[3] if len(sys.argv) > 3 else None
R = ROOT + '/tools/dryrun/runs/'


def prose(f):
    L = io.open(f, encoding='utf8').read().replace('\r\n', '\n').split('\n')
    i0 = next(i for i, l in enumerate(L) if l.startswith('§正文'))
    i1 = next((i for i, l in enumerate(L) if i > i0 and l.startswith('§分支')), len(L))
    out = []
    for l in L[i0 + 1:i1]:
        if not l.strip():
            continue
        if l.startswith('§话'):
            c = l.split('｜', 3)
            out.append('「' + c[1].split('·')[0] + '」' + (c[3] if len(c) > 3 else ''))
        elif l.startswith('§'):
            continue
        else:
            out.append(l)
    return out


def cut(f, a, b=None, n=1):
    """从含 a 的那一段起取 n 段（或者取到含 b 的那一段为止）"""
    P = prose(f)
    i = next(k for k, l in enumerate(P) if a in l)
    j = i + n if b is None else next(k for k in range(i, len(P)) if b in P[k]) + 1
    return '\n\n'.join('> ' + l for l in P[i:j])


doc = []
w = doc.append
w('# 打起来怎么写：改前改后（12-12e）')
w('')
w('同一场仗，同一下，各份回复是怎么写的。改前两份是现成的旧回复，改后是 Opus 照新规矩写的。Gemini 的额度 12-14 晚上才回来，新规矩在 Gemini 上是什么样还没跑。')
w('')
w('## 一、低位阶：水渠那一仗（主角启源 LVL 7）')
w('')
w('### 主角拿阔剑接那一道水柱')
w('')
w('**改前（Gemini，12-08 的提示词）**')
w('')
w(cut(R + '文风_12-08/B_水渠/轮5_回复_新.txt', '左手食指上的稳风铜戒泛起'))
w('')
w('**改前（Opus，12-12d 的提示词）**')
w('')
w(cut(R + '千风原试跑/整条_水渠/轮5_回复.txt', '蛙的肚皮猛地一缩'))
w('')
w('**改后（Opus，12-12e）**')
w('')
w(cut(R + '战斗写法_12-12/水渠_改后/轮5_回复.txt', '水柱是一下砸过来的'))
w('')
w('### 双子收掉一头苔背蜥')
w('')
w('**改前（Gemini，12-08 的提示词）**')
w('')
w(cut(R + '文风_12-08/B_水渠/轮5_回复_新.txt', '粉色短弧收拢的刹那', '厚重的青苔连同颈骨'))
w('')
w('**改前（Opus，12-12d 的提示词）**')
w('')
w(cut(R + '千风原试跑/整条_水渠/轮5_回复.txt', '左边沿子上，莉安娜手腕一抖', '那头蜥蜴到死都没回头'))
w('')
w('**改后（Opus，12-12e）**')
w('')
w(cut(R + '战斗写法_12-12/水渠_改后/轮5_回复.txt', '左边干石沿上，莉安娜先动了手') + '\n\n' + cut(R + '战斗写法_12-12/水渠_改后/轮5_回复.txt', '莉安娜在这时候挥出最后一刀'))
w('')
w('## 二、位阶上去以后：灵格 LVL 52 的诡刃对一位同阶的持盾人')
w('')
w('这一局是 12-08 做数值的时候造的。玩家那一句是：先用五成力试他的盾，架住了就退进影子里，下一下用两倍的力。两份回复用的骰子次序不一样（旧的那一份两倍的一刺掷了 1，落空了），所以只拿头一下试盾来比，新的那一份另附两倍的那一刺。')
w('')
w('### 五成力试盾')
w('')
w('**改前（Gemini，12-08 的提示词）**')
w('')
w(cut(R + '数值_12-08/B_同阶/轮2_回复.txt', '她这一手只收着五成力道', '持盾人身上罩着厚实的重甲'))
w('')
w('**改后（Opus，12-12e）**')
w('')
w(cut(R + '战斗写法_12-12/灵格_改后/轮2_回复.txt', '叶澄照原先想好的，只用五成力'))
w('')
w('### 两倍的那一刺（改后）')
w('')
w(cut(R + '战斗写法_12-12/灵格_改后/轮2_回复.txt', '叶澄在暗处看得清他的架势松在哪里', '叶澄落在持盾人身后一步远的地方'))
w('')
w('旁人先看见结果，隔一口气才是蹬地那一处的裂缝、一路溅起的水，最后才是声音。这就是你给的那一段的次序，句子是它照这一场自己写的。')
w('')
if LOOT and os.path.exists(LOOT):
    P = prose(LOOT)
    w('## 三、打完收东西（改后，Opus，12-12e）')
    w('')
    w('接着水渠那一仗往下一轮：结果掉那只蛙，剥素材，凿矿。看的是正文还当不当账本。')
    w('')
    w('\n\n'.join('> ' + l for l in P))
    w('')
io.open(OUT, 'w', encoding='utf8', newline='\n').write('\n'.join(doc) + '\n')
print('写了', OUT, len('\n'.join(doc)), '字')
