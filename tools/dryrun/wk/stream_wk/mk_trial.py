# 出试验卡：在现行成卡的显示正则上照位置换（不照名字）：拿掉两条清记号的、把第三条换成并好的、
# 在「预载藏起来」前头插「写完再展开」、五条地图页前头添“§记忆 冒头了才搭”。
# 用法：python -I -X utf8 mk_trial.py <成卡.json> <出卡.json>
import io, json, os, sys
sys.path.insert(0, os.environ.get('ALDRAN_ROOT', 'E:/aldran_art') + '/底稿/状态栏/大框')
sys.dont_write_bytecode = True
import stream_gate as SG
src, dst = sys.argv[1:3]
c = json.load(io.open(src, encoding='utf-8'))
R = c['assistantRegexReplace']
n0 = len(R)


def find(rx, rep=None):
    hit = [i for i, r in enumerate(R) if r['regex'] == rx and (rep is None or r['replaceString'] == rep)]
    assert len(hit) == 1, (rx, len(hit))
    return hit[0]


i = find('/ⓠ/', ''); del R[i]
i = find('/ⓨ/', ''); del R[i]
i = find('/ⓑ/', ''); R[i]['regex'] = '/[ⓠⓨⓑ]/g'
j = find(r'/^§预载｜[^\n]*\n?/gm', '')
for name, rx, rep in reversed(SG.RULES):
    R.insert(j, {'regex': rx, 'replaceString': rep, 'enabled': True, 'messageRole': 'assistant', 'applyMode': 'front-end'})
maps = [r for r in R if 'class="sz-page sz-pane p-map"' in r['replaceString'] and r['regex'].startswith('/^(')]
assert len(maps) == 5, len(maps)
for r in maps:
    r['regex'] = '/^' + SG.DONE_AHEAD + r['regex'][2:]
json.dump(c, io.open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
print('显示正则', n0, '→', len(R), '；写完再展开 在第', j, '条；地图页', len(maps), '条添了条件')
