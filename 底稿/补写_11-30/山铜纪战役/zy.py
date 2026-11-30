#!/usr/bin/env python3
# 山铜纪的战役（11-30，主会话派的活：山铜纪眼下只有前段、后段两条战役总表，照纷争纪、前传一场仗一条的写法添十场）。
# 写的是 Gemini（agy，gemini-4-carbon-high），这一支只切材料、派活、收稿、机械核、拼进 山铜纪/补卷/补卷_79_战役.md。
#   python -I -X utf8 底稿/补写_11-30/山铜纪战役/zy.py cut              写 包/<键>.md（派活说明＋材料）
#   python -I -X utf8 底稿/补写_11-30/山铜纪战役/zy.py run [-j 5] [键…]  交 agy，成稿 成稿/<键>.md，已有的跳过
#   python -I -X utf8 底稿/补写_11-30/山铜纪战役/zy.py recv             机器核（标点、禁词、栏目、字数）
#   python -I -X utf8 底稿/补写_11-30/山铜纪战役/zy.py apply [--write]  拼成 山铜纪/补卷/补卷_79_战役.md（条目设置这一行脚本写：纪元年份窗＋成稿里的话题）
import concurrent.futures as cf
import glob
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
NL = chr(10)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
PACK = os.path.join(HERE, '包')
OUT = os.path.join(HERE, '成稿')
DEST = os.path.join(ROOT, '山铜纪', '补卷', '补卷_79_战役.md')

# 键、条目名、头一年（底座早于它的局里不醒）、碑、主线、找人用的词
BATTLES = [
    ('灰旗', '灰旗', 469, ['灰旗'], ['长夜的年月·灰旗'], ['灰旗', '红泥城', '磨盘城', '旧门城', '山口迎战']),
    ('灰雨之夜', '灰雨之夜', 661, ['灰雨之夜', '灰雨城之乱'], ['黎明的年月·灰雨之夜'], ['灰雨之夜', '火墙', '穆塔兹', '封路令', '灰雨城']),
    ('鸢羽滩', '鸢羽滩', 670, ['十四家之乱'], ['黎明的年月·十四家之乱'], ['鸢羽滩', '十四家', '格伦茨', '大征服者', '成排开铳']),
    ('碎碑矿坑', '碎碑矿坑', 720, ['碎碑矿坑'], ['黎明的年月·碎碑矿坑'], ['碎碑矿坑', '葛摩恩', '铸枷者', '祖拉克', '第七坑', '枷匠家']),
    ('苍焰角城', '苍焰角城', 742, ['苍焰角城'], ['七城的年月·苍焰角城'], ['苍焰角城', '七道弯', '赤脊氏', '贾比尔', '吞兵兽', '折下右角']),
    ('无名碑林', '无名碑林', 790, ['无名碑林'], ['七城的年月·无名碑林'], ['无名碑林', '沉碑泽', '阿斯维尔', '噬名者', '维塞尔', '蜡板']),
    ('分潮', '分潮', 812, ['分潮'], ['七城的年月·分潮'], ['分潮', '双井', '豁牙', '骸鬣', '头兽', '白线']),
    ('雷暴荒地', '雷暴荒地', 846, ['雷暴荒地'], ['七城的年月·雷暴荒地'], ['雷暴荒地', '法伊勒', '引雷台', '三千个', '第一坑营', '锻营']),
    ('最后一尊', '最后一尊', 851, ['最后一尊'], ['七城的年月·最后一尊'], ['最后一尊', '饥渊', '枯祭原', '库特鲁', '图尔本', '莫罗赫', '石碗']),
    ('对峙', '对峙', 930, [], ['麦的年月·对峙'], ['对峙', '鹳桥', '贾瓦德', '罗兰德', '换俘门', '四十三万']),
]
ORDER = [b[0] for b in BATTLES]
PAGE = {'灰旗': '二', '灰雨之夜': '四', '鸢羽滩': '四', '碎碑矿坑': '四', '苍焰角城': '五', '无名碑林': '五', '分潮': '五', '雷暴荒地': '五',
        '最后一尊': '五', '对峙': '六'}
