import sys
from PIL import Image, ImageDraw, ImageFont
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24)
rows=[]
for k in sys.argv[2:]:
    d=R+k+'/'
    def fl(p):
        im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(150,150,155,255)); bg.alpha_composite(im); return bg.convert('RGB')
    s=fl(d+'sheet.png'); s=s.resize((int(s.width*480/s.height),480))
    f=fl(d+'faces.png').crop((0,0,836,418)); f=f.resize((960,480))
    a=fl(d+'art.png').crop((0,0,1024,1024)).resize((480,480))
    row=Image.new('RGB',(s.width+f.width+a.width,480)); row.paste(s,(0,0)); row.paste(f,(s.width,0)); row.paste(a,(s.width+f.width,0))
    ImageDraw.Draw(row).text((4,4),k[6:],fill=(255,230,60),font=F); rows.append(row)
W=max(r.width for r in rows); can=Image.new('RGB',(W,480*len(rows)))
for i,r in enumerate(rows): can.paste(r,(0,480*i))
can.save(sys.argv[1],quality=86)
