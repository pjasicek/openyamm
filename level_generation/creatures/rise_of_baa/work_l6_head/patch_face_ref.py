"""One-off edit of l6_compose_head.py: the skin reference is the body paint's own skin on the same head surface
(l6_headlib.face_skin_lab), the neck seam pairs only a fallback and a report: the necks of these families sit under
collars, wraps, coifs and beards, and their seam pairs read leather or coat as skin (recruit L 9, servant L 28)."""
from pathlib import Path

p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py')
t = p.read_text()
start = t.index("mode = json.load(open(HERE / 'scripts' / 'head_split.json')).get('seam', 'auto')")
end = t.index("report['seam'] = seam")
new = """mode = json.load(open(HERE / 'scripts' / 'head_split.json')).get('seam', 'auto')
r1 = lambda v: None if v is None else [round(float(x), 1) for x in v]  # noqa: E731
hlab, blab, pairs = HL.face_skin_lab(H, graded, body)
ref = 'face'
if hlab is None:
    hlab, blab, pairs = HL.seam_skin_lab(H, graded, body)
    ref = 'seam'
asked = mode
if mode == 'auto':
    mode = 'lab' if hlab is not None and np.abs(blab[1:] - hlab[1:]).max() > 3 else 'luminance'
seam = {'mode': mode, 'asked': asked, 'reference': ref, 'skin_pairs': pairs}
if hlab is None:
    seam['note'] = 'fewer than 40 skin pairs on the face and at the seam: head skin unchanged'
    out, skin_share = graded, 0.0
elif mode == 'lab':
    shift = np.clip(blab - hlab, [-25, -15, -15], [25, 15, 15])
    out, skin_share = HL.apply_skin_lab(graded, cov, shift)
    seam['lab_shift'] = [round(float(v), 2) for v in shift]
else:
    lum = lambda lab: HL.to_linear(HL.lab_to_rgb(np.asarray(lab)[None, None])[0, 0]) @ HL.LUMA  # noqa: E731
    gain = float(np.clip(lum(blab) / max(lum(hlab), 1e-6), 0.6, 1.6))
    out, skin_share = HL.apply_skin_gain(graded, cov, gain)
    seam['gain'] = round(gain, 4)
out = texlib.pad(out.astype(np.float32), cov).round().astype(np.uint8)
Image.fromarray(out).save(T / f'{name}_raw_graded.png')
fh, fb, fp = HL.face_skin_lab(H, out, body)
sh0, sb, sp = HL.seam_skin_lab(H, graded, body)
sh1, _, _ = HL.seam_skin_lab(H, out, body)
seam.update(face_lab_before={'head': r1(hlab if ref == 'face' else None), 'body': r1(blab if ref == 'face' else None)},
            face_lab_after={'head': r1(fh), 'body': r1(fb), 'pairs': fp},
            neck_seam_lab_before={'head': r1(sh0), 'body': r1(sb), 'pairs': sp},
            neck_seam_lab_after={'head': r1(sh1), 'body': r1(sb)},
            body_paint=f'rob_{body_tier}_raw_graded.png', skin_share_of_head=round(skin_share, 3))
"""
t = t[:start] + new + t[end:]
p.write_text(t)
print('patched')
