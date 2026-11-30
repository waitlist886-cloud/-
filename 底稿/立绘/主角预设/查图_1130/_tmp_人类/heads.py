import sys,glob,os
from PIL import Image, ImageDraw
R='底稿/状态栏/comfy/out/立绘_主角/'
T='底稿/立绘/主角预设/查图_1130/_tmp_人类/'
k=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else (160,0,480,260)
fs=sorted(glob.glob(R+k+'/cell_b_*.png'))
w,h=box[2]-box[0],box[3]-box[1]
cols=8; rows=(len(fs)+cols-1)//cols
c=Image.new('RGB',(cols*w,rows*(h+20)),(30,30,30)); d=ImageDraw.Draw(c)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im)
    x,y=(i%cols)*w,(i//cols)*(h+20)
    c.paste(bg.convert('RGB').crop(box),(x,y+20)); d.text((x+4,y+4),os.path.basename(f)[7:-4],fill=(255,230,120))
c.save(T+k+'_heads.jpg',quality=90)
