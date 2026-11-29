# 干跑用的临时卡：本体卡换上重写稿的主提示词、前置词、后置词，世界书 #5（输出模板）和 #0（首轮入局驱动）照说明页第八节跟一下。
# 只写到临时目录，不动仓库里的卡。用法：python -I -X utf8 make_tempcard.py <本体卡.json> <重写稿目录> <输出卡.json>
import glob, json, os, sys

src, draft, dst = sys.argv[1:4]
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')
c = json.load(open(src, encoding='utf-8'))
pr = c['prompt']
sp = ''.join(read(p) for p in sorted(glob.glob(os.path.join(draft, '[0-9][0-9]_*.md'))))
pr['systemPrompt'] = sp
pr['rearPrompt'] = read(os.path.join(draft, '后置词.md')).rstrip('\n')
pr['headPrompt'] = read(os.path.join(draft, '前置词.md'))
L = pr['lorebook']


def once(t, a, b, what):
    assert t.count(a) == 1, (what, t.count(a))
    return t.replace(a, b)


t = L[5]['content']
assert t.startswith('# 输出模板·完整版')
t = once(t, '｜调子：冒险（初到这一层）', '｜调子：冒险（初到这一层）｜对白：…和…·三轮来回', '模板推演0')
t = once(t, '｜行动分支：3条，末条自定义\n§推演｜9', '｜行动分支：3条，末条自定义｜换样：头一轮·从钟点和地方起笔、停在一个动作上\n§推演｜9', '模板推演8')
t = once(t, '正文头一段（按当前输出档位；建档补了哪些缺项，开场那一句话写在这里）。\n\n正文下一段。段与段之间空一行。',
         '正文头一段（按当前输出档位；头两三句交代什么时候、在哪、谁在、出了什么事）。\n\n§话｜开口的人的全名或叫法｜表情｜台词\n\n§话｜接话的人的全名或叫法｜表情｜台词\n\n正文下一段。段与段之间空一行，§话 前后也空一行。', '模板正文')
L[5]['content'] = t

t = L[0]['content']
t = once(t, '写着“未选择”的照全卡补全口径补上、开场说明。', '写着“未选择”的照全卡补全口径补上，面板照补定的写。', '#0 未选择')
t = once(t, '照全卡补全口径你自己定一个、开场用一句话说明，不得默认十八岁', '照全卡补全口径你自己定一个，写进面板，不得默认十八岁', '#0 未填写')
L[0]['content'] = t
json.dump(c, open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', dst, '主提示词', len(sp), '后置词', len(pr['rearPrompt']), '前置词', len(pr['headPrompt']))
