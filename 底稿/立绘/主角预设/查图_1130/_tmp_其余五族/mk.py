import sys, os, json, glob
from PIL import Image
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
O='E:/aldran_art/底稿/立绘/主角预设/查图_1130/_tmp_其余五族/'
def g(p):
    im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im); return bg.convert('RGB')
def sc(im,h): return im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
def row(ims,gap=8):
    W=sum(i.width for i in ims)+gap*(len(ims)-1); H=max(i.height for i in ims)
    s=Image.new('RGB',(W,H),(0,0,0)); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+gap
    return s
def col(ims,gap=8):
    W=max(i.width for i in ims); H=sum(i.height for i in ims)+gap*(len(ims)-1)
    s=Image.new('RGB',(W,H),(0,0,0)); y=0
    for i in ims: s.paste(i,(0,y)); y+=i.height+gap
    return s
mode,key=sys.argv[1],sys.argv[2]
if mode=='base':
    d=R+key+'/'
    a=col([g(d+'sheet.png'), row([sc(g(d+'art.png'),1024), g(d+'faces.png').resize((1024,1024))])])
    a.save(O+key+'_base.jpg',quality=88); print(a.size)
elif mode=='alt':
    base=sys.argv[3]
    a=row([sc(g(R+base+'/head.png'),1024), sc(g(R+base+'/cell_casual.png'),1024), g(R+key+'/sheet.png')])
    a.save(O+key+'_alt.jpg',quality=88); print(a.size)
elif mode=='crop':  # crop file x0 y0 x1 y1
    f=sys.argv[3]; box=tuple(int(v) for v in sys.argv[4:8])
    im=g(R+key+'/'+f).crop(box); im.save(O+key+'_crop.jpg',quality=92); print(im.size)
