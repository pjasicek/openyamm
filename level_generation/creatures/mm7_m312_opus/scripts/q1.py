from mot import *
d=np.load(P/'work/clips.npz')
for c,f in (('Standing',0),('Walking',9),('Death',22),('Death',41)):
    R,p=d[c+'|R'][f],d[c+'|p'][f]
    print(c,f)
    for n in ('B_Pelvis','B_Spine','B_Spine1','B_Neck','B_Head','B_L_Clavicle','B_R_Clavicle','B_L_UpperArm','B_L_Hand','B_L_Thigh','B_L_Calf','B_L_Foot'):
        i=ix[n]; D=R[i]@BR[i].T; a=par[i]; Dr=D if a<0 else D@(R[a]@BR[a].T).T; e=Ro.from_matrix(D).as_rotvec(degrees=True).round(0); r=Ro.from_matrix(Dr).as_rotvec(degrees=True).round(0); print('  ',n,'world',e,'to parent',r,'at',p[i].round(2))
