"""One-off edit of l6_compose_head.py: seam match in Lab when scripts/head_split.json says "seam": "lab"; the seam's
skin Lab on both sides reported before and after in every mode."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py')
t = p.read_text()
old_doc = """  lesson: skin luminance only, the colour comes from the shared ramps).
"""
new_doc = """  lesson: skin luminance only, the colour comes from the shared ramps);
- or, where the family's scripts/head_split.json has "seam": "lab" (crossbowman: the regraded light-skin masters
  must land on the body's light skin in L, a and b; skin is no ramp region there), the head's skin texels moved by
  the Lab offset body - head of the seam's skin medians (l6_headlib.seam_skin_lab / apply_skin_lab; dL clipped to
  +-25, da and db to +-15);
- report: the seam's skin Lab on both sides before and after (seam.lab_before / lab_after).
"""
assert old_doc in t
t = t.replace(old_doc, new_doc)
old = """gain, pairs, seam = HL.seam_gain(H, graded, body)
out, skin_share = HL.apply_skin_gain(graded, cov, gain)
Image.fromarray(texlib.pad(out.astype(np.float32), cov).round().astype(np.uint8)).save(T / f'{name}_raw_graded.png')
seam.update(body_paint=f'rob_{body_tier}_raw_graded.png', skin_share_of_head=round(skin_share, 3))
"""
new = """mode = json.load(open(HERE / 'scripts' / 'head_split.json')).get('seam', 'luminance')
hlab, blab, lpairs = HL.seam_skin_lab(H, graded, body)
if mode == 'lab':
    seam = {'mode': 'lab', 'skin_pairs': lpairs}
    if hlab is None:
        seam['note'] = 'fewer than 40 skin pairs at the seam: no shift'
        out, skin_share = graded, 0.0
    else:
        shift = np.clip(blab - hlab, [-25, -15, -15], [25, 15, 15])
        out, skin_share = HL.apply_skin_lab(graded, cov, shift)
        seam['lab_shift'] = [round(float(v), 2) for v in shift]
else:
    gain, pairs, seam = HL.seam_gain(H, graded, body)
    seam['mode'] = 'luminance'
    out, skin_share = HL.apply_skin_gain(graded, cov, gain)
out = texlib.pad(out.astype(np.float32), cov).round().astype(np.uint8)
Image.fromarray(out).save(T / f'{name}_raw_graded.png')
hlab2, _, _ = HL.seam_skin_lab(H, out, body)
r1 = lambda v: None if v is None else [round(float(x), 1) for x in v]  # noqa: E731
seam.update(lab_before={'head': r1(hlab), 'body': r1(blab)}, lab_after={'head': r1(hlab2), 'body': r1(blab)},
            body_paint=f'rob_{body_tier}_raw_graded.png', skin_share_of_head=round(skin_share, 3))
"""
assert old in t
t = t.replace(old, new)
p.write_text(t)
print('patched')
