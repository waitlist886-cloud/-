import sys
from PIL import Image
R='底稿/状态栏/comfy/out/立绘_主角/'
T='底稿/立绘/主角预设/查图_1130/_tmp_人类/'
def g(p):
    im=Image.open(p).convert('RGBA'); bg=Image.new('RGBA',im.size,(60,62,74,255)); bg.alpha_composite(im); return bg.convert('RGB')
for k in sys.argv[1:]:
    s=g(R+k+'/sheet.png')
    a=g(R+k+'/art.png').resize((512,768)); f=g(R+k+'/faces.png').resize((768,768))
    c=Image.new('RGB',(1536,1024+778),(0,0,0)); c.paste(s,(0,0)); c.paste(a,(0,1034)); c.paste(f,(522,1034))
    c.save(T+k+'_all.jpg',quality=88)
