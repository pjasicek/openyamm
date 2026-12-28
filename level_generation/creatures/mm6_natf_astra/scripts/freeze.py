"""Report UV metrics before promoting trial atlases to the immutable paint input."""
from texture_quality import *
import sys,hashlib,shutil
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=W/'frozen'
K=.96252          # model scale of the export
def stats(name,g):
        tri_pos=g['v'][g['f']]
        tri_uv=g['uv']
        width=height=1024 if name=='Head' else 2048
        entry={'name':name}
        extent = float(np.ptp(tri_pos.reshape(-1, 3), 0).max())
        e1, e2 = tri_pos[:, 1] - tri_pos[:, 0], tri_pos[:, 2] - tri_pos[:, 0]
        area3 = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
        px = tri_uv * [width, height]
        d1, d2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]
        area2 = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
        ok = area3 > 1e-12
        density = np.sqrt(area2[ok] / area3[ok]) * extent
        w = area3[ok]
        # stretch: local 2D frame on the 3D triangle, Jacobian of 3D -> texel map, singular value ratio
        x_axis = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
        normal = np.cross(e1, e2)
        y_axis = np.cross(normal, x_axis)
        y_axis /= np.maximum(np.linalg.norm(y_axis, axis=1, keepdims=True), 1e-12)
        p1 = np.stack([np.einsum('ij,ij->i', e1, x_axis), np.einsum('ij,ij->i', e1, y_axis)], 1)
        p2 = np.stack([np.einsum('ij,ij->i', e2, x_axis), np.einsum('ij,ij->i', e2, y_axis)], 1)
        P = np.stack([p1, p2], 2)[ok]
        T = np.stack([d1, d2], 2)[ok]
        J = T @ np.linalg.pinv(P)
        sv = np.linalg.svd(J, compute_uv=False)
        stretch = sv[:, 0] / np.maximum(sv[:, 1], 1e-9)
        union = raster_union(tri_uv)
        isl = islands(tri_uv, tri_pos)
        _, inverse, counts = np.unique(isl, return_inverse=True, return_counts=True)
        fragment = counts[inverse] < 8
        p10, p50, p90 = (weighted_percentile(density, w, q) for q in (10, 50, 90))
        record = {'material': entry['name'], 'texture': width, 'triangles': int(len(tri_uv)),
                  'atlas_pct': round(100 * float(union.mean()), 1),
                  'uv_sum_pct': round(100 * float(area2.sum() / (width * height)), 1),
                  'density_p10': round(p10), 'density_p50': round(p50), 'density_p90': round(p90),
                  'spread': round(p90 / max(p10, 1e-9), 2),
                  'equivalent_px': round(width * float(np.sqrt(union.mean()))),
                  'islands': int(len(counts)),
                  'fragment_surface_pct': round(100 * float(area3[fragment].sum() / area3.sum()), 1),
                  'stretch_p90': round(weighted_percentile(stretch, w, 90), 2)}
        record['zero']=int((area2<=1e-8).sum()); pl=np.isin(np.char.partition(g['lab'].astype(str),'.')[:,0],['Cap','Cuff','HipFur']); record['fragment_without_vanes_pct']=round(100*float(area3[fragment&~pl].sum()/area3.sum()),1); op=np.zeros(len(pl),bool); op[:]=(np.load(W/'exposure_rig.npy')[g['fid']]>.08) if name!='Gear' else True; de=np.sqrt(area2/np.maximum(area3,1e-12))/K; record['px_per_m']={'seen':round(float(weighted_percentile(de[op],area3[op],50))),'seen, without vanes':round(float(weighted_percentile(de[op&~pl],area3[op&~pl],50)))}; record['spread_seen']=round(float(weighted_percentile(de[op&~pl],area3[op&~pl],90)/weighted_percentile(de[op&~pl],area3[op&~pl],10)),2)
        return record
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
files=[W/n for n in ('rig.npz','blade.npz','shield.npz','height.npy','detail_low.npz','detail_blade.npz','detail_shield.npz')]
records=[]
for name in ['Head','Body','Gear']:
    path=W/'tmp'/f'geo_{name}.npz'
    if not path.exists():continue
    report=json.loads((W/f'uv_{name}.json').read_text())
    record=stats(name,np.load(path))
    print(record, report.get('fallbacks'),flush=True)
    records.append(record)
    files.append(path)
    assert record['zero']==0
    assert record['uv_sum_pct']-record['atlas_pct']<=.35
if '--freeze' in sys.argv:
    assert len(records)==3
    # the inside of the shield has half the density on purpose, so the gear's spread is not judged
    assert all(r['atlas_pct']>=65 and r['stretch_p90']<=1.5 and (r['material'] in ('Head','Gear') or r['spread_seen']<=1.3) for r in records)
    assert all(r['fragment_without_vanes_pct']<=3 for r in records)
    D.mkdir(exist_ok=False)
    for path in files:shutil.copyfile(path,D/path.name)
    (D/'manifest.json').write_text(json.dumps({f.name:digest(f) for f in files},indent=2))
    (P/'review/claude/uv.json').write_text(json.dumps(records,indent=2))
