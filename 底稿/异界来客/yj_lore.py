#!/usr/bin/env python3
# 模组「异界来客」的世界书：常驻说明写在这里，别的条目读 条目/甲乙丙丁.md。yj_mod.py 调 entries()。
# 条目名写进 §预载 下一轮就醒（第一面：、羁绊：、命星：、旅途同行·背景：），档案认名字。
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = '94·异界来客'
BL = ['/纪元：(?:月银纪|纷争纪|山铜纪|迷宫纪(?:元年|[1-9]\\d{0,2}年|1000年))/']     # 只在迷宫纪1001年以后；温迪那几条不挂
# 名字怎么认：短名容易撞别的字的收窄
PEOPLE = {
    '佐藤和真': '佐藤和真|(?<![一-鿿])和真(?![相龙正实名诚人神])|(?:找|见|跟|问|叫|让|对|到|识|带|陪|给)和真(?![相龙正实名诚人神])',
    '阿库娅': '阿库娅',
    '菜月昴': '昴',
    '桐人': '桐人|桐谷和人',
    '空': '空与白|空和白|空白兄妹|§(?:角色|话)｜空｜|立绘:空(?:\\n|$)|(?<![一-鿿])空(?=[：:]“)',
    '白': '空与白|空和白|空白兄妹|§(?:角色|话)｜白｜|立绘:白(?:\\n|$)|(?<![一-鿿])白(?=[：:]“)',
    '白厄': '白厄',
    '贝尔': '贝尔·克朗尼|(?<![·一-鿿])贝尔(?=[｜：，。、“”…！？\\s说问笑跑点抬站也又跟和的]|$)|(?:找|见|跟|和|问|叫|让|对|到|识|带|陪|给)贝尔(?![维特泽纳娜登托加德芒蒙林兰曼])',
    '温迪': '温迪',
    '鲁迪': '鲁迪|路迪乌斯',
}
ANY_ERA = '温迪'
ANYONE = '|'.join(v for k, v in PEOPLE.items() if k not in ('空', '白')) + '|空与白|空和白|§(?:角色|话)｜[空白]｜'
NEED = {'协战：和真与阿库娅': PEOPLE['佐藤和真'], '昴的回归怎么写': '昴', '协战：空与白': PEOPLE['空'], '赌约：照约定办': PEOPLE['空'], '白厄收火': '白厄', '白厄的神躯': '白厄', '阿库娅的神格': '阿库娅',
        '温迪的神域技巧': '温迪', '鲁迪家里的人': None, '同乡会': ANYONE, '同乡会的多人事件': ANYONE}
LONE = ('没人肯坐的桌子', '玻璃宫那张小桌', '灰巷的公用井', '井栏上的女人', '金穗平原的麦田', '麦草堆上睡觉的少年', '采集区的黑衣少年', '喷泉边的白发小姑娘', '会发光的扁盒子')
KINDS = ('旅途同行·背景', '旅途同行', '命星', '第一面', '羁绊')

