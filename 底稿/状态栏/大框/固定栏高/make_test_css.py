# 试样式用：图床上现行那一份（已经加过 .custom-styles 作用域）后头接上 pane_cap 的规则，@R@ 照成品里的样子换开。
# 另出一份“小卡全亮”的（悬停、聚焦才出来的小卡强行显示），看它们会不会被滚动框裁掉。
# 用法：python -I -X utf8 make_test_css.py <现行样式.css> <输出.css> [tips=1]
import re, sys
sys.path.insert(0, '底稿/状态栏/大框')
import pane_cap

src, dst = sys.argv[1], sys.argv[2]
tips = 'tips=1' in sys.argv[3:]
R = '.custom-styles .rili-markdown-renderer:has(.sz-hud)'
add = pane_cap.CSS_ADD.replace('@R@', R)
if tips:
    add += '\n' + '\n'.join([
        R + ' .sz-t>.sz-tip{opacity:1!important;visibility:visible!important;transform:none!important}',
        R + ' .sz-buff>.sz-btip{display:block!important}',
        R + ' .sz-cells>i>small{display:block!important}',
    ])
base = open(src, encoding='utf-8').read()
open(dst, 'w', encoding='utf-8', newline='\n').write(base + '\n' + add + '\n')
print('ok', dst, len(add), '字接在后头')
