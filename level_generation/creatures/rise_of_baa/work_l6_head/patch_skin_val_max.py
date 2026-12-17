"""One-off: replace the pale-patch fill (patch_pale_fill.py) by its cause's fix. Recruit B's pale patches were the
graded paint's brightest skin (value over 0.95) left out of the -25 L seam shift by skin_mask's value bound, so they
stayed pale while the skin around them darkened (the raw Meshy paint is smooth). head_split.json "skin_val_max"
(a number, or per tier {"b": 1.0}) raises that bound for the seam shift."""
from pathlib import Path

S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')
lib = S / 'l6_headlib.py'
t = lib.read_text()
i = t.index('\n\ndef fill_pale_patches(')
t = t[:i] + '\n'
old_mask = """def skin_mask(img_u8):
    H, S, V = hsv(img_u8)
    return ((H >= SKIN_HUE[0]) & (H <= SKIN_HUE[1]) & (S >= SKIN_SAT[0]) & (S <= SKIN_SAT[1])
            & (V >= SKIN_VAL[0]) & (V <= SKIN_VAL[1]))
"""
new_mask = """def skin_mask(img_u8, val_max=None):
    H, S, V = hsv(img_u8)
    return ((H >= SKIN_HUE[0]) & (H <= SKIN_HUE[1]) & (S >= SKIN_SAT[0]) & (S <= SKIN_SAT[1])
            & (V >= SKIN_VAL[0]) & (V <= (SKIN_VAL[1] if val_max is None else val_max)))
"""
assert t.count(old_mask) == 1
t = t.replace(old_mask, new_mask)
old_apply = '''def apply_skin_lab(img_u8, cov, shift, l_map=None):
    """Lab offset (dL, da, db) on the head's skin texels (feathered 2 px), other texels kept: the whole head's skin
    (face, ears, neck) moves to the body skin's tone, its own shading and detail kept. l_map (head L median, body L
    median, scale) replaces the L offset by L' = body median + (L - head median) * scale."""
    m = skin_mask(img_u8) & cov
'''
new_apply = '''def apply_skin_lab(img_u8, cov, shift, l_map=None, val_max=None):
    """Lab offset (dL, da, db) on the head's skin texels (feathered 2 px), other texels kept: the whole head's skin
    (face, ears, neck) moves to the body skin's tone, its own shading and detail kept. l_map (head L median, body L
    median, scale) replaces the L offset by L' = body median + (L - head median) * scale. val_max raises the skin
    mask's value bound (a paint whose brightest skin passes 0.95 after the grade: left out of a large shift, it stays
    pale in patches)."""
    m = skin_mask(img_u8, val_max) & cov
'''
assert t.count(old_apply) == 1
t = t.replace(old_apply, new_apply)
lib.write_text(t)

comp = S / 'l6_compose_head.py'
t = comp.read_text()
old_hook = """pf = hs_cfg.get('pale_fill')
if pf and a.tier in pf.get('tiers', []):
    # head_split.json "pale_fill": pale grey patches inside the painted face (recruit B) filled from the local skin
    graded, n_pale = HL.fill_pale_patches(H, graded, cov, pf.get('window', 24), pf.get('exclude_parts', []))
    report['pale_fill'] = {'texels': n_pale, 'window': pf.get('window', 24)}
"""
new_hook = """# head_split.json "skin_val_max" (a number, or per tier): the seam shift's skin mask value bound (default 0.95)
val_max = hs_cfg.get('skin_val_max')
if isinstance(val_max, dict):
    val_max = val_max.get(a.tier)
if val_max is not None:
    report['skin_val_max'] = val_max
"""
assert t.count(old_hook) == 1
t = t.replace(old_hook, new_hook)
old_r = "    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift, (float(hq[1]), float(bq[1]), k))\n"
new_r = "    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift, (float(hq[1]), float(bq[1]), k), val_max)\n"
assert t.count(old_r) == 1
t = t.replace(old_r, new_r)
old_l = "    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift)\n"
new_l = "    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift, val_max=val_max)\n"
assert t.count(old_l) == 1
t = t.replace(old_l, new_l)
comp.write_text(t)
print('patched')
