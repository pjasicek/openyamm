#!/usr/bin/env python3
"""Gate: no MM9 decoration model has coplanar overlay triangles that z-fight inside it.

For every mesh of every model (each LOD on its own), the overlap area of triangle pairs that lie within 0.3 engine
units of one plane, overlap and are drawn from the same side, divided by the mesh's area, must stay under 1 % (the
review's threshold, output/pins_fb/p11_20261217/mm9_geometry_findings.md F4 (a)). Engine units come from the
model's bindings in worlds/mm9/models/ (the smallest scale), 81.7 per metre without one. The measure and the fix are
in glb_overlay_zfight.py; fix_glb_overlay_zfight.py repairs a source GLB.

    check_glb_overlay_zfight.py                    # installed MM9 decorations (assets_dev/worlds/mm9/models)
    check_glb_overlay_zfight.py <glb>... [--all]   # given models; --all lists every model, not only failures
    check_glb_overlay_zfight.py --threshold 0.01 --json out.json

Exit 1 when a model is at or over the threshold. EXEMPT lists the models the fix cannot repair, with the reason; they
are printed on every run.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb_overlay_zfight as zf  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
# Models the fix cannot repair without changing their look; each is reported on every run, never silently passed.
EXEMPT = {
    # A fan of five playing cards 0.2 units tall in all (binding height 0.2): the card tops lie 0.03-0.04 units apart,
    # there is no room for a 0.5-unit gap inside the model's box, and no card top is wholly covered.
    'mm9_deco_cards.glb': 'flat card fan 0.2 units tall, no room for the gap',
    # A key lying flat, 1.3 units tall at its smaller binding: its head and bit plates sit 0.05-0.19 units over the
    # shank, the gap fits on neither side, and pushing the shank in undoes itself (more overlap, the fix's rule).
    'mm9_deco_key2.glb': 'flat key 1.3 units tall, plates 0.05-0.19 units apart, no room for the gap',
}
MANIFESTS = [ROOT / 'assets_dev/worlds/mm9/models' / n for n in ('indoor_decorations.yml', 'decorations.yml')]


def model_key(path):
    """worlds/mm9/models/<name>.glb for a source or runtime copy."""
    return f'worlds/mm9/models/{Path(path).name}'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('models', nargs='*', type=Path)
    parser.add_argument('--threshold', type=float, default=zf.GATE_SHARE, help='largest allowed share (0.01 = 1 %%)')
    parser.add_argument('--gap', type=float, default=zf.DETECT_GAP_UNITS, help='coplanar tolerance, engine units')
    parser.add_argument('--all', action='store_true', help='print every model')
    parser.add_argument('--json', type=Path, help='write every result to this file')
    args = parser.parse_args()
    models = args.models or sorted((ROOT / 'assets_dev/worlds/mm9/models').glob('mm9_deco_*.glb'))
    heights = zf.binding_heights(MANIFESTS)
    results = {}
    failing = 0
    for path in models:
        document, binary = zf.read_glb(path)
        scale = zf.units_per_metre_for(document, binary, heights.get(model_key(path), []))
        meshes = zf.measure(document, binary, scale, args.gap)
        share = max((m['share'] for m in meshes), default=0.0)
        pairs = sum(m['pairs'] for m in meshes)
        results[path.name] = {'share': round(share, 4), 'pairs': pairs, 'units_per_metre': round(scale, 2),
                              'meshes': meshes}
        exempt = EXEMPT.get(path.name)
        bad = share >= args.threshold and not exempt
        failing += bad
        if bad or args.all or exempt:
            label = 'FAIL' if bad else 'EXEMPT' if exempt else 'ok'
            print(f"{label:6s} {path.name:48s} share {share:.3f} pairs {pairs:5d} units/m {scale:.1f}"
                  + (f' ({exempt})' if exempt else ''))
    if args.json:
        args.json.write_text(json.dumps(results, indent=1))
    print(f'{len(models)} models, {failing} at or over {args.threshold:.3f} (gap {args.gap} units)')
    sys.exit(1 if failing else 0)


if __name__ == '__main__':
    main()
