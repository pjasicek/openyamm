from performance import *
def dot(a,b):return np.sum(a*b,axis=-1)
def wrists(x,q,E,s):
    j=5*s
    w=x[:,arms[s][-1]]
    fore=unit(w-E[:,s]);hand=unit(x[:,digits[j+2][0]]-w)
    across=unit(x[:,digits[j+1][0]]-x[:,digits[j+4][0]])
    normal=unit(np.cross(across,hand))*(2*s-1)
    bend=np.rad2deg(np.arcsin(dot(fore,normal)))
    dev=np.rad2deg(np.arcsin(dot(fore,across)))
    elbow=np.rad2deg(np.arccos(dot(fore,unit(E[:,s]-x[:,spine]-(q[:,spine]@(np.array([(1-2*s)*219.,0,1304])-heads[spine]))))))
    return np.array([elbow,dev,bend])
if __name__=='__main__':
    for role in sys.argv[1:] or roles:
        data=np.load(work/(role+'.npz'))
        x,q,e=data['x'],data['r'],data['e']
        delta=Rot.from_matrix((q[1:]@q[:-1].swapaxes(-2,-1)).reshape(-1,3,3)).as_rotvec().reshape(-1,len(keys),3)
        worst=np.linalg.norm(delta,axis=2)*57.3
        f,j=np.unravel_index(worst.argmax(),worst.shape)
        print(role,keys[j],f,int(worst[f,j]),'travel',np.linalg.norm(np.diff(x,axis=0),axis=-1).max().round(1))
        for s in (0,1):
            a=wrists(x,q,e,s)
            print(s,a.min(1).round(1),a.max(1).round(1))
