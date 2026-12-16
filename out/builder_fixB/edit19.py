import json,copy
f='shorts/story_01/shots_fix_b.json'
d=json.load(open(f))['shots']
base=[s for s in json.load(open('shorts/story_01/shots.json'))['shots'] if s['id']=='s19'][0]
s=copy.deepcopy(base)
s['focal_mm']=22
s['cam']=[[-5.0,-10.5,3.0],[5.0,-10.5,3.0]]
s['look']=[[-6.2,1.0,1.1],[6.2,1.0,1.1]]
L,R=s['place'][2],s['place'][3]
L['team'].update(start=[-3.2,1.0],walk=[-0.75,0,1.2],stagger=0.05,delay=0.0)
R['team'].update(start=[3.2,1.0],walk=[0.75,0,1.2],stagger=0.05,delay=0.9)
L['team']['act']=[[0,"walk"],[1.2,"stand"],[1.6,"stamp"]]
R['team']['act']=[[0,"walk"],[1.2,"stand"],[1.6,"stamp"]]
d=[x for x in d if x['id']!='s19']+[s]
json.dump({'shots':d},open(f,'w'))
