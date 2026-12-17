"""One-off edit of l6_prep_head_masters.py: optional --zero-grey (the prophet's flat grey sun rays)."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_prep_head_masters.py')
t = p.read_text()
t = t.replace("""  names) and review/head/prep_<t>.png (source over the request copy, on grey).
Usage: l6_prep_head_masters.py <family> <tier> [<tier> ...]\"\"\"""", """  names) and review/head/prep_<t>.png (source over the request copy, on grey).
- --zero-grey (prophet, L1's note): the flat opaque mid-grey fill of parts outside the head set (the cut sun crown's
  rays) made transparent: connected regions of 1500 px or more of low-saturation grey (channel spread <= 10, value
  90-170) lose their alpha (and RGB), grown 2 px into their anti-aliased rim.
Usage: l6_prep_head_masters.py <family> <tier> [<tier> ...] [--zero-grey]\"\"\"""")
t = t.replace("""from PIL import Image
""", """from PIL import Image
from scipy import ndimage
""")
t = t.replace("""family, tiers = sys.argv[1], sys.argv[2:]""", """args = [a for a in sys.argv[1:] if a != '--zero-grey']
zero_grey = '--zero-grey' in sys.argv
family, tiers = args[0], args[1:]""")
t = t.replace("""        im = before.copy()
        clear = im[..., 3] < 16""", """        im = before.copy()
        greyed = 0
        if zero_grey:
            rgb = im[..., :3].astype(int)
            grey = (rgb.max(-1) - rgb.min(-1) <= 10) & (rgb.mean(-1) >= 90) & (rgb.mean(-1) <= 170) & (im[..., 3] > 0)
            lab, n = ndimage.label(grey)
            sizes = np.bincount(lab.ravel())
            big = np.isin(lab, np.nonzero(sizes >= 1500)[0][1:] if n else [])
            big = ndimage.binary_dilation(big, iterations=2) & (im[..., 3] > 0) & (rgb.max(-1) - rgb.min(-1) <= 40)
            im[big, 3] = 0
            greyed = int(big.sum())
        clear = im[..., 3] < 16""")
t = t.replace("""'px, opaque (alpha >= 250)', int((im[..., 3] >= 250).sum()))""",
              """'px, opaque (alpha >= 250)', int((im[..., 3] >= 250).sum()), 'grey made clear', greyed)""")
p.write_text(t)
print('patched')
