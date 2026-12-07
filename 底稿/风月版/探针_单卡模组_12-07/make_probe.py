#!/usr/bin/env python3
# 风月“单卡加 Mod”探针（12-07）。用户要把四纪加 1001 年做进一张风月卡，装不下的做成 Mod；先测平台那一头几样读不出来的事。
# 用法（仓库根上）：python -I -X utf8 底稿/风月版/探针_单卡模组_12-07/make_probe.py
# 出：out/风月探针_12-07/
#   探针卡.json                  小探针卡（卡的格式照现成的风月外壳）
#   探针Mod_甲.json              小 Mod（Mod 配置模板的格式：前置词、后置词、提示词、世界书、正则、样式）
#   探针Mod_甲_概率.json         只有一条概率模式的世界书（Mod 编辑器里没有这个开关，单放一份，导不进不耽误甲）
#   探针Mod_乙_5兆.json          容量：真条目一千来条
#   探针Mod_丙_9兆.json          容量：真条目两千来条
#   卡世界书_第1份.json … 第4份  容量：世界书模板的格式，一份 4.6MB 以内，往探针卡的世界书里一份份导
#   清单.json、风月探针_第二轮_容量.zip（第二轮那六份加测法；第一轮三个小文件直接发）
# 真条目取自 out/发布卡_风月_四纪/<纪>/世界书_转换.json（11-28 那一回转的，钥匙是单纪卡的写法，只拿来凑真实的大小，测完删）。
# 怎么测、看什么：同目录 测法.md。
import hashlib
import json
import os
import re
import sys
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FY = os.path.join(ROOT, 'out', '发布卡_风月_四纪')
OUT = os.path.join(ROOT, 'out', '风月探针_12-07')
BASE = os.path.join(FY, '迷宫纪此刻', '导入', '迷宫纪此刻_小底卡.json')
EXT_CSS = 'https://cdn.jsdelivr.net/gh/waitlist886-cloud/aldran-img@0337700dee417961f02175370563a3f222e87b37/fy_probe_import.css'
BAN_RE = re.compile('rili|扣扣|日历|风月|fengyue', re.I)
PART = 4600 * 1024
ALWAYS = '[\\s\\S]+'
WB_KEYS = ['group', 'match_type', 'key', 'key_region', 'value_type', 'value', 'value_configs', 'value_region', 'sort', 'depth', 'probability', 'enable']
N_NOOP = 1000


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def wb(key, value, region=6, depth=1, mt=3, group='探针', sort=10, vtype=0, configs=None):
    return dict(group=group, match_type=mt, key=key, key_region=region, value_type=vtype, value=value, value_configs=configs or [],
                value_region=1, sort=sort, depth=depth, probability=100, enable=True)


def dice(who):
    return [dict(value='〔探针·%s·骰%d〕' % (who, i), probability=5) for i in range(1, 21)]


def rx(title, pat, rep, scope=1, render=True):
    return dict(group='', title=title, match_regex=pat, replace_text=rep, scope=scope, is_enable=True, is_only_render=render)


PROMPT = ('你是一枚探针，不讲故事，不扮演任何人。每一轮只做一件事：把这一轮你收到的全部文字里所有形如〔探针·某某〕的记号找出来，'
          '系统提示、世界书、用户的话（连同前头后头自动拼上的字）都算，照出现的先后各抄一行，一枚不漏，一枚不重，不解释，不加别的话。'
          '抄完另起一行写“共N枚”，N 是这一轮抄了几枚。历史回复里的记号不算，只抄这一轮收到的。〔探针·卡·提示词〕')

