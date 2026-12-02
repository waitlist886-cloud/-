#!/usr/bin/env python3
# 把 Gemini 的重写稿拼成一张试验卡（12-03）：只给本地干跑做改前改后对照，不动发布目录、不动主提示词源稿。
#   python -I -X utf8 底稿/主提示词/重写_12-03/mk_trial.py [重写稿.md]
#     读 重写稿_Gemini_第一版.md 和现行的全本卡，写 tools/dryrun/runs/对照_12-03/试验卡_改后.json（runs 不进库）
# 换的地方：主提示词里「反媚主协议」一节、推演第三行和第八行连同两条说明、角色栏的 §角色话 和关系因果两行、
#           「正文怎么写」的旁白、人怎么说话、表达约束、示范四块；后置词整段；世界书「输出模板·完整版」里跟着改名的四行，
#           「难度·困难」里点名“反媚主那一节”的一句。别处一个字不动。
# 收稿时主会话只动西幻词表管的词（FIX），不改口气。每一处替换都要求原文正好出现一回，对不上就停。
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
SRC = os.path.join(ROOT, '底稿', '状态栏', '大框', '主提示词')
CARD = os.path.join(ROOT, 'out', '发布卡_四纪大框', '奥尔德兰_四纪大框_原介绍页_全本.json')
OUT = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '对照_12-03', '试验卡_改后.json')
NL = chr(10)
rd = lambda p: io.open(p, encoding='utf-8').read()

# 西幻词表管的词（只换不在禁词单子里的用法）
FIX = [('后头顺着脾气', '后面顺着脾气')]     # “后头”是用户 11-29 点过名的旧腔（这一句是我原稿里的，Gemini 照留了）


def parts(md):
    """重写稿照 '# 第X节' 切开；每节去掉节与节之间的 --- 线"""
    out = {}
    for blk in re.split(r'(?m)^(?=# )', md):
        m = re.match(r'# (第[一二三四五六]节|附)[^\n]*\n', blk)
        if m:
            out[m.group(1)] = re.sub(r'\n---\s*$', '', blk[m.end():].strip()).strip()
    return out


def sub1(s, old, new, what):
    n = s.count(old)
    if n != 1:
        raise SystemExit('对不上（%d 处）：%s｜%s' % (n, what, old[:50]))
    return s.replace(old, new)


def seg(text, a, b=None):
    i = text.index(a)
    j = text.index(b, i) if b else len(text)
    return text[i:j].strip()


def main():
    draft = rd(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '重写稿_Gemini_第一版.md'))
    for a, b in FIX:
        draft = draft.replace(a, b)
    P = parts(draft)
    card = json.load(io.open(CARD, encoding='utf-8'))
    pr = card['prompt']
    sp = pr['systemPrompt']
    s2, s5, s7 = (rd(os.path.join(SRC, f)) for f in ('02_世界与知情.md', '05_输出驱动_骨架.md', '07_正文怎么写.md'))
    L5 = s5.split(NL)
    line = lambda head: next(l for l in L5 if l.startswith(head))

    # 第一节
    sp = sub1(sp, seg(s2, '## 反媚主协议'), P['第一节'], '反媚主协议一节')
    # 第二节：推演第三行、【3】的说明
    p2 = [l for l in P['第二节'].split(NL) if l.strip()]
    sp = sub1(sp, line('`§推演｜3｜'), p2[0], '推演第三行')
    sp = sub1(sp, line('- 【3】和【4】'), p2[1], '【3】的说明')
    # 第三节：推演第八行、【8】的说明
    p3 = [l for l in P['第三节'].split(NL) if l.strip()]
    sp = sub1(sp, line('`§推演｜8｜'), p3[0], '推演第八行')
    sp = sub1(sp, line('- 【8】的'), p3[1], '【8】的说明')
    # 第四节：§角色念、关系因果
    p4 = P['第四节']
    nian = seg(p4, '`§角色念｜心情｜心里话`', '### 2.')
    rel = seg(p4, '`§角色行｜关系因果｜')
    sp = sub1(sp, line('`§角色话｜'), nian, '§角色话 那一行')
    sp = sub1(sp, line('`§角色行｜关系因果｜'), rel, '关系因果那一行')
    sp = sp.replace('§角色话', '§角色念')
    # 第五节
    p5 = P['第五节']
    sp = sub1(sp, seg(s7, '## 旁白怎么写', '## 设定怎么用'), seg(p5, '## 旁白怎么写', '## 表达约束'), '旁白和人怎么说话')
    sp = sub1(sp, seg(s7, '## 表达约束', '## 这是西幻'), seg(p5, '## 表达约束', '## 示范'), '表达约束')
    sp = sub1(sp, seg(s7, '## 示范'), seg(p5, '## 示范', '### 【附'), '示范')
    left = [l[:50] for l in sp.split(NL) if '反媚主' in l or '「要」' in l or '「做」' in l]
    if left:
        print('主提示词里还剩旧名：', left)
    pr['systemPrompt'] = sp
    # 第六节
    pr['rearPrompt'] = P['第六节']
    # 世界书
    lb = pr['lorebook']
    t = lb[5]['content']
    assert t.startswith('# 输出模板·完整版')
    t = sub1(t, '（锚定源：本地角色）｜女·人类·24岁｜底线：…｜要：…｜知：…（亲眼看见）｜做：…｜好感', '（锚定源：本地角色）｜知：…（亲眼看见）｜心绪：…｜待人：…｜好感', '模板·推演三')
    t = sub1(t, '｜反媚主：无｜', '｜情理：妥｜', '模板·推演八')
    t = sub1(t, '§角色话｜她此刻会说的话。', '§角色念｜心情｜她此刻心里在想的一两句。', '模板·角色念')
    t = sub1(t, '未兑现承诺/债务：暂无 ｜ 当前矛盾与边界：暂无', '记挂的约定与人情：暂无 ｜ 相处的默契或芥蒂：暂无', '模板·关系因果')
    lb[5]['content'] = t
    hit = [i for i, e in enumerate(lb) if '照主提示词反媚主那一节' in (e.get('content') or '')]
    for i in hit:
        lb[i]['content'] = lb[i]['content'].replace('照主提示词反媚主那一节', '照主提示词「世界运转与人情分寸」那一节')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(card, io.open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    old = json.load(io.open(CARD, encoding='utf-8'))['prompt']
    print('主提示词 %d → %d 字，后置词 %d → %d 字；世界书改了第 5 条和 %s' % (len(old['systemPrompt']), len(sp), len(old['rearPrompt']), len(pr['rearPrompt']), hit))
    print(OUT)


if __name__ == '__main__':
    main()
