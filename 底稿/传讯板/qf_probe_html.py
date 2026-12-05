#!/usr/bin/env python3
# 12-05 千风原在平台上没接上：探针一二四都出了（模组的正则在跑、排在本体后头），可千风原那几条一条没认上。
# 这个探针模组把平台上本体展开出来的千风原那一段 HTML 原样印成字（< 换成 ‹），另在回复最上头标出几截认得上的：
#   【T1】有 data-m="千风原"  【T2】卡头那一截对得上  【T3】卡头接 sz-arct 对得上  【T4】开板整行对得上  【T5】有分支的 ol  【T6】扩展页千风原那一组的头对得上
#   python -I -X utf8 底稿/传讯板/qf_probe_html.py   写 out/探针_模组_12-05/千风原_看HTML.json
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qf_mod  # noqa: E402

ROOT = qf_mod.ROOT
rx = qf_mod.rx
ROW = qf_mod.ROW
F = qf_mod.F
N = qf_mod.N


def tests():
    T = [
        ('T1', 'data-m="千风原"'),
        ('T2', ROW + '开板<\\/b>'),
        ('T3', ROW + '开板<\\/b><span class="sz-arct">'),
        ('T4', '%s开板<\\/b><span class="sz-arct">%s · 第 ?([^<·]*?) ?天(?: · 风势 ?([^<·]*?))?(?: · (肃穆))?<\\/span><\\/div>' % (ROW, F)),
        ('T5', '<div class="sz-choices"><ol>'),
        ('T6', '<div class="sz-nw sz-mods" data-k="%s"><b class="sz-nwt"><i class="sz-ic"><\\/i>%s<\\/b>' % (N, N)),
    ]
    # 倒着插：每一条都插在回复最前头，最后插的在最前，读起来是 T1 到 T6
    return [rx('/^(?=[\\s\\S]*?%s)/' % p, '【%s】' % k) for k, p in reversed(T)]


def dump():
    return [
        # 从头一次出现“千风原”的地方往后抄一千个字，原样贴在后头
        rx('/(千风原[\\s\\S]{0,1000})/', '$1@@QFD@@$1@@QFE@@'),
        # 抄出来那一截里的 < 换成 ‹，就不会被当成标签
        rx('/<(?=[^@]*@@QFE@@)/g', '‹'),
        rx('/@@QFD@@/', '<br><b>【千风原 HTML 开始】</b><br>'),
        rx('/@@QFE@@/', '<br><b>【千风原 HTML 结束】</b><br>'),
    ]


def main():
    mod = {'prompt': {'systemPrompt': '', 'headPrompt': '', 'rearPrompt': '', 'lorebook': []},
           'assistantRegexReplace': tests() + dump(), 'injectStyles': '', 'voices': []}
    out = os.path.join(ROOT, 'out', '探针_模组_12-05', '千风原_看HTML.json')
    json.dump(mod, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(out, len(mod['assistantRegexReplace']), '条')


if __name__ == '__main__':
    main()
