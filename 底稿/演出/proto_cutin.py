#!/usr/bin/env python3
# 12-07 模组「演出」方向稿的小样：只试“立绘切入”这一样做不做得成（横幅里有出手人的名字，立绘表认 .jg-w 加 data-portrait）。
# 出一份只有两条显示正则的小模组（样式直接塞在回复里，只给本地复刻台看，不是正式的做法），再把战斗样本里艾莉娅那一招改成 Legend。
#   python -I -X utf8 底稿/演出/proto_cutin.py <输出目录>
#   python -I -X utf8 底稿/结算/merge_local.py out/发布卡_四纪大框/奥尔德兰_四纪大框.json <输出目录>/演出_小样.json <输出目录>/卡.json
#   node tools/dryrun/render.mjs <输出目录>/样本.txt <输出目录>/r card=<输出目录>/卡.json tabs=panel
#   node tools/dryrun/el_shot.mjs <输出目录>/r/页面.html <输出目录>/shot sel=.sz-waza sizes=1920x1080,390x844m mid=1
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))

CSS = '''
.custom-styles .sz-waza.sz-waza.sz-waza:has(.yc-cut){overflow:hidden;padding-right:calc(min(40%,380px) + 6px)!important}
.yc-cut{position:absolute;inset:0;z-index:0;pointer-events:none;overflow:hidden;border-radius:inherit}
.yc-cut .yc-w{position:absolute;right:0;top:0;bottom:0;width:min(40%,380px);clip-path:polygon(22% 0,100% 0,100% 100%,0 100%);overflow:hidden;animation:ycWin .5s cubic-bezier(.2,.9,.2,1) backwards}
.yc-cut .yc-p{position:absolute;right:2%;top:-12%;height:270%;aspect-ratio:2/3;background:var(--por,none) calc(var(--p0,5%) + 2*var(--pk,30%)) 0/var(--pw,600%) 150% no-repeat;filter:saturate(1.08) contrast(1.04);animation:ycIn .7s cubic-bezier(.16,.9,.2,1) backwards;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 26%);mask-image:linear-gradient(90deg,transparent 0,#000 26%)}
.yc-cut .yc-l{position:absolute;right:0;top:0;bottom:0;width:min(40%,380px);background:repeating-linear-gradient(100deg,transparent 0 22px,rgba(255,244,214,.16) 22px 24px,transparent 24px 61px);mix-blend-mode:screen;clip-path:polygon(22% 0,100% 0,100% 100%,0 100%);animation:ycLine .9s ease-out forwards}
.yc-cut .yc-e{position:absolute;right:min(40%,380px);top:-10%;bottom:-10%;width:3px;transform:translateX(52px) skewX(-13deg);background:linear-gradient(180deg,transparent,rgba(255,236,190,.95) 30%,rgba(255,236,190,.95) 70%,transparent);box-shadow:0 0 14px rgba(255,214,140,.8);animation:ycWin .5s cubic-bezier(.2,.9,.2,1) backwards}
.sz-waza:has(.yc-cut) :is(.wz-who,.wz-n,.wz-k,.wz-d){position:relative;z-index:1}

@keyframes ycWin{0%{transform:translateX(60%);opacity:0}100%{transform:none;opacity:1}}
@keyframes ycIn{0%{transform:translateX(34%) scale(1.12);opacity:0}100%{transform:none;opacity:1}}
@keyframes ycLine{0%{background-position:160px 0;opacity:1}100%{background-position:0 0;opacity:0}}
@media (max-width:640px){.yc-cut .yc-w,.yc-cut .yc-l{width:36%}.yc-cut .yc-e{right:36%}.custom-styles .sz-waza.sz-waza.sz-waza:has(.yc-cut){padding-right:calc(36% + 2px)!important}.yc-cut .yc-p{right:-14%}}
@media (prefers-reduced-motion:reduce){.yc-cut *{animation:none!important}}
'''

RULES = [
    {'name': '演出·切入',
     'regex': r'/(<div class="sz-waza" data-c="(?:Active|Special|Art|主动|命星|技艺)" data-r="(?:Legend|Unique|传说|传奇|唯一|独有)"[^>]{0,160}>)([\s\S]{0,700}?<span class="wz-who">)([^<· ]{1,14})(·[^< ]{1,24}|)(<\/span>)/g',
     'replace': '$1<i class="yc-cut"><i class="yc-w jg-w" data-portrait="$3" data-w="$3$4"><i class="yc-p"></i></i><i class="yc-l"></i><i class="yc-e"></i></i>$2$3$4$5'},
    {'name': '演出·样式', 'regex': r'/^(?=[\s\S]*?class="yc-cut")/', 'replace': '<style>' + CSS.replace('\n', '') + '</style>'},
]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    base = json.load(io.open(os.path.join(ROOT, 'out', '发布卡_四纪大框', 'DLC', '奥尔德兰模组_结算_12-07.json'), encoding='utf-8'))
    proto = dict(base['assistantRegexReplace'][0])
    rules = []
    for r in RULES:
        x = dict(proto)
        for k in list(x):
            if k in ('name', 'scriptName', 'title'):
                x[k] = r['name']
            elif k in ('regex', 'findRegex', 'pattern'):
                x[k] = r['regex']
            elif k in ('replace', 'replaceString', 'replacement'):
                x[k] = r['replace']
        rules.append(x)
    json.dump({'assistantRegexReplace': rules}, io.open(os.path.join(out, '演出_小样.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    s = io.open(os.path.join(ROOT, '底稿', '状态栏', '大框', '样本_队友浮栏_战斗.txt'), encoding='utf-8').read()
    a = '§技｜艾莉娅·罗森塔尔｜炎断｜Active·Epic｜'
    assert s.count(a) == 1
    s = s.replace(a, '§技｜艾莉娅·罗森塔尔｜炎断｜Active·Legend｜')
    io.open(os.path.join(out, '样本.txt'), 'w', encoding='utf-8', newline='\n').write(s)
    print('写了', out, '规则的字段', sorted(proto))


if __name__ == '__main__':
    main()
