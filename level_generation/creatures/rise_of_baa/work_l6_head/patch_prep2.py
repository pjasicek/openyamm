"""One-off edit of l6_prep_head_masters.py: --zero-grey also clears the ray outlines left as loose specks."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_prep_head_masters.py')
t = p.read_text()
t = t.replace("""            im[big, 3] = 0
            greyed = int(big.sum())""", """            im[big, 3] = 0
            # the rays' darker outline strokes stay as loose specks: visible pieces under 2 % of the largest go too
            lab, n = ndimage.label(im[..., 3] >= 16)
            sizes = np.bincount(lab.ravel())
            sizes[0] = 0
            loose = np.isin(lab, np.nonzero((sizes > 0) & (sizes < 0.02 * sizes.max()))[0])
            im[loose, 3] = 0
            greyed = int(big.sum() + loose.sum())""")
t = t.replace("""  90-170) lose their alpha (and RGB), grown 2 px into their anti-aliased rim.""",
              """  90-170) lose their alpha (and RGB), grown 2 px into their anti-aliased rim; then visible pieces under 2 % of the
  largest one (the rays' outline strokes) too.""")
p.write_text(t)
print('patched')