CARD_WB = [
    wb(ALWAYS, '〔探针·卡·常驻·锚点甲〕'),
    wb(ALWAYS, '', vtype=1, configs=dice('卡')),
    wb('_or_苹果@wb@香蕉', '〔探针·卡·关键词苹果〕', region=2, mt=2),
    wb('共\\d+枚', '〔探针·卡·只扫回复〕', region=4, depth=2),
    wb('锚点甲[\\s\\S]*话题乙', '〔探针·卡·跨消息·锚在前·深度二〕', region=6, depth=2),
    wb('话题乙[\\s\\S]*锚点甲', '〔探针·卡·跨消息·题在前·深度二〕', region=6, depth=2),
    wb('锚点甲[\\s\\S]*话题乙', '〔探针·卡·跨消息·锚在前·深度一〕', region=6, depth=1),
    wb('苹果', '〔探针·卡·用户的话·深度一〕', region=2, depth=1),
    wb('苹果', '〔探针·卡·用户的话·深度三〕', region=2, depth=3),
    wb('探针·卡·提示词', '〔探针·卡·扫到系统〕', region=1),
]
MOD_A = dict(
    pre_text='〔探针·模组·前置词〕', post_text='〔探针·模组·后置词〕', pre_prompt='〔探针·模组·提示词〕',
    custom_css='@import url("%s");\n.pb-card::before{content:"〔模组的样式生效〕";color:#2f9e63;font-weight:700}\n' % EXT_CSS,
    world_book=[
        wb(ALWAYS, '〔探针·模组·常驻·正则键〕'),
        wb('_or_苹果@wb@香蕉', '〔探针·模组·关键词苹果〕', region=2, mt=2),
        wb('共\\d+枚', '〔探针·模组·只扫回复〕', region=4, depth=2),
        wb('锚点甲[\\s\\S]*话题乙', '〔探针·模组·跨消息·锚在前·深度二〕', region=6, depth=2),
        wb('(?:1[0-9]|2[0-4])年[^｜\\n]{0,8}话题乙|苹果[ \\t　]{0,3}话题[乙丁]', '〔探针·模组·带字类和次数的正则〕', region=2, depth=1),
        wb('探针·卡·提示词', '〔探针·模组·扫到卡的系统〕', region=1),
    ],
    regex_replaces=[rx('探针·模组的正则', '共(\\d+)枚', '共$1枚 <span class="pb-mod">〔模组的正则生效〕</span>')],
)
MOD_A_P = dict(pre_text='', post_text='', pre_prompt='', custom_css='',
               world_book=[wb(ALWAYS, '', vtype=1, configs=dice('模组'))], regex_replaces=[])
CARD_RX_TAIL = [
    rx('探针·显示', '共(\\d+)枚',
       '共$1枚 <span class="pb-card">〔卡的正则生效·第%d条〕</span> <span class="fyp-b"><span class="no">〔模组样式里的外链没载到〕</span></span>' % (N_NOOP + 1)),
]
CARD_CSS = ('.pb-card{color:#e5484d;font-weight:700}\n.pb-card::after{content:"〔卡的样式生效〕"}\n'
            '.pb-mod{color:#e5484d;font-weight:700;text-decoration:underline}\n')
DESCR = ('<div style="padding:16px;line-height:1.8"><b>奥尔德兰·单卡加 Mod 探针</b><br>这是一张平台探针，不能玩，测完删掉。'
         '开一段对话，照测法里写的发那几句。</div>')


def probe_text():
    """探针一局里会出现的字：真条目的钥匙中了它的不带（免得每轮白塞进来）。"""
    t = [PROMPT, '探针', '苹果 话题乙', '话题丙', '共12枚', '容量卡一 容量卡二 容量卡三 容量卡四 容量乙 容量丙']
    for e in CARD_WB + MOD_A['world_book']:
        t.append(e['value'])
        t += [c['value'] for c in e['value_configs']]
    t += [MOD_A['pre_text'], MOD_A['post_text'], MOD_A['pre_prompt']]
    return '\n'.join(t)


def real_entries(era, text):
    p = os.path.join(FY, era, '世界书_转换.json')
    out, drop = [], 0
    for x in json.load(open(p, encoding='utf-8'))['entries']:
        try:
            hit = re.search(x['key'], text)
        except re.error:
            hit = True
        if hit or len(x['value']) > 40000 or BAN_RE.search(x['value']) or BAN_RE.search(x['key']):
            drop += 1
            continue
        out.append({k: x[k] for k in WB_KEYS})
    return out, drop


