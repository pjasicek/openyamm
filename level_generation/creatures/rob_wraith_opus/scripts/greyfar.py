"""greyfar.py <out.png> <levels>: grey picture of far meshes, rows = level x look"""
import sys
from draw import *;from parts import W
from grey import COL
from PIL import Image
rows=[]
for l in sys.argv[2]:
    q=np.load(W/(f'wmesh{l}.npz' if l<'4' else f'wshadow{l}.npz'));r=[]
    for t in 'abc':
        k=np.array([t in x for x in q['wear']])&(q['map']!='vee');m=q['m'][k];c=np.array([COL.get(x,(.85,.85,.85) if 'air' in x else (.1,.1,.1) if x=='Socket' else (.5,.6,.55) if x in('Wrap','Skirt','LSleeve','RSleeve') else (.7,.65,.6)) for x in m]);S=soup([dict(v=q['v'],f=q['f'][k],n=q['n'][q['f'][k]],uv=np.zeros((k.sum(),3,2)),tex=WHITE,tint=c)]);r+=[shoot(S,a,10,(0,0,1.45),.85,430) for a in (25,150)]
    rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows)).save(sys.argv[1])
