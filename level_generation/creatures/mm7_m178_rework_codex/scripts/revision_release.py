"""Choose the smallest tested follow-through that clears both the native floor and the detailed posed meshes."""
from revision_common import *
import subprocess
diagnostics=[]
for end,fade,outward in [(1.120,.093,0),(1.205,.110,12),(1.270,.155,21),(1.31,.155,32),(1.23,.118,36),(1.26,.15,45)]:
    profile=dict(end=end,fade=fade,outward=outward);save(W/'trial-profile.json',profile)
    def run(script,*args):subprocess.run([sys.executable,ROOT/'scripts'/script,*args],check=True)
    run('revision_arms.py',W/'trial-profile.json');run('revision_floorcheck.py')
    floor=json.loads((W/'floorcheck.json').read_text())
    row=dict(profile=profile,floor=floor);diagnostics.append(row)
    if floor['Attack']['floor_mm']>=-2:
        out=W/'attack-final.json'
        subprocess.run([REPO/'tools/run_creature_blender.sh',str((ROOT/'scripts/posed.py').relative_to(REPO)),'after',W/'arms.glb',out,'--attack-only'],check=True)
        cross=json.loads(out.read_text())['Attack'];assert len(cross)==8
        row['pairs']={name:{k:z['pairs'] for k,z in pairs.items()} for name,pairs in cross.items()}
        if not any(cross.values()):
            run('revision_rigcheck.py',W/'arms.glb')
            save(V/'release-profile.json',profile);save(V/'release-trials.json',diagnostics)
            print('Selected',profile,flush=True);break
    print(row,flush=True);save(V/'release-trials.json',diagnostics)
else:raise RuntimeError('No tested follow-through cleared both the mesh and floor')
