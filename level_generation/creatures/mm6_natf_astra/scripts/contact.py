"""Every keyed frame of GLB playback. Distances in mm. Blade, shield, and arms checked on the actual mesh."""
from stage import *
import sys,csv
s=Stage()
from scipy.spatial import cKDTree
L=s.labels
def topo(f,sel):
    q=f[sel[f].all(1)]
    return np.flatnonzero(sel),q,edges(q)
def gap(v,a,b,trees):
    # Upper bound on separation, tightened with both sets of vertex-to-face queries.
    bound=cKDTree(v[a[0]]).query(v[b[0]])[0].min()+.00001
    def one(first,second):
        indices,q,e=first
        ix,_,edges2=second
        c=v[indices]
        mn,mx=c.min(0),c.max(0)
        def far(x):return np.any((x>mx+bound)|(x<mn-bound),axis=1)
        close=ix[~far(v[ix])]
        if id(q) not in trees:trees[id(q)]=Tree(v,q)
        tree=trees[id(q)]
        d=tree.near(v[close],bound)[0].min() if len(close) else bound
        i,j=edges2.T
        mask=~np.any(((v[i]<mn)&(v[j]<mn))|((v[i]>mx)&(v[j]>mx)),axis=1)
        if not mask.any():return d,0
        start=v[i[mask]]
        t=tree.ray(start,v[j[mask]]-start,1.)[0]
        return d,np.isfinite(t).sum()
    da,m=one(a,b);db,n=one(b,a)
    return min(da,db)*1000,int(m+n)
def belongs(k,prefixes):
    return np.array([n.startswith(tuple('B_'+k+'_'+p for p in prefixes)) for n in s.own])
arm={k:belongs(k,('UpperArm','Hand','Finger','Forearm')) for k in 'LR'}
ha={k:belongs(k,('Hand','Finger')) for k in 'LR'}
fa={k:belongs(k,('Forearm',)) for k in 'LR'}
core=~(arm['L']|arm['R']|(np.char.startswith(L,'Cap')))
body=core&~(np.char.startswith(L,'HipFur'))&~(L=='Loin')
head=s.own=='B_Head'
# The side cloth hangs from the belt under the pelt: its two upper rows (form.py, rows t=0 and .25 of Panel.L) are sewn there and lie inside the fur on purpose. Only these points are exempt, by name.
g_=np.load(P/'work/rig.npz',allow_pickle=True); k_=np.flatnonzero(g_['part']==list(g_['parts']).index('Panel.L')); assert len(k_)==132
row_=np.tile(np.repeat(np.arange(6),11),2); q_=(g_['v'][k_[row_<2]]@C)*(np.ptp(s.v[:,1])/np.ptp((g_['v'][np.unique(g_['f'])]@C)[:,1]))
sewn=np.zeros(len(L),bool); pl_=np.flatnonzero(L=='Panel.L'); d_=cKDTree(q_).query(np.asarray(s.v,float)[pl_,:3])[0]; sewn[pl_[d_<2e-4]]=True
print('Panel.L: points',len(pl_),'of them sewn under belt and pelt (exempt)',int(sewn.sum()))
def depth(v,a,b,trees):
    """how deep one part lies in the other, mm: on every edge that passes through the other surface, the points behind that surface, measured to its nearest point; a point whose nearest point is the free edge of an open surface lies beside it, not behind it (offset more than 45 degrees off the normal), and does not count"""
    def one(first,second):
        q,e=first[1],first[2]; f=second[1]; c=v[second[0]]; A,B=v[e[:,0]],v[e[:,1]]; k=(np.maximum(A,B)>c.min(0)).all(1)&(np.minimum(A,B)<c.max(0)).all(1); A,B=A[k],B[k]
        if not len(A): return 0.
        if id(f) not in trees: trees[id(f)]=Tree(v,f)
        t=trees[id(f)]; deep=0.
        for x,y in ((A,B),(B,A)):                      # from each end to the first surface it meets
            h,i=t.ray(x,y-x,1.)[:2]; o=np.flatnonzero(np.isfinite(h)&(h<1))
            if not len(o): continue
            n=t.fn[i[o]]; into=((y[o]-x[o])*n).sum(1)<0; o=o[into]; h_=h[o]     # going in
            for w in np.linspace(.15,1,6): p=x[o]+(y[o]-x[o])*(h_+(1-h_)*w)[:,None]; d,_,near,_,nn=t.near(p,.05); ins=(-((p-near)*nn).sum(1)>.7*d)&(d<.049); deep=max(deep,float(d[ins].max()) if ins.any() else 0.)
        return deep
    return round(1000*max(one(a,b),one(b,a)),2)
