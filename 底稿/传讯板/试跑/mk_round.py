#!/usr/bin/env python3
# 千风原的规矩怎么试：拼一轮的提示（规矩、世界背景、前几轮写过的千风原那几行、这一轮的正文摘要），交给模型只写这一轮的千风原那几行。
# 这不是整条回复的干跑：主提示词只带“世界自己在转”那几句，状态栏只带一行队伍。它量的是规矩这几段话本身管不管用，
# 整条回复里守不守得住要另拿 tools/dryrun/assemble.mjs 跑。
#   python -I -X utf8 底稿/传讯板/试跑/mk_round.py <臂> <第几轮> [--lore 现行|<放着旧版 qf_lore.py 的目录>] [--hist 臂:到第几轮]
#   臂是 tools/dryrun/runs/千风原试跑/<臂>/ 底下的目录名，这一轮的提示写成 轮N_提示.txt，模型的回复存成 轮N_千风原.txt。
#   --hist 另一臂:k：前 k 轮的历史用另一臂写的（拿旧规矩写出来的历史接新规矩，试“接着旧档玩”）。
import argparse, importlib.util, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
RUNS = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '千风原试跑')
SRC = os.path.join(ROOT, '底稿', '状态栏', '大框', '主提示词')


def rd(p):
    return io.open(p, encoding='utf-8').read().replace('\r\n', '\n')


def lore(where):
    d = os.path.join(ROOT, '底稿', '传讯板') if where == '现行' else where
    spec = importlib.util.spec_from_file_location('qf_lore_x', os.path.join(d, 'qf_lore.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def section(text, head, n):
    """从一份源稿里取某个标题起的 n 段"""
    i = text.index(head)
    return '\n'.join(text[i:].split('\n')[:n])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arm')
    ap.add_argument('round', type=int)
    ap.add_argument('--lore', default='现行')
    ap.add_argument('--hist', default='')
    a = ap.parse_args()
    S = json.load(io.open(os.path.join(HERE, 'scenes.json'), encoding='utf-8'))
    L = lore(a.lore)
    n = a.round
    d = os.path.join(RUNS, a.arm)
    os.makedirs(d, exist_ok=True)
    harm, hupto = (a.hist.split(':') + ['0'])[:2] if a.hist else ('', '0')
    hupto = int(hupto)

    def prev(k):
        arm = harm if (harm and k <= hupto) else a.arm
        return rd(os.path.join(RUNS, arm, '轮%d_千风原.txt' % k)).strip()

    out = ['下面是一张角色扮演卡在这一轮发给模型的内容（节选）。你就是这张卡的主持模型。',
           '请只写出这一轮回复里“千风原”那几行记录（以 §MOD｜千风原｜ 起头，一行一条）。别的记录这里不用写。',
           '直接输出那几行，前后不加任何说明、标题和代码围栏。', '',
           '======== 主提示词（节选） ========',
           section(rd(os.path.join(SRC, '02_世界与知情.md')), '## 反媚主协议', 4), '',
           '======== 世界书：这一轮醒着的条目 ========',
           section(rd(os.path.join(SRC, '常驻_迷宫纪1001年.md')), '## 世界硬锚', 6), '',
           L.CORE.strip(), '']
    if n >= 2:
        nm, _, text = L.ERAS['now']
        out += [L.DETAIL.strip(), '', (text + L.demo('now')).strip(), '']
    out += ['======== 这一局的队伍（状态栏里每一轮都写着） ========', S['队伍'], '']
    if n >= 2:
        out.append('======== 对话历史 ========')
        for k in range(1, n):
            r = S['轮'][k - 1]
            out += ['【玩家·第 %d 轮】%s' % (k, r['玩家']), '【回复·第 %d 轮】（只留底座、正文的摘要和千风原那几行，别的记录略）' % k,
                    r['底座'], '（正文摘要）' + r['正文'], prev(k), '']
    r = S['轮'][n - 1]
    out += ['======== 这一轮 ========', '【玩家·第 %d 轮】%s' % (n, r['玩家']),
            '【回复·第 %d 轮】你已经写好的部分：' % n, r['底座'], '（正文摘要）' + r['正文'], '',
            '现在写这一轮的千风原那几行。']
    p = os.path.join(d, '轮%d_提示.txt' % n)
    io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    print(p.replace('\\', '/'), len('\n'.join(out)), '字')


if __name__ == '__main__':
    main()
