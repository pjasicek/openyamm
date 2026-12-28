import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus/scripts')
from hang import *
D=np.load(P/'work/tmp/aud.npz')
for nm,fs in (('Standing',(0,)),('AttackA',(0,6,8,10,14)),('AttackB',(8,10,14,18))):
    for f in fs:
        R=D[nm+'|R'][f:f+1].copy(); p=D[nm+'|p'][f:f+1]; c=ix['B_Spine2']; P0=fr(R,c)
        for s,k in (('L',1),('R',-1)):
            i=ix[f'B_{s}_Flap']; row=[]
            for q in range(0,61,10):
                A,t=world(R,p,0); x=pskin(CAPS[s],A,t); A2=P0[0]@rv(-Y*math.radians(q)*k); A[i]=A2; t[i]=p[0,i]-A2@Bp[i]; h=signed(Tree(pskin(CU,A,t),OT),x); h=h[~np.isnan(h)]; h=h[np.abs(h)<.12]; row.append((int((h>.002).sum()),round(1000*float(h.max())) if len(h) else None))
            print(nm,f,s,row)
