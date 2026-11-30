import sys
from PIL import Image
from mk import flat,sh,stack,hrow,R
out=sys.argv[1]; base=sys.argv[2]; others=sys.argv[3:]
ims=[sh(flat(Image.open(R+base+'/sheet.png')),520)]
row=[sh(flat(Image.open(R+k+'/sheet.png')),520) for k in others]
ims+= row
stack(ims).save(out,quality=86)
