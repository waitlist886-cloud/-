# 12-08f 历练点拿掉、心得改成抽的（用户：“或者心得也可以做成随机的好了，不烧心。卡中类似这种‘挑一种’的如果无法让玩家挑就最好让ai自己挑然后记好”）。
# 改底卡洗稿层 #114、#142、#143、#1396 几处。可重跑（改过的跳过）。
#   python -I -X utf8 底稿/成长/进卡/apply_1208f.py [--write]
# 心得的抽法写在 通用条目/成长_心得与突破印记.md 和主提示词 04，这里只把底卡那几条说历练点的地方理掉。
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
F0 = os.path.join(ROOT, '底卡洗稿', '批次_00核心运行_01玩家建档_一.md')


def block(s, num):
    """第 num 条洗稿块的正文（四个反引号之间），返回 (起, 止)"""
    m = re.search(r'^## #%d [^\n]*\n' % num, s, re.M)
    assert m, num
    a = s.index('````\n', m.end()) + 5
    b = s.index('\n````', a)
    return a, b


def rep(s, num, old, new):
    a, b = block(s, num)
    body = s[a:b]
    if new in body:
        return s, 0
    assert body.count(old) == 1, (num, old[:40], body.count(old))
    return s[:a] + body.replace(old, new) + s[b:], 1


EDITS = [
    (114, '每升一级给资源和历练点，跨小能级给心得，', '每升一级给资源，跨小能级抽一枚心得，'),
    (142, '2. 历练点 +1。MIND 到了本阶单项上限的一半，再 +1。\n3. 跨进一个新的小能级（初识到凝华这样的一道），挑一枚心得（见【成长·心得】）。\n4. 写明有没有到位阶门槛、职业节点、新的 Ability。',
     '2. 跨进一个新的小能级（初识到凝华这样的一道），抽一枚心得，列三枚候选，看这一轮命运骰的第六颗定是哪一枚（见【成长·心得】）。\n3. 写明有没有到位阶门槛、职业节点、新的 Ability。'),
    (142, '### 6. 历练点\n一点换一样：一项属性的潜力 +15%，或者一门 Skill 进一截熟练，或者攒着。玩家没点的，照这一级里用得最多的那一项替他用掉。历练点不直接给属性经验。\n\n### 7. 老练',
     '### 6. 老练'),
    (142, '### 8. 队友\n同行的队友照同一套结算。参战或者出了力的按贡献取 60%～100%，在场没出手的 0。队友的历练点照他用得最多的那一项自动用掉，跨小能级的心得照他的性子挑。',
     '### 7. 队友\n同行的队友照同一套结算。参战或者出了力的按贡献取 60%～100%，在场没出手的 0。队友跨小能级的心得不抽，照他的性子给一枚，要挑定一样的也替他挑好，写进括号。'),
    (142, '### 9. 算例', '### 8. 算例'),
    (143, '好饭、灵泉、稀有药剂、神恩、历练点都能推过 100%。', '好饭、灵泉、稀有药剂、神恩都能推过 100%。'),
    (1396, '旧档的位阶那一行没有阅历、历练两格的，末尾补 `｜阅历 0｜历练 0`。',
     '旧档的位阶那一行没有阅历那一格的，末尾补 `｜阅历 0`，写着 历练 n 的那一格拿掉（往后没有历练点，攒着的不补）。'),
]


def main():
    s = io.open(F0, encoding='utf-8').read()
    n = 0
    for num, old, new in EDITS:
        s, k = rep(s, num, old, new)
        n += k
        print('#%d' % num, '改了' if k else '改过了', old[:24].replace('\n', ' '))
    left = [l for l in s.split('\n') if '历练点' in l and '往后没有历练点' not in l]
    print('改了', n, '处｜还提到历练点的行', len(left))
    for l in left:
        print('  ', l[:80])
    if '--write' in sys.argv and n:
        io.open(F0, 'w', encoding='utf-8', newline='\n').write(s)
        print('写了', F0)


if __name__ == '__main__':
    main()
