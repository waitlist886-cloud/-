#!/usr/bin/env python3
# 《龙血论》补一章（12-03，玩家问“卡中的真龙血该怎么获得怎么用”，用户：“我觉得可以在龙血论里补一下”）。
#   python -I -X utf8 底稿/龙之廊/add_chapter.py cut     写 书包/龙血_补章.md
#   python -I -X utf8 底稿/龙之廊/add_chapter.py run     交 agy，成稿 成稿/_补章_龙血论.md
#   python -I -X utf8 底稿/龙之廊/add_chapter.py splice  把补章接进 成稿/龙之廊_龙血论.md（接在第七章后头，原第八章答问改叫第九章，目录跟着改）
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import lib  # noqa: E402

NL = chr(10)
BOOK = os.path.join(lib.OUT, '龙之廊_龙血论.md')
PACK = os.path.join(lib.PACK, '龙血_补章.md')
ADD = os.path.join(lib.OUT, '_补章_龙血论.md')
MAT = [('c', r'真龙｜鳞祷（|鳞祷目录·阳雷|鳞祷目录·借相|北麓的石脊与杆头的鳞|龙雷灌膛炮技|真龙｜龙给的鳞|龙族总则|巨龙血脉 \(|古龙之鳞 \(|龙王逆鳞影|迷宫｜七重龙门和骸影|^# 苍雷龙血|吃心的与匍龙|纷争纪·魔法｜祷告的两面')]
BRIEF = '''# 给《龙血论》补一章

《龙血论》是《奥尔德兰年代记》（日式西幻、JRPG 的 AI 角色卡）门面“大图书馆·龙之廊”里的一本书，你上回写的，全文附在后头。读过的玩家接着问了一句：**真龙的血到底怎么才得得到，得到了怎么用。** 作者请你照这个问题补一章，接在第七章（吞龙心）后头、第八章（答问）前头。

## 这一章要答的

章名用白话，像“第八章 真龙的血，凡人怎么沾得上，沾上了能做什么”。照全书的体例：先摆外头的说法，再摆她自己见过、查过的，末了一句断语。

外头的人以为真龙的血是一瓶能买能抢的东西。这一章要把话说清：

1. **瓶子里的真龙血世上没有。** 真龙落下当场化成石脊，不留血；活着的成年真龙只有龙君一位。黑市上叫“真龙血”的，是飞龙和古龙的血、龙血晶，或者干脆是假的（这些前头几章写过，这里一句带过，别重写）。
2. **真龙的血要紧的是血里那道赤红的阳雷。** 凡人沾得上它的路只有这几条，一条一条写清怎么得、得了能做什么、有什么毛病，数和规矩照材料：
   - **受鳞（鳞祷）。** 一头真龙亲手给一片鳞、许一个名，拿鳞念祷，借的是那头龙血里的阳雷。持鳞念得出什么、鳞入了心口又多出什么、借来的东西要还，照材料“鳞祷”“鳞祷目录·阳雷”“鳞祷目录·借相”写她知道的那一层。黑潮里给过鳞的龙一头没剩，入了鳞的人心口的鳞碎在肉里，只借得到碎鳞里存下的一点。蜕下来的旧鳞没许过名，念不出东西。
   - **北麓的石脊。** 落下的真龙化成的石脊里阳雷没有凉透，怎么引、多久攒得起一回，照材料“北麓的石脊与杆头的鳞”。
   - **龙裔血里的余火。** 龙裔血里本来有一点阳雷的余火，没有鳞也借得到一线；蓝鳞压雷、龙雷炮手把血里的雷压进炮弹，前头第四章写过，这里只接一句。
   - **生来带着的。** 祖上沾过真龙的人家，血里留着一片鳞的记忆，生下来带着那几样天赋的。这一层她只能当天脊老人的讲法转述，写明她没法验。
3. **阳雷做得到什么。** 照材料写看得见的：顺着兵刃走、凝成长刃、张成翼；对井里上来的东西和照着古王捏出来的骸影格外重；寻常的火化不开的澄冰它化得开。604 年七重龙门那一天是人人看见的。
4. **哪些路走不通。** 吞龙心吃不到真龙的心（第七章写过，一句带过）；井里、迷宫里带不出真龙的血脉；借来的阳雷不让人变成龙，也不给龙王的权柄。
5. 末了的断语。

## 规矩

- 作者薇尔德·白鳞是凡人，约迷宫纪 905 年生的龙裔血医，975 年写书。材料里标着“只给 AI”的事她不知道，不写（真龙化人形生子、卵窖和龙卵、龙王和龙的真名、哪一头龙的鳞在谁手里这类）。975 年以后的事不写。她没见过的就写没见过。
- 名字、年份、数照材料，一个不改；材料里没有的不编成定论。病人和见闻可以有，不起有名有姓的新人物。
- 口气、句子、用词跟全书一样：现代白话，像医生写给外行看的笔记。不用文言虚字（亦、皆、唯、系、其、之、者、则、乃、遂、俱），不用破折号、分号、省略号，不写月亮和月相，时间不用“息”“丈”。
- 篇幅两千到三千字。可以带一两条注（接着全书的注号往下排，全书现在排到注几你看附文）。
- 第八章答问里要是有哪一问跟这一章说重了，不用管，作者会理。

## 交什么

只写一个文件 `底稿/龙之廊/成稿/_补章_龙血论.md`：从 `## 第八章　……` 这一行标题起，到这一章的断语止；有注的，在末尾另起一节 `## 注` 把新注列上。不要重写全书，不要改别的文件，不要跑终端命令。
'''


