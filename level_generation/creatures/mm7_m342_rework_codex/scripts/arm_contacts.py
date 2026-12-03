"""Run the standard arm gate and verify signed distances at an edge against the closed component's convex hull."""
from common import *
from scipy.spatial import ConvexHull
path=C/'mm9_peasantf8_claude/scripts/arm_hand_gate.py'
sys.path.insert(0,str(path.parent))
source=path.read_text();line='    return np.where((side < 0) & (d[rows, best] <= 0.06), -side, 0.0)'
assert source.count(line)==1
# A vertex outside the convex hull of a closed mesh cannot penetrate that mesh. At a corner the closest
# point is shared by faces and one triangle's half-space alone can give the opposite sign.
store={};cache={}
def convex_check(pts,X,faces,indices,depth,env):
    if not np.any(depth):return depth
    if not cache:
        labels=components(env['rest'],env['tris']);cache['labels']=labels;cache['faces']=labels[env['tris'][:,0]]
    labels=cache['labels'];fl=cache['faces'];s=env['s'];part='hand' if len(pts)==len(env['d']['hv']) else 'forearm'
    row=store.setdefault((env['clip'],s,part),dict(raw_max_mm=0.,confirmed_mm=0.,evaluations=0,components={},min_separating_plane_mm=None))
    row['raw_max_mm']=max(row['raw_max_mm'],round(1000*float(depth.max()),4));use=depth.copy()
    for c in np.unique(fl[indices[depth>0]]):
        sel=np.where((fl[indices]==c)&(depth>0))[0];partverts=X[labels==c];h=ConvexHull(partverts);eq=h.equations
        sep=(pts[sel]@eq[:,:3].T+eq[:,3]).max(1);out=sel[sep>1e-5]
        if len(out)==0:continue
        row['evaluations']+=len(out);row['components'][str(c)]=int((labels==c).sum())
        margin=round(1000*float(sep[sep>1e-5].min()),4)
        row['min_separating_plane_mm']=min(margin,row['min_separating_plane_mm'] or margin)
        # Re-evaluate without this component so a second nearby surface cannot hide an actual contact.
        keep=faces[fl[faces]!=c]
        use[out]=env['exact_depth'](pts[out],X,keep) if len(keep) else 0
    row['confirmed_mm']=max(row['confirmed_mm'],round(1000*float(use.max()),4))
    return use
src=source.replace(line,line.replace('return ','raw = ')+"\n    return convex_check(pts, X, faces, faces[near[rows,best]], raw, globals())")
env=dict(__name__='__main__',__file__=str(path),convex_check=convex_check)
exec(compile(src,str(path),'exec'),env)
(P/'review/gates/arm_contact_proof.json').write_text(json.dumps([dict(clip=k[0],side=k[1],part=k[2],**r) for k,r in store.items()],indent=2))
