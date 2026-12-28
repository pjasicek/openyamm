"""Where the two strings cross each draw finger's plane at full draw (f19-26, hand frame: along, palm; metres) -> work/hookpts.json, read by final.py hookcurls()."""
import sys, json; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('hookfit.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
d=np.load(P/'work/fin_Attack.npz'); q=skin(d['R'],d['p'],d['s']); h=IX['B_R_Hand']; S_=fs('Bow.String'); ed=np.unique(np.sort(np.concatenate([S_[:,[0,1]],S_[:,[1,2]],S_[:,[2,0]]]),1),axis=0)
# connected halves = the two strings
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
n_,lab=cc(coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(len(V),len(V))),directed=False); ids=[l for l in np.unique(lab[np.unique(S_)])]; O={}
for k in (1,2,3):
    al=[]
    for f in range(19,27):
        X=(q[f]-d['p'][f,h])@d['R'][f,h]; z=np.mean([((d['p'][f,IX[f'B_R_Finger{k}{j}']]-d['p'][f,h])@d['R'][f,h])[2] for j in ('','1','2')]); row=[]
        pr=[]
        for l in ids:
            e=ed[lab[ed[:,0]]==l]; a,b=X[e[:,0]],X[e[:,1]]; m=(a[:,2]-z)*(b[:,2]-z)<0; x=a[m]+(b[m]-a[m])*((z-a[m,2])/(b[m,2]-a[m,2]))[:,None]
            x=x[np.linalg.norm(x[:,:2]-[-.128,-.019],axis=1)<.08]
            if len(x): pr.append(((x.min(0)+x.max(0))/2)[:2])
        if len(pr)==2: al.append(sorted(pr,key=lambda v:v[0]))
    al=np.array(al); O[k]=al.mean(0).tolist(); print('finger',k,'frames',len(al),'strings at mm',(al.mean(0)*1000).round(1).tolist(),'spread over the frames',(np.ptp(al,0)*1000).round(1).tolist())
json.dump(O,open(P/'work/hookpts.json','w'))
