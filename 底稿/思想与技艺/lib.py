#!/usr/bin/env python3
# 思想与技艺 DLC 的门面那一半：大图书馆添书（11-30，用户“补全吧”）。书都是 DLC 条目里提到、书架上还没有的，交 Gemini 照大图书馆的体例写。
#   python -I -X utf8 底稿/思想与技艺/lib.py cut           写 书包/<份>.md
#   python -I -X utf8 底稿/思想与技艺/lib.py run [-j 5]    交 agy，成稿 书稿成稿/<书稿文件名>.md（一份写几本）
#   python -I -X utf8 底稿/思想与技艺/lib.py recv          机器核：厅前缀、头部几栏、篇幅、卡面
#   python -I -X utf8 底稿/思想与技艺/lib.py apply         核过的拷进 底稿/门面/第二轮/大图书馆/书稿/
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
NL = chr(10)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
LIB = os.path.join(ROOT, '底稿', '门面', '第二轮', '大图书馆')
PACK = os.path.join(HERE, '书包')
OUT = os.path.join(HERE, '书稿成稿')
CG = os.path.join(HERE, '成稿')

# 份：[(书稿文件名, 书名, 作者和年份、照什么、要点, DLC 成稿里对应那一条的标题)]
JOBS = {
    '诸家': [
        ('月银纪廊_火度残篇.md', '火度残篇', '索尔本（灰桥量火的人，约4330到4415年），晚年封进灰桥初火坑底石匣的熏羊皮箴言卷，后世从石匣里取出抄传；照赫拉克利特残篇的体例（一条一条短硬的话，后人编号、加注，有几条注家吵了几千年）', '索尔本，灰桥量火的人'),
        ('月银纪廊_诸家之言.md', '诸家之言', '编年院一位史家约6300年辑录诸国期追问万物本原的诸家残句和逸事（看水算潮的人、奥斯蒙的无定之说、索尔本、静弦社、不答的神那位诗人、七曜相引、镜湖的悖论、拆不动的种、只问不答的人），作者名照卡里编年院的规矩自己起；照第欧根尼·拉尔修《名哲言行录》和第尔斯《前苏格拉底残篇》的体例', '无定之说'),
    ],
    '算与炉': [
        ('奥法与工程厅_环论.md', '环论', '鲁珀特，约6660年，十三卷；照欧几里得《几何原本》的体例（定义、公设、命题、证明），书架上放目录本加卷一全文，别的卷只列命题；跟书架上的《百环阵图说》《几何学》对上', '环论'),
        ('奥法与工程厅_炉火年记.md', '炉火年记', '法比乌斯，约9300年，赤月之律头一回成文；照卡诺《论火的动力》的体例（从炉子的观察起，推到一条普遍的规矩），书里有他记了几十年的炉色表；跟书架上的《热与蒸汽》《以太导论》《魔晶学》对上', '法比乌斯，算出火尽的守炉人'),
    ],
    '天与地': [
        ('奥法与工程厅_天顶论.md', '天顶论', '塞普提米乌斯，约9800年；照托勒密《至大论》的体例（天球一层套一层，星表，岁差）；书里引科尔内莉亚的话来驳', '塞普提米乌斯，巡空画天的人'),
        ('奥法与工程厅_无顶论.md', '无顶论', '科尔内莉亚，约9820年，回塞普提米乌斯的书；照德谟克利特和卢克莱修《物性论》的路子（种和空，以太越高越稀）', '科尔内莉亚，双影量地的人'),
        ('奥法与工程厅_量地记.md', '量地记', '科尔内莉亚，约9700年量地的那一回，夏至深井和北口辉塔的两道影子，里程借的是塞普提米乌斯那边的浮舟空路；照埃拉托斯特尼量地球那一段和后世测量报告的体例；不报公里数，照「奥尔德兰的尺度」那一条', '科尔内莉亚，双影量地的人'),
    ],
    '手记': [
        ('月银纪廊_致自己.md', '致自己', '安东尼乌斯，萨尔维斯的皇帝，约9830年起在军帐里写给自己的手记十二卷；照马可·奥勒留《沉思录》的体例（不是写给人看的，一条一条，提醒自己）', '皇帝的手记'),
        ('月银纪廊_归源六卷.md', '归源六卷', '弗拉维安，六卷五十四篇，随手记在岩纸零页上、旧友编拢的；照普罗提诺《九章集》的体例（波菲利编的那种六卷各九篇）；他管的那件事不说破', '弗拉维安，溯流归一的人'),
    ],
    '墙上': [
        ('纷争纪廊_第十九块石铭.md', '第十九块石铭', '奥瑟里克·灰镘1342年凿在长垒背阴石砖上的推石头的人那一段，后人的拓本和历代守墙人在旁边添刻的话汇成一册；照加缪《西西弗神话》的思路，体例是碑铭拓本集（拓本、释文、添刻、注）', '奥瑟里克·灰镘，推石头的人'),
        ('纷争纪廊_廊下问答.md', '廊下问答', '亨里克·断踝约1110年在南段第三段城立廊下派，学生记的问答；照爱比克泰德《语录》和《手册》的体例（短问答，只管自己做得了主的那一样）', '只管手里那一样'),
    ],
    '年表': [
        ('圆厅_思想与技艺年表.md', '思想与技艺年表', '迷宫纪1001年研究院算学所和协会合编的一本年表：从赤金纪神授、葬火以后从零起，到1001年门阵开阵，奥尔德兰人一样一样把学问和手艺挣回来的年表，一纪一卷，一格一年，每格写谁、做了什么、往后长成了什么；照《科学技术史年表》和李约瑟那一类大年表的体例，卷首一篇导言讲“知识从神给的变成自己量出来的”；年份和条目照下面的四纪总纲和条目年表（每行 纪｜起年｜条目），不另添卡里没有的大事', '月银纪的学问'),
    ],
}


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def han(s):
    return len(re.findall(r'[一-鿿]', s))


