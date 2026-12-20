"""Audit the reloaded skin at every key, over the complete 250 mm sphere and the lead's lateral subset."""
from shoulder6 import *
from fit6 import edges
from collections import Counter
import csv
M=palette()
file=Glb(candidate)
weights=weightmap(file)
after=original.copy()
after[src]=weights[src]
changed=abs(after-original).max(1)>1.e-7
ed=edges(tri)
ed=ed[changed[ed].any(1)]
steps=abs(after[ed[:,0]]-after[ed[:,1]]).max(1)
# Separate new edges that skip rings near the elbow from the shoulder and from source adjacency.
source=np.load(D/'weights.npy')
adjacent=edges(T)
adjacent=adjacent[(abs(source-original).max(1)>1.e-7)[adjacent].any(1)]
source_step=abs(source[adjacent[:,0]]-source[adjacent[:,1]]).max()
skipped=ed[steps>.25]
assert source_step<=.25
stats=dict(source_step=float(source_step),keys=len(frames),bands={},blends={},lod_steps=[],
           lod0_edges_over_limit=skipped.tolist(),lod0_peak=float(steps.max()))
for j,side in enumerate(('L','R')):
    cuff=np.intersect1d(s['arms'][j][10],src)
    assert np.all(after[cuff,ix(side+' Forearm')]==1)
    sh,arm,ax,rad=data(side)
    shoulder=((ax<=.6)&(rad<.7))[ed].any(1)
    assert steps[shoulder].max()<=.25
    zone=src[(np.abs(ax[src])<=.3)&(rad[src]<.7)]
    skin=(after[zone]>0).sum(1)
    print('zone',side,len(zone),Counter(skin.tolist()))
    cl=after[:,ix(side+' Clavicle')]
    assert np.max(cl[ax>=.35])==0 and skin.min()>=2 and skin.max()<=4
    stats['blends'][side]=dict(vertices=len(zone),influences=dict(Counter(skin.tolist())),
                             shoulder_step=float(steps[shoulder].max()),last_clavicle=float(ax[cl>0].max()))
    stats['bands'][side]={}
    for k in (2,3,4,5):
        row=np.intersect1d(s['arms'][j][k],src)
        dirs=directions(side,row,180)
        b=posed(after,M,row)
        bone=M[:,ix(side+' UpperArm')]
        widths=np.ptp((b@bone[:,:,:3])@dirs.T,axis=1)
        lag=norm(b[51]-(v[row]@bone[51,:,:3].T+bone[51,:,3])).mean()
        print('band',side,k,widths.min(),widths.max(),lag)
        stats['bands'][side][str(k)]=dict(along=float(np.mean(ax[row])),minimum=float(widths.min()),maximum=float(widths.max()),lag_mm=float(lag))
        assert widths.min()>=.8 and widths.max()<=1.25
for role in clips:
    use=[i for i,(name,k) in enumerate(frames) if name==role]
    p=posed(after,M[use],np.arange(len(v)))
    np.save(D/f'{role}_actual.npy',p)
rows=[]
for l,f in enumerate(levels):
    # Every colour/shadow pair has identical welded weights and topology.
    w=original.copy()
    pr,=file.json['meshes'][4+l]['primitives']
    a={k:file.accessor(i) for k,i in pr['attributes'].items()}
    ids=np.unique(f)
    assert np.array_equal(ids[file.accessor(pr['indices']).astype(int).reshape(-1,3)],f)
    assert np.max(abs(a['POSITION']@C.T*1000-v[ids]))<4
    w[ids]=0
    np.add.at(w,(ids[:,None],a['JOINTS_0'].astype(int)),a['WEIGHTS_0'])
    for side in ('R','L'):
        along,rad=data(side)[2:]
        inside=(np.abs(along)<=.3)&(rad<.7)
        edge=edges(f)
        blend=edge[inside[edge].all(1)]
        change=abs(w[blend[:,0]]-w[blend[:,1]]).max()
        influences=(w[np.intersect1d(ids,np.where(inside)[0])]>0).sum(1)
        assert change<=.25 and influences.min()>=2 and influences.max()<=4
        assert np.all(w[ids[along[ids]>=.35],ix(side+' Clavicle')]==0)
        stats['lod_steps'].append(dict(lod=l,side=side,edges=len(blend),step=float(change)))
        local=f[near(f,side)]
        lead=near(local,side,True)
        ixv,rev=np.unique(local,return_inverse=True)
        assert np.max(abs((a['POSITION']@C.T*1000)[np.searchsorted(ids,ixv)]-v[ixv]))<.002
        for label,skin in [('before',original),('after',w)]:
            p=posed(skin,M,ixv)
            growth=area(p[:,rev.reshape(-1,3)])/area(v[local])
            for role in clips:
                select=np.array([k==role for k,t in frames])
                for region,mask in [('sphere',np.ones(len(local),bool)),('lead',lead)]:
                    a0=growth[select][:,mask]
                    k,face=np.unravel_index(a0.argmax(),a0.shape)
                    ids2=local[mask][face]
                    counts=(a0>2).sum(1)
                    rows.append([l,side,role,label,region,len(a0[0]),round(float(a0.max()),5),k,int(counts.max()),
                                 int(counts.argmax()),*ids2])
                    if label=='after':
                        assert a0.max()<=3 and counts.max()<=10,(l,side,role,a0.max(),counts.max())
            if l==0:
                a0=growth[frames.index(('Attack',51)),lead]
                stats[f'{label}_{side}']=dict(peak=float(a0.max()),count=int((a0>2).sum()))
with open(out/'stretch.csv','w') as stream:
    writer=csv.writer(stream)
    writer.writerow('lod,side,clip,version,region,triangles,max_area_ratio,peak_key,max_count_over_2,count_key,v0,v1,v2'.split(','))
    writer.writerows(rows)
(out/'skin.json').write_text(json.dumps(stats,indent=2))
