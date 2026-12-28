"""far_parts.py [gain]: how much of the picture each body part covers and how bright it is, per far level against LOD0 (front and back, 220 px, that part alone). gain: writes the missing brightness into far_gain.json, which far_bake.py puts on the base colour."""
import json
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus/scripts')
from far_view import *
at,N_,JX,SWJ=poser(('Standing',)); R,p=at('Standing',0); PN=np.load(P/'work/frozen/body.npz')['parts'].astype(str); MP=dict(Chestbone='Spine',Lumbar='Spine',Neck='Spine',Back='Spine',Pad='Spine',Finger='Hand',Carpus='Hand',Palm='Hand',Mitt='Hand',Thumb='Hand',Toe='Foot',Ulna='Fore',Radius='Fore',Forearm='Fore',Tibia='Shin',Fibula='Shin',Eye='Skull',Teeth='Skull',Cheek='Skull',Dark='Skull')
res={}
for l in (0,1,2,3):
    ms=level(l); res[l]={}
    for az in (0,180):
        full=[pose(x,R,p,JX,SWJ) for x in ms]; # per part: other parts black glow? draw visible pixels by part id: colour textures replaced
        for i,m in enumerate(ms[:-1]):
            lab=np.array([MP.get(x.split('.')[0],x.split('.')[0]) if not x.startswith('Meta.') else ('Foot' if 'toe' in x else 'Hand') for x in (PN[m[7]] if l==0 else np.load(O/f'geo_{l}.npz')['lab'].astype(str))])
            for q in np.unique(lab):
                k=lab==q; mm=[m[0],m[1][k],None,m[3][k],m[4],m[5],m[6],None]; a,c=picture([mm],[(full[i][0],full[i][1][k])],az,0,np.array([p[0][0],p[0][1],.85]),2.1,220,3,bg=(0,0,0)); e=res[l].setdefault(q,[0,0]); e[0]+=a.sum()/3; e[1]+=c.sum()
for q in res[0]: print(q.ljust(10),' '.join(f'LOD{l} cover {res[l][q][1]/res[0][q][1]:.2f} light {res[l][q][0]/res[l][q][1]/(res[0][q][0]/res[0][q][1]):.2f} |' for l in (1,2,3) if q in res[l]))

if 'gain' in sys.argv:
    g_ = P / 'scripts/far_gain.json'; old = json.loads(g_.read_text()) if g_.exists() else {}
    for l in (1, 2, 3):
        for q in res[l]:
            if q in res[0]: o = old.setdefault(str(l), {}); o[q] = round(float(np.clip(o.get(q, 1.) / (res[l][q][0] / res[l][q][1] / (res[0][q][0] / res[0][q][1])), .85, 1.6)), 3)
    g_.write_text(json.dumps(old, indent=1)); print(old)
