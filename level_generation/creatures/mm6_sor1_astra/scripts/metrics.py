from motion import *
def metrics(G,role):
    z=[];u=[];hand=[];legs=[];knee=[]
    for g in G:
        xyz=skinning(g)
        z.append([xyz[:,2].min(),xyz[np.r_[*globals()['legs']],2].min()])
        row=[];leg=[];kn=[]
        for i,side in enumerate(sides):
            a,e,w,h,m,f=[anchor(g,side+' '+n) for n in ('UpperArm','Forearm','Hand','Thigh','XhalfCalf','Foot')]
            wrist=unit(w-e)
            F=g[index[side+' Hand'],:3,:3]@np.diag(signs[i])@basis
            ang=np.degrees(np.arcsin(np.clip(F.T@wrist,-1,1)))
            angle=lambda a,b:np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1)))
            row.append([np.linalg.norm(e-a),np.linalg.norm(w-e),angle(e-a,w-e),*ang[:2]])
            leg.append([np.linalg.norm(h-m),np.linalg.norm(f-m)])
            kn.append(angle(m-h,f-m))
        u.append(row)
        legs.append(leg)
        knee.append(kn)
    def ext(v):
        q=np.array(v).reshape(len(v),-1)
        return ' '.join(f'{a:.0f}/{b:.0f}' for a,b in zip(q.min(0),q.max(0)))
    print(role,'floor',ext(z),'arm',ext(u),'leg',ext(legs),'knee',ext(knee))
if __name__=='__main__':
    for role in sys.argv[1:] or clips:
        metrics(np.load(W/(role+'.npy')),role)
