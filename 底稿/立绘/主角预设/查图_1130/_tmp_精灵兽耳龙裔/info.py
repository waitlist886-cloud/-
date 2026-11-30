import json,sys
D={}
for f in ['精灵','兽耳族','龙裔']:
    for p in json.load(open('E:/aldran_art/底稿/状态栏/comfy/cast/主角/'+f+'.json',encoding='utf8')): D[p['en']]=p
for k in sys.argv[1:]:
    p=D[k]; print('##',k,p['name'])
    for f in ['who','build','face','palette','battle_note']:
        if p.get(f): print(f+':',p[f])
    for f in ['casual','private','battle','formal','art']:
        print(f+':',p.get(f,'')[:260])
