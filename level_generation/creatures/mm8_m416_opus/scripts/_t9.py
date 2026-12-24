from stand import *; import cloth, time
t0=time.time(); R=cloth.dress(ST['R'],ST['root'],True); print(time.time()-t0,'s'); np.savez(P/'work/standtest.npz',**{'Standing|R':R,'Standing|p':r.fk(R,ST['root'])}); print([np.round(x[0], 1) for x in bend_of(R, 'R')])
p=r.fk(R,ST['root']); X=r.skin(R[:1],p[:1])[0]; body=F[~XF & (fp!='Arm.R')]; print('xbow body clear', Tree(X,body).signed(X[XV]).min()); A=F[(fp=='Arm.R')&~np.isin(F,HV['R']).any(1)]; print('xbow arm', Tree(X,A).signed(X[XV]).min()); 
