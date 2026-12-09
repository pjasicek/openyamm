"""Measure the authored full-body chop in glTF metres (+Y up, +Z forward)."""
from common import *
from dense import animate,skin_matrix
def scan(f):
    rig=gg.Glb(f);m=gg.load_meshes(rig)[0];m.find_components();tip,edge=tip_geometry()
    stamps=[0,.25,.45,.6,.67,.75,.9,1.,1.05,1.1,1.125,1.2,1.45,1.8,2.4]
    t=np.unique(np.r_[stamps,np.linspace(0,2.4,481)]);w=world_at(rig,'Attack',t);mat=skin_matrix(m);v=animate(m,w,mat)
    markers={}
    for s in 'LR':
        mask=(m.weight([f'B_{s}_Foot',f'B_{s}_Toe*'])>.5)&(m.vertices[:,1]<.065)
        z=m.vertices[mask,2];pts=v[:,mask]
        for label,select in [('heel',z<np.quantile(z,.3)),('toe',z>np.quantile(z,.7))]:
            xyz=pts[:,select];markers[s+' '+label]=np.c_[xyz[:,:,0].mean(1),xyz[:,:,1].min(1),xyz[:,:,2].mean(1)]
    for name in ['B_Pelvis','B_Spine2','B_Neck','B_Head','B_L_Calf','B_R_Calf','B_R_Hand']:
        markers[name]=w[:,rig.names[name],:3,3]
    for name,pt in [('tip',tip),('edge',edge)]:
        M=w[:,rig.names['Sword']];markers[name]=M[:,:3,3]+M[:,:3,:3]@pt
    span={}
    for s in 'LR':
        pelvis=w[:,rig.names['B_'+s+'_Thigh'],:3,3];shoulder=w[:,rig.names['B_'+s+'_UpperArm'],:3,3]
        gap=np.linalg.norm(shoulder-pelvis,axis=1);span[s]=[float(gap.min()),float(gap.max())]
    return dict(sha256=sha(f),axes='glTF X lateral, Y up, Z forward. Toe/heel Y is the lowest weighted patch point.',shoulder_to_hip_m=span,
                markers=[dict(time_s=t[i],points={k:a[i] for k,a in markers.items()}) for i in np.flatnonzero(np.isin(t,stamps))])
save(ROOT/'review/chop.json',{s:scan(f) for s,f in [('before',BODY),('after',EXPORT)]})
