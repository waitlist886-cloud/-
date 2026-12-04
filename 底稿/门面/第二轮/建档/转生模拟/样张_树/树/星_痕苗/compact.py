# 只读：all.json 切成紧凑批次 c/NN.txt：id｜S/P｜名｜档｜brief｜desc 前 90 字
import io, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
r = json.load(io.open(os.path.join(HERE, 'all.json'), encoding='utf-8'))
os.makedirs(os.path.join(HERE, 'c'), exist_ok=True)
N = 75
for i in range(0, len(r), N):
    with io.open(os.path.join(HERE, 'c', '%02d.txt' % (i // N)), 'w', encoding='utf-8') as f:
        for x in r[i:i + N]:
            d = re.sub(r'^(Special|Passive)。', '', x['eff'])
            d = d.replace('属性加成', '').strip()
            f.write('%s｜%s｜%s｜%s｜%s｜%s\n' % (x['id'], x['ty'], x['n'], x['t'][0], x['brief'], d[:90]))
print((len(r) + N - 1) // N)
