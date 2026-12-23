"""graft.py <before.glb> <out.glb> <level or sN>=<glb> ...: the installed file with single levels (3=, shadow s3=) taken from other files; everything else stays as it is. N=<glb>:M takes level M, sN=<glb>:M shadow level M, sN=<glb>:cM the merged colour level M colour level M turned into one."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G
g = G.Glb(sys.argv[1]); was = [(g.tris(k), g.tris(k, True)) for k in range(4)]
for x in sys.argv[3:]: k, f = x.split('='); f, _, m = f.partition(':'); g.merged(G.Glb(f), int(m[-1]), int(k[-1])) if m[:1] == 'c' else g.take(G.Glb(f), int(k[-1]), k[0] == 's', int(m[-1]) if m else None)
g.compact(); g.save(sys.argv[2]); g = G.Glb(sys.argv[2]); print('GRAFT', sys.argv[2], 'colour', [f'{a}->{g.tris(k)}' for k, (a, _) in enumerate(was)], 'shadow', [f'{b}->{g.tris(k, True)}' for k, (_, b) in enumerate(was)], round(Path(sys.argv[2]).stat().st_size / 1e6, 1), 'MB')
