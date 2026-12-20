"""Independent geometric union and island separation at delivery density. Run in sparrow_venv."""
import numpy as np, shapely as sh,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
for part,n in [('body',2048),('head',1024)]:
    a=np.load(P/f'work/{part}_uv.npz')
    uv=a['uv']*n
    group=a['islands']
    polygons=sh.polygons(uv)
    islands=np.array([sh.union_all(polygons[group==i]) for i in np.unique(group)])
    overlap=sh.area(polygons).sum()-sh.area(sh.union_all(islands))
    gaps=sh.distance(islands[:,None],islands)
    np.fill_diagonal(gaps,np.inf)
    stats=dict(overlap_px2=float(abs(overlap)),minimum_gap=float(gaps.min()))
    print(part,stats)
    (P/f'review/s3/{part}_gap.json').write_text(json.dumps(stats))
    assert abs(overlap)<1.e-5 and gaps.min()>=3.9
