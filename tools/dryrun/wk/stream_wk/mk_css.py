# 重拼试验样式：现行卡钉着的那两份（电脑、手机）后头接上 stream_gate.CSS；demo_* 再接上前传、迷宫纪的立绘表。
# 用法：python -I -X utf8 mk_css.py
import io, os, sys
ROOT = os.environ.get('ALDRAN_ROOT', 'E:/aldran_art')
sys.path.insert(0, ROOT + '/底稿/状态栏/大框')
sys.dont_write_bytecode = True
import stream_gate as SG
S = os.path.dirname(os.path.abspath(__file__))
O = ROOT + '/底稿/状态栏/外链样式/out'
R = '.custom-styles .rili-markdown-renderer:has(.sz-hud)'
rd = lambda p: io.open(p, encoding='utf-8').read()


def wr(p, s):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


add = SG.CSS.replace('@R@', R)
pc = rd(O + '/aldran_565746cae0b0.css') + '\n' + add
m = rd(O + '/aldran_m_8af7a92c5b8b.css') + '\n' + add
wr(S + '/trial_pc.css', pc)
wr(S + '/trial_m.css', m)
wr(S + '/demo_pc.css', pc + rd(O + '/aldran_por_pre_e3229d512b6d.css') + rd(O + '/aldran_por_maze_fb4eecd899fc.css'))
wr(S + '/demo_m.css', m + rd(O + '/aldran_m_por_pre_c82fcdda1341.css') + rd(O + '/aldran_m_por_maze_8657027150a5.css'))
print('ok', len(add))
