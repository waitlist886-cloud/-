import sys
from PIL import Image
sys.path.insert(0,'.')
from mk import flat,head,hrow,R
k=sys.argv[1]; out=sys.argv[2]; files=sys.argv[3:]
ims=[]
for f in files:
    if f.startswith('crop:'):
        _,fn,x0,y0,x1,y1=f.split(':'); im=flat(Image.open(R+k+'/'+fn)); W,H=im.size
        c=im.crop((int(float(x0)*W),int(float(y0)*H),int(float(x1)*W),int(float(y1)*H)))
        ims.append(c.resize((int(500*c.width/c.height),500)))
    else:
        ims.append(head(R+k+'/'+f,380,0.2))
hrow(ims).save(out,quality=88)
