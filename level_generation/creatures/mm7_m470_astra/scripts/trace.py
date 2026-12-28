"""Specialise the wave diagnostics for a built-in claw and plain LOD0. Originals stay read-only."""
from common import *
import subprocess
from posed import roles

def run(name,src,jobs):
    path=W/(name+'.py')
    path.write_text(src)
    with (OUT/(name+'.txt')).open('w') as f:
        for args in jobs:
            print(*args,file=f,flush=True)
            subprocess.run([sys.executable,str(path),*args],check=True,stdout=f)
    print(name,flush=True)

m=C/'opus_wave/motion_trace'
a=C/'opus_wave/attack_review'
start=f"import sys\nsys.path.insert(0,{str(m)!r})\nmodel={str(MODEL)!r}\nroles={roles!r}\n"
def trace(file): return start+(m/(file+'.py')).read_text()

def motion():
    src=trace('energy')
    run('energy',src.split('rows=[')[0]+"""rows=[('Ghoul NEW '+s,'',model,'Attack',s) for s in 'RL']
keep={}
"""+src.split('keep={}')[1].replace('keep[c]','keep[c+s]'),[[]])
    src=trace('arm_spin')
    src=src.split('old=')[0]+"""for clip in roles:
    lab=clip+sys.argv[1]
    g=G('',model)
    t,W=g.world(clip)
    """+src.split("g.world('Attack')\n    ")[1].replace('range(12,26)','range(1,len(t))')
    run('spin',src.replace('B_R_', "B_'+sys.argv[1]+'_"),[['R'],['L']])
    src=trace('cloth_motion')
    src=src[:src.index('main=next')]+"""main=j['meshes'][0]; """+src[src.index('P=[];JJ='):]
    src=src.split("report('mm7")[0].replace('g=G(m)','g=G(m,model)')
    run('cloth',src+"""for c in roles:
    report('Ghoul',c,lambda d:d.startswith('Hair'),'B_Spine2',['B_Head','B_Spine2'],'mane')
""",[[]])

def claws():
    src=(a/'energy.py').read_text()
    # Read FK at the actual sample times, including the denser sprint.
    src=src[:src.index('P=[pose(t)')]+f"""sys.path.insert(0,{str(m)!r})
from fk import G
ts,world=G('',str(D/g)).world(sys.argv[6])
times=ts
P=[{{i:world[n['name']][k] for i,n in enumerate(N)}} for k in range(len(ts))]
""" + src[src.index('Y=lambda v:'):]
    src=src[:src.index('jw,bw=')]+"""ix=np.flatnonzero(own==WN)
# The distal bone owns the tip. Use the farthest point along the extended digit.
tipl=(IB[JN.index(WN)]@np.r_[V[ix[V[ix,1].argmin()]],1])[:3]
ew=np.array([1.,0.,0.])
"""+src[src.index('rows=[]'):]
    src=src.replace('bt=Y((M@[*buttl,1])[:3])',"bt=pos(k,f'B_{S}_Hand')")
    src=src.replace('blade against','wrist to claw against').replace('cutting edge','local X')
    run('strike',src,[[P.name,MODEL.name,'-',s,str(f/30),'Attack','B_'+s+'_Finger22'] for s,f in [('R',19),('L',24)]])
    src=(a/'arm_in_body.py').read_text()
    src=src.split('src=open')[0]+f"""src=open({str(W/'strike.py')!r}).read().split("rows=[]")[0]
clip,side,imp=sys.argv[1:]
sys.argv=['x',{P.name!r},{MODEL.name!r},'-',side,imp,clip,'B_'+side+'_Finger22']
exec(src)
"""+src[src.index('F=[];off='):]
    src=src[:src.index("    M=P[k][nm['Staff']")] + """    M=P[k][nm[WN]]
    T_,B_=Y((M@[*tipl,1])[:3]),ha
""" + src[src.index("    dd="):]
    src=src.replace("w('Staff')","w(WN)").replace("arm=isin('R_UpperArm','R_Forearm','R_Hand')","arm=armm")
    src=src.replace("rel(k,'B_R_ForearmTwist','B_R_Hand')","np.degrees(np.arccos(np.clip(fb@Y(-rot(k,'B_R_Hand')[:,1]),-1,1)))")
    src=src.replace('B_R_',"B_'+side+'_").replace('6 cm','9 cm')
    src=src.replace('    M=P[k][nm[WN]]',"""    if inn.any():
        # On continuous skin a subset of torso triangles is open. Check the actual edges.
        sys.path.insert(0,str(D.parent/'scripts'))
        from check import torso,legs,part,fast
        targets=torso|legs[side]
        faces=F[targets[F].all(1)]
        samples=X[a][inn]
        gap,hit=fast.nearest(samples,X,faces,.35)
        assert np.all(hit>=0)
        af=F[a[F].all(1)]
        crossing=fast.pierce(X,fast.edges(af),X,faces).sum()+fast.pierce(X,fast.edges(faces),X,af).sum()
        print('centroid',k,sorted(set(part[a][inn].tolist())),sorted(set(part[tf[i[inn],0]].tolist())),
              'crossings',crossing,'of',len(samples),'min_gap_mm',round(float(np.min(abs(gap)))*1000,3))
    M=P[k][nm[WN]]""")
    src=src.replace('*30 if k else 0','*round(1/times[1]) if k else 0')
    run('arm',src,[[clip,s,str(f/30)] for clip in roles for s,f in [('R',19),('L',24)]])
if __name__=='__main__':
    motion()
    claws()