PEOPLE = {
    '灰旗': ['妮维', '雅戈', '德尔斯', '苏伦', '灰旗', '绮洛', '穆塔兹', '巴赫拉姆', '岑瓦'],
    '灰雨之夜': ['哈诺', '朵特', '瑞嘉', '伊坦', '白鸦', '穆塔兹', '巴尔缇娜', '瑟涅', '索恩薇娅'],
    '鸢羽滩': ['延斯', '伯尔塔', '海伦妮', '赛弗里德', '海姆里希', '齐格哈德', '珂杜拉', '索恩薇娅', '十四家'],
    '碎碑矿坑': ['瓦尔德拉克', '赛壬缇娅', '博鲁', '乌戈', '巴尔缇娜', '葛摩恩', '纳迪尔', '祖拉克', '西尔维奥'],
    '苍焰角城': ['瓦尔德拉克', '伊德娜', '努尔', '贾比尔', '纳吉玛'],
    '无名碑林': ['叶琳', '莉西娅', '莫尔图斯', '黛洛', '阿斯维尔', '维塞尔', '巴尔缇娜'],
    '分潮': ['雅兹嘉', '吉多', '布莉塔', '索恩薇娅', '双井那一夜', '背盐的', '帘后人'],
    '雷暴荒地': ['格罗姆', '乌戈', '舍克尔', '法伊勒', '达丽', '三千个人'],
    '最后一尊': ['图尔本', '哈莎', '库特鲁', '扎希尔', '赛勒斐恩', '莫罗赫', '奥兹伦', '巴尔缇娜'],
    '对峙': ['吕迪格', '茉妲', '文策尔', '鹳桥那一回', '马尔奎德', '七魔神将', '索恩薇娅', '巴尔缇娜', '罗兰德', '贾瓦德'],
}


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', NL)


def han(s):
    return len(re.findall(r'[一-鿿]', s))


def blocks(text, src):
    """一条一块：从上一行「> 条目设置」以后的头一个标题，到这一条的「> 条目设置」为止"""
    out, start = [], None
    lines = text.split(NL)
    for i, ln in enumerate(lines):
        if start is None and re.match(r'^#{2,3} ', ln):
            start = i
        if ln.startswith('> 条目设置') and start is not None:
            body = NL.join(lines[start:i + 1])
            out.append((lines[start].lstrip('#').strip(), body, src))
            start = None
    return out


def corpus():
    allb = []
    for f in sorted(glob.glob(os.path.join(ROOT, '山铜纪', '山铜纪时段_*.md'))):
        allb += blocks(read(f), os.path.basename(f))
    for f in sorted(glob.glob(os.path.join(ROOT, '山铜纪', '补卷', '*.md'))):
        b = os.path.basename(f)
        if '说明' in b or '目录条' in b or b.startswith('补卷_79'):
            continue
        allb += blocks(read(f), '补卷/' + b)
    return allb


def total_para(kw):
    t = read(os.path.join(ROOT, '山铜纪', '补卷', '补卷_16_战役危险魔兽与魔法.md'))
    t = t.split('## 山铜纪·规则｜各地的危险')[0]
    paras = [p for p in t.split(NL + NL) if p.startswith('**') and any(k in p for k in kw)]
    return (NL + NL).join(paras[:2])


def clock_lines(kw):
    t = read(os.path.join(ROOT, '山铜纪', '补卷', '第一项_常驻与纪元钟.md'))
    t = t.split('## 山铜纪·示范')[0]
    return NL.join(ln for ln in t.split(NL) if any(k in ln for k in kw) and len(ln) > 20)


BASE = [('第一项_常驻与纪元钟.md', ['山铜纪·常驻｜这一局在山铜纪', '山铜纪·纪元钟｜前段', '山铜纪·纪元钟｜后段']),
        ('第一项_规则.md', ['山铜纪·规则｜命路与超凡', '山铜纪·规则｜止戈', '山铜纪·规则｜钱与物价']),
        ('补卷_17_史诗战与生死.md', ['山铜纪·规则｜史诗战与生死']),
        ('补卷_01_奥法协会与铳枪.md', ['山铜纪·规则｜铳枪'])]


def base():
    L = ['=================== 时代底子：这一纪有什么、没什么、人有多强（每一份都一样） ===================', '']
    for f, names in BASE:
        for t, b, s in blocks(read(os.path.join(ROOT, '山铜纪', '补卷', f)), f):
            if t in names:
                L += ['---- ' + t, b, '']
    return NL.join(L)


