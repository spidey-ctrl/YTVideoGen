import sys,glob
from PIL import Image
files=sys.argv[2:]
ims=[Image.open(f).convert('RGB') for f in files]
w,h=ims[0].size
W=Image.new('RGB',(w*len(ims),h))
for i,im in enumerate(ims): W.paste(im,(i*w,0))
W.save(sys.argv[1])
