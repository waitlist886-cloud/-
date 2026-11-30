import json,sys
for f in ['魔族_一','魔族_二']:
  for x in json.load(open('底稿/状态栏/comfy/cast/主角/'+f+'.json',encoding='utf8')):
    if x['en'].startswith(sys.argv[1]):
      print('##',x['en'],x['name']); print('who:',x['who']); print('note:',x.get('battle_note','')); print('art:',x['art'][:200]); print()
