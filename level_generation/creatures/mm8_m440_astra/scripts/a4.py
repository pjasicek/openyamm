"""Close-ups from the assembled GLBs at the pre-paint and textured checkpoints."""
from boards import *
from scipy.spatial import cKDTree
levels=[m,*[Model(new,i) for i in (1,2,3)]]
prior=Model(P/'work/a3')
def sheet(file,title,notes,rows,cols,draw,w=418,h=372):
    im=board(w*cols,h*rows,title,notes)
    for i in range(rows):
        for j in range(cols):
            tile(im,draw(i,j,(w-2,h-2)),w*j,72+h*i)
    im.save(OUT/(file+'.png'))
def head(i,j,size):
    q=[models[0],*levels][i]
    v=q.pose('Standing',0)[0][np.isin(q.owner,['B_Head','Jaw'])]
    return q.draw('Standing',0,[0,45,90][j],size,.55,(v.min(0)+v.max(0))/2,exclude=True,persp=1)
sheet('a4_head','440    /    Crest, horns and tusks','Installed   /   LOD0   /   LOD1   /   LOD2        ·        front, quarter and profile',4,3,head)
def skirt(i,j,size):
    q=[models[0],prior,m][i//2]
    c,u=[('Standing',0),('Walking',.23),('Walking',.73),('Attack',.40),('Death',.72),('Dead',0)][j]
    idx=pose_idx(q,c,u)
    center=q.world(c)[1]['B_Pelvis'][idx,:3,3].copy()
    center+=([0,-.045,.056] if j>3 else [0,-.07,0])
    a,e=(90,0) if not i%2 else (0,-3 if j>3 else -59)
    if i%2 and j>3:
        # The feet are toward +Z in the supine rest pose.
        a=0
    return q.draw(c,idx,a,size,.97,center,elev=e,exclude=True)
sheet('a4_skirt','440    /    Seat and hem · side and from the feet',
      'Pairs of rows   /   Installed, A3, current     ·     Standing, Walking ×2, Attack, Death and Dead',6,6,skirt,378,348)
def wraps(i,j,size):
    q=[models[0],prior,m][i]
    if j==4:return figure(q,0,*size,False)
    side='RL'[j//2]
    c='Standing' if j%2==0 else 'Attack'
    k=pose_idx(q,c,.40)
    w=q.world(c)[1]
    center=(w['B_'+side+'_Forearm'][k,:3,3]+w['B_'+side+'_Hand'][k,:3,3])/2
    return q.draw(c,k,(76 if side=='R' else -72)+j%2*41,size,.56,center,elev=26 if j%2 else -20,
                  show=isolate(q,side,True)[0],exclude=True)
sheet('a4_wraps','440    /    Wrist closures and club carry',
      'Installed, A3, current   /   right and left, guard and wind-up   /   Standing from the front',3,5,wraps)
sheet('a4_levels','440    /    Full figure and gear','Installed   /   LOD0 to LOD3    ·    front, quarter, profile, back',4,5,
    lambda i,j,size:figure([models[0],*levels][j],[0,45,90,180][i],*size,False),404,488)
with (OUT/'seat.txt').open('w') as stream:
    grid=np.array([[a,b,12-a-b] for a in range(13) for b in range(13-a)])/12
    f=m.f[m.f.max(1)<m.count]
    f=f[(m.parts[f]=='Mail').all(1)]
    for c in ('Standing','Walking','Attack','Death','Dead'):
        t,w,M=m.world(c)
        gaps=[]; floors=[]
        for i in range(len(t)):
            v=m.pose(c,i)[0][:m.count]*1000
            x,y,z=((v-M[i,0,:3,3]*1000)@M[i,0,:3,:3]).T
            mail=m.parts=='Mail'
            # Surface distance from the central rear seat to the lining, sampled on both skins.
            skin=np.isin(m.parts,['LegR','LegL','Barrel'])&(y<=850)&(y>=746)&(z<-75)&(abs(x)<158)
            d=cKDTree((grid@v[f]).reshape(-1,3)).query(v[skin])[0]
            gaps.append(d)
            floors.append(v[mail&(y<705)&(abs(x)<165),1].min(initial=1e3))
        print(c,'seat mm p50 p95 max',np.round(np.percentile(np.concatenate(gaps),[50,95,100]),2),
              'rear hem floor min / last',round(min(floors),2),round(floors[-1],2),file=stream)