CORE = '''# 异界来客（模组）
【调用】一直在，迷宫纪1001年以后。十位从别的世界来的人落在了奥尔德兰，这一条管他们在哪碰得上、什么时候让他们露面。

他们不是降临者，怎么来的没有答案，别解释。各人的档案、第一面、命星、羁绊另有条目，提到名字或者写进 §预载，下一轮就到。

**在哪碰得上**
- 佐藤和真和阿库娅：阿卡迪亚下城，回收广场的鉴定台边，灰巷的公用井边。两个人总在一起吵。
- 菜月昴：阿卡迪亚下城集市收摊的时候。
- 桐人：大迷宫浅层的采集区，一个人。
- 空和白：黑耀帝国掷月城，玻璃宫没人肯坐的那张小桌，喷泉边。两个人不能分开。
- 白厄：金穗平原的麦田，霍布睡觉的麦草堆边，往后在去金穗王仓城的路上。
- 贝尔：阿卡迪亚浅层的水边，公会的训练场。
- 温迪：晚灯酒馆靠门那张桌子，傍晚以后。
- 鲁迪：旅印大厅门口，他家在阿卡迪亚外环东门里。

**怎么让他们露面**
- 玩家点了名要见谁，或者走到了上面写的地方，就让他碰上。先在 §预载 里写 `第一面：名字`（名字照上面这几个全写，空和白写 `第一面：空、第一面：白`），下一轮照那一条开场。玩家这一轮已经站在那里、条目还没到，先写远远看见一个打扮古怪的人。
- 玩家没点名、也没走到那些地方，不主动塞人。一局里头一回见一位新的，跟上一位隔开几天。他们各有各的日子，没碰上的时候不写他们。
- 玩家有自己的旅伴和主线，他们是路上多出来的热闹，不抢主线，不替玩家打赢，不围着玩家夸。
- 同行以后，个人线到了火候，在 §预载 里写 `羁绊：名字`。两位以上的同乡碰到一起，写 `同乡会`。昴要出事或者刚回来，写 `昴的回归怎么写`。温迪碰上生死关头，写 `温迪的神域技巧`。白厄比力气、身上有了火种，写 `白厄的神躯`。阿库娅的神力、她跟七神的事要落到戏里，写 `阿库娅的神格`。

**记录里怎么写名字**
§角色、§话 的名字写 佐藤和真、阿库娅、菜月昴、桐人、空、白、白厄、贝尔·克朗尼、温迪、路迪乌斯，立绘栏写 `立绘:` 加 和真、阿库娅、昴、桐人、空、白、白厄、贝尔、温迪、鲁迪。白厄换上那一身黄上衣紫裤子的时候，立绘写 白厄（黄紫）。

**不能越过的几条**
- 白十一岁，温迪是少年模样，贝尔只有憧憬：这三位不开感情线，不写身体。白在场，好色的玩笑一句不开。
- 鲁迪开局十八岁，童年只提家世和学过什么，不写场面。
- 原作后来会发生的事，他们自己不知道，同乡照规矩不说，旁白也不说破。
'''

VENTI = '''# 温迪在别的纪（模组「异界来客」）
【调用】月银纪、纷争纪、山铜纪、迷宫纪1001年以前的局里温迪露面时用。
他哪一纪都碰得上，模样一直不变。换成那一纪的酒馆、驿站、火边、行军的路上，抱着琴唱那一纪已经传开的歌。没有酒馆的年月，他在最大的那一堆火边坐着。
- 他只唱到这一年为止已经发生过的事，往后的事一个字不提，被问到就说风没告诉他。
- 那一纪没有旅印、没有公会的，他照那一纪的规矩跟着走：给守夜的人唱一段，换一个火边的位置。档案里写的晚灯、旅印、同乡会都是迷宫纪1001年以后的事，这里不用。
- 射术、风系的小法术、神域的技巧照他的档案，平常照诗人和弓手的本事来。
- 那一纪的大事他在场也不替人扭过来，他陪着走完，记成一首歌。玩家要改，他不拦。
- 玩家带着旧档从别的纪过来，他先认出来，说又见面了。
'''


def blocks():
    out = []
    for f in '甲乙丙丁':
        t = open(os.path.join(HERE, '条目', f + '.md'), encoding='utf-8').read()
        for b in re.split(r'\n?^=== ', t, flags=re.M)[1:]:
            lines = b.strip().split('\n')
            m = re.match(r'触发：(.*)', lines[1])
            assert m, lines[0]
            body = '\n'.join(lines[2:]).strip()
            assert body.startswith('## '), lines[0]
            out.append((lines[0].strip(), [w.strip() for w in re.split('[、，]', m.group(1)) if w.strip()], body))
    return out


