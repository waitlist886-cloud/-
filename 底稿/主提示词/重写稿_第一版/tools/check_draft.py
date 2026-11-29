# 重写稿自查：字数、格式串、被条目点名的节名、打架的旧句、几样标点和禁字
import glob, os, re, sys

OLD = sys.argv[1]   # 现行源稿目录
NEW = sys.argv[2]   # 重写稿目录


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')


def system(d):
    return ''.join(read(p) for p in sorted(glob.glob(os.path.join(d, '[0-9][0-9]_*.md'))))


old_sp, new_sp = system(OLD), system(NEW)
old_rp, new_rp = read(os.path.join(OLD, '后置词.md')).rstrip('\n'), read(os.path.join(NEW, '后置词.md')).rstrip('\n')
print(f'主提示词 {len(old_sp)} → {len(new_sp)} 字（{len(new_sp) - len(old_sp):+d}）；后置词 {len(old_rp)} → {len(new_rp)} 字（{len(new_rp) - len(old_rp):+d}）')
for p in sorted(glob.glob(os.path.join(NEW, '[0-9][0-9]_*.md'))):
    print('  ', os.path.basename(p), len(read(p)), '字')

fm = lambda t: re.findall(r'`(§[^`\n]*)`', t)
f_old, f_new = fm(old_sp), fm(new_sp)
lost = [f for f in dict.fromkeys(f_old) if f not in f_new and not any(g.startswith(f + '｜') for g in f_new)]
print(f'\n格式串：旧 {len(set(f_old))} 条，新 {len(set(f_new))} 条，少了 {len(lost)} 条')
for f in lost:
    print('   少：', f[:90], '…')

need = ['# 输出驱动·骨架', '每轮结算尺度', '# 正文输出档位', '好感十五级', '# 统一运行驱动', '## 玩家主权与防抢话', '# 单轮协议', '**同行**', '## 记忆区', '## 输出入口',
        '【名录与固定名词】', '一次呼吸', '【输出模板·完整版】', '【首轮入局驱动】', '【格式刷新】', '①推演底座', '③正文与行动分支', '④战斗栏', '⑤面板', '⑥成长与伟业', '⑦背包', '⑧角色', '⑨冒险见闻', '⑩记忆', '⑪预载']
miss = [n for n in need if n not in new_sp]
print('\n条目点名、骨架圈号：缺', miss or '无')

clash = ['多半落在叙述上', '路人七嘴八舌的照旧写在段落里', '段短、段多', '西幻长篇的译本', '不靠吐槽', '一场戏里至多一个人说一句具体的好话', '这类开场的话，都写在正文头一段', '短的一两句也成段', '一轮至多一处', '整张表在骨架末尾', '质量闸']
left = [c for c in clash if c in new_sp + new_rp]
print('打架的旧句还在的：', left or '无')

def outside_quotes(t):
    return re.sub(r'“[^”\n]*”', '', t)
for name, t in (('主提示词', new_sp), ('后置词', new_rp)):
    o = outside_quotes(t)
    print(f'\n{name}：破折号 —— {t.count("——")}，单个 — {t.count("—") - 2 * t.count("——")}（多是数值区间），分号 ； {t.count("；")}，引号外感叹号 ！ {o.count("！")}')
moon = [w for w in ('新月', '满月', '残月', '月牙', '弦月', '月亮', '月光') if w in new_sp + new_rp]
print('月相字：', moon or '无')
