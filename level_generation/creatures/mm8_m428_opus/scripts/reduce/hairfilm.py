"""hairfilm.py <tag> <model.glb> [film.py options]: film.py with the run and the walk from behind, several frames each (the hair over the dress)."""
import runpy, sys; from pathlib import Path; S = Path(__file__).resolve().parent; sys.path.insert(0, str(S)); import chars
c = chars.CH['mm8_m428']; V, M = {}, {}
for clip, n, times in (('Running', 'r', (.05, .18, .3, .37, .48, .6)), ('Walk2', 'w', (.1, .35, .6, .85))):
    for i, t in enumerate(times): M[f'F_{n}{i}'] = (clip, t); V[f'{n}{i}'] = (f'F_{n}{i}', (150, 180, 210)[i % 3] if (clip, t) != ('Running', .37) else 150, 0, 0)
c['moments'] = M; c['views'] = V; sys.argv = [str(S / 'film.py'), 'mm8_m428', *sys.argv[1:]]; runpy.run_path(sys.argv[0], run_name='__main__')
