from stand import *
def sup(R,root,s):
    """angle of the palm from full supination (0 = palm toward the bending side of the elbow, 90 thumb up, 180 full pronation)"""
    p=r.fk(R,root); S,E,W=(p[:,ix[f'B_{s}_{x}']] for x in ('UpperArm','Forearm','Hand')); e=unit(W-E); f=S-E; f=unit(f-e*(f*e).sum(1)[:,None]); m=R[:,ix[f'B_{s}_Hand']][:,:,2]; m=unit(m-e*(m*e).sum(1)[:,None]); k=1 if s=='L' else -1; return np.degrees(np.arctan2((np.cross(f,m)*e).sum(1)*k,(f*m).sum(1)))
if __name__=='__main__':
    B=BR[None].copy(); print('bind',sup(B,Bp[:1],'L'),sup(B,Bp[:1],'R')); print('stand',sup(R0s[None],r0s[None],'L'),sup(R0s[None],r0s[None],'R'))
    d=np.load(P/'work/c_Attack.npz'); print('attack L',sup(d['Attack|R'],d['Attack|p'][:,0],'L').round().tolist()); print('attack R',sup(d['Attack|R'],d['Attack|p'][:,0],'R').round().tolist())
