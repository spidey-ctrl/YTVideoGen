import sys; sys.path.insert(0,'.')
from PIL import Image
from studio.drawings import scholar as s
import time
t=time.time()
heads=[s.head(e,f,m) for e,f,m in [('neutral','front','closed'),('scoff','front','open'),('indignant','front','open'),('astonished','front','open'),('baffled','right','closed'),('peering','left','closed'),('blink','front','closed')]]
W=Image.new('RGBA',(7*300,330+700),(120,170,120,255))
for i,h in enumerate(heads):
    h=h.resize((300,338)); W.alpha_composite(h,(i*300,0))
g=s.gown().resize((270,520)); W.alpha_composite(g,(0,340))
for i,p in enumerate(['grip','cup','point','open','fist']):
    W.alpha_composite(s.hand(p).resize((200,200)),(300+i*200,340))
W.alpha_composite(s.book_cover().resize((160,220)),(300,560)); W.alpha_composite(s.book_pages().resize((160,220)),(480,560)); W.alpha_composite(s.shoe().resize((160,106)),(660,560))
W.save('out/builder_people/prev/scholar_sheet.png'); print(time.time()-t)
