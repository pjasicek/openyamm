"""Measure both skeletons in their real coordinates and plot native silhouettes and joint centres."""
from common import *
from PIL import Image,ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
def graph(p):
    xyz,inv=np.unique(p['positions'].round(6),axis=0,return_inverse=True)
    faces=inv.ravel()[p['triangles']]
    e=np.unique(np.sort(faces[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
    d=np.linalg.norm(xyz[e[:,0]]-xyz[e[:,1]],axis=1)
    g=coo_matrix((d,(e[:,0],e[:,1])),shape=(len(xyz),)*2).tocsr()
    return xyz,inv.ravel(),g+g.T
if __name__=='__main__':
    report={}
    for src,stand,bones in [(BODY,'Standing',['B_R_Hand','B_R_Calf','B_R_Foot','B_Head','B_Tail0','B_Tail7']), (DONOR,'stand',['Bip01 R Hand','Bip01 R Calf','Bip01 R Foot','Xhead','Xtailbase','XtailE'])]:
        m=Model(Glb(src));names=[n['name'] for n in m.glb.json['nodes']];w=np.asarray(m.world({})); ws=np.asarray(m.world(m.sample(stand,0)))
        v=np.vstack([a for a,t in m.skinned_positions(ws)]);h=np.ptp(v[:,1]); pr=m.primitives[0];j=np.array(m.joints)[pr['joints'][np.arange(len(pr['joints'])),pr['weights'].argmax(axis=1)]]
        a=pr['positions']; hw=np.isin(j,[i for i,n in enumerate(names) if ('R_Hand' in n or 'R_Finger' in n or 'R Hand' in n or 'R Finger' in n)])
        v0=list(m.skinned_positions(ws))[0][0]
        print(src.name,'hand rest points',a[hw].min(0),a[hw].max(0),'head',a[j==names.index(bones[3])].min(0) if np.any(j==names.index(bones[3])) else None)
        print([(n,w[names.index(n),:3,3].round(3)) for n in bones])
        report[src.name]=dict(stand_height=h, wrist_to_tip=np.max(np.linalg.norm(v0[hw]-ws[names.index(bones[0]),:3,3],axis=1))/h, lowest_digit_relative_knee=(v0[hw,1].min()-ws[names.index(bones[1]),1,3])/h,wrists=ws[names.index(bones[0]),:3,3],hand_span=np.ptp(v0[hw],axis=0)/h,poses={})
        for clip in m.clips:
            dt=m.clip_times(clip)[-1];t=np.linspace(0,dt,61); joints=[names.index(bones[0].replace('R','L')),names.index(bones[0])]
            path=np.array([np.asarray(m.world(m.sample(clip,s)))[joints,:3,3] for s in t])
            sp=np.linalg.norm(np.diff(path,axis=0),axis=-1)/(dt/60)
            report[src.name]['poses'][clip]=dict(duration=dt,peak_time=t[sp.argmax(axis=0)]+dt/120,peak_speed=sp.max(axis=0),vertical_span=np.ptp(path[:,:,1],axis=0)/h)
        if src==BODY:
            xyz,inv,g=graph(pr)
            wrist=w[names.index('B_R_Hand'),:3,3]; seed=np.linalg.norm(xyz-wrist,axis=1).argmin()
            dist=dijkstra(g,indices=seed)
            ends=[]
            for i in np.unique(inv[hw]):
                ne=g[i].indices
                if np.isfinite(dist[i]) and (dist[i]>=dist[ne]).all():
                    ends.append((round(dist[i],3),i,xyz[i].tolist()))
            print('right wrist',wrist,'geodesic maxima',sorted(ends,reverse=True)[:25])
            ll,lab=connected_components(g);print('parts',[(k,int((lab==k).sum()),xyz[lab==k].mean(axis=0).round(3).tolist()) for k in range(ll) if (lab==k).sum()>2])
    save(ROOT/'review/donor-study.json',report)
    canvas=Image.new('RGB',(960,440),'#29292b');d=ImageDraw.Draw(canvas)
    for row,(seq,view) in enumerate([('abcdefgh',0),('abcdefgh',2),('abcd',0)]):
        for i,k in enumerate(seq):
            stem='m178'+('d' if row==2 else 'a')+k+str(view)
            im=Image.open(C/'mm7_m178/native'/(stem+'.png')).convert('RGBA');im.thumbnail((117,120),Image.Resampling.NEAREST)
            canvas.paste(im,(120*i+(120-im.width)//2,145*row+121-im.height),im)
            d.text((i*120+15,row*145+125),stem,fill='white')
    canvas.save(ROOT/'review/native.jpg')
