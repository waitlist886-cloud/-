#!/usr/bin/env python3
# 前半生树的叶子画分几段上图床（12-05）：五千三百来片、一片十七 KB 上下，合起来八九十兆，不能跟外壳挤一段
# （外壳那一段带上它们以后 3203 个文件、85 MB，预取一遍遍回 403，越取越不对）。
# 叶子画照旧画在 小样_外壳/assets/bx/leaf_<编号>.webp（gen_leaf_art.py 出，不进库），哪一片放哪一段只看编号，
# 跟出生地、画了多少都无关，所以往后再添叶子，已经推上去的那几片不会换段。
#   deploy_front.py：front_leaf_<段> 照它挑文件；外壳那一段不带 leaf_*；推完写 小样_外壳/data/leaf_cdn.json。
#   mk_tree.py：叶子挂上画的时候记 lf（段名），树那一页照 leaf_cdn.json 的提交号拼地址。
import zlib

N = 3
SEGS = ['l%d' % (i + 1) for i in range(N)]


def seg(leaf_id):
    """leaf_id 是 c_t_<出生地>_<片>（不带 leaf_ 前缀、不带 .webp）。"""
    return SEGS[zlib.crc32(leaf_id.encode('utf-8')) % N]


def seg_of_file(rel):
    """rel 是 assets/bx/leaf_<编号>.webp 这样的路径；不是叶子画的回 None。"""
    name = rel.rsplit('/', 1)[-1]
    if not (name.startswith('leaf_') and name.endswith('.webp')):
        return None
    return seg(name[5:-5])
