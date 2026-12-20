"""Apply the druidess' fixed-triangle angle solve to the smooth regions of the new dress and portrait."""
import numpy as np
from pathlib import Path
import fairing,subprocess,sys,json
work=Path(__file__).resolve().parents[1]/'work'

def groups(tags):
    labels=tags.copy()
    labels[np.isin(tags,'Brow Face Neck Skin Arm Hand Nail'.split())]='Skin'
    labels[np.isin(tags,['Bodice','Sleeve','Skirt'])]='Gown'
    return labels

if __name__=='__main__':
    s=np.load(work/'surface.npz')
    v,t,g,sharp=[s[k] for k in ('v','tri','tag','sharp')]
    labels=groups(g)
    sections=json.loads((work/'sections.json').read_text())
    # Keep the original lid and lip loops of the pfem face. Work relative to the nose and pupils.
    head=v[:sections['skin_end']]
    x,y,z=head.T
    u=abs(x)
    def patch(cx,cz,w,h):
        return np.exp(-((u-cx)/w)**2-((z-cz)/h)**2)*np.clip((-y-12)/32,0,1)
    cheek=patch(44,1560,16,12)
    hollow=patch(39,1535,13,13)
    jaw=patch(45,1508,18,8)
    y-=2.75*cheek-1.75*hollow+1.54*patch(0,1580,8,15)+1.2*jaw
    x+=np.sign(x)*(1.55*jaw-.95*patch(21,1492,11,11))
    z+=2.35*cheek
    # Open the lids around the pupil and recess the return over the lash ridge.
    z+=(z-1581.4)*.13*np.clip((14-abs(z-1581.4))/6,0,1)*np.clip((20-abs(u-30))/6,0,1)*(y<-60)
    # Carry the entire lash, return and crease up, leaving the round pupil higher in the opening.
    eye=np.clip(1-((u-30)/15)**2,0,1)*np.clip((-y-55)/15,0,1)
    z+=1.29*eye*np.clip((z-1582.1)/3,0,1)*np.clip((1597-z)/6,0,1)
    for k in (371,1038):
        z[k:k+25]+=1.89
        z[k+25:k+73]+=.82*np.clip((1585-z[k+25:k+73])/4,0,1)
    y-=1.91*patch(37,1597,18,5)-.55*patch(36,1590,16,3)
    for i in [522,1189]:
        v[i-5:i+6,1]+=.85*np.sin(np.linspace(0,np.pi,11))
    # Take the smile out of the lip roll, bring the corners around the muzzle, leave a small dimple.
    x-=np.sign(x)*.62*patch(23,1519,9,7)
    y-=2.2*patch(23,1519,11,8)+1.15*patch(0,1513,12,4)
    z-=.68*patch(24,1520,9,6)
    y-=1.14*patch(0,1524,15,3.1)+1.58*patch(0,1514,15,3.4)+.94*patch(5,1529,2,5)
    z+=.58*patch(5,1527,2.4,2.4)-.24*patch(0,1527,2,2)
    for line in [list(range(588,598)),[588,*range(1255,1264)]]:
        v[line,2]=1519.57-.36*(v[line,0]/23.5)**2
        v[line[-1],1]+=.8
    # Give the rear hip fold ease over the seat, easing back to the waist and knee.
    for r in sections['skirt']:
        x,y,z=v[r].T
        v[r,1]+=10*np.exp(-((z-942)/147)**2-(x/107)**2)*np.clip(y/120,0,1)
    for name in ['Skin','Skin Hair','Gown','Stocking','Shoe','Underskirt','Veil','Roll','Veil inside','Lining','all','bells','returns','pleats']:
        mask=(labels==name) if name=='Veil inside' else np.isin(labels,name.split())
        if name=='all':
            mirror=dict(zip(sections['arm'],sections['mirror']))
            # Leave space for the lining to turn under at the elbow.
            ring=list(range(sections['forearm'],sections['forearm']+14))
            for r in (ring,[mirror[i] for i in ring]):
                v[r]=v[r]*.81+.19*v[r].mean(0)-[0,0,6]
            mask=np.isin(labels,['Skin','Hair','Gown','Stocking','Shoe','Underskirt','Veil','Roll','Veil inside','Lining'])
        if name=='bells':
            # Bend the cut after rounding the return. Move both sides of the cloth in the same space.
            for r in (sections['arm'],sections['mirror']):
                ids=r[len(sections['upper'][1])*7:sections['forearm']-sections['arm'][0]]
                x,y,z=v[ids].T
                a=np.arctan2((824-z)/290,(abs(x)-311)/79)
                blend=np.clip((1160-z)/360,0,1)
                b=np.sin(a)
                fold=blend*(8*np.cos(4*a+.48*blend)+2.5*np.sin(3*a))
                v[ids,0]+=np.sign(x)*(fold*np.cos(a)-blend*12*b*np.cos(a))
                v[ids,1]+=fold*b-57*np.clip((1060-z)/490,0,1)
            mask=np.isin(g,['Sleeve','Lining','Arm'])
        if name=='returns':
            # Leave clearance between the concealed upper forearm and the end of the sleeve lining.
            r=list(range(sections['forearm'],sections['forearm']+14))
            for rail in (r,[mirror[i] for i in r]):
                v[rail,2]-=5
            # Measure the turn-under against the forehead rail, stopping at the transition into the temples.
            head=v[:sections["head"]]
            fixed=[]
            forehead=v[sections['forehead']]
            base=forehead[:-1]
            d=np.diff(forehead,axis=0)
            for k in sections['fringe']:
                end=v[k]
                if end[0]>forehead[-1,0]:break
                foot=base+d*((d*(end-base)).sum(1)/(d*d).sum(1)).clip(0,1)[:,None]
                delta=end-foot
                dist=np.linalg.norm(delta,axis=1)
                j=dist.argmin()
                offset=delta[j]*(np.clip(dist[j],2.5,2.78)/dist[j]-1)
                offset[2]=np.clip(end[2]+offset[2],1616.5,1618.4)-end[2]
                if not end[0]:offset[0]=0
                right=np.linalg.norm(head-end*[-1,1,1],axis=1).argmin()
                fixed.extend([k,right])
                v[k]+=offset
                if right!=k:v[right]+=offset*[-1,1,1]
            mask=np.isin(g,['Arm','Lining','Underskirt','Stocking','Hair'])
        if name=='pleats':
            # Carry four crests down the bias from elbow to point. Fold the turned lining with the outer cloth.
            for j,r in enumerate(sections['bell'][1:-1],1):
                a=np.arange(len(r))*2*np.pi/len(r)
                depth=(5 if j==1 else 6.6)*np.cos(4*a+.54)
                motion=depth[:,None]*np.column_stack((np.cos(a),np.sin(a),np.zeros_like(a)))
                v[r]+=motion
                v[[mirror[i] for i in r]]+=motion*[-1,1,1]
            mask=np.isin(g,['Sleeve','Lining'])
        tri,parts=t[mask],labels[mask]
        free=np.setdiff1d(tri,t[np.isin(g,['Eye','Sole','Iris','Gold','Lash'])])
        if name=='bells':
            free=np.intersect1d(free,np.r_[sections['arm'],sections['mirror']])
        if name=='pleats':
            cut=np.concatenate(sections['bell'][1:-1])
            free=np.r_[cut,[mirror[k] for k in cut]]
        if name=='returns':
            free=np.intersect1d(free,np.r_[np.concatenate(sections['lining'][1:]),
                                           np.unique(t[np.isin(g,['Arm','Lining','Stocking','Hair'])])])
            free=np.setdiff1d(free,np.r_[t[np.isin(g,['Face','Shoe','Hand'])].ravel()])
        if name=='Skin Hair':
            free=np.intersect1d(free,np.unique(t[np.isin(t,t[labels=='Hair']).any(1)]))
        if name in ('Roll','Veil inside'):
            free=np.setdiff1d(free,t[labels=='Veil'])
        pairs=fairing.pairs(v,tri,parts,set(map(tuple,sharp)))
        for rep in range(4):
            stats=fairing.angles(v,tri,pairs)
            print(rep,stats,flush=True)
            if not any(a['over_35'] for a in stats.values()) or rep==3:break
            np.savez(work/'form.npz',v=v,tri=tri,tags=parts,sharp=sharp,free=free)
            subprocess.run([sys.executable,fairing.__file__,work/'form.npz',work/'fit.npy'],check=True,timeout=100)
            # The lining and thigh pull their shared rail in opposite directions at the last few edges.
            step=.5 if name=='returns' and rep>0 else 1.
            target=np.load(work/'fit.npy')[free]
            v[free]=(1-step)*v[free]+step*target
    np.save(work/'sculpt.npy',v)
