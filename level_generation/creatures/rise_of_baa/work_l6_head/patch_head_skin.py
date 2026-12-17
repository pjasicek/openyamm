"""One-off edit of l6_head_regions.py: head_split.json "head_skin" {hue_max, sat_min, val_min} replaces the skin
rule's colour selectors on the head (recruit: hair and face share hue, the hair is darker; the body rule's partial
selection left peach patches beside ramped brown ones)."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_head_regions.py')
t = p.read_text()
a = t[t.index("skin_hue_max = json.load("):t.index("\n\n\ndef hue_in")]
t = t.replace(a, "head_skin = json.load(open(HERE / 'scripts' / 'head_split.json')).get('head_skin')")
start = t.index("    if 'y' in reg:\n        sel &= (pos")
end = t.index("    if 'exclude_bones' in reg:")
new = """    if 'y' in reg:
        sel &= (pos[..., 1] >= reg['y'][0]) & (pos[..., 1] <= reg['y'][1])
    if 'skin' in reg['name'].lower() and head_skin is not None and skin_area is not None:
        # head_split.json "head_skin" {hue_max, sat_min, val_min}: on the head the skin region is every texel near
        # what the body build calls skin (its skin channel carried through the same triangles, grown 8 texels) that
        # the head paint shows as skin by these bounds, instead of the body rule's colour picks, which left peach
        # patches beside ramped ones (recruit: face and hair share hue 10-30, the hair is darker)
        near = ndimage.binary_dilation(skin_area, iterations=8)
        sel &= near & ((Hh <= head_skin['hue_max']) | (Hh >= 345)) & (Sa >= head_skin['sat_min'])
        sel &= (V >= head_skin['val_min']) & (V <= 0.98)
    else:
        if 'hue' in reg:
            sel &= hue_in(Hh, reg['hue'])
        if 'sat' in reg:
            sel &= (Sa >= reg['sat'][0]) & (Sa <= reg['sat'][1])
        if 'val' in reg:
            sel &= (V >= reg['val'][0]) & (V <= reg['val'][1])
        if 'skin' in reg['name'].lower() and skin_area is not None:
            # one skin across the neck: head texels the body build calls skin (its region carried through the same
            # triangles) that the head paint shows as skin join the skin region (hue capped at 30: blond and light
            # brown hair, hue 32-45, stays out)
            sel |= skin_area & HL.skin_mask((col * 255).round().astype(np.uint8)) & (Hh <= 30)
"""
t = t[:start] + new + t[end:]
p.write_text(t)
print('patched')
