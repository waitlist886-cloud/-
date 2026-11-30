import sys
from PIL import Image, ImageDraw, ImageFont
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
CODES='beimin cuifeng dinghuo duanzui feixue guiren hongliu jiegou jiguang jingxian jueying kurong mosuo qianchui rongxin siwu tianping tielv wuxing xinglie yuanlei zhenjian zhenli'.split()
F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
k=sys.argv[2]; mode=sys.argv[3] if len(sys.argv)>3 else 'low'
ims=[]
for c in (['sheet'] if False else [])+CODES:
    im=Image.open(R+k+'/cell_b_'+c+'.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(150,150,155,255)); bg.alpha_composite(im); im=bg.convert('RGB')
    W,H=im.size
    im=im.crop((int(W*0.12),int(H*0.35),int(W*0.88),int(H*0.85))) if mode=='low' else im
    im=im.resize((int(im.width*300/im.height),300)); ImageDraw.Draw(im).text((3,3),c,fill=(255,230,60),font=F); ims.append(im)
per=8; w=ims[0].width
can=Image.new("RGB",(per*w,3*300))
for n,i in enumerate(ims): can.paste(i,((n%per)*w,(n//per)*300))
can.save(sys.argv[1],quality=85)