def clip(name):
    s.load(name)
    mesh=np.r_[s.f,s.props['LeafShield'][1]+len(L),s.props['ForearmBlade'][1]+len(L)+len(s.props['LeafShield'][0])]
    lab=np.r_[L,s.props['LeafShield'][3],s.props['ForearmBlade'][3]]
    pad=lambda a:np.r_[a,np.zeros(len(lab)-len(a),bool)]
    tests={
        'shield': (np.isin(lab,['Green','Tan','Hide','Rib']),pad(core|arm['R']|arm['L'])),
        'blade': (np.isin(lab,['Ivory','Pommel','Ring']),pad(core|arm['L']|ha['R'])),
        'props':(np.isin(lab,['Green','Tan','Hide','Rib','Grip','Hook','Mount','Tab','Stitch']),np.isin(lab,['Ivory','Ring','Pommel'])),
        'grip':(lab=='Grip',pad(ha['L'])),
        'fixtures': (np.isin(lab,['Mount','Grip','Hook','Tab','Stitch']),pad(core|arm['R'])),
        'Rhand':(pad(ha['R']),pad(core|arm['L'])),
        'Lhand':(pad(ha['L']),pad(core|arm['R'])),
        'Rhead':(pad(ha['R']|fa['R']),pad(head)),
        'Lhead':(pad(ha['L']|fa['L']),pad(head)),
        'panel':(pad(np.char.startswith(L,'HipFur')),pad((L=='Panel.L')&~sewn)),
        'panel_sewn':(pad(np.char.startswith(L,'HipFur')),pad(L=='Panel.L')),
        'cloth':(pad(np.isin(L,['Loin','LoinInside'])),pad(np.isin(L,['Skin','Lining','Panel.L','HipCord.R','Edging.L']))),
    }
    for k in 'LR':
        tests[k+'forearm']=pad(fa[k]),pad(core)
        origin=s.v[:,:3]
        sh=(np.linalg.inv(s.ib[s.names.index(f'B_{k}_UpperArm')]))[:3,3]
        elbow=(np.linalg.inv(s.ib[s.names.index(f'B_{k}_Forearm')]))[:3,3]
        distal=(origin-sh)@un(elbow-sh)>.09
        tests[k+'upper']=pad(belongs(k,['UpperArm'])&distal&(L=='Skin')),pad(core)
    cache={}
    def cached(a):
        key=a.tobytes()
        if key not in cache:cache[key]=topo(mesh,a)
        return cache[key]
    tests={k:(cached(a),cached(b)) for k,(a,b) in tests.items()}
    for i,t in enumerate(s.t):
        v=np.vstack([s.pose(i),s.prop('LeafShield',i),s.prop('ForearmBlade',i)])
        row={'clip':name,'frame':i,'time':round(float(t),5)}
        trees={}
        for label,(a,b) in tests.items():
            d,n=gap(v,a,b,trees)
            row[label]=round(d,2);row[label+'_x']=n
            if label in ('grip','Rupper','panel','cloth'): row[label+'_mm']=depth(v,a,b,trees) if n else 0.
        masks={'body':pad(L==L),'shield':np.isin(lab,['Green','Tan','Hide','Rib']),'blade':np.isin(lab,['Ivory','Pommel','Ring']),'hair':pad(L=='Hair'),'hem':pad(L=='Loin'),'hip':pad(np.char.startswith(L,'HipFur')),'Rhand':pad(ha['R']),'Lhand':pad(ha['L'])}
        for k,a in masks.items():row[k+'_z']=round(v[a,2].min()*1000,3)
        for k in 'LR':
            def pt(x):return s.point(f'B_{k}_'+x,i)
            a,b,c=map(pt,['Thigh','Calf','Foot'])
            up=un(c-a)
            knee=b-a-up*(up@(b-a));foot=pt('Toe0')-c
            angle=np.rad2deg(np.arctan2(knee[0],-knee[1])-np.arctan2(foot[0],-foot[1]))
            row[k+'knee']=round((angle+180)%360-180,3)
            # A raised heel foreshortens the ankle-to-toe vector. Measure yaw also from the transverse axis.
            j=s.names.index(f'B_{k}_Foot')
            transverse=C@s.M[i,j,:3,0]
            toe=s.names.index(f'B_{k}_Toe0')
            rest=C@(np.linalg.inv(s.ib[toe])-np.linalg.inv(s.ib[j]))[:3,3]
            yaw=np.arctan2(transverse[1],transverse[0])+np.arctan2(rest[0],-rest[1])
            row[k+'yaw']=round((np.rad2deg(np.arctan2(knee[0],-knee[1])-yaw)+180)%360-180,3)
            row[k+'foot']=round(v[pad(belongs(k,['Foot','Toe0'])),2].min()*1000,3)
            row[k+'elbow']=round((pt('Forearm')-pt('UpperArm'))[2]*1000,2)
            row[k+'elbowX']=round((pt('Forearm')-pt('UpperArm'))[0]*1000,2)
        yield row
def inspect_clip(name):
    sample=list(clip(name))
    print(name,'floor',*[round(min(x[k+'_z'] for x in sample),1) for k in ('body','blade','shield')],'X',[(k,sum(x[k]>0 for x in sample),max(x[k] for x in sample)) for k in sample[0] if k.endswith('_x') and max(x[k] for x in sample)],flush=True)
    if name=='Death':print({k:float(v) for k,v in sample[-1].items() if k.endswith('_z')})
    return sample
if __name__=='__main__':
    import multiprocessing
    with multiprocessing.get_context('fork').Pool(4) as pool:
        rows=[row for block in pool.map(inspect_clip,sys.argv[1:] or s.clips) for row in block]
    os.makedirs(A,exist_ok=True)
    with (A/'contact.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    bad=[(r['clip'],r['frame'],k,r[k],r.get(k[:-2]+'_mm')) for r in rows for k in ('panel_x','cloth_x','shield_x','blade_x','props_x','Rhead_x','Lhead_x','Rhand_x') if r[k]>0]
    for k in ('grip','Rupper','panel','cloth'): m=max(rows,key=lambda r:r[k+'_mm']); print(k,'frames with contact',sum(r[k+'_x']>0 for r in rows),'of',len(rows),'deepest',m[k+'_mm'],'mm in',m['clip'],m['frame'])
    print('faults',len(bad),bad[:12]); sys.exit(1 if bad else 0)
