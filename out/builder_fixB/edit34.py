import json,copy
f='shorts/story_01/shots_fix_b.json'
d=json.load(open(f))['shots']
base=[s for s in json.load(open('shorts/story_01/shots.json'))['shots'] if s['id']=='s34'][0]
s=copy.deepcopy(base)
b=s['place'][1]; ch=s['place'][2]
b['centre']=[[0,[0.0,-0.45,0.8]],[0.5,[0.0,-0.45,1.0]],[1.0,[0.0,-0.45,1.0]],[1.3,[0.0,-0.45,0.72]],[1.9,[0.0,-0.45,0.72]]]
b['gap']=[[0,0.1],[0.5,0.42],[1.0,0.42],[1.3,0.5]]
ch['cues']=[[0,"curious"],[0.4,"beaming"],[1.1,"curious"]]
ch['lean']=[[0,0.0],[1.0,0.0],[1.3,-0.18],[1.9,-0.2]]
ch['tilt']=[[0,0.0],[1.0,0.0],[1.3,-0.35],[1.9,-0.4]]
ch['hands']={"left":[[0,{"body":[0.3,0.7],"pose":"cup","angle":170}],[0.5,{"body":[0.52,0.95],"pose":"cup","angle":120,"elbow":[0.1,0.0]}],[1.0,{"body":[0.52,0.95],"pose":"cup","angle":120,"elbow":[0.1,0.0]}],[1.3,{"body":[0.55,0.68],"pose":"cup","angle":120,"elbow":[0.1,-0.05]}]],
 "right":[[0,{"body":[0.3,0.7],"pose":"cup","angle":10}],[0.5,{"body":[0.52,0.95],"pose":"cup","angle":60,"elbow":[0.1,0.0]}],[1.0,{"body":[0.52,0.95],"pose":"cup","angle":60,"elbow":[0.1,0.0]}],[1.3,{"body":[0.55,0.68],"pose":"cup","angle":60,"elbow":[0.1,-0.05]}]]}
d=[x for x in d if x['id']!='s34']+[s]
json.dump({'shots':d},open(f,'w'))
