"""Lane V-L's landmarks for V-O's Vharakesh generator (lanes/V-L.md, "Contract with V-O").

V-O's gen.py calls, on its finished structure list:

    sys.path.insert(0, str(HERE / 'landmarks'))
    import hook as vl_landmarks
    things = vl_landmarks.apply(things, base=str(HERE))

`apply` drops V-O's shells whose ids a V-L row names (`id` and `replaces`) and adds every built V-L landmark (a GLB
in landmarks/out) at its row's cell and turn. A row whose GLB is not built yet keeps V-O's shell.
`footprints(margin)` gives each landmark's turned outline in cells, for V-O's flattening and scatter keep-out.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import registry  # noqa: E402


def apply(things, base=None, groups=registry.GROUPS):
    built = [r for r in registry.rows(groups) if (registry.OUT / r['glb']).exists()]
    drop = {r['id'] for r in built} | {i for r in built for i in r['replaces']}
    out = [t for t in things if t.get('id') not in drop]
    by_id = {t.get('id'): t for t in things}
    for r in built:
        s = registry.structure(r, base)
        # V-O's door logic and state on the shell carry over (D14's seal until Kill the Ship, hidden twins).
        shell = by_id.get(r['id'], {})
        for k in ('condition', 'locked_text', 'effects', 'hidden'):
            if k in shell and k not in s:
                s[k] = shell[k]
        out.append(s)
    return out


def footprints(margin=0.5, groups=registry.GROUPS):
    return {r['id']: registry.footprint(r, margin) for r in registry.rows(groups) if (registry.OUT / r['glb']).exists()}


if __name__ == '__main__':
    import json
    print(json.dumps({'structures': apply([]), 'footprints': footprints()}, indent=1))
