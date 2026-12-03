"""Transplant only the independently grafted MPFB hand shells at each LOD. Paint comes from MM7."""
from common import *
from scipy.spatial import cKDTree
from transfer_textures import closest_on_triangles

def hand_components(pos,tri):
    fc,_=components(pos,tri)
    parts={}
    for c in np.unique(fc):
        pts=pos[np.unique(tri[fc==c])]
        center=pts.mean(0)
        if abs(center[0])>.30 and center[1]<.53 and len(pts)>4:
            side='R' if center[0]<0 else 'L'
            assert side not in parts
            parts[side]=fc==c
    assert set(parts)==set('LR')
    return parts

def weighted(g,p):
    a=p['attributes']
    j=g.accessor(a['JOINTS_0']).astype(int);w=g.accessor(a['WEIGHTS_0'])
    if 'JOINTS_1' in a:
        j=np.column_stack([j,g.accessor(a['JOINTS_1']).astype(int)])
        w=np.column_stack([w,g.accessor(a['WEIGHTS_1'])])
    return j,w

def main():
    old,donor=Model(Glb(OLD)),Model(Glb(GRAFT))
    mapping=bone_map();rev={v:k for k,v in mapping.items()}
    fits=graft_frames(old,donor)
    on=[old.glb.json['nodes'][n]['name'] for n in old.joints]
    dn=[donor.glb.json['nodes'][n]['name'] for n in donor.joints]
    for lod in range(4):
        op,pos,tri=primitive(old.glb,lod);dp,dpos,dtri=primitive(donor.glb,lod)
        oh,dh=hand_components(pos,tri),hand_components(dpos,dtri)
        keep=~(oh['L']|oh['R'])
        oj,ow=weighted(old.glb,op);dj,ww=weighted(donor.glb,dp)
        a=op['attributes'];du=old.glb.accessor(a['TEXCOORD_0'])
        ix,tri0=np.unique(tri[keep],return_inverse=True)
        vv=[pos[ix]];nn=[old.glb.accessor(a['NORMAL'])[ix]];uv=[du[ix]]
        ff=[tri0.reshape(-1,3)];jj=[oj[ix]];weights=[ow[ix]];hands=[np.zeros(len(ff[0]),bool)]
        for s in 'LR':
            di,fi=np.unique(dtri[dh[s]],return_inverse=True)
            rot,from_wrist,to_wrist=fits[s]
            # The hand length matches MM7. The cuff end overlaps the bracer, as in the fitted donor.
            gp=(dpos[di]-from_wrist)@rot.T+to_wrist
            gn=donor.glb.accessor(dp['attributes']['NORMAL'])[di]@rot.T
            src=tri[oh[s]]
            _,near=cKDTree(pos[src].mean(1)).query(gp,k=min(16,len(src)))
            candidates=src[near];v=pos[candidates]
            dist,bary=closest_on_triangles(gp,v[:,:,0],v[:,:,1],v[:,:,2])
            best=dist.argmin(1);row=np.arange(len(gp))
            guv=np.einsum('nk,nkd->nd',bary[row,best],du[candidates[row,best]])
            joints=np.zeros_like(dj[di])
            for i in np.unique(dj[di][ww[di]>0]):
                dn_=dn[i]
                target=rev.get(dn_,'B_'+s+'_ForearmTwist' if dn_.endswith('_h') else None)
                assert target, dn_
                joints[dj[di]==i]=on.index(target)
            ff.append(fi.reshape(-1,3)+sum(len(q) for q in vv));vv.append(gp);nn.append(gn);uv.append(guv)
            jj.append(joints);weights.append(ww[di]);hands.append(np.ones(len(ff[-1]),bool))
        width=max(q.shape[1] for q in weights)
        stack=lambda x:np.vstack([np.pad(q,((0,0),(0,width-q.shape[1]))) for q in x])
        w=stack(weights);j=stack(jj)
        assert np.allclose(w.sum(1),1,atol=.002)
        np.savez_compressed(P/f'work/mesh{lod}.npz',pos=np.vstack(vv),normal=normalize(np.vstack(nn)),
                            uv=np.vstack(uv),tri=np.vstack(ff),j=j,w=w,hand=np.concatenate(hands))
        print(lod,len(np.vstack(ff)),len(ff[1]),len(ff[2]),flush=True)
if __name__=='__main__':main()
