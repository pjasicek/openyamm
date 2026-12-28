"""Hem points of the cleric's robe in pelvis space: share of points that reverse, and the size of the wobble after a 5 frame smoothing."""
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/motion_trace')
src=open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/motion_trace/cloth_motion.py').read().split('def report')[0]
src=src.replace("if (m.get('extras') or {}).get('openyamm_lods')","if m['name'].startswith('Cyclops')"); exec(compile(src.replace('Path(__file__).resolve().parent',"'%s'"%sys.path[0]),'cm','exec'))
g=G('',sys.argv[1])
for c in sys.argv[2:]:
    t,V,dom,W,idx=skinned(g,c)
    for lab,pre in(('hide','Loin'),('back hair','Hair'),('whiskers','Lock'),('discs','Disc')):
        s=np.array([d.startswith((pre,'B_'+pre)) for d in dom]); L=local(V[:,s],W,idx,{'Loin':'B_Pelvis','Hair':'B_Head','Lock':'B_Head','Disc':'B_Spine1'}[pre])*1000
        loop=np.abs(L[0]-L[-1]).max()<30
        k=np.array([1,4,6,4,1])/16; pad=np.concatenate([L[-3:-1],L,L[1:3]]) if loop else np.concatenate([L[:1]]*2+[L]+[L[-1:]]*2)
        sm=sum(k[i]*pad[i:i+len(L)] for i in range(5)); wob=np.linalg.norm(L-sm,axis=2); d=np.diff(L,axis=0); sp=np.linalg.norm(d,axis=2); dot=(d[1:]*d[:-1]).sum(2)
        rev=((dot<-.3*sp[1:]*sp[:-1])&(np.minimum(sp[1:],sp[:-1])>4)).mean(1)*100
        print(f'{c:9}{lab:12} wobble mm 95% {np.percentile(wob,95):5.1f} max {wob.max():5.1f} at {t[wob.max(1).argmax()]:.2f} | top speed {np.percentile(sp,99):.0f} mm/frame | turning back % per frame:',' '.join(f'{x:.0f}' for x in rev))