def material(b, allb):
    key, name, y0, steles, mains, kw = b
    L = []
    used = set(n for f, ns in BASE for n in ns)
    for s in steles:
        hit = [x for x in allb if x[0] == '山铜纪·碑｜' + s and x[2].startswith('山铜纪时段')]
        if hit:
            L += ['【碑｜%s】（页上现行的那一块，经过以它为准）' % s, hit[0][1], '']
            used.add(hit[0][0])
    for m in mains:
        hit = [x for x in allb if x[0] == '山铜纪·主线｜' + m]
        if hit:
            L += ['【主线｜%s】（事实以它为准）' % m, hit[0][1], '']
            used.add(hit[0][0])
    tp = total_para([name] + kw[:3])
    if tp:
        L += ['【战役总表里这一场的那一段】', tp, '']
    cl = clock_lines([name] + kw[:3])
    if cl:
        L += ['【纪元钟里提到这一场的行】', cl, '']
    # 出场的人：这一页的旅伴条、背景条、人物条，补卷里的人物（凡世至强在页上的人物条里），先放
    budget = 60000
    L += ['【出场的人】（性子、位阶、命星和技艺、生卒和下场照这些写）', '']
    for title, body, src in allb:
        if title in used or title.startswith(('山铜纪·羁绊', '这一段旅伴之间', '山铜纪·主线', '山铜纪·碑', '山铜纪·支线')):
            continue
        is_person = title.startswith(('旅途同行', '山铜纪·人物')) or '（人物）' in title
        same = src.startswith('山铜纪时段_' + PAGE[key]) or src.startswith('补卷')
        if is_person and same and any(n in title for n in PEOPLE[key]) and len(body) < budget:
            budget -= len(body)
            used.add(title)
            L += ['---- %s（%s）' % (title, src), body, '']
    # 别的条目：按出现几回排
    scored = []
    for title, body, src in allb:
        if title in used or title.startswith('山铜纪·战役') or '设计备注' in title or '传奇表' in title:
            continue
        n = sum(body.count(k) for k in kw)
        if n >= 2:
            scored.append((n, title, body, src))
    scored.sort(key=lambda x: -x[0])
    budget = max(budget, 20000)
    L += ['【卡里提到这一场的别的条目】（按提到的次数排，人和地方照这些写）', '']
    for n, title, body, src in scored:
        if len(body) > budget:
            continue
        budget -= len(body)
        L += ['---- %s（%s）' % (title, src), body, '']
    return NL.join(L)


def brief():
    return read(os.path.join(HERE, '派活说明.md'))


def cmd_cut(a):
    os.makedirs(PACK, exist_ok=True)
    allb = corpus()
    sample = [x for x in blocks(read(os.path.join(ROOT, '纷争纪', '补卷', '补卷_68_群陨之役_炮的年月.md')), 'x') if x[0] == '纷争纪·战役｜高灯之冬'][0][1]
    for b in BATTLES:
        key, name, y0 = b[0], b[1], b[2]
        t = NL.join([brief(), '',
                     '=================== 格式的样子：纷争纪·战役｜高灯之冬（另一纪的一场，只学栏目和写法，不借一个名字，篇幅比它短一截） ===================', '',
                     sample, '',
                     '=================== 这一份写：山铜纪·战役｜%s（%d年起） ===================' % (name, y0), '',
                     '【条目名】山铜纪·战役｜' + name,
                     '【底座早于%d年的局里这一条不醒】【调用】里写明“%d年以前的局里不提前说”这一类的话。' % (y0, y0), '',
                     material(b, allb), '', base()])
        open(os.path.join(PACK, key + '.md'), 'w', encoding='utf-8', newline=NL).write(t)
        print(key, len(t), '字')


def one(key):
    src, dst = os.path.join(PACK, key + '.md'), os.path.join(OUT, key + '.md')
    if os.path.exists(dst) and os.path.getsize(dst) > 2000:
        return key, '已有'
    model = os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-high')
    msg = ('读 %s 这一个文件，照里头的派活说明把活做完，成稿写到 %s。不许运行任何终端命令，只读这一个文件，只写这一个文件。'
           '写完只回一句“写好了”。') % (src.replace(os.sep, '/'), dst.replace(os.sep, '/'))
    r = subprocess.run(['agy', '--model', model, '--mode', 'accept-edits', '--print-timeout', '25m', '-p', msg], cwd=ROOT, shell=True,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(HERE, '_日志'), exist_ok=True)
    open(os.path.join(HERE, '_日志', key + '.txt'), 'w', encoding='utf-8').write((r.stdout or '') + NL + '---stderr---' + NL + (r.stderr or ''))
    return key, ('写了' if os.path.exists(dst) and os.path.getsize(dst) > 2000 else '没写出来')


def cmd_run(a):
    os.makedirs(OUT, exist_ok=True)
    j = int(a[a.index('-j') + 1]) if '-j' in a else 5
    keys = [k for k in a if k in ORDER] or ORDER
    with cf.ThreadPoolExecutor(j) as ex:
        for k, r in ex.map(one, keys):
            print(k, r)


