from _t11 import *
d=np.load(P/'work/c_Attack.npz'); R=d['Attack|R'][12:13]; p=d['Attack|p'][12:13]; root=p[:,0]
import json
for gf in ('scripts/grip.json',):
  g=json.loads((P/gf).read_text())['L']; GL['R'][:]=g['R']; GL['p'][:]=g['p']; print(gf); H,W=left_on(R,p); C,o=xpose(R,p)
  for ph in (0,):
   for a in (-20,-10,0,10):
    pole=[math.sin(math.radians(-a)),0,-math.cos(math.radians(a))]
    M=C[0]@Ro.from_rotvec([0,0,math.radians(ph)]).as_matrix()@C[0].T; H2=(M@H[0])[None]; W2=o+(M@(W-o)[0])[None]; Q=arm(R.copy(),root,'L',W2,pole); Q[:,ix['B_L_Hand']]=H2; b=bend_of(Q,'L'); q=r.fk(Q,root)
    print(ph,a,'back %d side %d'%(b[0][0],b[1][0]),'sup',int(sup(Q,root,'L')[0]),'elbow',q[0,ix['B_L_Forearm']].round(2),end=' | ')
   print()
