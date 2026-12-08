"""文风试改（叙事者）：拿用户那一局后段造两局，给干跑台子跑改前改后。
  python -I -X utf8 底稿/主提示词/文风_12-08/mk_runs.py <拆好的游玩记录目录>
记录目录里是一条消息一个文本（NN_user.txt、NN_assistant.txt，00 是建档凭证、01 是入局那一轮），原件不进库。
写到 tools/dryrun/runs/文风_12-08/ 下（runs 不进库）：
  A_立队  轮1 凭证和入局，轮2..4 是第 47、49、51 条，轮5 玩家是第 52 条（回城交单、立队那一轮）
  B_水渠  轮1 凭证和入局，轮2..4 是第 43、45、47 条，轮5 玩家是第 48 条（第二层水渠那一仗）
"""
import io
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = os.path.join(ROOT, 'tools', 'dryrun', 'runs', '文风_12-08')
RUNS = {'A_立队': (47, 49, 51), 'B_水渠': (43, 45, 47)}


def rd(d, n, who):
    return io.open(os.path.join(d, '%02d_%s.txt' % (n, who)), encoding='utf-8').read().replace('\r', '').strip() + '\n'


def wr(text, *p):
    f = os.path.join(*p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(text)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    for name, rounds in RUNS.items():
        d = os.path.join(OUT, name)
        wr(rd(src, 0, 'user'), d, '轮1_玩家.txt')
        wr(rd(src, 1, 'assistant'), d, '轮1_回复.txt')
        for k, n in enumerate(rounds, start=2):
            wr(rd(src, n - 1, 'user'), d, '轮%d_玩家.txt' % k)
            wr(rd(src, n, 'assistant'), d, '轮%d_回复.txt' % k)
        last = rounds[-1] + 1
        wr(rd(src, last, 'user'), d, '轮%d_玩家.txt' % (len(rounds) + 2))
        wr(rd(src, last + 1, 'assistant'), d, '原来的回复.txt')
        print(name, '轮%d 玩家是第 %d 条' % (len(rounds) + 2, last))


if __name__ == '__main__':
    main()
