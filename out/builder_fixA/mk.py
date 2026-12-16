import json,sys
d=json.load(open('shorts/story_01/shots.json'))
try: f=json.load(open('shorts/story_01/shots_fix_a.json'))['shots']
except Exception: f=[]
m={s['id']:s for s in f}
d['shots']=[m.get(s['id'],s) for s in d['shots']]
json.dump(d,open('out/builder_fixA/story_01/shots.json','w'))
