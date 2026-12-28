from export import *
for model in names:
    for i in range(1,8):
        q=dict(np.load(L/f'{model}_{i}.npz'))
        x,f=q['v'],q['f']
        length=np.linalg.norm(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]),axis=1)
        if length.min()<1.e-10:
            b=length<1.e-10
            print(model,i,'collapsed',len(f[b]),np.unique(q['lab'][b]),x[f[b][0]])
        assert length.min()>=1.e-10
        if 'uv' in q:
            b=np.abs(np.linalg.det(q['uv'][:,1:]-q['uv'][:,:1]))<1.e-12
            if b.any():print(model,i,'uv',b.sum(),np.unique(q['lab'][b]))
            assert not b.any()
    print(model, 'passed')
