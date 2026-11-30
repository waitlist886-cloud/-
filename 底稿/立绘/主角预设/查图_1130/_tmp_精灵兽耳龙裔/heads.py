import sys
from PIL import Image
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
k=sys.argv[1]; cs=sys.argv[2].split(','); out=sys.argv[3]
o=Image.new('RGB',(len(cs)*260,260),(0,0,0))
for i,c in enumerate(cs):
  im=Image.open(R+k+'/cell_b_'+c+'.png').convert('RGBA'); bb=im.split()[-1].getbbox(); im=im.crop(bb)
  bg=Image.new('RGBA',im.size,(70,72,84,255)); bg.alpha_composite(im); im=bg.convert('RGB')
  # head: find top center
  w=im.width; a=Image.open(R+k+'/cell_b_'+c+'.png').split()[-1].crop(bb)
  row=a.crop((0,30,w,31)); xs=[x for x in range(w) if row.getpixel((x,0))>128]
  cx=(xs[0]+xs[-1])//2 if xs else w//2
  hd=im.crop((cx-90,0,cx+90,180)).resize((260,260)); o.paste(hd,(i*260,0))
o.save(out)
