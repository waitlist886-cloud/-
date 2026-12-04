# 12-05 试位阶那一行、底座那一行的显示正则认不认新格
import io, json, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '状态栏', '大框')
R = json.load(io.open(os.path.join(D, 'rules_frame.json'), encoding='utf-8'))
def rx(name, flags=0):
    r = [x for x in R if x['name'] == name][0]['regex']
    return re.compile(r[1:r.rindex('/')], flags)
m = rx('面板·位阶').search('§面板｜位阶｜LVL 12 启源·凝华｜EXP 3000/12000｜蓄势 0/0｜阅历 2400｜历练 1')
print('位阶 带两格', m and m.group(7, 8))
m = rx('面板·位阶').search('§面板｜位阶｜LVL 12 启源·凝华｜EXP 3000/12000｜蓄势 0/0')
print('位阶 旧写法', m and m.group(7, 8))
m = rx('面板·位阶·别的').search('§面板｜位阶｜LVL 12 启源·凝华｜EXP 3000/12000｜蓄势 无｜阅历 2400｜历练 1')
print('位阶 蓄势无', m and m.groups()[4:])
m = rx('底座加环境', re.M).search('§底座｜纪元：迷宫纪1001年·春·萌芽月·上旬三日 · 09:30 上午 · 阿卡迪亚·井环 · 第一兆·魔兽离巢·潮位一 · 防抢话 开 · 难度 魂游 · 节奏 均衡 · 调子 随场 · 路人 热闹 · 成长 慢 · 档位 很长\n§环境｜晴')
print('底座', m and m.group(10))
m = rx('底座加环境', re.M).search('§底座｜纪元：迷宫纪1001年·春·萌芽月·上旬三日 · 09:30 上午 · 阿卡迪亚·井环 · 第一兆·魔兽离巢·潮位一 · 防抢话 开 · 难度 普通 · 节奏 均衡 · 调子 随场 · 档位 很长\n§环境｜晴')
print('底座 旧写法', m and m.group(10))
