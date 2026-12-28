"""Where string and forearm bones of the bow arm pass each other in the last frames of Death: heights in mm"""
import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('corpse_string.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
d=np.load(P/'work/fin_Death.npz'); v=skin(d['R'],d['p'],d['s'])*1000
def dens(y,f): t=y[f]; return np.concatenate([t@0+0*t for _ in ()]+[ (t*np.array(w)[None,:,None]).sum(1) for w in [(a/12,b/12,(12-a-b)/12) for a in range(13) for b in range(13-a)]])
for f in (34,36,37,38,40,42):
    for n in ('Bone.radius.L','Bone.ulna.L','Bone.humerus.L'):
        a,b=dens(v[f],fs('Bow.String')),dens(v[f],fs(n)); from scipy.spatial import cKDTree; dd,i=cKDTree(b[:,:2]).query(a[:,:2]); k=dd<6
        if k.any(): print(f,n,'string z',a[k,2].min().round(),a[k,2].max().round(),'bone z',b[i[k],2].min().round(),b[i[k],2].max().round(),'at',a[k].mean(0).round())
        g=cKDTree(b).query(a)[0].min(); print('   nearest',round(float(g),1))
    print('  elbow',d['p'][f,IX['B_L_Forearm']].round(3)*1000,'wrist',d['p'][f,IX['B_L_Hand']].round(3)*1000,'bow axis',d['R'][f,IX['Bow'],:,2].round(2),'back',d['R'][f,IX['Bow'],:,1].round(2))
