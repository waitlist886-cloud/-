#!/usr/bin/env python3
# 12-05 叶子画面改走 Claude API 的批处理（Gemini 命令行额度用完了；用户：“其实应该留给你写，不过……交给 claude api”）。
# 跟 leafart_run.sh 同一份派活说明，同样一处出生地写一个 叶子画面/<出生地>.json，写过的跳过。
#   python -I -X utf8 leafart_api.py build [一份几处=4]     只看要交几份、多长
#   python -I -X utf8 leafart_api.py submit [一份几处=4]    交批处理（五折），批号记在 叶子画面/api_batch.json
#   python -I -X utf8 leafart_api.py wait                   等它跑完、取回、写 JSON、印用量和钱；完了跑 leafart.py check
# 密钥照 tools/api/claude_api.py：环境变量或注册表 HKCU\Environment 的 ANTHROPIC_API_KEY，不打印不写盘。
import io
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'api'))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import leafart as LA  # noqa: E402

OUT = LA.OUT
BATCH = os.path.join(OUT, '日志', 'api_batch.json')   # 别放在 叶子画面/ 那一层：gen_leaf_art.py 把那一层的 json 都当出生地读
MODEL = os.environ.get('LEAF_MODEL', 'claude-opus-5-5')
PRICE = {'claude-fable-5-2': (8.0, 40.0), 'claude-opus-5-5': (4.0, 20.0), 'claude-sonnet-5-5': (2.0, 10.0), 'claude-haiku-5-5': (1.0, 5.0)}


def brief():
    s = io.open(os.path.join(OUT, '派活说明.md'), encoding='utf-8').read()
    s = s.replace('（Gemini 用）', '')
    s = s.replace('`活/<份>.md` 里一处出生地一节', '下面的材料里一处出生地一节')
    s = re.sub(r'## 交什么[\s\S]*$', '## 交什么\n\n只回一个 JSON 对象，不加说明、不加代码块：`{"<出生地编号>": {"<叶子编号>": "英文画面", …}, …}`。材料里的每一处、每一片叶子都要有，不加别的键。\n', s)
    return s


def todo():
    R = LA.rows()
    out = []
    for k in sorted(R):
        f = os.path.join(OUT, k + '.json')
        have = json.load(io.open(f, encoding='utf-8')) if os.path.exists(f) else {}
        miss = [r for r in R[k] if r['id'] not in have]
        if miss:
            out.append((k, miss))
    return out


def block(k, rs, P):
    L = ['## 出生地 %s\n这一处的样子（英文，出生地那张小画用的）：%s\n' % (k, P.get(k, '（自己写的那一处，照牌面写一座寻常的城镇）'))]
    for r in rs:
        L.append('- %s｜年纪 %s｜%s｜%s' % (r['id'], LA.AGE[min(r['slot'], 5)], r['t'], r['d']))
    return '\n'.join(L)


def build(n):
    P = LA.place_scene()
    T = todo()
    sysm = brief()
    reqs, groups = [], []
    for i in range(0, len(T), n):
        part = T[i:i + n]
        body = '\n\n'.join(block(k, rs, P) for k, rs in part)
        nleaf = sum(len(rs) for _, rs in part)
        params = {'model': MODEL, 'max_tokens': 32000, 'system': sysm,
                  'messages': [{'role': 'user', 'content': '这一份 %d 处出生地、%d 片叶子：\n\n%s' % (len(part), nleaf, body)}]}
        if not MODEL.startswith('claude-fable') and not MODEL.startswith('claude-haiku'):
            params['thinking'] = {'type': 'adaptive'}
            params['output_config'] = {'effort': 'medium'}
        reqs.append({'custom_id': 'leaf_%d' % len(reqs), 'params': params})
        groups.append([k for k, _ in part])
    return reqs, groups, T


