"""Filter the collapse sequence on the visible figure. Score the final exports with compare6."""
from compare6 import *
import ctypes
from reduce5 import budgets

def select(level,threshold,extra,delta):
    screen=ctypes.CDLL(str(work/'screen6.so')).screen
    lib=dict(np.load(work/f'library{level}.npz'))
    reg=lib['regions']
    d=dict(np.load(work/f'catalog{level}.npz'))
    f,n,tex=d['faces'],d['normal'],d['uv']
    atlas=np.ascontiguousarray(d['atlas'],'f')
    assert atlas.shape[1:]==(2048,4) and tex.min()>=.5
    assert (tex.max((0,1))<np.array(atlas.shape[1::-1])-.5).all()
    changes=json.loads((work/f'changes{level}.json').read_text())
    # Assess the thin, independently attached wand before spending the error budget on cloth.
    changes.sort(key=lambda c:int(reg[c[0][0]]!='wand'))
    steps=np.array([i for a,b in changes for i in [len(a),*a,*b]],'i')
    start=np.ones(len(f),'i')
    start[[i for a,b in changes for i in b]]=0
    use=np.ones(len(changes),'i')
    m=np.linalg.pinv(tex[:,1:]-tex[:,:1],rcond=1e-6)
    def packed(v):return np.ascontiguousarray(v,'f')
    for k in [0,5,6,3,7,4,1,2,8,9]:
        clip,j=poses6[k]
        q=read_clip(clip)
        pos=np.vstack([q['v'][j],q['staff'][j]])[f]*scale4
        tangents=unit3(m@(pos[:,1:]-pos[:,:1]))
        rot=np.concatenate([np.einsum('vj,jkl->vkl',weight,q['r'][j,:len(bones)]),
                            np.tile(q['r'][j,len(bones)+1],(len(wand['v']),1,1))])
        normals=np.einsum('nmij,nmj->nmi',rot[f],n)
        total=0
        stats=[]
        for a in angles:
            R=camera(a).T
            for height in sizes[level][:extra]:
                (w,y),center,span=frame(k,a,height)
                coords=(pos-center)@R
                coords[:,:,:2]=[w*2,y*2]+coords[:,:,:2]*[1,-1]*4*y/span
                coords[:,:,2]=5-coords[:,:,2]*.001
                rgb,mask=render(k,a,height,0)
                reference=np.dstack((rgb@LUMA,mask))
                live=start.copy()
                result=np.zeros(2,'f')
                args=[packed(coords),packed(normals@R),tex,atlas,packed(tangents@R),packed(reference),steps,use,live]
                assert all(x.flags.c_contiguous for x in args)
                tol=([.03,.05][level-2]-delta*.001) if height==sizes[level][0] else 1.
                total+=screen(int(w),int(y),len(f),len(changes),*[ctypes.c_void_p(x.ctypes.data) for x in args],
                              ctypes.c_float(2*level-delta*.05),ctypes.c_float(tol),ctypes.c_float(threshold),6,
                              ctypes.c_void_p(result.ctypes.data))
                stats.append(result)
        print(level,k,total,live.sum(),np.max(stats,0)[0].round(2),np.min(stats,0)[1].round(4),flush=True)
    file=work/f'choice{level}.npz'
    np.savez(file,use=use,live=live)
    save(level,lib,live)
def save(level,lib,live):
    data={}
    for k in [*budgets,'wand']:
        keep=(lib['regions']==k)&(live>0)
        data[k]=lib['faces'][keep]
        if k=='head':np.savez(work/f'head{level}.npz',uv=lib['charts'][keep])
    for tri in [np.vstack([data[k] for k in budgets]),data['wand']]:
        e=np.vstack([tri[:,[i,(i+1)%3]] for i in range(3)])
        assert np.unique(e,axis=0).shape==e.shape
        assert np.count_nonzero(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==1) in (0,40)
    print(level,{k:len(t) for k,t in data.items()},flush=True)
    np.savez(work/f'cuts{level}.npz',**data)
if __name__=='__main__':select(int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]))
