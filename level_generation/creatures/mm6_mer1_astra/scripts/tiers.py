from parts import *
from PIL import Image
folder=P.parent/'mm6_mer1/native_variants'
def lookup():
    samples=[]
    for a in range(5):
        row=[]
        for i in [252,253,770]:
            q=np.asarray(Image.open(folder/f'mer1sta{a}_{i}.png').convert('RGBA'))
            row.append(q[:,:,:3].reshape(-1,3))
        samples.append(np.hstack(row)[q[:,:,3].ravel()>0])
    x,c=np.unique(np.vstack(samples),axis=0,return_counts=True)
    mask=np.any(x[:,:3]!=x[:,3:6],axis=1)|np.any(x[:,:3]!=x[:,6:],axis=1)
    return x[mask].reshape(-1,3,3),c[mask]
if __name__=='__main__':
    x,c=lookup()
    print(len(x))
    for k in np.argsort(-c)[:30]:
        print(c[k],x[k].ravel())
