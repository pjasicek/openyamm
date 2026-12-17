"""Run several rider rig stages in ONE Blender process (one heavy slot): B.sh run_rider.py <stage> [<stage> ...]
Stages, in pipeline order ('mpfb' must come first in its process: the extension is imported before any file loads):
  mpfb    mpfb_hands_wr.py -> work/mpfb_hands_v1.blend, work/mpfb_hands_v1.json (relaxed MPFB hands)
  source  source_rest.py on anim_library/humanoid_set/1Hand.glb -> work/source_rest.json
  prep    rider_prep.py -> work/rider_dump_v1.npz, review/rider_v1/prep_*.png
  rig     rider_rig.py -> work/rider_rig_stage1.blend (skeleton, hands, weights, Sword socket)
  pose    rider_pose.py -> work/rider_rig_v1.blend, export/check/rider_v1_check.glb (scimitar, fist, carry pose)
  shots   rider_shots.py -> review/rider_v1/*.png
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
stages = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
PLAN = {
    'mpfb': ('mpfb_hands_wr.py', []),
    'source': ('source_rest.py', [os.path.join(REPO, 'anim_library', 'humanoid_set', '1Hand.glb')]),
    'prep': ('rider_prep.py', []),
    'rig': ('rider_rig.py', []),
    'pose': ('rider_pose.py', []),
    'shots': ('rider_shots.py', []),
}
for st in stages:
    script, args = PLAN[st]
    print('STAGE', st, script)
    sys.argv = ['blender', '--'] + args
    runpy.run_path(os.path.join(HERE, script), run_name='__main__')
print('ALLDONE', ' '.join(stages))