def entry(content, trig, prio, bl=True, depth=2):
    return {'enabled': True, 'triggerWords': trig, 'triggerWordsType': 'OR', 'blackListWords': list(BL) if bl else [], 'blackListWordsType': 'OR',
            'folder': FOLDER, 'priority': prio, 'probability': 100, 'scanDepth': depth, 'triggerRange': ['user', 'assistant'],
            'impactRange': ['system'], 'contentMethod': 'single', 'content': content.strip()}


def entries(common=None):
    """common：一个函数，告诉这个触发词是不是太常见（yj_mod.py 拿全本卡和样本回复数）"""
    # 常驻说明的门照本体「迷宫纪·常驻｜这一局在迷宫纪1001年」那一条原样抄（gate_1001.json），别的纪不醒
    core = entry(CORE, [], 7840)
    core.update(json.load(open(os.path.join(HERE, 'gate_1001.json'), encoding='utf-8')))
    out = [core, entry(VENTI, ['/纪元：(?:月银纪|纷争纪|山铜纪|迷宫纪(?:元年|[1-9]\\d{0,2}年|1000年))[\\s\\S]*温迪/'], 7090, bl=False)]
    dropped, names = [], []
    alias = {v: k for k, v in {'佐藤和真': '和真', '菜月昴': '昴', '鲁迪': '路迪乌斯'}.items()}
    for title, words, body in blocks():
        kind = next((k for k in KINDS if title.startswith(k + '：')), None)
        who = title.split('：', 1)[1] if kind else None
        if kind == '旅途同行':
            trig = ['/%s/' % PEOPLE[who]]
        else:
            short = who and {'佐藤和真': '和真', '菜月昴': '昴'}.get(who)
            trig = ['/%s/' % (re.escape(kind) + '：(?:%s)' % '|'.join(filter(None, [who, short])) + ('(?!厄)' if who == '白' else '') if kind else re.escape(title))]
            if kind == '旅途同行·背景' and who not in ('空', '白'):
                trig.append('/(?:%s)[^\\n]{0,10}(?:的来历|从哪里?来|的过去|的身世|的故乡)/' % PEOPLE[who])
            if kind == '羁绊':          # 章名单说就醒，问起他的个人线也醒
                trig.append('/%s/' % next(w for w in words if w.endswith('之章')))
                if who not in ('空', '白'):
                    trig.append('/(?:%s)[^\\n]{0,10}(?:羁绊|个人线|私人请求|传说任务)/' % PEOPLE[who])
            keep = []
            for w in words:
                if w in PEOPLE or w in alias or w in ('昴', '和真', '克朗尼', '贝尔·克朗尼', '协战', '记忆区', '命运骰') or (common and common(w)):
                    dropped.append((title, w))
                else:
                    keep.append(re.escape(w))
            # 12-13：词太寻常，单独叫得醒会在没有他的场面里白醒，所以要同一条消息里有他的名字；第一面只认点名去找他和 §预载
            if kind == '第一面':
                trig.append('/^(?![\\s\\S]{0,300}§)[\\s\\S]*(?:找|见|碰见|碰上|遇见|遇到|碰到|认识|拜访)[^\\n]{0,6}(?:%s)/' % {'空': '空白|空和白|空与白', '白': '空白|空和白|空与白'}.get(who, PEOPLE[who]))
                keep = [w for w in keep if len(w) >= 6 and w not in ('哀丽秘榭',) and kind and w in LONE]
                if keep:
                    trig.append('/%s/' % '|'.join(keep))
            elif keep:
                need = PEOPLE[who] if kind else NEED.get(title)
                trig.append(('/^(?=[\\s\\S]*(?:%s))[\\s\\S]*(?:%s)/' % (need, '|'.join(keep))) if need else '/%s/' % '|'.join(keep))
        prio = {'旅途同行': 7100, '旅途同行·背景': 7060, '命星': 7050, '第一面': 7095, '羁绊': 7070}.get(kind, 7085)
        out.append(entry(body, trig, prio, bl=who != ANY_ERA and '温迪' not in title))
        names.append(title)
    return out, names, dropped
