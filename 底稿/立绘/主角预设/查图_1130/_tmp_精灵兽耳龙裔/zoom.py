import sys
from PIL import Image
# zoom.py key file x0 y0 x1 y1 scale out
k,f,x0,y0,x1,y1,sc,out=sys.argv[1:9]
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'+k+'/'+f
im=Image.open(R).convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im)
c=bg.crop((int(x0),int(y0),int(x1),int(y1))); s=float(sc)
c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS).convert('RGB').save(out,quality=88)
