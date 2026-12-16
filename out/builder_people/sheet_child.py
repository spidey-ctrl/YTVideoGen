import sys; sys.path.insert(0,'.')
from PIL import Image
from studio.drawings import child as s
import time
t=time.time()
dn=lambda im: im.resize((im.width//2,im.height//2),Image.LANCZOS)
W=Image.new('RGBA',(2100,1000),(120,170,120,255))
for i,(e,f,m) in enumerate([('neutral','front','closed'),('curious','front','open'),('concentrating','front','closed'),('beaming','front','open'),('blink','right','closed'),('neutral','left','open')]):
    h=dn(s.head(e,f,m)); hrf=dn(s._hair_back(f,'still' if i<3 else ('blown_left' if i==3 else 'blown_right')))
    big=Image.new('RGBA',(1700,1500),(0,0,0,0)); big.alpha_composite(h,(850-400,540-500)); big2=Image.alpha_composite(hrf,big)
    if i%2==0:
        c=dn(s.cap(f)); big3=Image.new('RGBA',(1700,1500),(0,0,0,0)); big3.alpha_composite(c,(450,40)); big2=Image.alpha_composite(big2,big3)
    W.alpha_composite(big2.crop((250,0,1450,1100)).resize((350,320)),(i*350,0))
W.alpha_composite(dn(s.dress()).resize((260,300)),(0,340))
for i,p in enumerate(['grip','cup','point','open','fist']): W.alpha_composite(dn(s.hand(p)).resize((200,200)),(280+i*200,340))
W.alpha_composite(dn(s.cap_held()).resize((200,155)),(300,560)); W.alpha_composite(dn(s.shoe()).resize((160,110)),(520,560))
W.save('out/builder_people/prev/child_sheet.png'); print(time.time()-t)
