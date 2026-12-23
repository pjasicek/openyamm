import bpy, numpy as np, gzip, os, json
from pathlib import Path
P=Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P/'work/body.blend')); me=bpy.data.objects['Body'].data; co=np.array([v.co[:] for v in me.vertices]); ez=json.loads((P/'work/body_joints.json').read_text())['eye.L'][0][2]
w=np.zeros(len(co))
for l in gzip.open(Path(os.environ['BLENDER_USER_EXTENSIONS'])/'blender_org/mpfb/data/targets/ears/l-ear-trans-up.target.gz','rt'):
    if l[0]!='#' and l.strip():
        i,*d=l.split()
        if int(i)<len(co): w[int(i)]=np.linalg.norm([float(x) for x in d])
w/=w.max(); i=np.nonzero(w>.02)[0]; print(len(i), np.histogram(w[i],10)[0])
for t in np.linspace(-.07,.06,14):
    m=i[np.abs(co[i,2]-ez-t)<.005]
    if len(m): print(round(t,3), len(m), 'x',co[m,0].min().round(3),co[m,0].max().round(3),'y',co[m,1].min().round(3),co[m,1].max().round(3),'w',w[m].min().round(2),w[m].max().round(2))
