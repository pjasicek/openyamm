#!/usr/bin/env python3
"""Crossbowman (lane L6b): one review GLB per tier from a body GLB and the tier's attachments, as the bindings attach
them (rise_of_baa/scripts/rob_review_viewer.py's bake_skin: that skin's materials with the region ramps baked; and
attach_prop: each attachment rigid on its joint, merged into the skinned LOD0). The attachments per tier are TIERS
below (only files that exist are taken).
Usage: xb_viewer.py <body glb> <out dir> [tiers, default abc] [--suffix _candidate]
Prints the written files."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'level_generation' / 'creatures' / 'rise_of_baa' / 'scripts'))
import rob_review_viewer as rv  # noqa: E402

E = HERE / 'export'
TIERS = {
    'a': [('crossbow', 'Bow'), ('helm_a', 'B_Head')],
    'b': [('crossbow', 'Bow'), ('helm_b', 'B_Head'), ('shield_b', 'Socket_Shield')],  # socket: corpse_fix.sh
    'c': [('crossbow', 'Bow'), ('helm_c', 'B_Head'), ('pltop_l_c', 'B_L_Clavicle'), ('pltop_r_c', 'B_R_Clavicle')],
}


def attachments(t):
    out = []
    for part, joint in TIERS[t]:
        p = E / f'rob_crossbowman_{part}.glb'
        if p.exists():
            out.append((p, joint))
    return out


if __name__ == '__main__':
    body, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    tiers = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 'abc'
    suffix = sys.argv[sys.argv.index('--suffix') + 1] if '--suffix' in sys.argv else ''
    outdir.mkdir(parents=True, exist_ok=True)
    doc, binary = rv.read_glb(body)
    for t in tiers:
        out = outdir / f'rob_crossbowman_{t}{suffix}.glb'
        rv.bake_skin(doc, binary, f'rob_crossbowman_{t}', out)
        for p, joint in attachments(t):
            rv.attach_prop(out, p, joint)
        print('VIEWERGLB', out, [p.name for p, _ in attachments(t)])
