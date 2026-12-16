import json, copy
orig = {s['id']: s for s in json.load(open('shorts/story_01/shots.json'))['shots']}
out = {}
def get(i):
    return copy.deepcopy(orig[i])
def asset(s, name):
    return next(p for p in s['place'] if p.get('name') == name)

# ---- s17
s = get('s17')
asset(s,'ball').update({'tap': [[0,0],[1.3,0],[1.8,1]]})
asset(s,'pump').update({'hose_to':[0.40,1.141,1.417],'hose_radius':0.03,
  'hose_via':[[-0.50,0.75,0.75],[-0.45,1.5,1.0],[0.35,1.75,1.55],[0.52,1.12,1.55]]})
asset(s,'pump').pop('sag',None)
o = asset(s,'otto'); o['at']=[0.9,0.15,0]
s['cam']=[[0.5,-3.4,1.35],[0.5,-3.2,1.3]]; s['look']=[[0.5,0.9,1.1],[0.5,0.9,1.1]]
o['hands']={'left':[[0,{'to':'pump.handle','pose':'grip','angle':180,'elbow':[0.0,-0.2]}],[1.3,{'to':'pump.handle','pose':'grip','angle':180,'elbow':[0.0,-0.2]}],[1.6,{'to':[0.38,1.147,1.395],'pose':'grip','angle':150,'elbow':[0.05,-0.25]}]],
 'right':[[0,{'to':'pump.handle','pose':'grip','angle':180,'elbow':[0.0,-0.3]}],[1.4,{'to':'pump.handle','pose':'grip','angle':180,'elbow':[0.0,-0.3]}],[1.8,{'to':'@chop_up','pose':'open','angle':90,'elbow':[0.12,-0.1]}]]}
out['s17']=s


# ---- s11
s = get('s11')
s['focal_mm']=32
s['cam']=[[0.0,-3.2,0.8],[0.2,-3.2,0.8]]; s['look']=[[0.35,0.9,0.85],[0.35,0.9,0.85]]
asset(s,'shop')['bench']=[0.95,2.1]
asset(s,'ball').update({'centre':[0.95,2.1,1.17],'gap':0.3,'show':70})
asset(s,'barrel')['at']=[[0,[0.15,0.9,0]],[0.7,[-1.1,1.3,0]]]
asset(s,'pump')['at']=[[0,[1.8,1.0,0]],[0.9,[0.1,0.85,0]]]
o=asset(s,'otto'); o['at']=[-0.25,0.1,0]
out['s11']=s

# ---- s16
s = get('s16')
asset(s,'shop')['leather_ring']={'at':[0.0,1.0,1.165],'radius':0.272,'width':0.055}
b=asset(s,'ball'); b.pop('seal',None)
o=asset(s,'otto'); o['at']=[-0.4,1.9,0]
def H(x,side):
    z=[[0,1.56],[0.9,1.56],[1.5,1.26]]
    return [[t,{'to':[x,0.9,zz],'pose':'grip','angle':(0 if side=='left' else 180),'elbow':[(-0.12 if side=='left' else 0.12),-0.1]}] for t,zz in z]
o['hands']={'left':H(-0.215,'left'),'right':H(0.215,'right')}
out['s16']=s

# ---- s03
s = get('s03')
s['focal_mm']=38
s['cam']=[[-5.0,-3.9,2.0],[-5.6,-4.4,2.9]]
s['look']=[[0.0,0.0,1.15],[0.0,0.0,1.2]]
out['s03']=s
# ---- s04
s = get('s04')
o=asset(s,'otto'); o['at']=[0.15,1.2,0]
s['look']=[[-0.6,0.3,0.8],[0.1,1.2,1.5]]
out['s04']=s

# ---- s05
s = get('s05')
asset(s,'shop')['bench']=[0.5,1.2]
asset(s,'shop')['flask']=[[0,[0.38,1.0,0.92]],[0.75,[0.38,1.0,0.92]],[1.15,[0.28,0.6,1.35]],[1.9,[0.3,0.58,1.42]]]
asset(s,'ball').update({'centre':[0.7,1.35,1.17],'gap':0.28})
out['s05']=s
# ---- s06
s = get('s06')
s['focal_mm']=24
s['cam']=[[-0.1,-3.3,1.35],[0.0,-3.0,1.35]]; s['look']=[[0.05,0.5,1.3],[0.05,0.5,1.3]]
asset(s,'shop')['bench']=[0.05,1.9]
asset(s,'ball').update({'centre':[0.05,1.9,1.17],'gap':0.12})
asset(s,'shop')['flask']=[[0,[-0.3,0.1,1.25]],[0.4,[-0.3,0.1,1.25]]]
o=asset(s,'otto'); o['at']=[-0.65,0.25,0]
sc=asset(s,'scholar'); sc['at']=[[0,[1.0,1.0,0]],[0.8,[0.75,0.7,0]]]
out['s06']=s
# ---- s09
s = get('s09')
s['focal_mm']=26
s['cam']=[[0.3,-3.3,1.4],[0.4,-3.0,1.3]]; s['look']=[[0.3,1.0,1.2],[0.35,1.0,1.2]]
asset(s,'shop')['bench']=[1.1,2.3]
asset(s,'ball').update({'centre':[1.15,2.3,1.17],'gap':0.25,'show':70})
b=asset(s,'barrel'); b['at']=[0.55,1.2,0]; b['pour_to']=[1.2,0.95,0.3]
asset(s,'shop')['bucket']=[1.25,0.95]
asset(s,'otto')['at']=[-0.3,0.55,0]
out['s09']=s
# ---- s14
s = get('s14')
sh=asset(s,'shop'); sh['bench']=[-0.2,1.1]; sh['contacts']=[[0.3,1.3,0.92,0.7]]
sh['candle']=[0.95,1.15,0.92]
b=asset(s,'ball'); b['centre']=[0.25,1.3,1.17]; b['gap']=0.28
out['s14']=s
only = None
import sys
for k in list(out): pass
json.dump({'shots':[out[k] for k in sorted(out)]}, open('shorts/story_01/shots_fix_a.json','w'), indent=1)
