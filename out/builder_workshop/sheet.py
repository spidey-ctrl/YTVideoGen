import sys
from pathlib import Path
from PIL import Image
files = [Path(f) for f in sys.argv[2:]]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size
cols = len(ims)
sheet = Image.new("RGB", (w * cols, h))
for i, im in enumerate(ims):
    sheet.paste(im, (i * w, 0))
sheet.save(sys.argv[1])
