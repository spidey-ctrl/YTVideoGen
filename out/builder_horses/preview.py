import sys, pathlib
sys.path.insert(0, '.')
from pathlib import Path
from PIL import Image
import importlib.util
spec = importlib.util.spec_from_file_location('h', 'studio/drawings/horse.py'); h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
d = Path('out/builder_horses/tex'); d.mkdir(exist_ok=True, parents=True)
h.draw(d)
coat = sys.argv[1] if len(sys.argv) > 1 else 'bay'
# assemble side view standing
bg = Image.new('RGBA', (2100, 1500), (150, 200, 120, 255))
def put(name, x, z, sheet_name=None):
    im = Image.open(d / f'horse_{name}.png')
    x0, z1, w, hh = h.PARTS[sheet_name or name.split('_', 1)[-1] if False else sheet_name]
    bg.alpha_composite(im, (int(450 + (x + x0) * h.PPM), int(900 - (z - z1) * h.PPM - 0 - 0) - 0))
# pivot positions: part origin at (x,z) => canvas top-left = origin + (x0, -z1)
def place(file, part, x, z):
    im = Image.open(d / file); x0, z1, w, hh = h.PARTS[part]
    bg.alpha_composite(im, (int(800 + (x + x0) * h.PPM), int(1350 - (z + z1) * h.PPM)))
place(f'horse_{coat}_tail.png', 'tail', -1.24, 1.46)
place(f'horse_{coat}_upper_fore.png', 'upper_fore', 0.0, 1.08)
place(f'horse_{coat}_lower_fore.png', 'lower_fore', 0.03, 0.56)
place(f'horse_{coat}_body.png', 'body', 0, 0)
place(f'horse_{coat}_upper_hind.png', 'upper_hind', -0.8, 1.12)
place(f'horse_{coat}_lower_hind.png', 'lower_hind', -0.85, 0.58)
place(f'horse_{coat}_upper_fore.png', 'upper_fore', 0.45, 1.08)
place(f'horse_{coat}_lower_fore.png', 'lower_fore', 0.45, 0.56)
place(f'horse_{coat}_neck_{sys.argv[2] if len(sys.argv)>2 else "calm"}.png', 'neck', 0.48, 1.38)
place('horse_collar.png', 'collar', 0, 0)
bg.save('out/builder_horses/side.png')
# sheet of rest
sh = Image.new('RGBA', (1800, 900), (150, 200, 120, 255)); x = 0
for n in ['rear_up', 'rear_low']:
    im = Image.open(d / f'horse_{coat}_{n}.png'); sh.alpha_composite(im, (x, 0)); x += im.width
im = Image.open(d / f'horse_{coat}_rear_leg.png'); sh.alpha_composite(im, (x, 0))
sh.save('out/builder_horses/rear.png')