def main():
    sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
    a = sys.argv[1:]
    cmd = a[0] if a else 'build'
    n = int(a[1]) if len(a) > 1 else 4
    if cmd in ('build', 'submit'):
        reqs, groups, T = build(n)
        print('要写 %d 处、%d 片，分 %d 份，模型 %s' % (len(T), sum(len(rs) for _, rs in T), len(reqs), MODEL))
        for r, g in zip(reqs, groups):
            print('  %s：%s｜约 %d 字' % (r['custom_id'], '、'.join(g), len(r['params']['messages'][0]['content'])))
        if cmd == 'submit' and reqs:
            import review_batch as rb
            d = json.loads(rb.call(rb.API, {'requests': reqs}))
            json.dump({'id': d['id'], 'groups': groups, 'model': MODEL}, io.open(BATCH, 'w', encoding='utf-8'), ensure_ascii=False)
            print('交上去了：', d['id'], d.get('processing_status'))
    elif cmd == 'salvage':
        # 12-05 头一批一份四处、max_tokens 32000 撞了上限，回到半截 JSON 没收尾：从 日志/api_leaf_*.txt 里把写完整的那些片抢回来
        b = json.load(io.open(BATCH, encoding='utf-8'))
        tot = 0
        for f in sorted(os.listdir(os.path.join(OUT, '日志'))):
            m = re.match(r'api_leaf_(\d+)\.txt$', f)
            if not m:
                continue
            g = b['groups'][int(m.group(1))]
            s = io.open(os.path.join(OUT, '日志', f), encoding='utf-8').read()
            pos = [(x.start(), x.group(1)) for x in re.finditer(r'"([a-z_]+)"\s*:\s*\{', s)]
            got = {}
            for j, (p, k) in enumerate(pos):
                seg = s[p:pos[j + 1][0] if j + 1 < len(pos) else len(s)]
                d = {}
                for x in re.finditer(r'"(c_t_[^"]+)"\s*:\s*"((?:[^"\\]|\\.)*)"', seg):
                    try:
                        d[x.group(1)] = json.loads('"%s"' % x.group(2))
                    except Exception:
                        pass
                if k in g:
                    got[k] = d
            for k, d in got.items():
                fp = os.path.join(OUT, k + '.json')
                have = json.load(io.open(fp, encoding='utf-8')) if os.path.exists(fp) else {}
                have.update(d)
                tot += len(d)
                io.open(fp, 'w', encoding='utf-8').write(json.dumps(have, ensure_ascii=False, indent=1))
            print(f, {k: len(v) for k, v in got.items()})
        print('抢回', tot, '片')
    elif cmd == 'try':
        # 先试几处量消耗：不走批处理、照正式的参数一处一份直接发，写回 JSON，印用量和照批处理五折折算的钱
        import urllib.request
        from claude_api import key
        k_n = n if len(a) > 1 else 2
        reqs, groups, T = build(1)
        tin = tout = tth = 0
        for r, g in list(zip(reqs, groups))[:k_n]:
            t0 = time.time()
            req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps(r['params']).encode('utf-8'), method='POST',
                                         headers={'x-api-key': key(), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
            msg = json.loads(urllib.request.urlopen(req, timeout=900).read().decode('utf-8'))
            u = msg.get('usage', {})
            th = (u.get('output_tokens_details') or {}).get('thinking_tokens', 0)
            tin += u.get('input_tokens', 0); tout += u.get('output_tokens', 0); tth += th
            text = re.sub(r'^```(?:json)?\s*|\s*```$', '', ''.join(c.get('text', '') for c in msg['content'] if c.get('type') == 'text').strip())
            J = json.loads(text)
            for kk in g:
                got = J.get(kk) or {}
                f = os.path.join(OUT, kk + '.json')
                have = json.load(io.open(f, encoding='utf-8')) if os.path.exists(f) else {}
                have.update({x: v for x, v in got.items() if isinstance(v, str) and v.strip()})
                io.open(f, 'w', encoding='utf-8').write(json.dumps(have, ensure_ascii=False, indent=1))
            nleaf = sum(len(rs) for kk2, rs in T if kk2 in g)
            print('%s：%d 片，写了 %d｜进 %d 出 %d（其中思考 %d）｜%.0f 秒｜停在 %s' % ('、'.join(g), nleaf, sum(len(J.get(x) or {}) for x in g),
                  u.get('input_tokens', 0), u.get('output_tokens', 0), th, time.time() - t0, msg.get('stop_reason')))
        pr = PRICE.get(MODEL, (4.0, 20.0))
        done = sum(len(rs) for kk2, rs in T if any(kk2 in g for g in groups[:k_n]))
        full = (tin * pr[0] + tout * pr[1]) / 1e6
        print('这几处直接发的实价 $%.3f（照批处理五折 $%.3f），%d 片' % (full, full / 2, done))
        allleaf = sum(len(rs) for _, rs in T)
        print('照这个比例全部 %d 片：直接发约 $%.2f，批处理约 $%.2f' % (allleaf, full / done * allleaf, full / done * allleaf / 2))
    elif cmd == 'wait':
        import review_batch as rb
        b = json.load(io.open(BATCH, encoding='utf-8'))
        for _ in range(600):
            d = json.loads(rb.call(rb.API + '/' + b['id']))
            print(time.strftime('%H:%M'), d.get('processing_status'), d.get('request_counts'))
            if d.get('processing_status') == 'ended':
                break
            time.sleep(60)
        tin = tout = 0
        for line in rb.call(d['results_url']).splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            g = b['groups'][int(r['custom_id'].split('_')[1])]
            res = r['result']
            if res['type'] != 'succeeded':
                print('！%s 没成：%s' % ('、'.join(g), json.dumps(res, ensure_ascii=False)[:300]))
                continue
            msg = res['message']
            u = msg.get('usage', {})
            tin += u.get('input_tokens', 0)
            tout += u.get('output_tokens', 0)
            text = ''.join(c.get('text', '') for c in msg['content'] if c.get('type') == 'text').strip()
            text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text)
            try:
                J = json.loads(text)
            except Exception as e:
                io.open(os.path.join(OUT, '日志', 'api_%s.txt' % r['custom_id']), 'w', encoding='utf-8').write(text)
                print('！%s 回的不是 JSON（%s），原文存在 日志/api_%s.txt' % ('、'.join(g), str(e)[:80], r['custom_id']))
                continue
            for k in g:
                got = J.get(k) or {}
                f = os.path.join(OUT, k + '.json')
                have = json.load(io.open(f, encoding='utf-8')) if os.path.exists(f) else {}
                have.update({kk: v for kk, v in got.items() if isinstance(v, str) and v.strip()})
                io.open(f, 'w', encoding='utf-8').write(json.dumps(have, ensure_ascii=False, indent=1))
                print('%s：写了 %d 片（停在 %s）' % (k, len(got), msg.get('stop_reason')))
        pr = PRICE.get(b.get('model'), (4.0, 20.0))
        print('合计进 %d、出 %d token（%s），批处理五折约 $%.2f' % (tin, tout, b.get('model'), (tin * pr[0] + tout * pr[1]) / 1e6 / 2))


if __name__ == '__main__':
    main()