BAD_P = ('——', '—', '；', '…', '！', '...', '!', ';')
BAD_W = ['学宫', '客栈', '朝廷', '门客', '时辰', '掌柜', '百官', '丫头', '宗门', '长老', '功法', '镖局', '一丝', '一抹', '不禁', '威压', '修为',
         '登记', '军令', '条例', '晋升', '抚恤', '核验', '量子', '熵', '坐标', '频率', '能量', '系统', '新月', '满月', '残月', '月牙', '弦月', '月亮', '月光',
         '厄洛伽', '江湖', '武功', '内力', '爹', '师父', '徒弟', '营寨', '营帐', '军帐', '眼、墙、锤', '撼世级', '「', '」']
FIELDS = ['年月', '地方', '为了什么', '两边', '手里的', '怎么打的', '伤亡', '留下的', '玩家在场', '锁']


def parse(key):
    f = os.path.join(OUT, key + '.md')
    if not os.path.exists(f):
        return None
    t = read(f).strip()
    t = re.sub(r'^```\w*\n|\n```$', '', t).strip()
    m = re.search(r'(?m)^触发话题：(.+)$', t)
    trig = m.group(1).strip() if m else ''
    body = re.sub(r'(?m)^触发话题：.*$', '', t)
    body = re.split(r'(?m)^拿不准：', body)[0].strip()
    return body, trig


def unsure(key):
    t = read(os.path.join(OUT, key + '.md'))
    m = re.search(r'(?m)^拿不准：([\s\S]*)$', t)
    return m.group(1).strip().strip('`').strip() if m else ''


def check(key, body, trig):
    bad = []
    name = [b for b in BATTLES if b[0] == key][0][1]
    if not body.startswith('## 山铜纪·战役｜' + name):
        bad.append('标题不对')
    if '【调用】' not in body:
        bad.append('没有【调用】')
    for fld in FIELDS:
        if not re.search(r'(?m)^- ' + fld + r'[^：\n]{0,6}：', body):
            bad.append('缺栏 ' + fld)
    bad += ['标点 ' + x for x in BAD_P if x in body]
    bad += ['词 ' + x for x in BAD_W if x in body]
    for ln in body.split(NL):
        m = re.match(r'^\s*(?:- )?([^，。：\n]{9,})：', ln)
        if m:
            bad.append('标签过八字 ' + m.group(1)[:12])
        if ln.count('：') > 1 and not ln.startswith('【调用】'):
            bad.append('一行多个冒号 ' + ln.strip()[:16])
    h = han(body)
    if not 2400 <= h <= 4800:
        bad.append('%d 字' % h)
    if not trig or not trig.startswith('/') and '|' not in trig:
        bad.append('没有触发话题')
    else:
        try:
            re.compile(trig.strip('/'))
        except re.error as e:
            bad.append('触发写不成正则 %s' % e)
    if body.count('“') != body.count('”'):
        bad.append('引号不配对')
    return bad, h


def cmd_recv(a):
    for key in ORDER:
        p = parse(key)
        if p is None:
            print('  %s｜还没有' % key)
            continue
        bad, h = check(key, *p)
        print(('✗ ' if bad else '✓ ') + '%s｜%d 字｜★%d｜%s' % (key, h, p[0].count('★'), '；'.join(bad) or '过'))


def rng_lt(n):
    """2 到 n-1 的年份（不带前导零），写成正则"""
    parts = []
    for lo, hi in ((2, 9), (10, 99), (100, 999)):
        hi = min(hi, n - 1)
        if lo > hi:
            continue
        parts += _rng(str(lo), str(hi))
    return '(?:%s)' % '|'.join(parts)


def _rng(a, b):
    # 同位数的 a..b
    if a == b:
        return [a]
    if len(a) == 1:
        return ['[%s-%s]' % (a, b)] if a != b else [a]
    if a[0] == b[0]:
        return [a[0] + x for x in _rng(a[1:], b[1:])]
    out = []
    w = len(a) - 1
    if a[1:] != '0' * w:
        out += [a[0] + x for x in _rng(a[1:], '9' * w)]
        a0 = int(a[0]) + 1
    else:
        a0 = int(a[0])
    if b[1:] != '9' * w:
        b0 = int(b[0]) - 1
    else:
        b0 = int(b[0])
    if a0 <= b0:
        d = a[0] if False else ('%d' % a0 if a0 == b0 else '[%d-%d]' % (a0, b0))
        out.append(d + r'\d' * w)
    if b[1:] != '9' * w:
        out += [b[0] + x for x in _rng('0' * w, b[1:])]
    return out


