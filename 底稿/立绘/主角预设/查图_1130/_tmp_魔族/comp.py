import sys, os
from PIL import Image, ImageDraw, ImageFont
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
OUT='E:/aldran_art/底稿/立绘/主角预设/查图_1130/_tmp_魔族/'
CODES='beimin cuifeng dinghuo duanzui feixue guiren hongliu jiegou jiguang jingxian jueying kurong mosuo qianchui rongxin siwu tianping tielv wuxing xinglie yuanlei zhenjian zhenli'.split()
GREY=(150,150,155)
try: F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
except: F=None
def flat(im):
    im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,GREY+(255,)); bg.alpha_composite(im); return bg.convert('RGB')
def sh(im,h): return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
def head(p):
    im=Image.open(p).convert('RGBA'); a=im.split()[3]
    bb=a.getbbox()
    if not bb: return flat(im).resize((220,220))
    x0,y0,x1,y1=bb; H=y1-y0; s=int(H*0.24)
    band=a.crop((0,y0,im.width,y0+s)).getbbox()
    cx=(band[0]+band[2])//2 if band else (x0+x1)//2
    c=flat(im).crop((cx-s//2-10,y0-8,cx+s//2+10,y0+s+12))
    return c.resize((220,int(220*c.height/c.width)))
for k in sys.argv[1:]:
    d=R+k+'/'
    row=[sh(flat(Image.open(d+'sheet.png')),560), sh(flat(Image.open(d+'art.png')),560), sh(flat(Image.open(d+'faces.png')),560)]
    W=sum(i.width for i in row)+20
    heads=[(c,head(d+'cell_b_'+c+'.png')) for c in CODES]
    hh=max(h.height for _,h in heads)
    per=12; rows=2
    hw=per*226
    canvas=Image.new('RGB',(max(W,hw),560+10+rows*(hh+6)),(40,40,45))
    x=0
    for i in row: canvas.paste(i,(x,0)); x+=i.width+10
    dr=ImageDraw.Draw(canvas)
    for n,(c,h) in enumerate(heads):
        r,col=divmod(n,per); X=col*226; Y=570+r*(hh+6)
        canvas.paste(h,(X,Y)); dr.text((X+3,Y+2),c,fill=(255,230,80),font=F)
    canvas.save(OUT+k+'_A.jpg',quality=88)
