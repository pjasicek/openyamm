"""One-off edit of l6_compose_head.py: seam mode "auto" (default): Lab when the seam's skin medians differ by more than
3 in a or b, else luminance (coordinator 2026-12-11: one skin across the neck)."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py')
t = p.read_text()
pairs = [
    ("""mode = json.load(open(HERE / 'scripts' / 'head_split.json')).get('seam', 'luminance')
hlab, blab, lpairs = HL.seam_skin_lab(H, graded, body)
""", """mode = json.load(open(HERE / 'scripts' / 'head_split.json')).get('seam', 'auto')
hlab, blab, lpairs = HL.seam_skin_lab(H, graded, body)
asked = mode
if mode == 'auto':
    mode = 'lab' if hlab is not None and np.abs(blab[1:] - hlab[1:]).max() > 3 else 'luminance'
"""),
    ("""    seam = {'mode': 'lab', 'skin_pairs': lpairs}""", """    seam = {'mode': 'lab', 'asked': asked, 'skin_pairs': lpairs}"""),
    ("""    seam['mode'] = 'luminance'""", """    seam.update(mode='luminance', asked=asked)"""),
    ("""- or, where the family's scripts/head_split.json has "seam": "lab\"""",
     """- or, by default ("seam": "auto" or no key in scripts/head_split.json) when the seam's skin medians differ by more
  than 3 in a or b (coordinator 2026-12-11: one skin across the neck), and always where it says "seam": "lab\""""),
]
for a, b in pairs:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
p.write_text(t)
print('patched')
