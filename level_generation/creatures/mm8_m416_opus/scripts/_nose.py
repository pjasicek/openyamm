from limb import *
v=Mesh.load(P/'work/body.npz').p['Body'][0]; m=v[(np.abs(v[:,0])<.004)&(v[:,2]>1.40)]; i=m[:,1].argmin(); print('nose tip',m[i])
S=Mesh.load(P/'work/suit.npz').p['Suit']; fm=np.load(P/'work/form.npz'); t=tri(np.asarray(S[1])); TR=Trunk(Tree(S[0],t[fm['arm'][t].mean(1)<.45]),z0=.90,z1=1.42,rmax=.17)
A_=np.arange(.94,1.42,.04); f_=lambda a:TR.pt(np.full(len(A_),a),A_)
for z,x,y,w in zip(A_,f_(0.)[:,1],f_(math.pi)[:,1],f_(math.pi/2)[:,0]): print(z.round(2),"front",x.round(3),"back",y.round(3),"half",w.round(3))
