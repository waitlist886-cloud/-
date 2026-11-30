import sys
from PIL import Image, ImageDraw, ImageFont
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
CODES='beimin cuifeng dinghuo duanzui feixue guiren hongliu jiegou jiguang jingxian jueying kurong mosuo qianchui rongxin siwu tianping tielv wuxing xinglie yuanlei zhenjian zhenli'.split()
F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
H=int(sys.argv[2]); keys=sys.argv[3:]
rows=[]
for k in keys:
    ims=[]
    for c in CODES:
        im=Image.open(R+k+'/cell_b_'+c+'.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(150,150,155,255)); bg.alpha_composite(im); im=bg.convert('RGB').resize((H*2//3,H))
        ImageDraw.Draw(im).text((2,2),c[:5],fill=(255,230,60),font=F); ims.append(im)
    w=H*2//3; row=Image.new('RGB',(12*w,2*H))
    for n,i in enumerate(ims): row.paste(i,((n%12)*w,(n//12)*H))
    ImageDraw.Draw(row).text((w*11+4,H+H-24),k[6:],fill=(255,80,80),font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22))
    rows.append(row)
can=Image.new('RGB',(rows[0].width,sum(r.height for r in rows)))
y=0
for r in rows: can.paste(r,(0,y)); y+=r.height
can.save(sys.argv[1],quality=85)
