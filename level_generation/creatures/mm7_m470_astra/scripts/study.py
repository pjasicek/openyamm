"""Frame data for the throw, recoil and settled contacts."""
from measure import *
# Rejoin only known material splits and check the fitted anatomical skin from the GLB.
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
surface=order[F]
surface=surface[(surface<len(shape.v)+len(shape.split)).all(1)]
e=np.vstack([surface[:,[i,(i+1)%3]] for i in range(3)])
undirected,n=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
assert np.all(n==2)
assert (np.unique(e,axis=0).shape==e.shape)
a=coo_matrix((np.ones(len(e)),e.T))
assert connected_components(a,directed=False,return_labels=False)==1
_,w=g.world('Standing')
with (OUT/'skin.txt').open('w') as log:
    print('Standing height m',skin(w,0)[:,1].max(),file=log)
    print('Continuous anatomy',len(np.unique(surface)),'points',len(surface),'triangles',len(undirected),
          'edge pairs, 0 boundaries, 1 component',file=log)
    print('All meshes',len(shape.verts),'points',len(F),'triangles',len(names),'joints',file=log)
    mesh=np.load(W/'detail_surface.npz')
    print('Detail',len(mesh['v']),'points',len(mesh['f']),'triangles',file=log)
    print('Ear weight on Head',M[part=='Ear'][:,[names.index('B_Head'),names.index('EarRest')]].sum(1).min(),file=log)

q=channels(g,'Death',np.linspace(0,1,169),linear=True)
with (OUT/'landing.tsv').open('w') as log:
    print('frame low_mm',file=log)
    for k in range(169):
        print(k/4,round(1000*skin(q,k)[:,1].min(),4),file=log)

for c in ['Death','Hit','Attack','Fidget']:
    t,p=g.world(c)
    with (OUT/(c.lower()+'_study.tsv')).open('w') as f:
        print('frame pelvisY pelvisZ chestY chestZ headY headZ Rheel Lheel Rhand Lhand back hips mane skull ear Rarm Larm Rcuff Lcuff RwristY LwristY head_pitch head_yaw',file=f)
        for i in range(len(t)):
            x=skin(p,i)*1000
            values=[a for k in ('Pelvis','Spine2','Head') for a in p['B_'+k][i,1:3,3]*1000]
            for label in ('RHeel','LHeel','RPalm','LPalm','Chest','Suit','Mane','Skull','Ear','RArm','LArm','RCuff','LCuff'):
                values.append(x[part==label,1].min())
            print(i,*(round(b,2) for b in [*values,p['B_R_Hand'][i,1,3]*1000,p['B_L_Hand'][i,1,3]*1000,
                    np.degrees(np.arcsin(np.clip(p['B_Head'][i,1,2],-1,1))),
                    np.degrees(np.arctan2(*p['B_Head'][i,[0,2],2]))]),file=f)
        if c=='Death':
            for key in ('Chest','Skull','Suit','Mane','RArm','LArm','RClaws','LClaws','RHeel','LHeel'):
                m=np.flatnonzero(part==key)
                j=m[x[m,1].argmin()]
                print(key,x[j].round(1),(V[j]*1000).round(1))
