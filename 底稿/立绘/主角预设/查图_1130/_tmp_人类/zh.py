import sys
from PIL import Image, ImageDraw
R='底稿/状态栏/comfy/out/立绘_主角/'
T='底稿/立绘/主角预设/查图_1130/_tmp_人类/'
def g(p):
    im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im); return bg.convert('RGB')
def head(im):
    # find bbox of top of figure: use cell; crop top 300 around center
    return im.crop((170,0,470,300))
for zs in sys.argv[1:]:
    ks=[f'pc_h_{zs}_{s}' for s in ['m1','m2','m3','f1','f2','f3']]
    c=Image.new('RGB',(4*300,6*300),(0,0,0)); d=ImageDraw.Draw(c)
    for i,k in enumerate(ks):
        ims=[g(R+'pc_h_cx_'+k[-2:]+'/head.png').resize((300,300))]+[head(g(R+k+'/cell_'+n+'.png')) for n in ['casual','private','formal']]
        for j,im in enumerate(ims): c.paste(im,(j*300,i*300))
        d.text((304,i*300+2),k,fill=(255,230,120))
    c.save(T+'zh_'+zs+'.jpg',quality=90)
