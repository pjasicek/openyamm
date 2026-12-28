"""Steps of the joints at both ends of the one-shots, mm per frame: a last step larger than the one before it is a jump."""
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/scripts')
s=open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/scripts/fixclips.py').read().split('def local(M)')[0]; exec(s)
A=src; STAND_OLD=world('Standing',True)[0]; B=np.load(P/'work/clips_claude.npz'); KS=['Pelvis','Spine2','Head','L_Thigh','L_Calf','R_Calf','L_Foot','R_Foot','R_Hand','L_Hand','Club','Skirt0_2','Skirt3_2','Skirt6_2','Skirt9_2']; print(' '*22,*[k[:8].rjust(8) for k in KS])
for r in ('Attack','Hit','Fidget','Death'):
    for n_,q in (('old',A),('new',B)):
        src=q; M=world(r); st=np.linalg.norm(np.diff(M[:,:,:3,3],axis=0),axis=2)
        for f in (0,1,2,-4,-3,-2,-1): print(f'{r:7}{n_:4} step {f:3d}   ',*[f'{st[f,ix[k]]:8.1f}' for k in KS])
