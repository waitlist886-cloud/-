# 把几个模组的显示正则接在卡的后头，写成一张临时卡（卡的结构里 assistantRegexReplace 在哪一层都认）
#   python -I -X utf8 tools/dryrun/merge_mods.py <卡.json> <出卡.json> <模组.json…>
#   出卡写在仓库外头（会话临时目录）；次序别错，第二个参数是出卡，路径落在仓库的 out/ 底下就停
import io, json, sys
base, out, mods = sys.argv[1], sys.argv[2], sys.argv[3:]
import os
assert '/out/' not in os.path.abspath(out).replace(chr(92), '/') and '底稿' not in out, '出卡别写进仓库的 out/、底稿/（第二个参数是出卡）'
card = json.load(io.open(base, encoding='utf-8'))


def find(o):
    if isinstance(o, dict):
        if 'assistantRegexReplace' in o: return o
        for v in o.values():
            r = find(v)
            if r: return r


host = find(card)
n0 = len(host['assistantRegexReplace'])
for m in mods: host['assistantRegexReplace'] += json.load(io.open(m, encoding='utf-8'))['assistantRegexReplace']
json.dump(card, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(out.replace(chr(92), '/').split('/')[-1], n0, '→', len(host['assistantRegexReplace']))
