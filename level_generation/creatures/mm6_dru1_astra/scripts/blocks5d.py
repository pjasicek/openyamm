"""Fit the few remaining high-contrast cut texels to the desktop BC7 encoder."""
import subprocess,tempfile
from seams5d import *

def encode(tiles):
    # Batch the trial blocks. Preserve the cooker's 6 to 4 area filter on the 384 atlas.
    step=tiles.shape[1]
    n=2**int(np.ceil(np.log2(np.sqrt(len(tiles)))))
    buf=np.zeros((n*n,step,step,3),'B')
    buf[:len(tiles)]=tiles
    image=buf.reshape(n,n,step,step,3).transpose(0,2,1,3,4).reshape(n*step,n*step,3)
    with tempfile.TemporaryDirectory(dir=stage) as cwd:
        png=Path(cwd)/'fit.png'
        output=png.with_suffix('.oytex')
        jobs=png.with_suffix('.tsv')
        Image.fromarray(image).save(png,compress_level=1)
        jobs.write_text(f'{png}\t{output}\tbc7\tsrgb\t0\t0\t1024\t0\t0\n')
        subprocess.run([P.parents[2]/'build/game/openyamm_model_texture_cook',jobs],
                       check=True,stdout=subprocess.DEVNULL,timeout=60)
        cooked=decode(output)[0]
    return cooked.reshape(n,4,n,4,3).transpose(0,2,1,3,4).reshape(-1,4,4,3)[:len(tiles)]

def compression_fit(rgb,side,ids,wt):
    stride=4*len(rgb)//side
    count=side//4
    indices=ids.reshape(-1,2,4)
    weights=wt.reshape(-1,2,4)
    y,x=divmod(indices,side)
    keys=(y//4)*count+x//4
    used,lookup=np.unique(keys,return_inverse=True)
    lookup=lookup.reshape(keys.shape)
    sy,sx=divmod(used,count)
    iy=sy[:,None,None]*stride+np.arange(stride)[None,:,None]
    ix=sx[:,None,None]*stride+np.arange(stride)[None,None,:]
    blocks=rgb[iy,ix]
    actual=linear(encode(blocks).astype(float)/255)
    def residual(vals,coefs):
        c=srgb((vals*coefs[...,None]).sum(-2))
        return 255*(c[...,0,:]-c[...,1,:])
    # Each trial changes just one edge sample's strongest texel. Keep a change only
    # when the worst error over every affected edge improves after compression.
    for _ in range(32):
        vals=actual[lookup,y%4,x%4]
        error=residual(vals,weights)
        k,c=np.unravel_index(abs(error).argmax(),error.shape)
        if abs(error[k,c])<7.38:break
        candidates=[]
        changes=[]
        for j in np.unique(lookup[k]):
            for b,d in np.argwhere((lookup[k]==j)&(weights[k]>.04)):
                ty,tx=(np.array([y[k,b,d],x[k,b,d]])%4+.5)*stride/4
                for delta in [-8,-5,-3,-2,-1,1,2,3,5,8]:
                    tile=blocks[j].copy()
                    tile[int(ty),int(tx),c]=np.clip(int(tile[int(ty),int(tx),c])+delta,0,255)
                    candidates.append(tile)
                    changes.append(j)
        trials=linear(encode(np.asarray(candidates)).astype(float)/255)
        best=None
        for j in np.unique(changes):
            region=(lookup==j).any((1,2))
            take=np.flatnonzero(changes==j)
            data=np.repeat(vals[None,region],len(take),axis=0)
            a,b,d=np.where(lookup[region]==j)
            data[:,a,b,d]=trials[take[:,None],y[region][a,b,d]%4,x[region][a,b,d]%4]
            scores=abs(residual(data,weights[region])).max((1,2))
            row=(scores.min(),take[scores.argmin()])
            if best is None or row<best:best=row
        value,index=best
        if value>=abs(error[k,c]):break
        j=changes[index]
        blocks[j]=candidates[index]
        actual[j]=trials[index]
    rgb[iy,ix]=blocks
    print('BC7 peak',round(abs(error).max(),3),flush=True)
