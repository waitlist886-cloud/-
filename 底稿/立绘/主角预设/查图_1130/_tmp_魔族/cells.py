import sys
from PIL import Image, ImageDraw, ImageFont
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
# usage: cells.py out.jpg key:code[:box] ...   box = full|head|low
outs=[]
for a in sys.argv[2:]:
    k,c,*b=a.split(':'); b=b[0] if b else 'full'
    p=R+k+'/'+('cell_b_'+c if c not in('sheet','art','faces') else c)+'.png'
    im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(150,150,155,255)); bg.alpha_composite(im); im=bg.convert('RGB')
    W,H=im.size
    if b=='head': im=im.crop((W//6,0,W*5//6,H*3//10))
    elif b=='low': im=im.crop((0,H*2//5,W,H))
    elif b=='top': im=im.crop((0,0,W,H//2))
    im=im.resize((int(im.width*420/im.height),420))
    d=ImageDraw.Draw(im); d.text((4,4),k[6:]+' '+c,fill=(255,230,60),font=F); outs.append(im)
tw=sum(i.width for i in outs); can=Image.new('RGB',(tw,420))
x=0
for i in outs: can.paste(i,(x,0)); x+=i.width
can.save(sys.argv[1],quality=88)
