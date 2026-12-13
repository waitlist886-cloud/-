# -*- coding: utf-8 -*-
"""命之种成稿的机械核对（纷争纪、月银纪两纪用）。
用法：python -I -X utf8 chk.py <成稿目录> [编号…] [-v]
只查结构和卡面，不判文风。问题分“硬”（要改）和“看”（人看一眼）。"""
import io, json, os, re, sys

PATHS = ['渊垒', '摧锋', '断罪', '惊弦', '死舞', '沸血', '洪流', '极光', '千锤', '天平', '鼎镬', '悲悯',
         '枯荣', '魔梭', '无形', '绝影', '诡刃', '熔心', '真理', '阵剑', '行猎', '铁律', '解构']
# 纷争纪各路叫开的年份（纪元表第四节）
STRIFE_Y = {'渊垒': 1104, '熔心': 1193, '千锤': 1193, '真理': 1194, '惊弦': 1300, '断罪': 1400, '天平': 1500,
            '鼎镬': 1600, '诡刃': 1900, '极光': 2100, '悲悯': 3046, '摧锋': 4600, '魔梭': 5000, '洪流': 5400,
            '阵剑': 5600, '死舞': 6500, '枯荣': 7000, '行猎': 9000, '沸血': 9050, '绝影': 9200, '无形': 11000,
            '铁律': 99999, '解构': 99999}
BAN = ['时辰', '掌柜', '客栈', '丫头', '婆婆', '老板娘', '街坊', '铺子', '晌午', '咱们', '一丝', '一抹', '不禁',
       '师父', '徒弟', '银子', '铜钱', '朝廷', '百官', '宗门', '功法', '修为', '威压', '江湖', '内力', '武功',
       '厨娘', '老奶奶', '灯笼', '营帐', '爹', '袄', '公会', '旅印', '面板', '觉醒', '位阶', '冒险者',
       '命路', '系统', '能量', '频率', '坐标']
BAN_RE = [(r'(?<![姑新伴])娘(?![子娘])', '娘'), (r'灶', '灶'), (r'(?<![一两三四五六七八九十百千万几])丈(?!夫|量)', '丈'),
          (r'月亮|月光|新月|满月|残月|月牙|弦月', '月相'), (r'兵册', '兵册')]
PUNCT = ['——', '—', '；', '**', '【', '】', '...']
ST_KEYS = {'STR', 'DEX', 'MANA', 'MIND', 'VGR', 'FTH'}

# 带年份的字：不挂年份的叶子最早落在“窗头那一年减十二加格数乘二”，那一年还没有的东西不许写
GATE = {
 'moon': [(r'车队|车轮|车夫|车辕|马车|面车|粮车|铁车|车铃|水磨|水轮', 1080, '车轮约 1080 年才有'),
          (r'公秤|过秤|上秤', 1520, '秤约 1520 年才定'), (r'银币|铜币|便士|铸的钱', 3130, '3130 年才铸钱'),
          (r'骑士', 3040, '骑士 3040 年起'), (r'王道', 3040, '王道约 3040 年起修'), (r'祭火院', 4100, '祭火院 4100 年起'),
          (r'学院|铭环', 5900, '月银学院约 5900 年'), (r'辉塔|圣荫|荫册|户名', 6600, '6600 年起'),
          (r'浮舟', 6790, '约 6790 年'), (r'帝国', 8081, '8081 年'), (r'木牌|记名所|辨渊师', 8200, '8200 年以后'),
          (r'庄园', 9900, '9900 年起')],
 'strife': [(r'军册', 233, '军册 233 年起'), (r'烽塔', 300, '烽塔 300 年前后'), (r'战法学院|学院', 977, '学院 977 年起'),
            (r'魔晶炮|炮阵', 1020, '1020 年以后'), (r'提夫林', 1051, '1051 年以前不写提夫林'),
            (r'绯宴|白骸|梦魇|深潮|长生系', 1051, '系名 1051 年以前不出'), (r'炎角', 172, '炎角 172 年起'),
            (r'路册|命路', 1104, '1104 年起'), (r'蒸汽|汽笛|锅炉', 1193, '蒸汽机 1193 年'), (r'研究所', 1194, '1194 年起'),
            (r'龙雷炮', 2100, '约 2100 年'), (r'轰狱', 3046, '3046 年以后'), (r'神杀炮', 3046, '3046 年'),
            (r'列车|星纱轨', 3380, '约 3380 年'), (r'浮塔|浮空塔|锚石镇', 5300, '约 5300 年'), (r'夜翼', 5300, '5300 年以后'),
            (r'机兵|铁狼|上弦场', 8800, '约 8800 年'), (r'七神|星冠圣堂', 10994, '10994 年起')],
}


