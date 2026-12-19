"""Audit every reduced triangle at the centre and over its interior against nearest LOD0 points."""
from sheets4 import *
from patch5 import lookup,source
def metrics():
    results={}
    for l in [1,2,3]:
        for key in ['head','body','wand']:
            iswand=key=='wand'
            b=h if iswand else g
            prim=b.json['meshes'][l]['primitives'][int(key=='head')]
            t=b.accessor(prim['indices']).astype(int).reshape(-1,3)
            uv=b.accessor(prim['attributes']['TEXCOORD_0'])[t]
            ref,idx,w=source(key,l)
            tag=np.load(work/f'{key}_uv.npz')['tags'][idx[:,0]]
            tri=b.accessor(prim['attributes']['POSITION'])[t]@C*1000/scale4
            f=np.load(work/f'{key}{l}_proj.npz')['f']
            assert abs(tri-(wand['v'] if iswand else bind)[f]).max()<.001
            for j in range(3 if key=='body' else 1):
                m=maps(iswand,prim['material']+j)
                full=maps(iswand,3 if key=='head' else j)
                err=np.abs(lookup(m,w@uv)-lookup(full,ref)).mean(2)
                center=err[:,0]
                avg=err.mean(1)
                def pct(a):return np.percentile(a,[50,99]).round(3).tolist()
                log={}
                for name,ids in [('all',np.ones(len(t),bool))]+[(k,tag==k) for k in np.unique(tag)]:
                    log[name]=dict(count=int(ids.sum()),center=pct(center[ids]),triangle=pct(avg[ids]),interior=pct(err[ids]))
                k=key+str(l)+'abc'[j]
                results[k]=log
                print(k,log['all'],flush=True)
                if not j:print({z:[v['center'][1],v['triangle'][1]] for z,v in log.items() if max(*v['center'],*v['triangle'])>30},flush=True)
    (r4/'lookup.json').write_text(json.dumps(results,indent=2))
    for key,regions in results.items():
        for label,entry in regions.items():
            for sample in ['center','triangle']:
                median,p99=entry[sample]
                assert median<=6 and p99<=30,(key,label,sample,entry)
if __name__=='__main__':metrics()
