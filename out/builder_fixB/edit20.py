import json,copy
f='shorts/story_01/shots_fix_b.json'
d=json.load(open(f))['shots']
sh=json.load(open('shorts/story_01/shots.json'))['shots']
g=lambda i:copy.deepcopy([s for s in sh if s['id']==i][0])
s=g('s20'); p=s['place']
p[1]['centre']=[-1.2,1.8,1.17]
p[2]['team']['start']=[-5.15,1.8]
p[3]['team']['start']=[2.75,1.8]
s25=g('s25'); s25['place'][0]['trestle']=[0.0,0.3,0.62]
d=[x for x in d if x['id'] not in('s20','s25')]+[s,s25]
json.dump({'shots':d},open(f,'w'))
