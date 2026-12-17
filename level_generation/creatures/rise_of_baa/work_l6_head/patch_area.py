"""One-off: face_skin_lab and compose use the body's own skin region (l6_headlib.body_skin_area) when there is one."""
from pathlib import Path
S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')
p = S / 'l6_headlib.py'
t = p.read_text()
a = """    ok = cov & strict_skin(head_img_u8) & strict_skin(carried)
    if ok.sum() < 40:
        return None, None, int(ok.sum())
    return np.median(rgb_to_lab(head_img_u8[ok]), 0), np.median(rgb_to_lab(carried[ok]), 0), int(ok.sum())"""
b = """    ok = cov & strict_skin(head_img_u8) & (strict_skin(carried) if area is None else area)
    if ok.sum() < 40:
        return None, None, int(ok.sum())
    return np.median(rgb_to_lab(head_img_u8[ok]), 0), np.median(rgb_to_lab(carried[ok]), 0), int(ok.sum())"""
assert t.count(a) == 1
p.write_text(t.replace(a, b))
p = S / 'l6_compose_head.py'
t = p.read_text()
pairs = [
    ("""hlab, blab, pairs = HL.face_skin_lab(H, graded, body)
ref = 'face'""", """area = HL.body_skin_area(H, body_tier, graded.shape[0])
fix_area = cov if area is None else cov & area  # where the skin correction may act (feathered by skin_mask)
hlab, blab, pairs = HL.face_skin_lab(H, graded, body, area)
ref = 'face' if area is None else 'face (body skin region)'"""),
    ("""    out, skin_share = HL.apply_skin_lab(graded, cov, shift)""", """    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift)"""),
    ("""    out, skin_share = HL.apply_skin_gain(graded, cov, gain)
    seam['gain']""", """    out, skin_share = HL.apply_skin_gain(graded, fix_area, gain)
    seam['gain']"""),
    ("""fh, fb, fp = HL.face_skin_lab(H, out, body)""", """fh, fb, fp = HL.face_skin_lab(H, out, body, area)"""),
    ("""seam.update(face_lab_before={'head': r1(hlab if ref == 'face' else None), 'body': r1(blab if ref == 'face' else None)},""",
     """fref = ref != 'seam'
seam.update(face_lab_before={'head': r1(hlab if fref else None), 'body': r1(blab if fref else None)},"""),
]
for a, b in pairs:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
p.write_text(t)
print('patched')
