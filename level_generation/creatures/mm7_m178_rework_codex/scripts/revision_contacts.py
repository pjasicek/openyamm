"""Travel-compensated same-vertex intervals, including wrap, using real 3-D skin and interpolated authored keys."""
from revision_common import *
from scipy.spatial.distance import pdist
from scipy.spatial import ConvexHull, QhullError
import runpy
# Dense's geometry helpers do not execute either audit when neither side is requested.
args=sys.argv[:];sys.argv=['dense.py','helpers'];d=runpy.run_path(str(ROOT/'scripts/dense.py'));sys.argv=args
g=Glb(Path(args[1]));m=Model(g);gg=d['gates'];rg=gg.Glb(Path(args[1]));out={};sampling={}
def diameter(points,ids,phase,stride):
    # Compare every pair within a single loaded run, including runs straddling phase zero.
    xz=points[:,:,[0,2]].astype(float);xz[:,:,1]+=stride*phase[:,None]
    n=len(phase)-1;best=dict(drift_mm=0.,vertex=None,phases=None)
    for col,vertex in enumerate(ids):
        loaded=points[:,col,1]<.010
        if not loaded.any():continue
        flags=np.r_[loaded[:-1],loaded,False]
        starts=np.flatnonzero(flags&~np.r_[False,flags[:-1]])
        ends=np.flatnonzero(~flags&np.r_[False,flags[:-1]])
        for i,j in zip(starts,ends):
            if i>=n:continue
            if (i==0 and loaded[0] and loaded[-1]) and not loaded.all():continue
            ix=np.arange(i,min(j,i+n+1))
            if len(ix)<2:continue
            v=xz[ix%n,col].copy();v[:,1]+=(ix//n)*stride
            origin=v[0];shift=v-origin
            try:h=ConvexHull(shift).vertices
            except QhullError:
                axis=np.argmax(np.ptp(shift,axis=0));h=np.array([shift[:,axis].argmin(),shift[:,axis].argmax()])
            d=np.linalg.norm(v[h,None]-v[h][None,:],axis=2);a,b=np.unravel_index(d.argmax(),d.shape)
            if 1000*d[a,b]>best['drift_mm']:
                pair=ix[h[[a,b]]];best=dict(drift_mm=1000*d[a,b],vertex=int(vertex),phases=(phase[pair%n]+pair//n).tolist())
    return best
for clip,stride in [('Walk2',2.1506),('Walking',1.878),('Jog',2.9536),('Running',2.063),('Standing',0)]:
    keys=np.array(m.clip_times(clip));duration=keys[-1];ph=np.unique(np.r_[keys/duration,np.linspace(0,1,721)]);t=ph*duration
    sampling[clip]=dict(phases=len(ph),stored_key_times=len(keys),cycle_s=duration,stride_m=stride)
    a=next(x for x in rg.doc['animations'] if x['name']==clip);w=np.linalg.inv(gg.C)@rg.pose(a,t)
    vals=out[clip]={}
    for l in range(8):
        v,dom,mat=d['geom'](g,l);entry=vals[l]={};sides=[]
        for side in 'LR':
            ids=np.flatnonzero(np.isin(dom,[f'B_{side}_Foot',f'B_{side}_Toe0'])&(v[:,1]<.12))
            x=d['deform'](mat[ids],w,m);low=x[:,:,1].min(1);sides.append(low);z=v[ids,2]
            heel=z<np.quantile(z,.25);toe=z>np.quantile(z,.65)
            def intervals(mask):
                if mask.all():return [[0.,1.]]
                changes=np.flatnonzero(mask[1:]!=mask[:-1])+1
                edges=np.r_[0,changes,len(mask)-1];runs=[[ph[i],ph[j]] for i,j in zip(edges,edges[1:]) if mask[i]]
                if len(runs)>1 and mask[0] and mask[-1]:runs[0][0]=runs.pop()[0]-1
                return runs
            entry[side]={}
            for part,index in [('heel',heel),('toe',toe),('pad',~(heel|toe)),('sole',np.ones(len(z),bool))]:
                points=x[:,index];h=points[:,:,1].min(1);spans=intervals(h<.01)
                entry[side][part]=dict(ids=int(index.sum()),absolute_mm=[h.min()*1000,h.max()*1000],contact_phases=spans,
                     loaded_fraction=sum(j-i for i,j in spans),maximum_pairwise=diameter(points,ids[index],ph,stride),same_vertex_drift_mm=d['drift'](points,ph,stride,.01))
        support=np.min(sides,axis=0);entry['max_gap_mm']=support.max()*1000
    print(clip,[(s,{k:(round(v['same_vertex_drift_mm'],1),round(v['loaded_fraction'],2),round(v['absolute_mm'][0],1)) for k,v in vals[0][s].items()}) for s in 'LR'],round(vals[0]['max_gap_mm'],1),flush=True)
save(Path(args[2]),dict(source=sha(Path(args[1])),positive_travel_axis='+Z',up='+Y',sampling=sampling,data=out))