def dlc_entry(title):
    for f in os.listdir(CG):
        if not f.endswith('.md'):
            continue
        t = read(os.path.join(CG, f)).split('## 设计备注')[0]
        for blk in re.split(r'(?m)^(?=## )', t):
            if re.match(r'## \S+·思想与技艺｜' + re.escape(title) + r'\s*$', blk.split(NL)[0]):
                return blk.strip()
    return ''


BRIEF = '''# 派活说明｜大图书馆添书（思想与技艺那一轮，11-30）

这是日里角色卡《奥尔德兰》的介绍页门面里的大图书馆：久远与无垠的大图书馆，一本书讲透一件事，作者是世界里有名有姓的人。这一回卡里新添了一个 DLC「思想与技艺」（奥尔德兰的科技史和哲学史，魔法就是这个世界的科学、守以太三律），里头提到几本书，书架上还没有。你照大图书馆的体例把它们写出来。

下面依次是：大图书馆头一批和第三批的派活说明（体例、格式、注脚、卡面、剧透写法，照它们守）；一本现成的书《论浮石》当样子；这一份要写的书和每本对应的 DLC 条目（书的作者、年份、内容照条目，条目定了的不改）。

要点：
- 每本书写成一个文件，照下面给的文件名，文件开头照《论浮石》的头部（# 书名，> 厅｜，> 作者｜，> 成书｜，> 装帧｜，> 篇幅｜），再是扉页、正文各节、注脚、借阅记录、设计备注，照头一批说明第三节。
- 照现实里那一本书的体例写（单子里写了照什么），内容全照卡里，不搬原书的句子，正文里不写现实的人名和书名。设计备注写一句照的是哪一本、借了什么。
- 篇幅：一本三千到七千字。
- 书里的学说要落在以太、地脉、七曜、环、火、骸银这些卡里现成的东西上，跟 DLC 条目一致。
- 书架上已经有的书引得上就引（单子末尾列了书名），别打架。
- 不许运行终端命令。只读这一个包，只写单子里那几个文件。'''


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    h1 = read(os.path.join(LIB, '派活说明_头一批.md'))
    h3 = read(os.path.join(LIB, '派活说明_第三批.md'))
    ex = read(os.path.join(LIB, '书稿', '奥法与工程厅_论浮石.md'))
    shelf = '、'.join(sorted(f[:-3] for f in os.listdir(os.path.join(LIB, '书稿')) if f.endswith('.md')))
    tri = read(os.path.join(CG, '总纲.md')).split('## 月银纪·思想与技艺')[0].strip()
    for k, books in JOBS.items():
        L = [BRIEF, '', '=================== 这一份写这几本 ===================', '']
        for fn, name, note, _ in books:
            L.append('- 文件 %s：《%s》。%s' % (fn, name, note))
        L += ['', '=================== 大图书馆头一批派活说明 ===================', '', h1, '',
              '=================== 大图书馆第三批派活说明 ===================', '', h3, '',
              '=================== 样书：论浮石 ===================', '', ex, '',
              '=================== DLC：以太三律（这个世界的魔法物理，书里的学问照它） ===================', '', tri, '']
        for fn, name, note, t in books:
            L += ['=================== DLC 条目：%s（《%s》照这一条） ===================' % (t, name), '', dlc_entry(t), '']
        if k == '年表':
            for t in ('纷争纪的学问', '山铜纪的学问', '迷宫纪的学问'):
                L += ['=================== DLC 条目：%s ===================' % t, '', dlc_entry(t), '']
            L += ['=================== 条目年表（纪｜起年｜条目） ===================', '', read(os.path.join(HERE, '条目年表.txt')), '']
        L += ['=================== 书架上已经有的书（书稿文件名） ===================', '', shelf, '']
        open(os.path.join(PACK, k + '.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(L))
        print(k, len(books), '本', len(NL.join(L)), '字', ['缺条目' for *_, t in books if not dlc_entry(t)])


def done(k):
    return all(os.path.exists(os.path.join(OUT, fn)) and os.path.getsize(os.path.join(OUT, fn)) > 3000 for fn, *_ in JOBS[k])


def one(k):
    if done(k):
        return k, '已有'
    os.makedirs(OUT, exist_ok=True)
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    files = '、'.join(os.path.join(OUT, fn).replace(os.sep, '/') for fn, *_ in JOBS[k])
    msg = ('读 %s 这一个文件，照里头的派活说明把书写出来，一本一个文件，写到这几个路径：%s。不许运行任何终端命令，只读这一个文件，只写这几个文件。'
           '写完只回一句“写好了”。') % (os.path.join(PACK, k + '.md').replace(os.sep, '/'), files)
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '40m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(HERE, '_日志'), exist_ok=True)
    open(os.path.join(HERE, '_日志', '书_' + k + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    return k, '写了' if done(k) else '没写全'


def cmd_run(a):
    j = int(a[a.index('-j') + 1]) if '-j' in a else 5
    keys = [k for k in a if k in JOBS] or list(JOBS)
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, keys):
            print(k, r, flush=True)


BAD_P = ('——', '—', '；', '...', ';')
BAD_W = ['学宫', '客栈', '朝廷', '时辰', '掌柜', '百官', '宗门', '长老', '一丝', '一抹', '不禁', '威压', '修为', '登记', '晋升', '量子', '熵', '坐标',
         '频率', '能量', '系统', '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光', '庙', '祠', '磕头', '学塾', '核验', '厄洛伽',
         '泰勒斯', '柏拉图', '亚里士多德', '苏格拉底', '赫拉克利特', '毕达哥拉斯', '德谟克利特', '阿基米德', '欧几里得', '托勒密', '卡诺', '加缪', '西西弗',
         '马可', '奥勒留', '普罗提诺', '爱比克泰德', '卢克莱修', '埃拉托斯特尼']


def cmd_recv(a):
    for k, books in JOBS.items():
        for fn, name, *_ in books:
            p = os.path.join(OUT, fn)
            if not os.path.exists(p):
                print('  还没有', fn)
                continue
            t = read(p)
            body = t.split('## 设计备注')[0]
            bad = []
            if not t.startswith('# ' + name):
                bad.append('书名行')
            for col in ('厅', '作者', '成书', '装帧', '篇幅'):
                if not re.search(r'(?m)^> %s｜' % col, t):
                    bad.append('缺' + col)
            quoted = re.sub(r'“[^”\n]*”', '', body)
            bad += ['标点 ' + x for x in BAD_P if x in quoted]
            bad += ['词 ' + w for w in BAD_W if w in body]
            h = han(body)
            if not 2500 <= h <= 8000:
                bad.append('%d 字' % h)
            print(('✗ ' if bad else '✓ ') + '%s｜%d 字｜%s' % (fn, h, '；'.join(bad) or '过'))


def cmd_apply(a):
    for k, books in JOBS.items():
        for fn, *_ in books:
            p = os.path.join(OUT, fn)
            if os.path.exists(p):
                shutil.copy(p, os.path.join(LIB, '书稿', fn))
                print('拷了', fn)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'apply': cmd_apply}[cmd](sys.argv[2:])
