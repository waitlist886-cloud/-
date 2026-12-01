# 11-28i 成卡核对：提示词三段是不是源稿，输出模板、首轮入局驱动、核心结算、快捷指令、样式外链
# 用法：python -I -X utf8 verify_card.py <成卡.json>
import glob, json, os, re, sys
sys.path.insert(0, '底稿/状态栏/大框')
import prompt_src as P
import pane_cap

c = json.load(open(sys.argv[1], encoding='utf-8'))
pr = c['prompt']
L = pr['lorebook']
ok = True


def chk(name, cond, extra=''):
    global ok
    ok = ok and bool(cond)
    print(('对  ' if cond else '不对 ') + name + (' ｜ ' + extra if extra else ''))


body = lambda e: (e.get('content') or '') + ''.join(x.get('content', '') for x in (e.get('contents') or []))
chk('主提示词就是八节源稿接起来的', pr['systemPrompt'] == P.system(), f"{len(pr['systemPrompt'])} 字")
chk('后置词是源稿', pr['rearPrompt'] == P.rear(), f"{len(pr['rearPrompt'])} 字")
chk('前置词是源稿', pr['headPrompt'] == P.head(), f"{len(pr['headPrompt'])} 字")
t5 = L[5]['content']
chk('输出模板：推演零有「对白」、推演八有「换样」、正文里有两行 §话，旧占位没了',
    '｜对白：' in t5 and '｜换样：' in t5 and t5.count('§话｜') >= 2 and '建档补了哪些缺项' not in t5)
t0 = L[0]['content']
chk('首轮入局驱动：两句“开场说明”改了', '开场说明' not in t0 and '开场用一句话说明' not in t0 and '面板照补定的写，正文里不另外交代' in t0)
es = [e for e in L if body(e).startswith('## 快捷命令｜核心结算')]
chk('核心结算那一条在卡里（一条）', len(es) == 1)
if es:
    e = es[0]
    chk('  触发、范围、深度、文件夹', e['triggerWords'] == ['【结算核心记忆】', '【核心结算】', '【核心记忆结算】'] and e['triggerRange'] == ['user'] and e['scanDepth'] == 1
        and e['folder'] == '91·功能｜校准与反馈' and e['enabled'] and e['impactRange'] == ['system'], f"优先级 {e['priority']}，{len(body(e))} 字")
    old = [x for x in L if body(x).startswith('## 快捷命令｜核心记忆归纳')]
    chk('  排在核心记忆归纳那一条后头（同一个文件夹里优先级更大）', old and e['priority'] > old[0]['priority'], f"归纳 {old[0]['priority'] if old else None}")
items = c['options']['items']
labels = [it['label'] for it in items]
chk('快捷指令里有 核心归纳、核心结算', '核心归纳' in labels and '核心结算' in labels, '、'.join(labels))
chk('  核心结算填进输入框的字', [it['value'] for it in items if it['label'] == '核心结算'] == ['【结算核心记忆】'])
rules = c['assistantRegexReplace']
link = [r for r in rules if 'stylesheet' in (r.get('replaceString') or '')]
chk('显示正则条数不过五百，末尾有插样式的那一条', len(rules) <= 500 and len(link) >= 1, f'{len(rules)} 条')
if link:
    m = re.search(r'aldran_[0-9a-f]+\.css', link[-1]['replaceString'])
    f = os.path.join('底稿/状态栏/外链样式/out', m.group(0)) if m else ''
    has = os.path.exists(f)
    chk('  样式文件本地有一份', has, m.group(0) if m else '')
    if has:
        css = open(f, encoding='utf-8').read()
        chk('  样式里有固定栏高那一段', '.sz-page.sz-pane>.sz-pane-body{max-height:' in css and pane_cap.CAP in css, f'{len(css)} 字')
    # 12-01 起拆电脑、手机两份（css_cdn.py），两个 link 各带 media
    mm = re.search(r'aldran_m_[0-9a-f]+\.css', link[-1]['replaceString'])
    chk('  手机那一份的 link 和本地文件（12-01 起）', bool(mm) and os.path.exists(os.path.join('底稿/状态栏/外链样式/out', mm.group(0)))
        and link[-1]['replaceString'].count('media="') == 2, mm.group(0) if mm else '没有')
fm =lambda t: set(re.findall(r'`(§[^`\n]*)`', t))
chk('世界书条数、大小', True, f"{len(L)} 条，{os.path.getsize(sys.argv[1]) / 1048576:.1f} MB")
print('\n' + ('都对' if ok else '有不对的'))
