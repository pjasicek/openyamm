"""Resample colour, mask, relief and ORM from the bind surface of the same part; project the lost trim."""
from bake import *
from shade import tap,pixels
from fk import G
original=G('',W/'ready_stop_c'/model.name)
from scipy.ndimage import gaussian_filter
def transfer(name,level):
    q=np.load(U/f'far{level}.npz')
    tri=q[name];uv=q[name+'_uv']
    size=[0,1024,512,256][level]
    high,huv=frozen(name)
    idx,face,bary=raster(uv,size)
    px=tri[face]
    pos=interp(v,px,bary);norm=unit(interp(n,px,bary))
    lab=labels[px[:,0]]
    ref=labels[high[:,0]]
    ids=np.zeros(len(face),int)
    proj=np.zeros_like(pos)
    for k in np.unique(lab):
        sel=lab==k
        p=pos[sel];z=norm[sel]
        fid=np.flatnonzero(ref==k)
        tree=Tree(v,high[fid])
        dist,hit,point,weights,h=tree.near(p)
        # Query from just outside so a compressed fold prefers the outward wall.
        wrong=(z*h).sum(1)<0
        if wrong.any():
            d,no,_,b,h2=tree.near(p[wrong]+.007*z[wrong])
            good=(h2*z[wrong]).sum(1)>0
            ix=np.flatnonzero(wrong)[good]
            hit[ix]=no[good];weights[ix]=b[good]
        ids[sel]=fid[hit]
        proj[sel]=weights
        applique={'belt':['stud','buckle'],'face':['brow','eye','iris','pupil','lid'],'eye':['iris','pupil'],'nose':['nares'],
                  'Rbrace':['Rrivets'],'Lbrace':['Lrivets'],'Rleg':['Rlaces'],'Lleg':['Llaces']}
        if k not in applique:continue
        decal=[u for u in applique[k] if u not in lab]
        fid=np.flatnonzero(np.isin(ref,decal))
        if not len(fid):continue
        extra=Tree(v,high[fid])
        if k in ('face','eye','nose'):
            direction=np.broadcast_to(Z,p.shape)
        elif k.endswith('leg'):direction=np.broadcast_to(X*(-1 if k[0]=='R' else 1),p.shape)
        else:direction=unit(z*[1,0,1])
        origin=p+direction*(.082 if k=='face' else .04)
        t,hit,_=extra.ray(origin,-direction,.095 if k=='face' else .046)
        choose=(hit>=0)&((z*direction).sum(1)>.25)
        if k=='face':choose&=p[:,2]>.065
        ix=np.flatnonzero(sel)[choose]
        _,hit,_,bc,_=extra.near(origin[choose]-direction[choose]*t[choose,None])
        ids[ix]=fid[hit];proj[ix]=bc
    st=np.einsum('va,vab->vb',proj,huv[ids])
    keep=~np.isin(lab,'beard hook shirt Lsleeve Rsleeve'.split())
    for slot,key in enumerate(['base','normal','orm','mask']):
        source=np.asarray(Image.open(T/(name+'_'+key+'.png')),np.float32)
        if key!='mask':
            source=gaussian_filter(source,([0,.42,.76,1.22][level],)*2+(0,))
        val=tap(source,st)
        if key=='base' and level>=2:
            sole=np.char.endswith(lab,'boot')&(pos[:,1]<.037)
            val[sole]*=.55
        if level==3:
            # At the coarse silhouette a triangle of scalp can show through the nape.
            hair=(lab=='face')&(pos[:,2]<.058)&(pos[:,1]>1.065)
            cuff=np.char.endswith(lab,'sleeve')&(pos[:,1]<.64)
            if key=='base':
                val[hair]=[112,111,109]
                val[cuff]=[88,52,34]
            elif key=='mask':
                val[hair]=[0,255,0]
                val[cuff]=0
        if key=='normal':
            z=unit(interp(n,high[ids],proj))
            t,b=frame_axes(v[high[ids]],huv[ids],z)
            m=val/127.5-1
            lifted=unit(t*m[:,:1]-b*m[:,1:2]+z*m[:,2:])
            h=unit(norm+.72*(lifted-z))
            t,b=frame_axes(v[px],uv[face],norm)
            val=127.5*(1+np.stack([(h*axis).sum(1) for axis in (t,-b,norm)],1))
        if key=='mask':
            print(level,name,'mask R/G pix',np.count_nonzero(val[:,:2]>127,axis=0),flush=True)
            assert np.any(val[:,0]>127) and (name=='body' or np.any(val[:,1]>127))
        # Filtering along a chart edge can otherwise change a neighbouring part.
        old=np.asarray(pixels(original,8*level+4*order.index(name)+slot))
        val[keep]=old[idx][keep]
        Image.fromarray(fill(val.round().clip(0,255).astype('uint8'),idx,size)).save(W/'tmp'/f'{name}{level}_{key}.png')
if __name__=='__main__':
    for level in range(1,4):
        for name in order:transfer(name,level)
