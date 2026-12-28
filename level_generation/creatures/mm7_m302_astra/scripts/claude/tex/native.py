"""native.py: which palette entries of the sprite change between the nine looks, where they sit, and the colour of each material on the lit side; writes review/claude/stop_b/native_looks.png (front and side of every look)"""
import sys; from pathlib import Path
D=Path(__file__).resolve().parents[1]; sys.path[:0]=[str(D),str(D.parent)]
from palettes import *
def index(i): n=np.array(Image.open(P.parent/f'mm7_m302/native/m302sa{i}.png').convert('RGBA')); d,k=cKDTree(swatches[58]).query(n[:,:,:3]); return k,n[:,:,3]>0
L=np.array([.2126,.7152,.0722])
if __name__=='__main__':
    O=P/'review/claude/stop_b'; O.mkdir(parents=True,exist_ok=True); rows=[]
    pal=np.stack([swatches[p] for p in swatches]).astype(int); ch=(np.abs(pal-pal[3]).max(2)>6).sum(0); print('palettes',list(swatches),'entries changing in 3 looks or more',np.flatnonzero(ch>=3).tolist())
    used=np.zeros(256,int)
    for i in range(5): k,m=index(i); used+=np.bincount(k[m],minlength=256)
    print('used and changing',[(int(j),int(used[j]),int(ch[j])) for j in np.flatnonzero((ch>=1)&(used>0))])
    for i in (0,2,4):
        k,m=index(i); y,x=np.where(m); y0,y1,x0,x1=y.min(),y.max()+1,x.min(),x.max()+1; row=[]
        for p in swatches:
            im=swatches[p][k].astype(int).copy(); im[~m]=196; c=im[y0:y1,x0:x1]; w=max(0,104-c.shape[1]); h=max(0,154-c.shape[0]); row.append(np.pad(c,((h,2),(w//2,w-w//2),(0,0)),constant_values=196)[-156:,:104])
        rows.append(np.concatenate(row,1))
    a=np.concatenate(rows,0); Image.fromarray(a.astype('u1')).resize((a.shape[1]*2,a.shape[0]*2),0).save(O/'native_looks.png'); print(a.shape)
    k,m=index(1); im=np.zeros((*k.shape,3),'u1'); im[m]=(90,90,90); im[m&(ch[k]>=3)]=(255,60,60); Image.fromarray(im).resize((k.shape[1]*6,k.shape[0]*6),0).save(P/'work/tmp/chg.png')
