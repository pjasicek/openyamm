"""One-off: pale-patch fill (l6_headlib.fill_pale_patches) and its compose hook: head_split.json "pale_fill"
{"tiers": [...], "window": 24, "exclude_parts": [...]} (recruit B's pale grey patches on temples, cheeks and jaw in
its Meshy head paint, 2026-12-11)."""
from pathlib import Path

S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')
lib = S / 'l6_headlib.py'
t = lib.read_text()
t += '''

def fill_pale_patches(H, img_u8, cov, window=24, exclude_parts=(), chroma_ratio=0.55, l_margin=3.0, pull=0.6):
    """Pale grey patches inside a painted face (a Meshy paint fault): texels on the head whose chroma is under
    chroma_ratio of the local skin's and whose L is over the local skin's by l_margin, with at least 40 % skin in a
    window x window box around them, take the local skin's a and b and move L toward the local skin's by `pull`
    (the paint's own luminance detail kept), feathered 1.5 px. Local skin = strict_skin texels, box means. Texels of
    the LOD0 pieces exclude_parts (the eyes) are left alone. Returns (image, texels changed)."""
    lab = rgb_to_lab(img_u8)
    skin = (strict_skin(img_u8) & cov).astype(np.float64)
    frac = ndimage.uniform_filter(skin, window)
    mean = np.stack([ndimage.uniform_filter(lab[..., c] * skin, window) for c in range(3)], -1)
    mean = mean / np.maximum(frac, 1e-6)[..., None]
    chroma = np.hypot(lab[..., 1], lab[..., 2])
    local_chroma = np.hypot(mean[..., 1], mean[..., 2])
    keep = np.ones(cov.shape, bool)
    if len(exclude_parts):
        tri_id, _ = H.raster(img_u8.shape[0])
        piece = HS.dump_pieces(H.dump)[H.src]                 # head triangle -> LOD0 piece
        bad = np.isin(piece, list(exclude_parts))
        keep = ~(cov & bad[np.maximum(tri_id, 0)])
    pale = cov & keep & (frac >= 0.4) & (chroma < chroma_ratio * local_chroma) & (lab[..., 0] > mean[..., 0] + l_margin)
    pale = ndimage.binary_opening(pale, iterations=1)
    w = np.clip(ndimage.gaussian_filter(pale.astype(np.float64), 1.5) * 1.5, 0, 1) * (cov & keep)
    target = lab.copy()
    target[..., 1:] = mean[..., 1:]
    target[..., 0] = lab[..., 0] + (mean[..., 0] - lab[..., 0]) * pull
    out = lab + w[..., None] * (target - lab)
    return lab_to_rgb(out), int(pale.sum())
'''
lib.write_text(t)
comp = S / 'l6_compose_head.py'
t = comp.read_text()
a = """graded = np.asarray(Image.open(T / f'{name}_raw_graded.png').convert('RGB'))
body_tier = a.body or a.tier
hs_cfg = json.load(open(HERE / 'scripts' / 'head_split.json'))
"""
b = """graded = np.asarray(Image.open(T / f'{name}_raw_graded.png').convert('RGB'))
body_tier = a.body or a.tier
hs_cfg = json.load(open(HERE / 'scripts' / 'head_split.json'))
pf = hs_cfg.get('pale_fill')
if pf and a.tier in pf.get('tiers', []):
    # head_split.json "pale_fill": pale grey patches inside the painted face (recruit B) filled from the local skin
    graded, n_pale = HL.fill_pale_patches(H, graded, cov, pf.get('window', 24), pf.get('exclude_parts', []))
    report['pale_fill'] = {'texels': n_pale, 'window': pf.get('window', 24)}
"""
assert t.count(a) == 1
comp.write_text(t.replace(a, b))
print('patched')
