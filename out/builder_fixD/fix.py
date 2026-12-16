import json, copy
orig = {s['id']: s for s in json.load(open('shorts/story_01/shots.json'))['shots']}
def get(i): return copy.deepcopy(orig[i])
def asset(s, name): return next(p for p in s['place'] if p.get('name') == name)
out = {}
# ---- s03: one team, ball lower-left, rope slack -> taut
s = get('s03')
s['focal_mm']=18; s['f_stop']=8
s['place']=[p for p in s['place'] if p['name']!='left_team']
b=asset(s,'ball'); b['centre']=[0,0,1.17]; b['yaw']=20; b['ropes']=2.2
r=asset(s,'right_team')
r['team'].update({'start':[3.4,1.24],'heading':20,'spacing':1.15,'sway':0.4,'view':'side','stagger':0.22,
  'act':[[0,'stand'],[0.35,'strain'],[1.1,'toss'],[1.5,'stamp']]})
r['team'].pop('slack',None)
r['rope']={'ball':'ball','side':'right','length':2.2,'slack':[[0,1.6],[0.9,1.3],[1.3,0.0]]}
s['cam']=[[-1.2,-3.0,1.3],[-0.8,-2.8,1.3]]
s['look']=[[2.8,1.8,1.3],[3.0,1.9,1.3]]
N=14
a0,a1=[-1.2,-3.0,1.3],[-0.8,-2.8,1.3]
jit={9:(0.05,0.04),10:(-0.06,-0.05),11:(0.04,0.03),12:(-0.02,-0.02)}
cam=[]
for i in range(N):
    u=i/(N-1); j=jit.get(i,(0,0))
    cam.append([a0[0]+(a1[0]-a0[0])*u+j[0]*0.6, a0[1]+(a1[1]-a0[1])*u, 1.3+j[0]])
s['cam']=cam
out['s03']=s
# ---- s20
s = get('s20')
s['focal_mm']=24; s['f_stop']=5.6
s['place']=[p for p in s['place'] if p['name']!='left_team']
o=asset(s,'otto'); o['at']=[-0.35,-1.0,0]; o['facing']='right'
o['cues']=[[0,'eager'],[0.55,'effort']]
o['expressions']=['eager','effort']
o['hands']={'left':[[0,{'to':'@hip'}]],'right':[[0,{'to':'@chop_up'}],[0.5,{'to':'@chop_down'}]]}
b=asset(s,'ball'); b['centre']=[-1.0,0.5,1.17]; b['yaw']=0; b['ropes']=1.0
r=asset(s,'right_team'); r['team'].update({'start':[1.55,-0.6],'heading':0,'spacing':1.9,'act':[[0,'stand'],[0.5,'dig']],'stagger':0.1,'view':'side'})
r['rope']={'ball':'ball','side':'right','length':1.0,'slack':0.0}
s['cam']=[[-0.55,-3.6,1.25],[-0.5,-3.4,1.15],[-0.4,-3.0,1.05]]
s['look']=[[-0.05,-1.0,0.8],[0.0,-1.0,0.7],[0.15,-0.8,0.52]]
out['s20']=s
json.dump({'shots':[out[k] for k in ('s03','s20')]}, open('shorts/story_01/shots_fix_d.json','w'), indent=1)
d=json.load(open('shorts/story_01/shots.json'))
m={s['id']:s for s in out.values()}
d['shots']=[m.get(s['id'],s) for s in d['shots']]
json.dump(d,open('out/builder_fixD/story_01/shots.json','w'))
