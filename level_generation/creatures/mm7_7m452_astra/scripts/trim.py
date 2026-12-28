"""An armhole section buried in the doublet breaks the pale outline in profile."""
from actor import *

wool = np.flatnonzero(tagsV == 'Fleece')
doublet = F[tags == 'Doublet']
with open(O / 'checks/trim.txt','w') as log:
    for clip in body.clips:
        time, world = g.world(clip)
        low = []
        for i in range(len(time)):
            v = vertices(world, i)
            d = fast.nearest(v[wool], v, doublet, .12)[0].reshape(2,26,7)
            low.append(d.max(axis=2).min(axis=1))
        low = np.array(low)*1000
        print(clip, len(time), 'minimum exposed height in mm L R', low.min(0).round(2),
              'at frames', low.argmin(0), file=log)
        assert np.all(low > 0), clip

