"""Paint, step 1: views2.py [set ...] -> work/repaint/<set>_<view>.png: the frozen mesh with the baked relief in flat material colours on slate blue, one set and one view per picture, for the picture model to paint over."""
from tx import *
COL=dict(Skin='d3a57e',Nail='e0b898',Shadow='5a3026',Lips='9a5f4a',Brass='b08a44',Tongue='6a3420',Brow='6b4a36',Hair='7a5b4c',White='cfc6b8',Iris='6f8f7c',Pupil='1a1614',Cap='77746f',Band='85827c',Seam='6a6762',Tunic='477a47',Gold='8f5c24',Lining='33432f',Blue='4c62b4',Belt='8a867f',Tin='a5a29a',Leather='a28f76',Purse='736849',Boot='5e2c1b',Sole='2e1a12',Leg='45220f',Wood='8a452c')
if __name__=='__main__':
    for s in (sys.argv[1:] or list(SETS)):
        key=SETS[s]['k']; q=geo(key); z=np.load(P/f'work/uv2/{key}_bake.npz'); Lo,size=layout(s,q); names=[str(x) for x in z['names']]; miss=[n for n in names if n not in COL]; assert not miss,miss
        own=z['own']; i=tuple(nd.distance_transform_edt(~own,return_distances=False,return_indices=True)); wn=z['world'][i]; ao=z['fine'][i][...,None]; flat=np.array([[int(COL[n][k:k+2],16)/255 for k in(0,2,4)] for n in names])[np.maximum(z['mat'],0)][i]**2.2; R2=2*S
        for v,A in Lo.items():
            dz,t,w=zbuf(s,q,A,size,R2); m=t.ravel()>=0; uv=np.einsum('ij,ijk->ik',w[m],q['uv'][t.ravel()[m]]); n=unit(sample(wn,uv)); c=sample(flat,uv); a=sample(ao,uv); key_=unit(A['d']*.75-A['r']*.45+A['u']*.55); s_=(.44+.13*(n@A['u'])[:,None])*(.35+.65*a)+.66*np.clip(n@key_,0,None)[:,None]*(.5+.5*a); im=np.tile(np.array([.075,.105,.19]),(R2*R2,1)); im[m]=c*s_*1.25
            im=im.reshape(S,2,S,2,3).mean((1,3)); png(np.clip(im,0,1)**(1/2.2),O/f'{s}_{v}.png')
        print('SET',s,'px per mm',round(S/size/1000,2),flush=True)
