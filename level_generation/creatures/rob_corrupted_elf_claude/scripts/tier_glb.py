"""One tier's geometry of the Corrupted Elf GLB, for the shared gates (they read every primitive and know nothing of
KHR_materials_variants, so B's hood, C's hood and cloak and A's hair cap would all be on every tier at once): every
primitive that this tier maps to Elf_Hidden (another tier's part, or A's hidden old hair shell) is removed from every
mesh (LODs and shadow meshes), and the tier's materials become the defaults. Accessors stay (unused ones are harmless).

Usage: tier_glb.py <in glb> <out glb> <tier a|b|c>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

SRC, OUT, TIER = sys.argv[1:4]
g = Glb(SRC)
doc = g.doc
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
vi = next(i for i, v in enumerate(variants) if v.endswith('_' + TIER))
mats = doc['materials']
removed, kept = 0, 0
for mesh in doc['meshes']:
    new = []
    for pr in mesh['primitives']:
        mat = pr.get('material')
        for m in pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
            if vi in m['variants']:
                mat = m['material']
        if mat is not None and mats[mat]['name'].startswith('Elf_Hidden'):
            removed += 1
            continue
        if mat is not None:
            pr['material'] = mat
        new.append(pr)
        kept += 1
    mesh['primitives'] = new
g.save(OUT)
print(f'tier {TIER}: primitives kept {kept}, removed {removed} -> {OUT}')
