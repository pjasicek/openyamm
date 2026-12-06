"""Fit the eight FHP skirt panels to the actual posed shin and shoe surfaces at every baked phase."""
from common import *
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
def drape(T,Q,m,idx,ps,rest,fk,skin,loop,role):
    names=[m.glb.json['nodes'][i]['name'] for i in m.joints];pr=m.primitives[0];tri=pr['triangles'];pp=pr['positions']
    cloth=np.array([i for i,n in enumerate(names) if n.startswith(('xfr','xrt','xbk'))])
    W=np.zeros((len(pp),len(names)))
    for k in range(4):np.add.at(W,(np.arange(len(pp)),pr['joints'][:,k]),pr['weights'][:,k])
    sw=W[:,cloth].sum(1);cw=W[:,cloth];legs=[j for j,n in enumerate(names) if any(s in n for s in ('Thigh','Calf','Toe0','Foot'))]
    lv=np.unique(pp[W[:,legs].sum(1)>.5].round(5),axis=0,return_index=True)[1]
    lv=np.where(W[:,legs].sum(1)>.5)[0][lv]
    center=pp[tri].mean(1);normal=np.cross(pp[tri[:,1]]-pp[tri[:,0]],pp[tri[:,2]]-pp[tri[:,0]])
    radial=center.copy();radial[:,1]=0
    F=tri[(sw[tri].min(1)>.3)&((normal*radial).sum(1)>0)]
    fy=pp[F,1].mean(1);hem=pp[F,1].min()
    # Restrict directions to the link's rest radial plane, so a nearby knee cannot drag cloth along the shin.
    rad=rest[cloth,:3,3]-rest[idx['FHP Pelvis'],:3,3];rad[:,1]=0;rad=unit(rad)
    pos,rot=fk(T,Q);frame=rot[:,idx['FHP Pelvis']]@rest[idx['FHP Pelvis'],:3,:3].T
    dirs=np.einsum('tij,kj->tki',frame,rad)
    surf=skin(T,Q);original=surf[:,np.unique(F)];cs,ind=np.unique(F,return_inverse=True);faces=ind.reshape(-1,3)
    leg=surf[:,lv];support=surf[:,np.isin(W.argmax(1),[idx['FHP '+s+' '+k] for s in 'LR' for k in ('Foot','Toe0')]),1].min(1)
    del surf
    offs=np.zeros((len(T),len(cloth)));vertical=np.zeros_like(offs)
    trweights=cw[F].mean(1);field=cw[cs]
    # Adjacent belt/hem levels share any correction. Smooth neighborhood support rather than distorting a single pleat.
    bind=rest[cloth,:3,3];dtheta=rad@rad.T
    neighbors=np.exp(-((bind[:,None,1]-bind[None,:,1])/.24)**2)*np.clip((dtheta+.05)/1.05,0,1)**4
    for it in range(12):
        world=dirs*offs[:,:,None];world[:,:,1]+=vertical
        mesh=original+np.einsum('vj,tjk->tvk',field,world)
        need=np.zeros_like(offs)
        for t in range(len(T)):
            a,b,c=mesh[t,faces].transpose(1,0,2);pts=leg[t]
            near=cKDTree((a+b+c)/3).query(pts,k=6)[1];query=np.repeat(pts,6,axis=0);j=near.ravel()
            q,bar=closest_on_triangles(query,a[j],b[j],c[j]);dif=(query-q).reshape(-1,6,3)
            dist=np.linalg.norm(dif,axis=2);k=dist.argmin(1);row=np.arange(len(pts));picked=near[row,k]
            n=unit(np.cross(b[picked]-a[picked],c[picked]-a[picked]))
            depth=np.sum(n*dif[row,k],axis=1)
            bad=(depth>.001)&(dist[row,k]<.085)&(fy[picked]>hem+.135)
            if not bad.any():continue
            f=picked[bad];bary=bar.reshape(-1,6,3)[row,k][bad]
            w=np.einsum('bvc,bv->bc',cw[F[f]],bary)
            directions=n[bad]@dirs[t].T
            influence=w*np.maximum(directions,0);influence=np.where(influence>.015,influence,0)
            for i in range(len(f)):
                active=influence[i]>.01
                if not active.any():continue
                step=min(.055,(depth[bad][i]+.009)/max(.33,influence[i,active].sum()))
                need[t,active]=np.maximum(need[t,active],step)
        if need.max()<.0001:break
        need=np.max(need[:,:,None]*neighbors[None,:,:],axis=1)
        if loop:
            v=gaussian_filter1d(maximum_filter1d(need[:-1],size=7,axis=0,mode='wrap'),2.1,axis=0,mode='wrap')
            need=np.concatenate([v,v[:1]])
        else:need=gaussian_filter1d(maximum_filter1d(need,size=7,axis=0,mode='nearest'),1.8,axis=0,mode='nearest')
        offs+=need*.92
        offs=np.minimum(offs,.145)
    world=dirs*offs[:,:,None]
    # At toe-off and on a horizontal torso the outside normal can point up or across a link's radial axis.
    # Relax any remaining contact in the actual posed surface normal, then spread it across neighbors and time.
    for it2 in range(10):
        mesh=original+np.einsum('vj,tjk->tvk',field,world)
        need=np.zeros_like(world)
        for t in range(len(T)):
            a,b,c=mesh[t,faces].transpose(1,0,2);pts=leg[t]
            near=cKDTree((a+b+c)/3).query(pts,k=6)[1];query=np.repeat(pts,6,axis=0);j=near.ravel()
            q,bar=closest_on_triangles(query,a[j],b[j],c[j]);dif=(query-q).reshape(-1,6,3)
            dist=np.linalg.norm(dif,axis=2);k=dist.argmin(1);row=np.arange(len(pts));picked=near[row,k]
            n=unit(np.cross(b[picked]-a[picked],c[picked]-a[picked]))
            depth=np.sum(n*dif[row,k],axis=1)
            bad=(depth>.0001)&(dist[row,k]<.083)&(fy[picked]>hem+.133)
            if not bad.any():continue
            f=picked[bad];bary=bar.reshape(-1,6,3)[row,k][bad]
            w=np.einsum('bvc,bv->bc',cw[F[f]],bary)
            for i in np.argsort(depth[bad]):
                wj=w[i];den=wj@wj
                if den<.02:continue
                delta=np.minimum((depth[bad][i]+.009)/den,.105)*wj
                for jj in np.flatnonzero(delta>.0002):
                    for tt in range(max(t-4,0),min(t+5,len(T))):
                        shift=delta[jj]*np.exp(-.5*((t-tt)/2.)**2)*neighbors[jj,:,None]*n[bad][i]
                        larger=np.linalg.norm(shift,axis=1)>np.linalg.norm(need[tt],axis=1)
                        need[tt,larger]=shift[larger]
        if abs(need).max()<.0001:break
        if loop:
            end=np.where((np.linalg.norm(need[-1],axis=1)>np.linalg.norm(need[0],axis=1))[:,None],need[-1],need[0])
            need[0]=end
            v=gaussian_filter1d(need[:-1],.8,axis=0,mode='wrap');need=np.concatenate([v,v[:1]])
        else:need=gaussian_filter1d(need,.8,axis=0,mode='nearest')
        world+=need*.85
    # The low petticoat clears the supporting shoe throughout the civilian walk. Cap settling on the body's floor.
    if role!='Death':
        posed=original+np.einsum('vj,tjk->tvk',field,world)
        low=posed[:,:,1].min(1);rise=np.maximum(0,(np.minimum(support,.0)+.048)-low)
        fac=np.clip((.7-bind[:,1])/.40,0,1)
        r=gaussian_filter1d(maximum_filter1d(rise,size=5,mode='wrap' if loop else 'nearest'),1.3,mode='wrap' if loop else 'nearest')
        world[:,:,1]+=r[:,None]*fac
    result=np.zeros_like(pos);result[:,cloth]=world
    for j in cloth:
        a=ps[j];T[:,j]+=np.einsum('tji,tj->ti',rot[:,a],result[:,j]-result[:,a])
    print('cloth',role,'max mm',round(1000*offs.max()),'iterations',it+1,flush=True)
