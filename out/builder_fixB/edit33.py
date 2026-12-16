import json
f='shorts/story_01/shots_fix_b.json'
d=json.load(open(f))['shots'];s=d[0]
s['focal_mm']=24
s['cam']=[[0.25,-4.4,0.4],[0.12,-3.5,0.45]]
s['look']=[[0.0,2.0,1.15],[-0.05,0.1,0.62]]
p=s['place']
p[0]['trestle']=[-0.1,0.1,0.44]
p[1].update(centre=[-0.1,0.1,0.62])
p[1]['gap']=[[0,0.0],[0.3,0.0],[0.6,0.02]]
c=p[2]; c['at']=[0.5,-0.45,0]
c['hands']['left'][0][1]['to']=[-0.06,-0.15,0.8]; c['hands']['right'][0][1]['to']=[-0.01,-0.15,0.7]
p[3]['at']=[-1.0,1.5,0]
p[4]['at']=[1.0,1.5,0]
h=p[5]; h['team']={"count":4,"start":[2.4,3.4],"heading":180,"spacing":1.6,"act":"tired","stagger":0.2}
h.pop('rope',None)
json.dump({'shots':d},open(f,'w'))