# 收稿时拿掉的触发词：旅伴和常出场的人名、整纪都在用的叫法，挂上了这一条三千多字每回都跟着醒（11-30 数过各词在山铜纪各页、补卷里的次数）
TRIG_DROP = {'瓦尔德拉克', '赎罪军', '伊德娜', '叶琳', '背水的', '舍克尔', '达丽', '蓓雅', '雅兹嘉', '栎溪', '吕迪格', '茉妲', '文策尔',
             '赫尔弗里德', '贾瓦德', '穆塔兹', '公开账碑', '灰雨公约', '桥西村'}
TRIG_ADD = {'对峙': ['对峙那一冬', '930年那一冬', '四十三万', '换俘门']}


def setting(y0, trig, key=''):
    ws = [w for w in trig.strip().strip('/').split('|') if w and w not in TRIG_DROP]
    ws += [w for w in TRIG_ADD.get(key, []) if w not in ws]
    t = '/' + '|'.join(ws) + '/'
    r = rng_lt(y0)
    bl = '/(?:<br>|hud-meta">|纪元：)山铜纪%s年|开局时段：无字碑｜年份：%s(?!\\d)/' % (r, r)
    for y in range(2, y0):            # 自己核一遍
        assert re.fullmatch(r, str(y)), (y0, y)
    for y in range(y0, 948):
        assert not re.fullmatch(r, str(y)), (y0, y)
    return '> 条目设置：文件夹 52·山铜纪｜战役，触发（同时满足）〔山铜纪·正则〕、`%s`，黑名单 `%s`，范围 用户与助手，深度 2。' % (t, bl)


HEAD = '''# 山铜纪世界书补卷｜第七十九份｜战役

> 11-30 添的十场，一场一条，进 52·山铜纪｜战役，接在补卷_16 前段、后段两条总表后头。总表只排先后、给分量，这一份把这一纪最要紧的十场一场一场写开：什么时候、谁打谁、两边手里有什么、几个阶段、传奇和英雄站在哪里、结果和留到后来的东西、玩家在场能做什么。事实以各块碑、各页主线和纪元钟为准，新添的细节标★。起稿是 Gemini（gemini-4-carbon-high），流水线和收稿记录在 `底稿/补写_11-30/山铜纪战役/`，改这一份改 `成稿/<键>.md` 再跑 `zy.py apply --write`。'''


def cmd_apply(a):
    out = [HEAD, '']
    for b in BATTLES:
        p = parse(b[0])
        if p is None:
            print('缺', b[0])
            continue
        body, trig = p
        bad, h = check(b[0], body, trig)
        if bad:
            print('✗ 不拼', b[0], '；'.join(bad))
            continue
        out += [body.rstrip(), '', setting(b[2], trig, b[0]), '']
    t = NL.join(out).rstrip() + NL
    if '--write' in a:
        open(DEST, 'w', encoding='utf-8', newline=NL).write(t)
        print('写了', DEST, han(t), '字')
    else:
        print(t[:600])
        print('……共', han(t), '字（加 --write 才写）')


if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] != 'facts'):
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'recv'
    {'cut': cmd_cut, 'run': cmd_run, 'recv': cmd_recv, 'apply': cmd_apply}[cmd](sys.argv[2:])


TERM = re.compile(r'[一-鿿]{2,8}?(?:剑律|枪术|剑术|息法|阵法|射术|之握|之手|之心|之躯|之眼|手札|法门|秘仪)')
NAME = re.compile(r'[一-鿿]{2,5}·[一-鿿]{2,5}')


def facts(key, body):
    """成稿里的年份、带·的人名、技艺和命星一类的专名，材料里找不到的列出来（不一定错，给人看）"""
    pack = read(os.path.join(PACK, key + '.md'))
    out = []
    for y in sorted(set(re.findall(r'(?<!\d)(\d{1,3})年', body)), key=int):
        if y + '年' not in pack:
            out.append(y + '年')
    for n in sorted(set(NAME.findall(body))):
        a_, b_ = n.split('·')
        if not any(a_[i:] + '·' + b_[:j] in pack for i in range(len(a_) - 1) for j in range(2, len(b_) + 1)):
            out.append(n)
    for t in sorted(set(TERM.findall(body))):
        if not any(t[i:] in pack for i in range(len(t) - 3)):
            out.append(t)
    return out


def cmd_facts(a):
    for key in [k for k in a if k in ORDER] or ORDER:
        p = parse(key)
        if p is None:
            continue
        print('%s｜材料里找不到的：%s' % (key, '、'.join(facts(key, p[0])) or '无'))


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'facts':
    cmd_facts(sys.argv[2:])
