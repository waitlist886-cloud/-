import sys, glob, os
from PIL import Image, ImageDraw
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
CW,CH,COLS=217,600,8
for k in sys.argv[1:]:
    fs=sorted(glob.glob(R+k+'/cell_b_*.png'))
    rows=(len(fs)+COLS-1)//COLS
    out=Image.new('RGB',(CW*COLS,rows*(CH+18)),(30,30,36)); dr=ImageDraw.Draw(out)
    for i,f in enumerate(fs):
        im=Image.open(f).convert('RGBA'); bb=im.split()[-1].getbbox() or (0,0,im.width,im.height)
        im=im.crop(bb); bg=Image.new('RGBA',im.size,(70,72,84,255)); bg.alpha_composite(im); im=bg.convert('RGB')
        s=min((CW-4)/im.width,CH/im.height); im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
        x=(i%COLS)*CW; y=(i//COLS)*(CH+18)
        out.paste(im,(x+(CW-im.width)//2,y+18+(CH-im.height)))
        dr.text((x+3,y+3),os.path.basename(f)[7:-4],fill=(255,230,120))
    out.save('b_'+k+'.jpg',quality=86)
