from pathlib import Path
import difflib,re,os
P=Path(__file__).resolve().parents[1]
src='assets_dev/worlds/mm7/models/actors.yml'
raw=(P.parents[2]/src).read_text()
def new(match):
    return match[0].replace('mm7_m438_forearm.glb','mm7_m438_forearm_astra.glb').replace('impact: 1.182','impact: 0.600')
s=re.sub(r'- descriptor: Zombie [ABC]\n  model: worlds/mm7/models/mm7_m438.glb[\s\S]*?node: Sword',new,raw)
assert s.count('mm7_m438_forearm_astra.glb')==3
assert s.count('impact: 0.600')==raw.count('impact: 0.600')+6
patch=P/'ready/actors_rows.patch'
diff=''.join(difflib.unified_diff(raw.splitlines(True),s.splitlines(True),'a/'+src,'b/'+src))
if os.environ.get('M438_REVIEW')=='stopB3':assert patch.read_text()==diff
else:patch.write_text(diff)
(P/'work/cand/cooked/worlds/mm7/models/actors.yml').write_text(s)
