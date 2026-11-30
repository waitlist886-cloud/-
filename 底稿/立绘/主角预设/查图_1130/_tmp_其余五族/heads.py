import sys
from PIL import Image
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
O='E:/aldran_art/底稿/立绘/主角预设/查图_1130/_tmp_其余五族/'
out=sys.argv[1]; items=sys.argv[2:]  # key:cell
ims=[]
for it in items:
    k,c=it.split(':')
    im=Image.open(R+k+'/cell_b_'+c+'.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im)
    ims.append(bg.convert('RGB').crop((120,0,520,330)))
s=Image.new('RGB',(400*len(ims),330))
for i,im in enumerate(ims): s.paste(im,(i*400,0))
s.save(O+out,quality=90)
