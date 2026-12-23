"""records.py: our row in astra_prompts/README.md and our lessons under "From the wave" in ASTRA_TIPS.md (own lines only, temporary file and rename). Run through opus_wave/shared.sh, once."""
import os
from pathlib import Path
C = Path(__file__).resolve().parents[2]
def put(p, f):
    s = p.read_text(); n = f(s); assert n != s; t = p.with_name(p.name + '.m464_new'); t.write_text(n); os.chmod(t, p.stat().st_mode & 0o777); os.replace(t, p); print('written', p)
def row(s):
    a = [l for l in s.split('\n') if l.startswith('| [B02](mm8/B02_mm8_m464.md)')]; assert len(a) == 1 and a[0].endswith('| open |'), a
    return s.replace(a[0], a[0][:-len('open |')] + 'installed 2026-12-23 (`mm8_m464_opus`), made by Claude instead of Astra; own attack clip, hair per tier; waiting for the user\'s look |')
LESSON = '''- **Hair per tier needs its own mask** (vampire townswoman): head as a second material with its own region mask and ramps; hair 1, brows about .4, lashes near 0, skin and embroidery 0
  (`mm8_m464_opus/scripts/compose.py`, `face_paint.py`). Paint the strands as noise averaged along the flow lines of the locks, no strand narrower than three texels: finer ones turn to flecks.
- **A hair-thin dark scratch may be no paint:** one triangle was turned over under the eye. List the faces whose normal points against their vertex normals before repainting; two vertices moved by .7 mm cured it.
- **Black dashes in thin brows at LOD3, in the game only:** the cook halves LOD3 maps to 256 and sharpens every map it halves. Deliver the LOD3 head map at 256, and make the front of the far face one flat chart
  read by rays from the front, so no seam and no lid rim lands in eye, nose or mouth (`far_maps.py`, `whole_face()`).
- **Studs and buttons on a coarser boot sink in half:** set each on the point with the same UV and raise it until no facet ridge shows through (`lods.py`, `lift()`).
'''
def tips(s):
    assert LESSON[:40] not in s; i = s.index('From the wave'); assert i > 0
    j = s.find('\n## ', i); return s.rstrip('\n') + '\n' + LESSON if j < 0 else s[:j].rstrip('\n') + '\n' + LESSON + s[j:]
put(C / 'astra_prompts/README.md', row); put(C / 'opus_wave/ASTRA_TIPS.md', tips)