def cmd_cut():
    book = io.open(BOOK, encoding='utf-8').read()
    L = [BRIEF, '', '=================== 《龙血论》现在的全文 ===================', '', book, '']
    for n, t in enumerate(lib.material(MAT), 1):
        L += ['=================== 材料 %d ===================' % n, '', t, '']
    io.open(PACK, 'w', encoding='utf-8', newline=NL).write(NL.join(L))
    print(PACK, len(NL.join(L)), '字，材料', n, '份')


def cmd_run():
    msg = '读 %s 这一个文件，照里头的要求补写一章，写到 %s 。不许运行任何终端命令，只读这一个文件，只写这一个文件。写完只回一句“写好了”。' % (
        PACK.replace(os.sep, '/'), ADD.replace(os.sep, '/'))
    r = subprocess.run(['agy', '--model', 'gemini-4-carbon-high', '--mode', 'accept-edits', '--print-timeout', '30m', '-p', msg], cwd=lib.ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or '')[-200:])
    print('写了' if os.path.exists(ADD) else '没写出来')


def cmd_splice():
    book = io.open(BOOK, encoding='utf-8').read()
    add = io.open(ADD, encoding='utf-8').read().strip()
    if '第九章' in book:
        raise SystemExit('已经接过了')
    notes = ''
    m = re.search(r'(?m)^## 注\s*$', add)
    if m:
        add, notes = add[:m.start()].rstrip(), add[m.end():].strip()
    title = add.split(NL, 1)[0]
    assert title.startswith('## 第八章'), title
    i = book.index(NL + '## 第八章')
    old8 = re.search(r'(?m)^## 第八章([^\n]*)$', book).group(1)
    book = book[:i] + NL + add + NL + book[i:].replace('## 第八章' + old8, '## 第九章' + old8, 1)
    # 目录
    book = book.replace('- 第八章' + old8, '- ' + title[3:] + NL + '- 第九章' + old8, 1)
    if notes:
        j = re.search(r'(?m)^## 设计备注', book)
        k = re.search(r'(?m)^## 注[^\n]*$', book)
        if k:
            # 接在原有注的末尾（下一节以前）
            nx = re.search(r'(?m)^## ', book[k.end():])
            pos = k.end() + (nx.start() if nx else len(book) - k.end())
            book = book[:pos].rstrip() + NL + notes + NL + NL + book[pos:]
        elif j:
            book = book[:j.start()] + '## 注' + NL + NL + notes + NL + NL + book[j.start():]
    io.open(BOOK, 'w', encoding='utf-8', newline=NL).write(book)
    print('接好了，全书', len(book), '字')


if __name__ == '__main__':
    {'cut': cmd_cut, 'run': cmd_run, 'splice': cmd_splice}[sys.argv[1]]()
