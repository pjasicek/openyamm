"""signs_motion.py: do the signs flicker? First film the walk in slow motion at both levels:
  python3 -B scripts/ingame.py <project> signs1 --world mm8 --ids 55,56,57 --cand --gait walk --slow .05 --lod 1   (and signs2 ... --lod 2)
Then this script follows the green one through ten frames in a row, near and far: sign pixels, patches, brightness, and a strip per case. The start positions suit that camera only."""
import numpy as np; from PIL import Image; from scipy import ndimage as nd
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus'; R=P+'/review/ingame/'
load=lambda l,k: np.asarray(Image.open(R+f'signs{l}/walk_{k:02d}.png').convert('RGB'),float)
def head(a,x,y):
    m=(a.min(2)>105)&(a.max(2)-a.min(2)<45); m[:305]=0; m[440:]=0; m[:,:560]=0; m[:,1180:]=0; lab,n=nd.label(nd.binary_closing(m,iterations=1)); c=[nd.center_of_mass(lab==j+1) for j in range(n) if (lab==j+1).sum()>25]; return min(c,key=lambda c:(c[1]-x)**2+4*(c[0]-y)**2)
for l,start,x,y in ((1,20,None,None),(2,20,None,None),(1,150,None,None),(2,150,None,None)):
    # the green one is the right-hand figure in both parts
    a=load(l,start); y,x=head(a,1150,340); out=[]; st=[]; H=[]
    for k in range(start,start+10):
        a=load(l,k); y,x=head(a,x,y); H.append((round(float(y)),round(float(x)))); r=a[int(y)-12:int(y)+98,int(x)-45:int(x)+45]; g=(r[...,1]-r[...,0]>14)&(r[...,1]-r[...,2]>6); g[:28]=0; g[92:]=0; lab,n=nd.label(g); st.append((int(g.sum()),n,round(float(r[g].mean()),1))); out.append(Image.fromarray(r.astype('u1')).resize((300,366),0))
    v=np.array(st); print('LOD',l,'frames',start,'-',start+9,'head y,x',H[0],H[-1]); print('   sign pixels',v[:,0].astype(int).tolist(),'patches',v[:,1].astype(int).tolist(),'brightness',v[:,2].tolist())
    w=Image.new('RGB',(1500,732)); [w.paste(i,(n%5*300,n//5*366)) for n,i in enumerate(out)]; w.save(P+f'/review/B_ingame_signs_lod{l}_{start}.png')
