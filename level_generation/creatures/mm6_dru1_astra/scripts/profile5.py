"""Silhouette stations on the supplied 1254 px portraits and 1024 x 1536 body studies."""
from sculpt5 import *
from features import sections

# One trace per original, reflected horizontally for 10. Five pixel vertical pitch
# up to the chin, then follow the return towards the neck.
profiles={
 8:(525,[270,271,274,278,284,300,308,309,308,307,304,300,299,300,303,306,311,309,306,305,306,308,314,
         318,321,323,323,322,321,320,319,319,320,321,323,327,332,340],
    [(350,712),(360,713),(370,712),(380,711),(390,709),(400,706),(410,704),(420,702),(430,699),(440,697),(444,697)]),
 10:(540,[273,274,276,280,285,296,309,311,310,309,308,305,302,303,305,308,312,316,313,311,311,312,
          314,322,326,329,331,331,330,329,328,328,328,329,331,333,336,341,349],
     [(360,733),(370,734),(380,734),(390,732),(400,731),(410,728),(420,726),(430,724),(440,722),(450,721),(454,721)])}
mid=[115,131,147,163,179,195,211,226,669,650,631,612,602,622,641,660,679,265,280,295,310,325,340]

def dense(a):
    f=np.arange(20)[:,None]/20
    return np.vstack([((1-f)*a[:-1,None]+f*a[1:,None]).reshape(-1,2),a[-1]])

def shape(v):
    data={}
    for i,(y,x,curve) in profiles.items():
        ref=np.vstack([np.c_[x,y+np.arange(len(x))*5],curve])
        ref=(ref-ref[0])/((713-432 if i==8 else 734-452)/(v[361,2]-v[325,2]))
        points=(v[mid]-v[115])[:,1:]*[1,-1]
        a=np.arctan2(*points[-1,::-1])-np.arctan2(*ref[-1,::-1])
        ref=ref@[[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]
        e=[]
        for p,q in [(points,ref),(ref,points)]:
            p=dense(p)
            errs=cKDTree(dense(q)).query(p)[0]
            e.append([errs.max(),*p[errs.argmax()]])
        data[i]=dict(pitch_deg=np.degrees(a),deviations_mm=e,maximum_mm=max(u[0] for u in e))
    return data

if __name__=='__main__':
    for v in [base,np.load(cache/'shape.npy')]:
        for i,k in shape(v).items():print(i,round(k['pitch_deg'],2),np.round(k['deviations_mm'],2))
