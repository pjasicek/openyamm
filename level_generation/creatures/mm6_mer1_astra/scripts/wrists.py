"""Audit actual GLB joints in model space. Distances in mm, angles in degrees."""
from play import *
import csv
from near import Tree

def profile(M,b):
    e=joint(M,b+'Forearm')
    a=e-joint(M,b+'UpperArm')
    d=joint(M,b+'Hand')-e
    hand=M[:,ids.index(name(b+'Hand')),:3,:3]
    local=np.einsum('nji,nj->ni',hand,unit(d))
    ab=np.linalg.norm(a,axis=1)
    cd=np.linalg.norm(d,axis=1)
    bend=np.rad2deg(np.arccos((-local[:,2]).clip(-1,1)))
    side=np.rad2deg(np.arcsin(local[:,1].clip(-1,1)))
    return np.c_[ab,cd,bend,side]

def edges(f):
    return np.sort(np.stack([f,np.roll(f,1,1)],2).reshape(-1,2),1)

def closed(f):
    return np.all(np.unique(edges(f),axis=0,return_counts=True)[1]==2)

def winding(points,tris):
    # A bent elbow can enclose a point twice. Count oriented wraps, not odd/even crossings.
    a,b,c=np.moveaxis(unit(tris[None]-points[:,None,None]),2,0)
    dot=lambda x,y:(x*y).sum(-1)
    return np.arctan2(dot(a,np.cross(b,c)),1+dot(a,b)+dot(b,c)+dot(c,a)).sum(1)/(2*np.pi)

def blocked(p,d,tris):
    # Recheck possible misses in double precision at the shared edges of the cloth.
    a,b,c=tris.transpose(1,0,2)
    s=p-a
    h=np.cross(d,c-a)
    q=np.cross(s,b-a)
    dot=lambda x,y:(x*y).sum(1)
    det=dot(b-a,h)
    sel=det<-1e-14
    u,v,t=[x[sel]/det[sel] for x in (dot(s,h),dot(q,d),dot(q,c-a))]
    return np.any((u>=0)&(v>=0)&(u+v<=1)&(t>0))

def test():
    clips={k:matrices(k) for k in roles}
    with (A/'wrists.tsv').open('w') as stream:
        table=csv.writer(stream,delimiter='\t')
        table.writerow(['clip','key','side','upper_mm','forearm_mm','bend_deg','side_deg','twist_offset_mm'])
        for b in ['R_','L_']:
            rest=[np.linalg.norm(pos[b+y]-pos[b+x]) for x,y in [('UpperArm','Forearm'),('Forearm','Hand')]]
            for role,M in clips.items():
                data=profile(M,b)
                for k,child in [('UpperArm','Forearm'),('Forearm','Hand')]:
                    R=M[:,ids.index(name(b+k)),:3,:3]
                    segment=joint(M,b+child)-joint(M,b+k)
                    # A rigid segment has one translation in its parent's coordinates, even between keys.
                    assert np.max(np.linalg.norm(segment-R@(pos[b+child]-pos[b+k]),axis=1))<.25
                mid=(joint(M,b+'Forearm')+joint(M,b+'Hand'))*.5
                err=np.linalg.norm(joint(M,b+'ForearmTwist')-mid,axis=1)
                for f,row in enumerate(data):
                    table.writerow([role,f,b[0],*(f'{x:.5f}' for x in [*row,err[f]])])
                assert abs(data[:,:2]-rest).max()<.25 and err.max()<.25
                assert data[:,2].max()<=55 and abs(data[:,3]).max()<=25,(role,b,data.max(0))
    levels=np.load(P/'work/levels.npz')
    t=np.arange(128)+.5
    z=1-2*t/len(t)
    angle=t*np.pi*(3-np.sqrt(5))
    r=np.sqrt(1-z*z)
    direction=np.c_[r*np.cos(angle),r*np.sin(angle),z]
    with (A/'cuff.tsv').open('w') as stream:
        table=csv.writer(stream,delimiter='\t')
        table.writerow(['lod','clip','key','side','probes','rays','miss','outside','cloth_mm','depth_mm'])
        for level in range(4):
            q,f,_,attrs=geometry(g,level)
            region=levels[f'body{level}region'] if level else lab
            coat=np.isin(region,['Doublet','R_Sleeve','L_Sleeve'])
            shell=f[coat[f].all(1)]
            assert closed(shell)
            joint_ids=attrs['JOINTS_0']
            wt=attrs['WEIGHTS_0']
            ends={}
            for b in ['R_','L_']:
                hand=region==b+'Palm'
                assert closed(f[hand[f].all(1)])
                # The planar cap is at 1006. Include the collapsed tip and its neighbouring high vertices.
                end=hand&(q[:,2]>=q[hand,2].max()-(17 if level else .01))
                cap=f[end[f].all(1)]
                if not level:assert len(cap)>0
                ends[b]=(end,cap)
            miss=outside=total=0
            depth=gap=1000
            for role,M in clips.items():
                for i,m in enumerate(M):
                    w=np.einsum('vk,vkab,vb->va',wt,posemat(m)[joint_ids,:3],np.c_[q,np.ones(len(q))])
                    tree=Tree(w*.001,shell)
                    for b,(end,cap) in ends.items():
                        points=np.r_[w[end],w[cap].mean(1)]
                        d=unit(joint(m,b+'Forearm')-joint(m,b+'Hand'))
                        h=((points-joint(m,b+'Hand'))@d).min()
                        gap0=tree.near(points*.001)[0].min()*1000
                        origins=np.repeat(points*.001,len(t),axis=0)
                        hits=tree.ray(origins,np.tile(direction,(len(points),1)))[1]
                        leaks=sum(not blocked(origins[k],direction[k%len(t)],tree.v[shell])
                                  for k in np.flatnonzero(hits<0))
                        check=points[~tree.inside(points*.001)]
                        out=(winding(check,w[shell])<.5).sum() if len(check) else 0
                        table.writerow([level,role,i,b[0],len(points),len(hits),leaks,out,round(gap0,4),round(h,4)])
                        total+=len(hits)
                        miss+=leaks
                        outside+=out
                        depth=min(depth,h)
                        gap=min(gap,gap0)
            print(level,'rays',total,'escapes',miss,'outside',outside,'closest cloth',gap,'min depth',depth,flush=True)
            assert miss==outside==0 and depth>100
if __name__=='__main__':test()
