import json, copy
orig = {s['id']: s for s in json.load(open('shorts/story_01/shots.json'))['shots']}
out = {}
def get(i): return copy.deepcopy(orig[i])
def asset(s, name): return next(p for p in s['place'] if p.get('name') == name)

# ---- s20
s = get('s20')
s['focal_mm']=31
s['cam']=[[-0.6,-3.2,0.95],[-0.5,-3.1,0.8]]
s['look']=[[0.05,1.0,0.75],[0.1,1.0,0.6]]
o=asset(s,'otto'); o['at']=[-0.4,-1.2,0]
b=asset(s,'ball'); b['centre']=[-1.15,1.0,1.17]; b['ropes']=1.0
l=asset(s,'left_team'); l['team'].update({'start':[-3.3,1.0],'act':[[0,'dig']]}); l['rope']['length']=1.0
r=asset(s,'right_team'); r['team'].update({'start':[0.6,1.0],'act':[[0,'dig']],'stagger':0.12}); r['rope']['length']=1.0
out['s20']=s
# ---- s09
s = get('s09')
sh=asset(s,'shop'); sh['water']=[[0,0],[0.5,0.0],[1.0,0.2],[1.6,0.4],[2.1,0.6]]
b=asset(s,'barrel')
b['pump']=[[0,0],[0.2,0],[0.65,1],[0.85,0],[1.3,1],[1.5,0],[1.95,1],[2.13,0.4]]
b['level']=[[0,0.2],[0.25,0.2],[0.65,0.27],[1.3,0.36],[1.95,0.46]]
o=asset(s,'otto')
o['bob']=[[0,0],[0.65,-0.05],[0.85,0],[1.3,-0.05],[1.5,0],[1.95,-0.05]]
o['cues']=[[0,'determined'],[0.2,'effort'],[0.7,'determined'],[0.85,'effort'],[1.5,'determined']]
out['s09']=s
# ---- s03
s = get('s03')
s['focal_mm']=31
s['cam']=[[-5.0,-4.4,2.2],[-5.8,-5.2,3.3]]
s['look']=[[1.0,0.35,1.1],[1.0,0.35,1.1]]
for n in ('left_team','right_team'):
    a=asset(s,n)
    a['team'].update({'spacing':1.15,'sway':0.4,'view':'side','act':[[0,'toss'],[0.5,'stamp'],[1.1,'strain']],'stagger':0.08})
out['s03']=s
json.dump({'shots':[out[k] for k in sorted(out)]}, open('shorts/story_01/shots_fix_c.json','w'), indent=1)
