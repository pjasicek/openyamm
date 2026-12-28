"""Section of the glove along the forearm in every frame of a clip: hull area against rest, %, at .2 .35 .5 .65 .8 .95 of the way elbow - wrist, turn of hand against forearm and against the upper arm chain; weights of the rows (glovesize.py [clip ...])"""
import sys; sys.argv,CL_=[sys.argv[0],'none'],sys.argv[1:] or ['Attack']
src=open(__file__.replace('glovesize.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
from scipy.spatial import ConvexHull
a,b,h,t,u=(IX[f'B_R_{x}'] for x in ('Forearm','Hand','Hand','ForeTwist','UpperArm')); ax=B[b]-B[a]; L=np.linalg.norm(ax); ax=ax/L; i=np.unique(fs('Glove.arm')); s=(V[i]-B[a])@ax/L
print('glove rows along the forearm (0 elbow, 1 wrist): place, n, weights upper arm / forearm / twist / hand')
o=np.argsort(s); rows=np.split(o,np.nonzero(np.diff(s[o])>.02)[0]+1)
for r in rows: print('  %.2f..%.2f'%(s[r].min(),s[r].max()),len(r),W[i[r]][:,[u,a,t,h]].mean(0).round(2).tolist())
def area(q,ce,d):
    F2=fs('Glove.arm'); e=np.unique(np.sort(np.concatenate([F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,0]]]),1),axis=0); x,y=q[e[:,0]],q[e[:,1]]; m,n=(x-ce)@d,(y-ce)@d; k=(m*n<0); p=x[k]+(y[k]-x[k])*(m[k]/(m[k]-n[k]))[:,None]; p=p[np.linalg.norm(p-ce,axis=1)<.09]
    if len(p)<4: return np.nan
    e1=unit(np.cross(d,[.3,.5,.8])); e2=np.cross(d,e1); return ConvexHull(np.c_[p@e1,p@e2]).volume
T_=(.2,.35,.5,.65,.8,.93); r0=[area(V,B[a]+ax*L*k,ax) for k in T_]
for c in CL_:
    d=np.load(P/f'work/fin_{c}.npz'); q=skin(d['R'],d['p'],d['s']); p=d['p']; out=[]
    for f in range(len(p)): dx=unit(p[f,b]-p[f,a]); out.append([area(q[f],p[f,a]+(p[f,b]-p[f,a])*k,dx)/r for k,r in zip(T_,r0)])
    out=np.array(out)*100; print(c,'smallest %',np.nanmin(out,0).round().astype(int).tolist(),'at frames',np.nanargmin(np.where(np.isnan(out),999,out),0).tolist()); print('   mid by frame',out[:,2].round().astype(int).tolist())
    Rr=np.einsum('nba,nbc->nac',d['R'][:,a],d['R'][:,h]); st=np.degrees(Ro_.from_matrix(np.einsum('nba,nbc->nac',Rr[:-1],Rr[1:])).magnitude()) if (Ro_:=__import__('scipy.spatial.transform',fromlist=['Rotation']).Rotation) else 0; print('   hand against forearm, deg per frame',st.round().astype(int).tolist()); w=d['R'][:,h]; print('   hand in the world, deg per frame',np.degrees(Ro_.from_matrix(np.einsum('nba,nbc->nac',w[:-1],w[1:])).magnitude()).round().astype(int).tolist())
