"""Close the concealed stockings at mid-shin, retaining the actual boots and the original shoe upper and covered shin."""
from common import *
def trim(d,bones,height=.205):
    pos=d['POSITION'];tri=d['idx'];dom=np.array(bones)[d['JOINTS_0'][np.arange(len(pos)),d['WEIGHTS_0'].argmax(1)]]
    leg=np.array([any(k in b for k in ('Calf','Thigh','Foot','Toe0')) for b in dom]);valid=leg[tri].all(1)
    # Select the complete leg shell through its weighted feet, including pelvis-weighted stocking tops.
    labels=components(pos,tri);parts=np.unique(labels[leg&(pos[:,1]<.075)]);valid=np.isin(labels[tri[:,0]],parts)
    if not valid.any():return
    below=pos[:,1]<=height;retain=~valid|below[tri].all(1);out=list(tri[retain]);edges={};cut=[set(),set()]
    vert={k:list(d[k]) for k in ('POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0')}
    def across(i,j):
        key=tuple(sorted((i,j)))
        if key in edges:return edges[key]
        u=(height-pos[i,1])/(pos[j,1]-pos[i,1]);k=len(vert['POSITION']);edges[key]=k
        for a in ('POSITION','NORMAL','TEXCOORD_0'):
            v=d[a][i]*(1-u)+d[a][j]*u;vert[a].append(unit(v) if a=='NORMAL' else v)
        ww=np.zeros(len(bones))
        for v,f in ((i,1-u),(j,u)):np.add.at(ww,d['JOINTS_0'][v],d['WEIGHTS_0'][v]*f)
        ids=np.argsort(ww)[-4:][::-1];vert['JOINTS_0'].append(ids);vert['WEIGHTS_0'].append(ww[ids]/ww[ids].sum())
        cut[int(vert['POSITION'][k][0]>0)].add(k);return k
    for face in tri[valid&below[tri].any(1)&~below[tri].all(1)]:
        poly=[]
        for i,j in zip(face,np.roll(face,-1)):
            if below[i]:poly.append(i)
            if below[i]!=below[j]:poly.append(across(i,j))
        for k in range(1,len(poly)-1):out.append([poly[0],poly[k],poly[k+1]])
    for ids in cut:
        if len(ids)<3:continue
        vs=np.array(sorted(ids));co=np.array(vert['POSITION'])[vs];_,u=np.unique(co.round(6),axis=0,return_index=True);vs=vs[u];co=co[u];center=co.mean(0)
        order=np.argsort(-np.arctan2(co[:,2]-center[2],co[:,0]-center[0]));vs=vs[order];co=co[order]
        # Duplicate the rim for a clean stocking end normal. Use the same shaded wool as the upper shin.
        ring=[]
        # Map the entire hidden cap to a small continuous wool patch. The body atlas has separate shin islands.
        wool=np.asarray(vert['TEXCOORD_0'][vs[0]])
        planar=(co[:,[0,2]]-center[[0,2]])*.035
        capuv={v:wool+uv for v,uv in zip(vs,planar)}
        for v in vs:
            ring.append(len(vert['POSITION']))
            for a in vert:vert[a].append(np.array([0.,1.,0.]) if a=='NORMAL' else capuv[v] if a=='TEXCOORD_0' else vert[a][v])
        mid=len(vert['POSITION']);side='L' if center[0]>0 else 'R'
        for a,x in [('POSITION',center),('NORMAL',[0,1,0]),('TEXCOORD_0',np.array(vert['TEXCOORD_0'])[vs[0]]),
                    ('JOINTS_0',[bones.index('FHP '+side+' Calf'),0,0,0]),('WEIGHTS_0',[1,0,0,0])]:vert[a].append(x)
        for i,j in zip(ring,np.roll(ring,-1)):out.append([i,j,mid])
    d.update({k:np.asarray(v) for k,v in vert.items()});d['idx']=np.asarray(out)
