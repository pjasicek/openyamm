"""Run several wolf raider stages in ONE Blender process (one heavy slot): B.sh run_wr.py <stage> [<stage> ...]
Stages, in pipeline order:
  groups    groups_wr.py on work/clean_v0.blend -> work/groups_v1.json, review/groups_v1_*.png, review/audit_v1_*.png
  clean     clean_wr.py twice: work/clean_v1_keep.blend (labels only), work/clean_v1.blend (wolf interior faces deleted)
  interior  interior_regions_wr.py on clean_v1_keep -> work/interior_v1.json, review/interior_v1_*.png
  fit       fit_wr.py on work/clean_v1<CLEAN_SUFFIX>.blend -> work/fit_v1.blend, work/fit_v1.json, review/fit_v1_*.png
  rig       rig_wr.py -> work/wolf_rig_v1.blend, work/rig_v1.json
  clips     clips_wr.py -> work/wolf_anim_v1.blend, work/clips_v1.json, work/wolf_anim_v1_check.glb, review renders
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wr_common as W  # noqa: E402

stages = W.args()
# The saddle horn goes on the saddle's bone (Bone35, with the rider and the rider's hand on it), not on the neck
# (Bone26) its vote picks: in the MM9 clips Bone33/35/32 never turn against each other (clips_v1.json
# spine_local_rotation_max_deg), so the saddle, blanket and rider move as one; the neck does not.
os.environ.setdefault('TACK_BONES', '2:Bone35')
work = lambda *a: W.p('work', *a)  # noqa: E731
CLEAN = work('clean_v1' + os.environ.get('CLEAN_SUFFIX', '') + '.blend')
PLAN = {
    'groups': [('groups_wr.py', [work('clean_v0.blend'), 'v1'])],
    'clean': [('clean_wr.py', [work('clean_v0.blend'), work('groups_v1.json'), work('clean_v1_keep.blend'), '0']),
              ('clean_wr.py', [work('clean_v0.blend'), work('groups_v1.json'), work('clean_v1.blend'), '1'])],
    'interior': [('interior_regions_wr.py', [work('clean_v1_keep.blend'), 'v1'])],
    'fit': [('fit_wr.py', [W.MM9_RIG, CLEAN, work('fit_v1.blend'), work('fit_v1.json')])],
    'rig': [('rig_wr.py', [work('fit_v1.blend'), work('groups_v1.json'), work('wolf_rig_v1.blend'),
                           work('rig_v1.json')])],
    'clips': [('clips_wr.py', [work('wolf_rig_v1.blend'), work('wolf_anim_v1.blend'), work('clips_v1.json'),
                               work('wolf_anim_v1_check.glb')])],
}
for st in stages:
    for script, args in PLAN[st]:
        print('STAGE', st, script, ' '.join(os.path.relpath(a, W.N) if a.startswith(W.N) else a for a in args))
        sys.argv = ['blender', '--'] + args
        runpy.run_path(os.path.join(HERE, script), run_name='__main__')
print('ALLDONE', ' '.join(stages))
