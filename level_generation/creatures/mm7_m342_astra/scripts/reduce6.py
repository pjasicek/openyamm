"""LOD0 cuts on the accepted GLB. Stage 4 IDs identify the welded vertex behind each split corner."""
from pathlib import Path
import hashlib, json, sys
import numpy as np
from scipy.ndimage import gaussian_filter

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / path) for path in ('claude_shared/floor', 'mm7_m274_texpass_claude/scripts')]
from glb_pose import Glb, Model, COMPONENTS
from viewer_variants import image, bake
import mpqem

work = P / 'work'
stage = work / 's6'
out = P / 'review/s6'
source = work / 'before_reduce/mm7_m342.glb'
export = P / 'export/mm7_m342.glb'
assert hashlib.sha256(source.read_bytes()).hexdigest() == '2f4d3c67a689cea10f179882a9385996e3a5afe5b9b3176d96e176c95903f720'
bound = np.load(work / 'bound.npz')
V, T, tags = bound['v'], bound['tri'], bound['tag']
names = ('VillageWoman', 'VillageWomanHead')
steps = ('light', 'middle', 'deep')
groups = {
    # Maximum per-collapse displacement in mm, then retention ratios.
    'Hair': (2.5, .70, .635, .60),
    'Skirt': (6, .84, .76, .68),
    'Lining Stocking Petticoat Ruffle': (10, .78, .69, .60),
    'Shoe': (4, .74, .66, .58),
    'Skin Bodice Frill Sleeve Band Cuff Arm': (4, .75, .715, .65),
    'Hand': (2, .75, .68, .60)
}
sections = json.loads((work / 'sections.json').read_text())
paths = json.loads((work / 'rings.json').read_text())
fingers = [v for chain in paths for row in chain for v in row]
fixed = np.r_[fingers, np.ravel(sections['armhole']), V[:,2].argmax()]
# The grip-side palm and thumb saddle, the two edges of the arm band and gathered cuff.
for offset in (0, sections['arm_size']):
    rims = [v for j in (4,6,11,12,14,15,16,17) for v in sections['sleeve'][j]]
    palm = sections['palm']
    pads = [palm+i for i in range(63) if (i + int(i>=16)) % 16 not in range(2,8)]
    fixed = np.r_[fixed, np.array(rims+pads) + offset]

def parts(g):
    assert any(n.get('name')=='M342' and n.get('mesh')==0 for n in g.json['nodes'])
    for j, p in enumerate(g.json['meshes'][0]['primitives']):
        ids = np.load(work / 's4' / (names[j]+'_ids.npy'))
        attrs = {k:g.accessor(i).astype(float) for k,i in p['attributes'].items()}
        tri = g.accessor(p['indices']).astype(int).reshape(-1,3)
        idx = np.flatnonzero(bound['head']==j)
        assert np.array_equal(ids[tri], T[idx])
        assert np.allclose(attrs['POSITION'], V[ids][:,[0,2,1]]*[1,1,-1], atol=2e-7, rtol=0)
        yield p, attrs, tri, ids, idx

def colours(g, p):
    maps = p['extensions']['KHR_materials_variants']['mappings']
    result = []
    for tier in range(9):
        mat = g.json['materials'][next(m['material'] for m in maps if tier in m['variants'])]
        base = image(g.json, g.bin, mat['pbrMetallicRoughness']['baseColorTexture']['index'])
        mask = image(g.json, g.bin, mat['extras']['openyamm_region_mask']['index'])
        rgb = bake(base.convert('RGB'), mask, mat['extras']['openyamm_region_ramps'])
        result.append(gaussian_filter(rgb.astype('f'), (1.5,1.5,0)))
    return result

