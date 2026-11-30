import json,glob,sys,os
C='E:/aldran_art/底稿/状态栏/comfy/cast/主角/'
B='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角_备选/'
keys=set(d for d in os.listdir(B) if os.path.isdir(B+d+'/查图前_1130'))
allx={}
for f in glob.glob(C+'*.json'):
    for x in json.load(open(f,encoding='utf8')):
        allx[x['en']]=(os.path.basename(f),x)
pat=sys.argv[1]
for k in sorted(allx):
    if k.startswith(pat) and (k in keys or '-a' in sys.argv):
        f,x=allx[k]
        print('##',k,x.get('name'),f)
        for fld in sys.argv[2].split(','):
            if fld in x: print(' ',fld+':',x[fld])
        print()
