import sys
from PIL import Image, ImageDraw
R='底稿/状态栏/comfy/out/立绘_主角/'
T='底稿/立绘/主角预设/查图_1130/_tmp_人类/'
def g(p):
    im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im); return bg.convert('RGB')
for zs in sys.argv[1:]:
    ks=[f'pc_h_{zs}_{s}' for s in ['m1','m2','m3','f1','f2','f3']]
    c=Image.new('RGB',(1280+10,6*490),(0,0,0)); d=ImageDraw.Draw(c)
    for i,k in enumerate(ks):
        src='pc_h_cx_'+k[-2:]
        ims=[g(R+src+'/cell_casual.png')]+[g(R+k+'/cell_'+n+'.png') for n in ['casual','private','formal']]
        for j,im in enumerate(ims):
            c.paste(im.resize((320,480)),(j*320+(10 if j else 0),i*490))
        d.text((330,i*490+2),k,fill=(255,230,120))
    c.save(T+'zs_'+zs+'.jpg',quality=88)
