# usage: mk.py A|B|H|P key [codes...]
import sys, os
from PIL import Image, ImageDraw, ImageFont
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
O='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角_备选/'
OUT='E:/aldran_art/底稿/立绘/主角预设/查图_1130/_tmp_复查/'
CODES='cuifeng feixue rongxin hongliu zhenli jiguang beimin duanzui wuxing jueying guiren jingxian xinglie mosuo yuanlei siwu zhenjian tianping dinghuo qianchui kurong tielv jiegou'.split()
GREY=(150,150,155)
F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
def flat(im):
    im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,GREY+(255,)); bg.alpha_composite(im); return bg.convert('RGB')
def sh(im,h): return im.resize((max(1,int(im.width*h/im.height)),h),Image.LANCZOS)
def head(p,w=200,frac=0.24):
    im=Image.open(p).convert('RGBA'); a=im.split()[3]; bb=a.getbbox()
    x0,y0,x1,y1=bb; H=y1-y0; s=int(H*frac)
    band=a.crop((0,y0,im.width,y0+s)).getbbox()
    cx=(band[0]+band[2])//2 if band else (x0+x1)//2
    c=flat(im).crop((cx-s//2-int(s*.25),y0-8,cx+s//2+int(s*.25),y0+s+12))
    return c.resize((w,int(w*c.height/c.width)))
def body(p,h):
    im=Image.open(p).convert('RGBA'); bb=im.split()[3].getbbox(); im=im.crop(bb)
    return sh(flat(im),h)
def grid(tiles,per,bg=(40,40,45)):
    tw=max(t.width for t,_ in tiles); th=max(t.height for t,_ in tiles)
    rows=(len(tiles)+per-1)//per
    can=Image.new('RGB',(per*(tw+4),rows*(th+4)),bg); d=ImageDraw.Draw(can)
    for n,(t,lab) in enumerate(tiles):
        r,c=divmod(n,per); X=c*(tw+4)+(tw-t.width)//2; Y=r*(th+4)
        can.paste(t,(X,Y)); d.text((c*(tw+4)+3,Y+2),lab,fill=(255,230,60),font=F)
    return can
def stack(ims,bg=(40,40,45)):
    W=max(i.width for i in ims); can=Image.new('RGB',(W,sum(i.height for i in ims)+6*len(ims)),bg); y=0
    for i in ims: can.paste(i,(0,y)); y+=i.height+6
    return can
def hrow(ims,bg=(40,40,45)):
    H=max(i.height for i in ims); can=Image.new('RGB',(sum(i.width for i in ims)+8*len(ims),H),bg); x=0
    for i in ims: can.paste(i,(x,0)); x+=i.width+8
    return can
mode=sys.argv[1] if __name__=="__main__" else ""; k=sys.argv[2] if mode else ""; d=R+k+'/'
if mode=='A':   # sheet art faces + 23 heads
    top=hrow([sh(flat(Image.open(d+'sheet.png')),620),sh(flat(Image.open(d+'art.png')),620),sh(flat(Image.open(d+'faces.png')),620)])
    tiles=[(head(d+'cell_casual.png'),'CASUAL')]+[(head(d+'cell_b_'+c+'.png'),c[:6]) for c in CODES]
    stack([top,grid(tiles,12)]).save(OUT+k+'_A.jpg',quality=86)
elif mode=='B': # 23 bodies
    tiles=[(body(d+'cell_casual.png',440),'CASUAL')]+[(body(d+'cell_b_'+c+'.png',440),c[:6]) for c in CODES]
    grid(tiles,8).save(OUT+k+'_B.jpg',quality=86)
elif mode=='P': # partial battle: new cells bodies + all heads, new marked *
    new=sys.argv[3].split(',')
    tiles=[(body(d+'cell_casual.png',420),'CASUAL')]+[(body(d+'cell_b_'+c+'.png',420),c[:6]) for c in new]
    a=grid(tiles,8)
    ht=[(head(d+'cell_casual.png',170),'CAS')]+[(head(d+'cell_b_'+c+'.png',170),('*' if c in new else '')+c[:5]) for c in CODES]
    stack([a,grid(ht,12)]).save(OUT+k+'_P.jpg',quality=86)
elif mode=='S': # swapped sheet: base sheet + new swap sheet + old swap sheet
    base=sys.argv[3]
    ims=[sh(flat(Image.open(R+base+'/sheet.png')),560),sh(flat(Image.open(d+'sheet.png')),560)]
    op=O+k+'/查图前_1130/sheet.png'
    if os.path.exists(op): ims.append(sh(flat(Image.open(op)),400))
    stack(ims).save(OUT+k+'_S.jpg',quality=86)
elif mode=='F': # one file new vs old + sheet
    f=sys.argv[3]
    ims=[sh(flat(Image.open(d+'sheet.png')),500), hrow([sh(flat(Image.open(d+f)),700),sh(flat(Image.open(O+k+'/查图前_1130/'+f)),500)])]
    stack(ims).save(OUT+k+'_F.jpg',quality=86)
