import json,copy
f='shorts/story_01/shots_fix_b.json'
d=json.load(open(f))['shots']
sh=json.load(open('shorts/story_01/shots.json'))['shots']
g=lambda i:copy.deepcopy([s for s in sh if s['id']==i][0])
a=g('s26'); b=g('s27')
for s in (a,b):
    for p in s['place']:
        if p['asset']=='otto': p['at']=[0.0,0.85,0]
r=[p for p in b['place'] if p['asset']=='otto'][0]['hands']['right']
r[1][1]={"to":"ball.ring_right","pose":"point","angle":150,"elbow":[0.12,-0.1]}
r[2][1]=dict(r[1][1])
d=[x for x in d if x['id'] not in('s26','s27')]+[a,b]
json.dump({'shots':d},open(f,'w'))