def take(pool, limit):
    """从池子头上取到 limit 字节为止"""
    got, size = [], 16
    while pool:
        n = len(dumps(pool[0]).encode('utf-8')) + 1
        if got and size + n > limit:
            break
        got.append(pool.pop(0))
        size += n
    return got


def main():
    assert os.path.exists(BASE), '要先有 %s（fy_shell.py、build_fy_era.py 出过的那一份）' % BASE
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    card = json.load(open(BASE, encoding='utf-8'))
    card.update(
        name='奥尔德兰·单卡加Mod探针（测完删）', abstract='平台探针，不能玩，测完删。', descr=DESCR,
        pre_pt=PROMPT, ptx='〔探针·卡·前置词〕', posttxt='〔探针·卡·后置词〕', world_bk=CARD_WB,
        regex_rp=[rx('探针·空转%04d' % i, '探针空转占位%04d号' % i, '') for i in range(1, N_NOOP + 1)] + CARD_RX_TAIL,
        built_in_css=CARD_CSS, preset_chats=[], suggest_q=[],
        short_cmds=[dict(label='一', command_text='探针'), dict(label='二', command_text='苹果 话题乙'), dict(label='三', command_text='话题丙'),
                    dict(label='容量·卡', command_text='容量卡一 容量卡二 容量卡三 容量卡四'), dict(label='容量·Mod', command_text='容量乙 容量丙')],
    )
    assert len(PROMPT) >= 120
    files = {}

    def put(name, obj):
        t = dumps(obj).encode('utf-8')
        assert not BAN_RE.search(t.decode('utf-8')), ('屏蔽词', name, BAN_RE.search(t.decode('utf-8')).group(0))
        open(os.path.join(OUT, name), 'wb').write(t)
        n = len(obj.get('world_book') or obj.get('world_bk') or [])
        files[name] = dict(bytes=len(t), world_book=n, sha256=hashlib.sha256(t).hexdigest()[:12])
        print('%-28s %6.2f MB  世界书 %d 条' % (name, len(t) / 1048576, n))

    put('探针卡.json', card)
    put('探针Mod_甲.json', MOD_A)
    put('探针Mod_甲_概率.json', MOD_A_P)

    text = probe_text()
    # 卡的容量：前传加月银纪的真条目，四份
    pool, dropped = [], 0
    for era in ('迷宫纪前传', '月银纪'):
        es, d = real_entries(era, text)
        pool += es
        dropped += d
    names = '一二三四'
    total = len(CARD_WB)
    for i in range(4):
        part = take(pool, PART - 400)
        part.append(wb('容量卡' + names[i], '〔探针·卡·容量第%s份末条〕' % names[i], region=2, depth=1, group='探针容量'))
        total += len(part)
        assert total <= 4990, total
        put('卡世界书_第%d份.json' % (i + 1), dict(world_book=part))
        files['卡世界书_第%d份.json' % (i + 1)]['cumulative'] = total
    # Mod 的容量：山铜纪一份 4.6MB，纷争纪一份 9.2MB
    for name, era, limit, word in (('探针Mod_乙_5兆.json', '山铜纪', PART, '容量乙'), ('探针Mod_丙_9兆.json', '纷争纪', 2 * PART, '容量丙')):
        es, d = real_entries(era, text)
        dropped += d
        part = take(es, limit - 400)
        part.append(wb(word, '〔探针·模组·%s末条〕' % word, region=2, depth=1, group='探针容量'))
        put(name, dict(pre_text='', post_text='', pre_prompt='', custom_css='', world_book=part, regex_replaces=[]))
    print('真条目里钥匙会中探针的话、没带的 %d 条' % dropped)
    json.dump(files, open(os.path.join(OUT, '清单.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    md = os.path.join(HERE, '测法.md')
    z = os.path.join(OUT, '风月探针_第二轮_容量.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(files):
            if f.startswith('卡世界书_') or '兆' in f:
                zf.write(os.path.join(OUT, f), f)
        if os.path.exists(md):
            zf.write(md, '测法.md')
    print('压缩包 %.2f MB' % (os.path.getsize(z) / 1048576))


if __name__ == '__main__':
    main()
