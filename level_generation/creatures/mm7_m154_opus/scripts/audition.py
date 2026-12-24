"""Run donors on his body: audition.py Name+src+key=value... ... -> work/aud.npz (strip.py clips=aud.npz)."""
import sys
src = (__import__('pathlib').Path(__file__).parent / 'clips.py').read_text().split('# GAITS')[0]; exec(src)
for a in sys.argv[1:]: n, d, *kv = a.split('+'); gait(n, d, **{k: (v if k == 'fl' else v == '1' if k in ('even', 'mir') else float(v)) for k, v in (x.split('=') for x in kv)}); print(n, INFO[n])
np.savez_compressed(P / 'work/aud.npz', **OUT_)
