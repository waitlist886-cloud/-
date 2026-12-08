# 游玩记录的文风统计：把每条回复的正文（§正文 到 §面板 之前，去掉 §判、§分支、战斗栏）拆成旁白和对话，数几样东西
import glob, os, re, sys, json
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(D, '*_assistant.txt')))
HERO = '林恩'
rows = []
ALLN = []   # 全部旁白段
ALLD = []   # 全部台词 (who, face, text)
for f in files:
    t = open(f, encoding='utf-8').read()
    a = t.find('§正文｜')
    b = t.find('§面板｜身份')
    if a < 0 or b < 0 or b < a:
        continue
    body = t[a:b]
    lines = body.split('\n')[1:]
    narr, dlg, other = [], [], []
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if s.startswith('§话｜'):
            p = s.split('｜', 3)
            if len(p) == 4:
                dlg.append((p[1], p[2], p[3]))
        elif s.startswith('§'):
            other.append(s)
        else:
            narr.append(s)
    n = int(os.path.basename(f)[:2])
    nch = sum(len(x) for x in narr)
    dch = sum(len(x[2]) for x in dlg)
    hero = [x for x in dlg if HERO in x[0]]
    rows.append((n, len(t), nch, len(narr), dch, len(dlg), len(hero), sum(len(x[2]) for x in hero), a))
    ALLN += [(n, x) for x in narr]
    ALLD += [(n,) + x for x in dlg]

print('轮  全文字数  推演段  旁白字 旁白段  台词字 台词条  主角台词条/字  旁白占正文  正文占全文')
for n, tot, nch, nn, dch, dn, hn, hch, a in rows:
    print('%2d  %6d  %5d  %5d  %3d   %5d  %3d    %2d/%4d      %3d%%       %3d%%' % (n, tot, a, nch, nn, dch, dn, hn, hch, 100 * nch // max(1, nch + dch), 100 * (nch + dch) // tot))
T = [sum(r[i] for r in rows) for i in range(1, 8)]
print('合计 全文 %d，旁白 %d 字 %d 段（一段 %d 字），台词 %d 字 %d 条（一条 %d 字），主角台词 %d 条 %d 字（占台词 %d%%）' % (
    T[0], T[1], T[2], T[1] // T[2], T[3], T[4], T[3] // T[4], T[5], T[6], 100 * T[6] // T[3]))
print('旁白占正文 %d%%，正文占全文 %d%%' % (100 * T[1] // (T[1] + T[3]), 100 * (T[1] + T[3]) // T[0]))

# 句子
sents = []
for n, p in ALLN:
    for s in re.split(r'(?<=[。！？])', p):
        s = s.strip()
        if s:
            sents.append(s)
L = sorted(len(s) for s in sents)
print('\n旁白句子 %d 句，中位 %d 字，平均 %d 字，九成位 %d 字，过 60 字的 %d%%，过 80 字的 %d%%，20 字以内的 %d%%' % (
    len(L), L[len(L) // 2], sum(L) // len(L), L[int(len(L) * .9)], 100 * sum(1 for x in L if x > 60) // len(L), 100 * sum(1 for x in L if x > 80) // len(L), 100 * sum(1 for x in L if x <= 20) // len(L)))
de = [s.count('的') for s in sents]
print('一句里“的”平均 %.1f 个，四个以上的句子 %d%%' % (sum(de) / len(de), 100 * sum(1 for x in de if x >= 4) // len(de)))
dl = sorted(len(x[3]) for x in ALLD)
print('台词 %d 条，中位 %d 字，平均 %d 字，九成位 %d 字，过 60 字的 %d%%，20 字以内的 %d%%' % (
    len(dl), dl[len(dl) // 2], sum(dl) // len(dl), dl[int(len(dl) * .9)], 100 * sum(1 for x in dl if x > 60) // len(dl), 100 * sum(1 for x in dl if x <= 20) // len(dl)))

narr_all = '\n'.join(p for _, p in ALLN)
dlg_all = '\n'.join(x[3] for x in ALLD)
K = len(narr_all) / 1000.0
WORDS = ['目光', '眼眸', '眼神', '眼底', '嘴角', '眉', '指尖', '指腹', '不由得', '忍不住', '深吸', '硬生生', '猛地', '骤然', '稳稳', '顿时', '瞬间', '当即', '毫无征兆', '毫不',
         '一丝', '一抹', '一缕', '几分', '仿佛', '宛如', '如同', '好似', '像是', '像', '一般', '似的', '微微', '缓缓', '轻轻', '淡淡', '静静', '默默', '悄悄', '狠狠', '死死',
         '清脆', '利落', '干净', '温润', '冷冽', '刺目', '沉稳', '从容', '锐', '精准', '稳健', '扎实', '了然', '兴味', '审视', '打量', '底气', '分寸', '踏实', '笃定',
         '没有', '并没有', '并未', '而是', '反而', '反倒', '却', '只是', '只有', '这才', '这才是', '正是', '就像', '让他', '让她', '令', '显然', '显得', '透着', '带着', '裹着', '泛着', '散发',
         '空气', '气息', '味道', '气味', '香', '滚烫', '喧嚣', '热闹', '轰', '嗡', '咔', '账', '算', '便士', '索恩', '规矩', '本事', '底子', '差事']
print('\n旁白里的词（每千字几回）：')
c = [(w, narr_all.count(w)) for w in WORDS]
c.sort(key=lambda x: -x[1])
print('  '.join('%s %d(%.1f)' % (w, n, n / K) for w, n in c if n))
print('\n台词里（每千字）：')
K2 = len(dlg_all) / 1000.0
W2 = ['规矩', '本事', '底子', '差事', '便士', '索恩', '月银', '账', '算', '按', '照', '稳', '扎实', '体面', '顺手', '顺路', '正好', '刚好', '先', '再', '然后', '免得', '省得', '可不', '千万', '好险', '嘛', '呢', '吧', '啊', '呀', '啦', '哎', '哼', '诶', '喂', '……', '！', '？']
c = [(w, dlg_all.count(w)) for w in W2]
c.sort(key=lambda x: -x[1])
print('  '.join('%s %d(%.1f)' % (w, n, n / K2) for w, n in c if n))

# 旁白每段怎么起头、怎么收
print('\n旁白段起头的头三个字：')
st = Counter(re.sub(r'[“”「」]', '', p)[:3] for _, p in ALLN)
print('  '.join('%s×%d' % kv for kv in st.most_common(30)))
print('旁白段以主角名起头的 %d%%' % (100 * sum(1 for _, p in ALLN if p.startswith(HERO)) // len(ALLN)))
# 每轮正文最后一个旁白段
json.dump({'narr': ALLN, 'dlg': ALLD}, open(os.path.join(D, 'split.json'), 'w', encoding='utf-8'), ensure_ascii=False)
