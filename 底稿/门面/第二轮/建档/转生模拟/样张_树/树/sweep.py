# 全部树的字扫一遍：卡面禁词、月相、科技词、中式口语和称呼、旧字（照 tools/check_people_v7.py 和 旧字换词表）。
#   python -I -X utf8 树/sweep.py [编号…]      不给编号就扫 成稿/ 下全部
# 只报不改。台词里的感叹号、省略号放开（照口径），叙述里的照报。
import io
import json
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
BAN_W = ['学宫', '客栈', '朝廷', '门客', '时辰', '掌柜', '客官', '百官', '丫头', '宗门', '长老', '功法', '镖局',
         '一丝', '一抹', '嘴角勾起', '玩味', '命运的齿轮', '历史的车轮', '山雨欲来', '不禁', '深不可测', '恐怖如斯', '威压', '修为',
         '封锁令', '军令', '除籍', '审批', '登记', '编制', '条例', '抚恤', '核验', '流程', '资质', '注册', '合规', '晋升']
MOON = ['新月', '满月', '残月', '月牙', '弦月', '月亮', '月光']
TECH = ['量子', '熵', '坐标', '频率', '能量', '系统']
# 中式口语、称呼、旧字（旧字换词表 10-20、写作口径）
OLD = ['爹', '娘亲', '俺', '啥', '甭', '晌午', '汉子', '后生', '闺女', '媳妇', '婆婆', '大叔', '大婶', '老人家',
       '师父', '徒弟', '剑客', '江湖', '武功', '内力', '银子', '铜钱', '铜子', '磕头', '伙计', '街坊', '庄子', '长衫',
       '城主', '诸侯', '管事', '史馆', '内侍', '诏书', '学塾', '驿卒', '官道', '佃户', '师门', '龛', '仪轨', '会盟',
       '米饭', '一盏茶', '茶楼', '刻钟', '一里', '丈', '息之间', '半刻']
OK = {'娘': ['姑娘', '新娘', '娘家'], '丈': ['丈夫', '丈量'], '城主': [], '龛': []}


def texts(n):
    out = [('t', n.get('t', '')), ('d', n.get('d', '')), ('mem', n.get('mem', '')), ('hook', n.get('hook', '')), ('pick', n.get('pick', ''))]
    b = n.get('b') or {}
    out += [('b.t', b.get('t', '')), ('b.d', b.get('d', '')), ('b.pick', b.get('pick', ''))]
    bd = n.get('bond') or {}
    out += [('bond.' + k, bd.get(k, '')) for k in ('how', 'me', 'her', 'gift')]
    return [(k, v) for k, v in out if v]


def outside_quotes(s):
    return re.sub(r'“[^”]*”', '', s)


def main():
    ids = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(os.path.join(HERE, '成稿')) if f.endswith('.json'))
    total = 0
    for pid in ids:
        T = json.load(io.open(os.path.join(HERE, '成稿', pid + '.json'), encoding='utf-8'))
        for n in T['nodes']:
            for k, v in texts(n):
                hits = []
                for w in BAN_W + MOON + TECH + OLD:
                    if w in v:
                        if any(ok in v for ok in OK.get(w, [])) and v.count(w) == sum(v.count(ok) for ok in OK.get(w, [])):
                            continue
                        hits.append(w)
                o = outside_quotes(v)
                for p in ['——', '—', '；', '...']:
                    if p in v:
                        hits.append(p)
                for p in ['！', '…']:
                    if p in o:
                        hits.append('叙述里' + p)
                if hits:
                    total += 1
                    print(f"{pid}\t{n['id']}\t{k}\t{'、'.join(hits)}\t{v}")
    print('合计', total)


if __name__ == '__main__':
    main()
