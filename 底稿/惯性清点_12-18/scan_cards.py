# 拿惯性单子数细纲卡。用法：python -X utf8 scan_cards.py <细纲试点目录> [卡名片段…]
# 不带卡名：出一张 卡×类 的表。带卡名：把那几张卡每一类命中的词和次数列出来。
import sys, io, os, re, glob, collections

D = sys.argv[1]
ONLY = sys.argv[2:]
SKIP = {'亚德丽芬_细纲卡.md', '凫沼_细纲卡.md', '总表_细纲卡.md'}

CLS = [
 ('点名记数', r'点名|报数|念名|名册|名单|划掉|册子|花名|记账|账本|账上|记进|数到|数着|数了|数碗|数响|数过|刻下|刻着|刻痕|刻了|应一声|报号|叫号|念.{0,4}名字|念国名|名字写|一道'),
 ('空着收尾', r'空着|空座|空位|空船|空椅|空碗|空的|亮着|留着|多出一|少了一|没人认|没有人动|没人动|没人去|不走了|没走过|还挂着|还摆着|还在原'),
 ('夜和冬', r'后半夜|守夜|换班|第[一二三四五六七八九十\d ]+夜|天亮|冬天|入冬|开春|个冬天|一夜|那一夜|熬'),
 ('数目', r'四十|三百|三下|三声|三遍|三样|三回|三响|三天三夜|三步'),
 ('家什', r'粥|汤|碗|勺|锅|火塘|灯油|油布|门闩|麻绳|绳|补丁|盐|面包|饼|炉|毯|灯'),
 ('人', r'寡妇|老兵|学徒|老妇|守门|老人|管账|伤兵|老太太|孤儿'),
 ('小动作', r'攥|蹲|袖口|袖子|手背|磨得发亮|磨亮|巴掌大|慢半拍|停了一下|断指|少一根|根指头|缺了'),
 ('声音信号', r'钟|哨|敲|调子|[^强协]调[^整查度动配律节]|谣|号角|吹号|鼓|响了|一声|[一二三四五六七八九十两]声|喊'),
 ('句架子', r'头一|那一|照旧|照样|谁也没|才肯|替'),
]

def body(t):
    # 只看卡的正文：去掉“跟旧稿比”“照倾向定下的”两节（那里在讲旧稿用了什么）
    t = re.split(r'\n## [^\n]*跟旧稿比', t)[0]
    return t

files = [p for p in sorted(glob.glob(os.path.join(D, '*_细纲卡*.md'))) if os.path.basename(p) not in SKIP]
if not ONLY:
    print('卡\t字数\t' + '\t'.join(c for c, _ in CLS))
    for p in files:
        t = body(io.open(p, encoding='utf-8').read())
        n = len(re.findall(r'[一-鿿]', t))
        row = [len(re.findall(rx, t)) for _, rx in CLS]
        print('%s\t%d\t%s' % (os.path.basename(p).replace('_细纲卡', '').replace('.md', '')[:8], n, '\t'.join(str(x) for x in row)))
else:
    for p in files:
        name = os.path.basename(p)
        if not any(o in name for o in ONLY):
            continue
        t = body(io.open(p, encoding='utf-8').read())
        print('#', name)
        for c, rx in CLS:
            cnt = collections.Counter(m.group(0) for m in re.finditer(rx, t))
            if cnt:
                print('  [%s] ' % c + '  '.join('%s%d' % (k, v) for k, v in cnt.most_common(18)))
