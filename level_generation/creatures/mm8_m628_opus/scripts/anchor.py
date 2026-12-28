"""Full draw: glove to skull/jaw and to hood, nock to jaw and teeth, string to hood and coat, mm (anchor.py [frames])"""
import sys; FR=[int(x) for x in sys.argv[1:]] or [22,24,26]; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('anchor.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
from scipy.spatial import cKDTree as KD
d=np.load(P/'work/fin_Attack.npz'); q=skin(d['R'],d['p'],d['s']); den=lambda q,f: np.concatenate([q[f].reshape(-1,3)]+[(q[f][:,i]*(1-t)+q[f][:,j]*t) for i,j in ((0,1),(1,2),(2,0)) for t in (.33,.66)]+[q[f].mean(1)])
for f in FR:
    g_=lambda *n: den(q[f],fs(*n)); D=lambda a,b: KD(b).query(a)[0].min()*1000; gl=g_('Glove.hand','Glove.finger'); nk=d['p'][f,IX['Nock']][None]; st=g_('Bow.String'); print(f'f{f}: glove-skull/jaw {D(gl,g_("Skull","Jaw","Teeth")):.0f}, glove-hood {D(gl,g_("Mail")):.0f}, nock-jaw {D(nk,g_("Jaw","Teeth")):.0f}, nock-skull {D(nk,g_("Skull")):.0f}, string-skull/jaw {D(st,g_("Skull","Jaw","Teeth")):.0f}, string-hood {D(st,g_("Mail")):.0f}, string-coat {D(st,g_("Coat")):.0f}, string-arm {D(st,g_("Bone.humerus.L","Bone.radius","Bone.ulna")):.0f}, glove-coat {D(gl,g_("Coat")):.0f}')
