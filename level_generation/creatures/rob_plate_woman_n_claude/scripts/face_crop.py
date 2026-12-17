"""Face crops of viewer head shots side by side (the face box of a 1036x763 head shot, x2). Args: <out png> <shot png>..."""
import sys
from PIL import Image

out, shots = sys.argv[1], sys.argv[2:]
ims = [Image.open(s).convert('RGB').crop((380, 250, 660, 560)).resize((560, 620), Image.LANCZOS) for s in shots]
o = Image.new('RGB', (560 * len(ims), 620))
for i, im in enumerate(ims):
    o.paste(im, (i * 560, 0))
o.save(out); print('CROP', out, len(ims))
