"""Dark inner surfaces that come out through the cloth: a visible dark triangle point (front side towards the viewer) with its own coat or breeches surface behind it within 40 mm. poke.py <glb> : per clip and frame the count of rays (from 12 directions, 8 mm grid) whose first front-facing hit is Lining/Dark although an outer surface that faces the same way lies up to 40 mm behind it"""
import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('poke.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
dark=np.array([str(n).startswith(('Lining','Dark')) for n in PN]); cloth=np.array([str(n).startswith(('Coat','Breeches','Mail','Glove')) for n in PN])
def run(q,az,step=.008):
    a=np.radians(az); D=np.array([np.sin(a),np.cos(a),0.]); D=-np.array([np.sin(a),-np.cos(a),0.]) ; X=np.cross(D,[0,0,1]); T=q[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f=n@D<0; T,pn,dk,cl=T[f],PN[f],dark[f],cloth[f]
    u=T@X; z=T[...,2]; t=T@D; best={}; clo={}
    for k in range(len(T)):
        if not(dk[k] or cl[k]): continue
        for iu in range(int(np.ceil(u[k].min()/step)),int(u[k].max()//step)+1):
            for iz in range(int(np.ceil(z[k].min()/step)),int(z[k].max()//step)+1):
                M=np.array([[u[k][1]-u[k][0],u[k][2]-u[k][0]],[z[k][1]-z[k][0],z[k][2]-z[k][0]]]); de=M[0,0]*M[1,1]-M[0,1]*M[1,0]
                if abs(de)<1e-10: continue
                r=(iu*step-u[k][0],iz*step-z[k][0]); b=(r[0]*M[1,1]-M[0,1]*r[1])/de; c=(M[0,0]*r[1]-M[1,0]*r[0])/de
                if b<0 or c<0 or b+c>1: continue
                d_=t[k][0]+b*(t[k][1]-t[k][0])+c*(t[k][2]-t[k][0]); s=best if dk[k] else clo; key=(iu,iz)
                if key not in s or d_<s[key][0]: s[key]=(d_,str(pn[k]))
    out={}
    for key,(d_,n_) in best.items():
        if key in clo and 0<clo[key][0]-d_<.04: out.setdefault((n_,clo[key][1]),[]).append(round((clo[key][0]-d_)*1000))
    return {k:(len(v),max(v)) for k,v in out.items()}
if __name__=='__main__':
    for c in ('Standing','Walk','Run','Attack','Hit','Death','Fidget'):
        d=np.load(P/f'work/fin_{c}.npz'); q=skin(d['R'],d['p'],d['s']); tot={}
        for f in range(0,len(q),3 if c!='Fidget' else 9):
            for az in (0,45,90,135,180,225,270,315):
                for k,(n,m) in run(q[f],az).items():
                    o=tot.setdefault(k,[0,0,'']); 
                    if n>o[0]: o[0]=n; o[2]=f'f{f} view {az}'
                    o[1]=max(o[1],m)
        print(c,{' > '.join(k):v for k,v in sorted(tot.items(),key=lambda x:-x[1][0])},flush=True)
