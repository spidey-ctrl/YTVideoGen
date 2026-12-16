"""Scratch wrapper: renders a still with studio.still but reads textures from our own folder.
Draws only the horse drawings into it (other drawings are copied from earlier runs)."""
import sys, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from studio import short, still
TEX = Path(__file__).resolve().parent / "run" / "textures"
spec = importlib.util.spec_from_file_location("horse_drawings", Path(short.__file__).parent / "drawings" / "horse.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
import hashlib
src = (Path(short.__file__).parent / "drawings" / "horse.py").read_bytes()
stamp = TEX / "horse_key"
key = hashlib.sha256(src).hexdigest()
if not stamp.exists() or stamp.read_text() != key:
    m.draw(TEX); stamp.write_text(key)
short.Run.textures = lambda self, folder=None: TEX
sys.exit(still.main())