def texts(n):
    out = [('t', n.get('t', '')), ('d', n.get('d', '')), ('pick', n.get('pick', '')), ('mem', n.get('mem', '')),
           ('hook', n.get('hook', '') if isinstance(n.get('hook'), str) else json.dumps(n.get('hook', ''), ensure_ascii=False))]
    it = n.get('item')
    if isinstance(it, dict):
        out += [('item.n', it.get('n', '')), ('item.d', it.get('d', ''))]
    bd = n.get('bond')
    if isinstance(bd, dict):
        for k in ('how', 'me', 'her', 'gift', 'again'):
            if bd.get(k):
                out.append(('bond.' + k, bd[k]))
    b = n.get('b')
    if isinstance(b, dict):
        out += [('b.' + k, v) for k, v in texts(b)]
    return [(k, v) for k, v in out if isinstance(v, str) and v]


def strip_quotes(s):
    return re.sub(r'“[^”]*”', '“”', s)


def avail(n, Y):
    yr = n.get('yr')
    if not yr:
        return True
    y = Y - 12 + 2 * n['slot']
    return yr[0] <= y <= yr[1]


def check(path, verbose=False):
    d = json.load(io.open(path, encoding='utf8'))
    hard, look = [], []
    pid = d.get('place') or os.path.basename(path)[:-5]
    era = d.get('era')
    ys = d.get('years')
    N = d.get('nodes') or []
    if not (isinstance(ys, list) and len(ys) == 2):
        hard.append('顶上没有 years')
        ys = [0, 0]
    if not d.get('d'):
        hard.append('顶上没有 d')
    ids = {}
    for n in N:
        if n.get('id') in ids:
            hard.append('编号重了 %s' % n.get('id'))
        ids[n.get('id')] = n
    if not (30 <= len(N) <= 52):
        look.append('片数 %d' % len(N))
    kids = {}
    for n in N:
        i, s = n.get('id'), n.get('slot')
        if s not in (0, 1, 2, 3, 4, 5):
            hard.append('%s slot 不对' % i)
            continue
        fr = n.get('from') or []
        if len(fr) != len(set(fr)):
            look.append('%s from 里有重的' % i)
        for f in set(fr):
            if f in ids:
                if ids[f].get('slot') != s - 1:
                    hard.append('%s 接在 %s 上，可格数不挨着' % (i, f))
                kids.setdefault(f, []).append(n)
            elif not (f.startswith('p_') or f.startswith('o_')):
                hard.append('%s 的 from 指不到 %s' % (i, f))
            elif s != 0:
                hard.append('%s 在第 %d 格却接在 %s 上' % (i, s, f))
        if not fr:
            hard.append('%s 没有 from' % i)
        if not n.get('need'):
            for f in set(fr):
                pn = ids.get(f)
                if pn and isinstance(pn.get('need'), dict) and pn['need'].get('race') == ['truedragon']:
                    hard.append('%s 是寻常叶子，却接在只给真龙幼体的 %s 上：真龙那一串自己往下长，别接到寻常叶子上' % (i, f))
        for side, m in (('', n), ('b.', n.get('b') or None)):
            if m is None:
                continue
            st = m.get('st')
            if side == 'b.' and st is None:
                continue
            if not isinstance(st, dict) or sum(st.values()) != 4 or set(st) - ST_KEYS:
                hard.append('%s %sst 不是合计 4：%s' % (i, side, st))
        if s == 5 and not (isinstance(n.get('item'), dict) and n['item'].get('n') and n['item'].get('d')):
            hard.append('%s 第 5 格没有 item' % i)
        yr = n.get('yr')
        if yr:
            if not (isinstance(yr, list) and len(yr) == 2 and yr[0] <= yr[1]):
                hard.append('%s yr 写法不对 %s' % (i, yr))
            else:
                lo, hi = ys[0] - 12 + 2 * s, ys[1] - 12 + 2 * s
                if yr[1] < lo or yr[0] > hi:
                    hard.append('%s 的 yr %s 落在这一格够得着的年份 [%d, %d] 外头，永远长不出来' % (i, yr, lo, hi))
        bd = n.get('bond')
        if bd is not None and not (isinstance(bd, dict) and bd.get('k') and bd.get('n') and bd.get('how')):
            hard.append('%s bond 缺栏' % i)
        if bd and not n.get('yr') and not n.get('need'):
            look.append('%s 给了旧识（%s）却没挂年份' % (i, bd.get('n')))
        # 卡面
        for k, v in texts(n):
            for p in PUNCT:
                if p in v:
                    hard.append('%s %s 里有 %s：%s' % (i, k, p, v[:30]))
            nar = strip_quotes(v)
            for p in ('！', '……', '…'):
                if p in nar:
                    hard.append('%s %s 引号外头有 %s' % (i, k, p))
            if re.search(r'（[^）]{0,40}）', v) and not k.startswith('bond'):
                hard.append('%s %s 里有括号注：%s' % (i, k, v[:30]))
            for w in BAN:
                if w in v:
                    hard.append('%s %s 里有 %s' % (i, k, w))
            for rx, nm in BAN_RE:
                if re.search(rx, v):
                    hard.append('%s %s 里有 %s：%s' % (i, k, nm, re.search(rx, v).group(0)))
            for pn in PATHS:
                if pn in v:
                    if era == 'moon':
                        hard.append('%s %s 里有路名 %s' % (i, k, pn))
                    else:
                        y0 = (n.get('yr') or [ys[0] - 12 + 2 * s])[0]
                        if y0 < STRIFE_Y.get(pn, 0):
                            hard.append('%s %s 里有路名 %s（%d 年才叫开，这一片最早 %d 年）' % (i, k, pn, STRIFE_Y[pn], y0))
            if not k.startswith('bond'):
                y0 = (n.get('yr') or [ys[0] - 12 + 2 * s])[0]
                for rx, gy, why in GATE.get(era, []):
                    m = re.search(rx, v)
                    if m and y0 < gy:
                        hard.append('%s %s 里有“%s”（%s），这一片最早落在 %d 年：挂 yr 或者换写法' % (i, k, m.group(0), why, y0))
            if k in ('d', 'b.d') and not (24 <= len(v) <= 110):
                look.append('%s %s 长 %d 字' % (i, k, len(v)))
            if re.search(r'\d+ ?%|公斤|kg|LVL|Epic|Rare|Legend|Unique|Normal', v):
                hard.append('%s %s 里有账本字：%s' % (i, k, v[:30]))
        mk = n.get('mk')
        if mk and (set(mk) - set(PATHS)):
            hard.append('%s mk 里不是路名：%s' % (i, list(mk)))
    # 年份走查
    if ys[1] - ys[0] <= 300:
        Ys = list(range(ys[0], ys[1] + 1))
    else:
        step = max(1, (ys[1] - ys[0]) // 60)
        Ys = set(range(ys[0], ys[1] + 1, step)) | {ys[0], ys[1]}
        for n in N:
            if n.get('yr') and isinstance(n['yr'], list):
                for e in n['yr']:
                    for dlt in (-1, 0, 1):
                        y = e + 12 - 2 * n['slot'] + dlt
                        if ys[0] <= y <= ys[1]:
                            Ys.add(y)
        Ys = sorted(Ys)
    thin = {}
    for Y in Ys:
        roots = [n for n in N if n['slot'] == 0 and avail(n, Y) and not n.get('need')
                 and any(f.startswith('p_') for f in n.get('from', []))]
        if len(roots) < 3:
            thin.setdefault('出生地直接长的根不到三片', []).append(Y)
        for n in N:
            if n.get('slot') in (0, 1, 2, 3, 4) and avail(n, Y):
                ks = [k for k in kids.get(n['id'], []) if avail(k, Y) and (not k.get('need') or k.get('need') == n.get('need'))]
                cnt = len(ks) + (sum(1 for k in ks if k.get('b')) if n.get('need') else 0)  # 只给某一族的一串里，两面牌算两枝
                if cnt < 2:
                    thin.setdefault('%s（第 %d 格）往下不到两枝' % (n['id'], n['slot']), []).append(Y)
    for k, v in thin.items():
        hard.append('%s：开局 %s 年%s' % (k, '、'.join(str(x) for x in v[:6]), '……共 %d 个年份' % len(v) if len(v) > 6 else ''))
    # 叶子可以带 not（写法跟 need 一样，眼下只认 race）：被排除的那一族那一条走法再走一遍，往下还够不够两枝。
    # 不算硬问题（排除以后不够枝是牌面的事，交主会话定），另列在 race_thin 里；没有 not 的树一个字不变。
    race_thin = {}
    for R in sorted({r for n in N for r in ((n.get('not') or {}).get('race') or [])}):
        out = lambda m: R in ((m.get('not') or {}).get('race') or []) or (isinstance(m.get('need'), dict) and m['need'].get('race') and R not in m['need']['race'])
        for Y in Ys:
            roots = [n for n in N if n['slot'] == 0 and avail(n, Y) and not out(n) and (not n.get('need') or R in (n['need'].get('race') or []))
                     and any(f.startswith('p_') for f in n.get('from', []))]
            if len(roots) < 3:
                race_thin.setdefault('%s：出生地直接长的根不到三片' % R, []).append(Y)
            for n in N:
                if n.get('slot') in (0, 1, 2, 3, 4) and avail(n, Y) and not out(n):
                    ks = [k for k in kids.get(n['id'], []) if avail(k, Y) and not out(k) and (not k.get('need') or k.get('need') == n.get('need'))]
                    cnt = len(ks) + (sum(1 for k in ks if k.get('b')) if n.get('need') else 0)
                    if cnt < 2 and any(R in ((k.get('not') or {}).get('race') or []) for k in kids.get(n['id'], [])):
                        race_thin.setdefault('%s：%s（第 %d 格）去掉排除的枝以后往下不到两枝' % (R, n['id'], n['slot']), []).append(Y)
    for k, v in race_thin.items():
        look.append('排除｜%s：开局 %s 年%s' % (k, '、'.join(str(x) for x in v[:6]), '……共 %d 个年份' % len(v) if len(v) > 6 else ''))
    # 第 5 格都走得到
    for n in N:
        if n.get('slot') == 5 and not any(avail(n, Y) for Y in Ys):
            hard.append('%s 哪一年都长不出来' % n['id'])
    # 养大人家的根
    orgs = sorted({f for n in N for f in n.get('from', []) if f.startswith('o_')})
    return pid, len(N), hard, look, orgs, d


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    v = '-v' in sys.argv
    root = args[0]
    only = set(args[1:])
    files = sorted(f for f in os.listdir(root) if f.endswith('.json') and (not only or f[:-5] in only))
    tot = 0
    for f in files:
        try:
            pid, n, hard, look, orgs, d = check(os.path.join(root, f), v)
        except Exception as e:
            print('%s　读不了：%s' % (f, e))
            tot += 1
            continue
        tot += len(hard)
        print('%s　%d 片　硬 %d　看 %d　养大人家的根 %d 种　窗 %s' % (pid, n, len(hard), len(look), len(orgs), d.get('years')))
        for h in hard:
            print('  硬｜' + h)
        for h in look:
            if h.startswith('排除｜'):
                print('  ' + h)
        if v:
            for h in look:
                if not h.startswith('排除｜'):
                    print('  看｜' + h)
    print('合计：%d 棵，硬问题 %d' % (len(files), tot))


if __name__ == '__main__':
    main()
