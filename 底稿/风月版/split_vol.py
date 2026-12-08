# 把打好的一卷 Mod 拆成“本篇”“扩展”两份（退路：平台传不上整卷的时候用，两份都启用才是整卷）。
# 本篇＝载卷的记号加骨干（常驻以外的时段、主线、人物、旅伴、地点、势力……），样式跟着本篇；
# 扩展＝fy_uni.EXT 那几个文件夹（命星详录、支线、羁绊、神谱、志书、生活技能），不带样式。
# 跟 build_fy_uni.py --split 是同一种分法，这一支只拆一卷、不动导入目录里别的文件。
# 用法：python -I -X utf8 底稿/风月版/split_vol.py <Mod_某某卷.json> <出目录>
import sys, os, re, json, collections, hashlib

EXT = {49, 56, 57, 58, 61, 62, 63, 64, 65, 66, 67, 68}
BAN = re.compile('rili|扣扣|日历|风月|fengyue', re.I)


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def folder_no(e):
    m = re.match(r'(\d+)·', e.get('group') or '')
    return int(m.group(1)) if m else -1


def main():
    src, out = sys.argv[1], sys.argv[2]
    raw = open(src, encoding='utf-8').read()
    j = json.loads(raw, object_pairs_hook=collections.OrderedDict)
    wb = j['world_book']
    assert wb and wb[0].get('group') == '40·载卷', '头一条不是载卷的记号，这不是一卷'
    main_ = [e for e in wb if folder_no(e) not in EXT]
    ext_ = [e for e in wb if folder_no(e) in EXT]
    assert main_[0] is wb[0] and len(main_) + len(ext_) == len(wb)
    os.makedirs(out, exist_ok=True)
    base = os.path.basename(src)[:-5]
    for tag, ents, css in (('本篇', main_, j.get('custom_css') or ''), ('扩展', ext_, '')):
        o = collections.OrderedDict(j)
        o['world_book'] = ents
        o['custom_css'] = css
        txt = dumps(o)
        assert not BAN.search(txt), '有屏蔽词'
        b = txt.encode('utf-8')
        p = os.path.join(out, '%s_%s.json' % (base, tag))
        with open(p, 'wb') as f:
            f.write(b)
        print('%s：%d 条，%.2f MB（%d 字节），样式 %d 字，sha256 %s' % (os.path.basename(p), len(ents), len(b) / 1048576, len(b), len(css), hashlib.sha256(b).hexdigest()[:12]))
    print('合起来 %d 条，原卷 %d 条' % (len(main_) + len(ext_), len(wb)))


main()