def ladder(refine=False):
    g = Glb(source)
    model = Model(g)
    poses = []
    assert len(model.clips)==8
    for clip in model.clips:
        end = model.clip_times(clip)[-1]
        for t in np.r_[np.arange(0,end,.1),end]:
            poses.append([v for v,_ in model.skinned_positions(model.world(model.sample(clip,t)))])
    print(len(poses), 'poses', flush=True)
    for j, (p, a, tri, ids, idx) in enumerate(parts(g)):
        maps = colours(g, p)
        name = names[j]
        mpqem.CHART.update(mpqem.chart_masks([dict(a, T=tri, material=name)], res=len(maps[0])))
        pos = np.stack([q[j] for q in poses])
        keep = np.ones(len(tri), bool)
        results = [[] for _ in steps]
        for label, (limit, *ratios) in groups.items():
            if refine and label=='Skirt':
                continue
            sub = np.flatnonzero(np.isin(tags[idx],label.split()))
            if not len(sub):
                continue
            keep[sub] = False
            locked = np.isin(ids, fixed) | np.isin(ids, T[~np.isin(tags,label.split())])
            if refine:
                # The two folds below the nape slide over each other on a full look turn.
                if label=='Hair':
                    locked |= (V[ids,2] > 1.255) & (V[ids,2] < 1.39)
                # Preserve the knuckle fan, the waving ruffle peak in Jog and the inner fold in Death.
                locked |= np.isin(ids, np.r_[T[np.isin(T,fingers).any(1)].ravel(),4082,4184])
                # The shoe top turns back against the stocking. Keep it and the moving lining at the ankle.
                z = V[:,2]
                seam = np.intersect1d(T[tags=='Shoe'], T[tags=='Stocking'])
                ankle = T[(tags=='Shoe') & (z[T].max(1)>.085)]
                inner = np.unique(T[tags=='Lining'])
                locked |= np.isin(ids,np.r_[ankle.ravel(),T[np.isin(T,seam).any(1)].ravel(),
                                            inner[(z[inner]>.105)&(z[inner]<.58)]])
                if label.startswith('Skin'):
                    limit = 5.2
                if label=='Shoe':
                    limit = 5
            pr = mpqem.Prim(name+'/'+label, a['POSITION'], a['TEXCOORD_0'], tri[sub],
                            a['JOINTS_0'], a['WEIGHTS_0'], pos, np.zeros(len(sub),bool), locked, maps, seams=True)
            pr.limit = limit / 1000
            for rows, (f, ix) in zip(results, pr.ladder(ratios), strict=True):
                rows.append(np.column_stack((sub[ix], f)))
            del pr
        for tag, rows in zip(steps,results):
            if refine:
                if tag!='deep':
                    continue
                prev = np.load(stage/f'deep_{j}.npy')
                rows.append(prev[keep[prev[:,0]]])
                table = np.vstack(rows)
                np.save(stage/f'fit_{j}.npy',table[table[:,0].argsort()])
                continue
            rows.append(np.column_stack((np.flatnonzero(keep),tri[keep])))
            table = np.vstack(rows)
            table = table[table[:,0].argsort()]
            np.save(stage/f'{tag}_{j}.npy',table)
        del maps

def pack(tag):
    # The source dedicates a packed buffer view to each attribute, including the merged shadow.
    g = Glb(source)
    doc = g.json
    changes = {}
    def replace(i, data):
        acc = doc['accessors'][i]
        buf = acc['bufferView']
        assert buf not in changes and not acc.get('byteOffset') and 'byteStride' not in doc['bufferViews'][buf]
        data = np.asarray(data, dtype=COMPONENTS[acc['componentType']])
        acc['count'] = len(data)
        for key in ('min','max'):
            if key in acc:
                acc[key] = getattr(data.reshape(len(data),-1), key)(axis=0).tolist()
        changes[buf] = data.tobytes()
    def rewrite(p, t):
        used, local = np.unique(t, return_inverse=True)
        for acc in p['attributes'].values():
            replace(acc, g.accessor(acc)[used])
        replace(p['indices'], local.ravel())
    shadow = doc['meshes'][4]['primitives'][0]
    offset = 0
    caster, rows = [], []
    for j,(p, a, tri, ids, idx) in enumerate(parts(g)):
        table = np.load(stage/f'{tag}_{j}.npy')
        t = table[:,1:]
        for k,acc in shadow['attributes'].items():
            assert np.array_equal(g.accessor(acc)[offset:offset+len(ids)],a[k])
        caster.append(t+offset)
        offset += len(ids)
        rows.append(np.column_stack((idx[table[:,0]], ids[t])))
        rewrite(p, t)
    rewrite(shadow, np.vstack(caster))
    binary = bytearray()
    for i,view in enumerate(doc['bufferViews']):
        begin = view.get('byteOffset',0)
        data = changes.get(i,g.bin[begin:begin+view['byteLength']])
        binary += bytes(-len(binary)%4)
        view.update(byteOffset=len(binary),byteLength=len(data))
        binary += data
    g.bin = binary
    doc['buffers'][0]['byteLength'] = len(binary)
    g.write(stage/f'{tag}.glb')
    table = np.vstack(rows)
    table = table[table[:,0].argsort()]
    f = table[:,1:]
    edges = {(a,b) for row in f for a,b in zip(row,np.roll(row,1))}
    assert len(edges)==3*len(f) and all((b,a) in edges for a,b in edges)
    np.savez(stage/f'{tag}.npz',tri=f,tag=tags[table[:,0]],which=table[:,0])
    print(tag, [len(t) for t in caster],len(f),round(100*(1-len(f)/len(T)),2),'% saved')

def fit():
    ladder(refine=True)
    pack('fit')

if __name__=='__main__':
    stage.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    if 'fit' in sys.argv:
        fit()
        sys.exit()
    if 'pack' not in sys.argv:
        ladder()
    for tag in steps:
        pack(tag)
