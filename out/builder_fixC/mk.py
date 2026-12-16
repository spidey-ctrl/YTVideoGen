import json,sys
d=json.load(open('shorts/story_01/shots.json'))
f=json.load(open('shorts/story_01/shots_fix_c.json'))['shots']
m={s['id']:s for s in f}
d['shots']=[m.get(s['id'],s) for s in d['shots']]
json.dump(d,open('out/builder_fixC/story_01/shots.json','w'))
