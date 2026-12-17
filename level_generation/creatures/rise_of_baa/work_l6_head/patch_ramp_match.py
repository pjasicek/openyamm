"""One-off: for families whose skin is a ramp region (recruit, devotee), the head skin's L spread is matched to the
body face skin's too (p10-p90), not only its median: the ramp's luminance range was fitted on the body skin, and the
head paint's brighter highlights clipped at its top end into flat pale patches (recruit B, 2026-12-11)."""
from pathlib import Path

S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')


def edit(name, pairs):
    p = S / name
    t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (name, a)
        t = t.replace(a, b)
    p.write_text(t)
    print('patched', name)


edit('l6_headlib.py', [
    ("""def apply_skin_lab(img_u8, cov, shift):
    \"\"\"Lab offset (dL, da, db) on the head's skin texels (feathered 2 px), other texels kept: the whole head's skin
    (face, ears, neck) moves to the body skin's tone, its own shading and detail kept.\"\"\"
    m = skin_mask(img_u8) & cov
    w = np.clip(ndimage.gaussian_filter(m.astype(np.float64), 1.0) * 1.5, 0, 1)
    lab = rgb_to_lab(img_u8) + w[..., None] * np.asarray(shift)[None, None]
    return lab_to_rgb(lab), float(m.sum() / max(cov.sum(), 1))""",
     """def face_skin_spread(H, head_img_u8, body_img_u8, area):
    \"\"\"(head L p10, p50, p90), (body L p10, p50, p90) of the face_skin_lab pairs.\"\"\"
    S = head_img_u8.shape[0]
    tri_id, _ = H.raster(S)
    carried = np.clip(H.carry(body_img_u8.astype(np.float64), S), 0, 255).round().astype(np.uint8)
    ok = (tri_id >= 0) & strict_skin(head_img_u8) & (strict_skin(carried) if area is None else area)
    q = (10, 50, 90)
    return np.percentile(rgb_to_lab(head_img_u8[ok])[:, 0], q), np.percentile(rgb_to_lab(carried[ok])[:, 0], q)


def apply_skin_lab(img_u8, cov, shift, l_map=None):
    \"\"\"Lab offset (dL, da, db) on the head's skin texels (feathered 2 px), other texels kept: the whole head's skin
    (face, ears, neck) moves to the body skin's tone, its own shading and detail kept. l_map (head L median, body L
    median, scale) replaces the L offset by L' = body median + (L - head median) * scale.\"\"\"
    m = skin_mask(img_u8) & cov
    w = np.clip(ndimage.gaussian_filter(m.astype(np.float64), 1.0) * 1.5, 0, 1)
    lab = rgb_to_lab(img_u8)
    target = lab + np.asarray(shift)[None, None]
    if l_map is not None:
        hm, bm, k = l_map
        target[..., 0] = bm + (lab[..., 0] - hm) * k
    lab = lab + w[..., None] * (target - lab)
    return lab_to_rgb(lab), float(m.sum() / max(cov.sum(), 1))"""),
])
edit('l6_compose_head.py', [
    ("""elif mode == 'lab':
    shift = np.clip(blab - hlab, [-25, -15, -15], [25, 15, 15])
    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift)
    seam['lab_shift'] = [round(float(v), 2) for v in shift]""",
     """elif area is not None:
    # the skin is a ramp region: L median and spread (p10-p90) to the body face skin's, so the head skin falls in the
    # ramp's luminance range; a and b shifted too (the ramp sets the colour, this keeps the raw paint consistent)
    hq, bq = HL.face_skin_spread(H, graded, body, area)
    k = float(np.clip((bq[2] - bq[0]) / max(hq[2] - hq[0], 1e-3), 0.5, 1.5))
    shift = np.clip(blab - hlab, [-25, -15, -15], [25, 15, 15])
    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift, (float(hq[1]), float(bq[1]), k))
    seam.update(mode='ramp', lab_shift=[round(float(v), 2) for v in shift], l_scale=round(k, 3),
                l_p10_50_90_before={'head': r1(hq), 'body': r1(bq)})
elif mode == 'lab':
    shift = np.clip(blab - hlab, [-25, -15, -15], [25, 15, 15])
    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift)
    seam['lab_shift'] = [round(float(v), 2) for v in shift]"""),
])
