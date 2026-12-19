"""Lighter LOD2/LOD3 for the finished model: rebuild only these two levels from the installed GLB, bake, score.
far6.py <name> <body2> <head2> <body3> <head3> <fist3> [build]   shares of LOD0's body (7,798) and head (4,202) triangles;
fist3: LOD3's fist is kept from a body of this many triangles (0: off). build: geometry only. Run with lod_repair_claude/venv through heavy.sh. Writes work/s6/<name>/; export/ and the installed files stay as they are."""
import json,shutil,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
house=P.parent/'lod_repair_claude/scripts'
sys.path[:0]=[str(P/'scripts'),str(house)]
only='build' in sys.argv
name,*share=[a for a in sys.argv[1:] if a!='build']
body2,head2,body3,head3,fist3=map(float,share)
out=P/'work/s6'/name
out.mkdir(parents=True,exist_ok=True)
source=P/'work/s6/source.glb'
import reduce as r
BODY,HEAD=7798,4202
far=lambda target,full,a,b:abs(target/full-a)<abs(target/full-b)      # LOD2, else LOD3
r.cloth_share=lambda t:.34*body2/.35 if far(t,BODY,body2,body3) else .21*body3/.20
r.head_budget=lambda t:HEAD*(head2 if far(t,HEAD,body2,body3) else head3)
r.symbol_budget=lambda n,t:n if far(t,BODY,body2,body3) else n*.5
r.fist_budget=lambda t:0 if far(t,BODY,body2,body3) else fist3
r.MIN_BODY=150
r.LONGEST=.14     # about 5 px at LOD3's largest size
r.FOLD=.3         # never past a right angle; the score below judges the look
built=out/'built.glb'
sys.argv=['build_lods.py',str(source),'Cleric',str(built),f'2:{body2},3:{body3}']
r.lod.main()
import numpy as np
doc,buf=r.lod.read_glb(built)
pts=r.lod.floats(doc,buf,doc['meshes'][doc['meshes'][0]['extras']['openyamm_lods'][2]]['primitives'][0]['attributes']['POSITION'])
q=r.grasp(pts); q=q[(np.hypot(q[:,1],q[:,2])<40)&(abs(q[:,0])<45)]
az=np.sort(np.degrees(np.arctan2(q[:,1],q[:,2])))
print('GRIP gap',round(np.diff(np.r_[az,az[0]+360]).max(),1))
if only:sys.exit()
def tool(script,*args):subprocess.run([sys.executable,house/(script+'.py'),*map(str,args)],check=True)
tool('unwrap_lods',built,'Cleric',out/'bake','2:512,3:256')
tool('transfer_textures',built,'Cleric',out/'bake')
import far_maps
read=far_maps.read_glb
far_maps.read_glb=lambda path:read(built if path==P/'work/reduced.glb' else path)
bake=far_maps.balance(out,out/'means.json',separate_buckle=True)
model=out/'cleric.glb'
tool('apply_bake',built,'Cleric',bake,model,'2,3')
tool('verify_far_only',source,model)
subprocess.run([house/'audit.sh',out/'audit',model],check=True)
print('SCORES',name,(out/'audit/scores.tsv').read_text())
