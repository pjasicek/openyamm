"""For master-only pixels (master alpha>127, base alpha<=127): how many have base alpha 0 vs soft (1-127)."""
import sys

import numpy as np
from PIL import Image

base = np.array(Image.open(sys.argv[1]).convert("RGBA"))[..., 3]
mast = np.array(Image.open(sys.argv[2]).convert("RGBA"))[..., 3]
mo = (mast > 127) & (base <= 127)
print(sys.argv[2].split("references_hd/")[-1], "master_only", int(mo.sum()), "base_a0", int((mo & (base == 0)).sum()),
      "base_soft", int((mo & (base > 0)).sum()))
