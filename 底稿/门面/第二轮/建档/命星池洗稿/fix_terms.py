#!/usr/bin/env python3
# 命星池牌面：把洗稿时换掉的已有名词放回去（11-29）。
# 用户 11-29：“注意一下一些已有的名词，比如金血，命星，是有来源的，比如金血来自的就是翁法罗斯的黄金裔”，问过以后说“查一查吧”。
# 昨晚第一遍洗牌面的说明里有一条“只有某一页才有的名词换成通用的说法”，洗下来金血、曜、渊染、各族和魔族各系的名字有几十处被换成了白话。
# 这一支只做一件事：名词放回去，白话留着当旁注，别的字不动。
#   python -I -X utf8 …/fix_terms.py list                 数哪些星少了哪些名词，写 批3/要放回的.json 和 批3/要放回的.md（给人看）
#   python -I -X utf8 …/fix_terms.py run [gemini|gpt]     交给模型放回（照 派活说明_放回名词.md），成稿 交稿3/放回.txt
#   python -I -X utf8 …/fix_terms.py check                机器核
#   python -I -X utf8 …/fix_terms.py apply                核过的写回 stars.json，对照写 交稿3/_放回了的.md
import difflib
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '底稿', '洗稿_注入层'))
STARS = os.path.join(ROOT, '底稿', '门面', '小样_外壳', 'data', 'stars.json')
ORIG = os.path.join(HERE, '交稿', '_原稿.json')
B3, O3 = os.path.join(HERE, '批3'), os.path.join(HERE, '交稿3')
BRIEF = os.path.join(HERE, '派活说明_放回名词.md')
NL = '\n'
# 卡里已有的名词（术语、各族、魔族各系、材料、地方的叫法）。专名表（entries.lex，从卡里条目标题上抠的）另加这一张
TERMS = ['金血', '黄金裔', '神裔', '命星', '命路', '誓心', '胎骨', '旅印', '凝名', '位阶', '渊染', '残响', '雾门', '圣座', '天灾', '撼世', '止戈', '法门',
         '七曜', '岩曜', '曜属', '曜核', '曜', '黑潮', '圣歌', '长垒', '白碑', '擎天级', '机兵', '号墙', '高座', '血誓', '灰旗', '以太', '魔晶', '符文', '神国', '权柄',
         '神性', '秘仪', '倒影', '活根', '根道', '听根', '渊垒', '摧锋', '惊弦', '断罪', '无形', '天平', '鼎镬', '千锤', '枯荣', '解构', '铁律', '死舞', '星纱',
         '晨曦', '黑耀', '萨尔维斯', '圣土', '祖地', '死域', '段城', '深潮', '炎角', '轰狱', '绯宴', '梦魇', '白骸', '长生系', '提夫林', '木精灵', '高等精灵',
         '暗精灵', '矮人', '半身人', '兽耳', '龙裔', '魔族', '月银', '山铜', '赤金', '沸血', '夜翼', '影魔', '圣堂', '魔物', '迷宫', '雷带', '雷季', '青风',
         '林市', '灯路', '王厅', '深井', '营主']
# 专名表里混进来的寻常话，不算
NOISE = {'天赋', '看得见', '过日子', '技艺', '兵器', '环境', '路程', '管不了风', '离地', '远望', '不晕船', '馋鼻', '长气', '填缝', '门楣', '门凳', '长生'}
BAD = ['——', '—', '；', '…', '！']
# 没过机器核、主会话读过定了收的：七曜调律补回了昨晚洗丢的一句限制（七曜各 +3 仅为均等亲和，达不到元素精通），所以多了一个数；不噬之身补回“谁家常有”那半句，长了
FORCE = {'七曜调律', '不噬之身'}


def load():
    old = json.load(open(ORIG, encoding='utf-8'))
    data = json.load(open(STARS, encoding='utf-8'))
    return old, data


def lost_terms(a, b):
    import entries as E
    lexs = (set(E.lex()) | set(TERMS)) - NOISE
    ws = {w for w in lexs if w in a and w not in b}
    return sorted(w for w in ws if not any(w != v and w in v for v in ws))


def nums(s):
    return sorted(re.findall(r'\d+(?:\.\d+)?', s))


