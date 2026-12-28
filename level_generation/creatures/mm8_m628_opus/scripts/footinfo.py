"""Feet of the real mesh: joints, heel, ball, toe points in the rest place (mm) and how the toe weights lie; the gaits' ankle, toe and pitch per frame (footinfo.py [clip ...])"""
import sys; from motion import *
G=np.load(P/'work/final.npz'); N2=[str(x) for x in G['names']]; I2={n:i for i,n in enumerate(N2)}
for s in 'LR':
    f,t=I2[f'B_{s}_Foot'],I2[f'B_{s}_Toe0']; w=G['w'][:,f]+G['w'][:,t]; k=np.nonzero(w>.5)[0]; v=G['v'][k]; lo=v[:,2]<.02; print(s,'ankle',(G['pos'][f]*1000).round(),'toe joint',(G['pos'][t]*1000).round(),'sole y back..front',(v[lo,1].max()*1000).round(),(v[lo,1].min()*1000).round(),'x',(v[lo,0].min()*1000).round(),(v[lo,0].max()*1000).round(),'zmin',(v[:,2].min()*1000).round(1),'toe-weighted y',(v[G['w'][k][:,t]>.5][:,1].max()*1000).round(),'calf at sole',int((G['w'][:,I2[f'B_{s}_Calf']]>.3).sum()))
print([n for n in N2 if 'Toe' in n or 'Foot' in n], 'legs', [np.linalg.norm(Bp[ix[f'B_L_{a}']]-Bp[ix[f'B_L_{b}']]).round(3) for a,b in (('Thigh','Calf'),('Calf','Foot'))],'hip h',Bp[ix['B_L_Thigh']].round(3))
for c in sys.argv[1:]:
    d=np.load(P/f'work/clip_{c}.npz'); R,p=d['R'],d['p']; print(c,len(R),'hip z',(p[:,ix['B_L_Thigh'],2].min()*1000).round(),(p[:,ix['B_L_Thigh'],2].max()*1000).round())
    for s in 'LR':
        a=p[:,ix[f'B_{s}_Foot']]*1000; M=R[:,ix[f'B_{s}_Foot']]@BR[ix[f'B_{s}_Foot']].T; pit=np.degrees(np.arcsin(-M[:,2,1])); yaw=np.degrees(np.arctan2(M[:,0,1],-M[:,1,1])); hp=p[:,ix[f'B_{s}_Thigh']]*1000
        print(' ',s,'y',a[:,1].round().astype(int).tolist()); print('    z',a[:,2].round().astype(int).tolist()); print('    x',a[:,0].round().astype(int).tolist()[::4],'pitch toe up +',pit.round().astype(int).tolist()); print('    yaw',yaw.round().astype(int).tolist()[::4],'leg length',np.linalg.norm(a-hp,axis=1).round().astype(int).tolist()[::3])
