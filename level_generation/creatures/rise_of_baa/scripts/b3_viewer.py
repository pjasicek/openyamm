#!/usr/bin/env python3
"""Lane B3 (T2R): rebuild a family's review viewer (<project>/review/viewer/) from its project export (the R
candidate), as t2r_viewer.py, but with the project's own viewer copy scripts/rob_review_viewer_<family>.py when it has
one (the drake's lifts the head focus by Fly's root offset). The composite row (viewer/families.json) is not touched.
Tiers in the rebuilt viewer are rob_<family>_<t> (candidate), the installed ones were rob_<family>_<t>_installed.

    b3_viewer.py <family id> [...]"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CREATURES = HERE.parents[1]
sys.path.insert(0, str(HERE))
import rob_review_viewer as SHARED  # noqa: E402

rows = {r['id']: r for r in json.loads((SHARED.ROB / 'viewer/families.json').read_text())['families']}
for fid in sys.argv[1:]:
    own = CREATURES / f'rob_{fid}_claude' / 'scripts' / f'rob_review_viewer_{fid}.py'
    mod = SHARED
    if own.exists():
        spec = importlib.util.spec_from_file_location(f'rob_review_viewer_{fid}', own)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        print('viewer copy', own)
    row = dict(rows[fid])
    # the cameras of the before shots: focuses from the T export (work/before_t2r/rob_<f>_t.glb), so before/after
    # sheets compare the same framing (a split head primitive moved the guessed head focus onto the chest: zombie)
    t_export = CREATURES / f'rob_{fid}_claude' / 'work' / 'before_t2r' / f'rob_{fid}_t.glb'
    if 'viewer_focuses' not in row and t_export.exists():
        tdoc, tbin = SHARED.read_glb(t_export)
        row['viewer_focuses'] = SHARED.focuses(tdoc, tbin, row.get('head_lift'))
        print('focuses of', t_export.name, row['viewer_focuses'])
    own_fx = CREATURES / f'rob_{fid}_claude' / 'scripts' / 'b3_viewer_focuses.json'
    if own_fx.exists():   # e.g. the rearing dragon's head from its posed skeleton (b3_pose_focus.py)
        extra = {k: v for k, v in json.loads(own_fx.read_text()).items() if k != 'comment'}
        row['viewer_focuses'] = dict(row.get('viewer_focuses') or SHARED.focuses(*SHARED.read_glb(
            CREATURES / f'rob_{fid}_claude' / 'export' / f'rob_{fid}.glb'), row.get('head_lift')), **extra)
        print('focuses from', own_fx.name, extra)
    row['installed'] = False
    row['status'] = 'candidate'
    mod.build(row)
    # the split head primitive is its own three.js SkinnedMesh; its bind-pose bounding sphere does not follow the
    # skinned pose, so close head shots frustum-culled the head (zombie): no frustum culling in this viewer
    js_path = CREATURES / row['dir'] / 'review' / 'viewer' / 'review.js'
    js = js_path.read_text()
    if 'frustumCulled=false' not in js:
        js = js.replace('model=gltf.scene;model.animations', 'model=gltf.scene;model.traverse(o=>{if(o.isMesh)o.frustumCulled=false;});model.animations', 1)
        assert 'frustumCulled=false' in js, 'model load line not found in review.js'
        js_path.write_text(js)
        print('frustum culling off', js_path)
