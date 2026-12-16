import sys
from PIL import Image
fs = sys.argv[2:]
ims = [Image.open(f).convert('RGB') for f in fs]
w, h = ims[0].size
sh = Image.new('RGB', (w * len(ims), h))
for i, im in enumerate(ims): sh.paste(im, (i * w, 0))
sh.save(sys.argv[1])