def cmd_list():
    os.makedirs(B3, exist_ok=True)
    old, data = load()
    rows, md = [], ['# 命星池牌面里被换掉的已有名词', '']
    for s in data['stars']:
        a = old.get(str(s['id']))
        if a is None:
            continue
        ws = lost_terms(a, s['desc'])
        if not ws:
            continue
        ctx = []
        for w in ws:
            i = a.find(w)
            ctx.append('…' + a[max(0, i - 30):i + len(w) + 24] + '…')
        rows.append({'id': str(s['id']), 'name': s['name'], 'type': s['type'], 'tier': s['tier'], 'terms': ws, 'ctx': ctx, 'old': a, 'washed': s['desc']})
        md += ['## %s（%s · %s）少了：%s' % (s['name'], s['type'], s['tier'], '、'.join(ws)), ''] + ['- 原稿：' + c for c in ctx] + ['- 现在：' + s['desc'], '']
    json.dump(rows, open(os.path.join(B3, '要放回的.json'), 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)
    open(os.path.join(B3, '要放回的.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(md))
    import collections
    c = collections.Counter(w for r in rows for w in r['terms'])
    print('要放回名词的星', len(rows), '颗；名词', len(c), '种，合计', sum(c.values()), '处')
    print('、'.join('%s×%d' % x for x in c.most_common()))


def pack():
    rows = json.load(open(os.path.join(B3, '要放回的.json'), encoding='utf-8'))
    parts = [open(BRIEF, encoding='utf-8').read(), '', '=================== 要改的星 ===================', '']
    for r in rows:
        parts += ['### %s｜%s' % (r['id'], r['name']), '要放回的名词：' + '、'.join(r['terms']), '原稿里是这么用的：' + '　'.join(r['ctx']), '现在的牌面：', r['washed'], '']
    p = os.path.join(B3, '包.md')
    open(p, 'w', encoding='utf-8', newline=NL).write(NL.join(parts))
    return p


def cmd_run(who):
    os.makedirs(O3, exist_ok=True)
    p = pack()
    out = os.path.join(O3, '放回.txt')
    rel = lambda x: os.path.relpath(x, ROOT).replace(os.sep, '/')
    if who == 'gemini':
        msg = '读 %s 这一个文件，说明和要改的星都在里面。照说明把每颗星的牌面改好，成稿写到 %s。不许运行任何终端命令，只读这一个文件，只写这一个文件。' % (rel(p), rel(out))
        subprocess.run(['agy', '--model', os.environ.get('GEMINI_MODEL', 'gemini-4-carbon-medium'), '--mode', 'accept-edits', '--print-timeout', '25m', '-p', msg], cwd=ROOT, shell=True)
    else:
        import glob
        cx = sorted(glob.glob(os.path.join(os.environ['LOCALAPPDATA'], 'OpenAI', 'Codex', 'bin', '*', 'codex.exe')), key=os.path.getmtime)[-1]
        head = '下面是一份说明和要改的星。你不用也不要读写任何文件、不要运行任何命令。照说明把每颗星的牌面改好，把成稿直接当回复输出，格式照说明「交什么」，回复里除了成稿一个字都不要多写。\n\n'
        r = subprocess.run([cx, 'exec', '--skip-git-repo-check', '--sandbox', 'read-only', '-C', O3, '-c', 'model_reasoning_effort="medium"', '-o', out, '-'],
                           input=(head + open(p, encoding='utf-8').read()).encode('utf-8'), capture_output=True)
    print('成稿', os.path.exists(out) and os.path.getsize(out))


def parse_out():
    t = open(os.path.join(O3, '放回.txt'), encoding='utf-8').read().replace('\r\n', NL)
    got = {}
    for m in re.finditer(r'^### ([^｜\n]+)｜[^\n]*\n([\s\S]*?)(?=^### |\Z)', t, re.M):
        body = m.group(2).strip()
        body = re.sub(r'^(?:现在的牌面|改好的牌面|牌面)[：:]\s*', '', body)
        got[m.group(1).strip()] = body.split(NL + NL)[0].strip().replace(NL, '')
    return got


def check_row(r, new):
    bad = []
    for w in r['terms']:
        if w not in new:
            bad.append('没放回“%s”' % w)
    if nums(new) != nums(r['washed']):
        bad.append('数变了')
    if not new.startswith(r['washed'].split('。')[0] + '。'):
        bad.append('开头的类别变了')
    for p in BAD:
        if p in new and p not in r['washed']:
            bad.append('有 ' + p)
    if '你' in new and '你' not in r['washed']:
        bad.append('有“你”')
    ratio = difflib.SequenceMatcher(None, r['washed'], new, autojunk=False).ratio()
    if ratio < 0.8:
        bad.append('别的字动得太多（相似 %.2f）' % ratio)
    han = lambda s: len(re.findall(r'[一-鿿]', s))
    if han(new) > han(r['washed']) * 1.15 + 12:
        bad.append('长了 %d→%d' % (han(r['washed']), han(new)))
    for k in ('被动：', '主动：', '限制：'):
        if (k in r['washed']) != (k in new):
            bad.append('少了或多了“%s”' % k)
    return bad


def cmd_check(apply=False):
    rows = json.load(open(os.path.join(B3, '要放回的.json'), encoding='utf-8'))
    got = parse_out()
    old, data = load()
    by = {str(s['id']): s for s in data['stars']}
    ok = nbad = 0
    md = ['# 命星池牌面：放回了的名词', '']
    for r in rows:
        new = got.get(r['id'])
        if not new:
            print('✗', r['name'], '成稿里没有'); nbad += 1
            continue
        bad = check_row(r, new)
        if r['name'] in FORCE:      # 主会话读过、定了收的（见 交稿3/_放回了的.md 末尾）
            bad = [b for b in bad if not b.startswith(('数变了', '长了'))]
        if by[r['id']]['desc'] != r['washed']:
            bad.append('stars.json 里这一颗跟切活的时候不一样了')
        if bad:
            nbad += 1
            print('✗', r['name'], '；'.join(bad))
            continue
        ok += 1
        md += ['## %s（%s · %s）放回：%s' % (r['name'], r['type'], r['tier'], '、'.join(r['terms'])), '', '- 洗后：' + r['washed'], '- 放回：' + new, '']
        if apply:
            by[r['id']]['desc'] = new
    print('过了 %d 颗，没过 %d 颗' % (ok, nbad))
    os.makedirs(O3, exist_ok=True)
    open(os.path.join(O3, '_放回了的.md'), 'w', encoding='utf-8', newline=NL).write(NL.join(md))
    if apply:
        json.dump(data, open(STARS, 'w', encoding='utf-8', newline=NL), ensure_ascii=False, indent=1)
        print('写回 stars.json')


if __name__ == '__main__':
    os.chdir(ROOT)
    a = sys.argv[1:]
    if not a:
        print('用法见文件头')
    elif a[0] == 'list':
        cmd_list()
    elif a[0] == 'run':
        cmd_run(a[1] if len(a) > 1 else 'gemini')
    elif a[0] == 'check':
        cmd_check(False)
    elif a[0] == 'apply':
        cmd_check(True)
