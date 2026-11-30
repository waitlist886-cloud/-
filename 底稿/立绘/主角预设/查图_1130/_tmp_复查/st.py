import os,time,sys,glob
R='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角/'
B='E:/aldran_art/底稿/状态栏/comfy/out/立绘_主角_备选/'
keys=[d for d in os.listdir(B) if os.path.isdir(B+d+'/查图前_1130')]
print(len(keys))
for k in sorted(keys):
    old=sorted(os.listdir(B+k+'/查图前_1130'))
    oldpng=[f for f in old if f.endswith('.png')]
    missing=[f for f in oldpng if not os.path.exists(R+k+'/'+f)]
    new=[f for f in os.listdir(R+k) if f.endswith('.png') and time.localtime(os.path.getmtime(R+k+'/'+f)).tm_mday==30]
    print(k, 'old',len(oldpng),'new',len(new),'missing',missing)
