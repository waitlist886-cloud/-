import sys, os
from PIL import Image
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
def grey(p):
    im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im); return bg.convert('RGB')
for k in sys.argv[1:]:
    d=R+k+'/'
    sh=grey(d+'sheet.png'); W=1800
    sh=sh.resize((W,round(sh.height*W/sh.width)))
    H=1000
    ar=grey(d+'art.png'); ar=ar.resize((round(ar.width*H/ar.height),H))
    fa=grey(d+'faces.png'); fa=fa.resize((H,H))
    out=Image.new('RGB',(W,sh.height+H+10),(0,0,0))
    out.paste(sh,(0,0)); out.paste(ar,(0,sh.height+10)); out.paste(fa,(ar.width+20,sh.height+10))
    out.save(k+'.jpg',quality=85)
