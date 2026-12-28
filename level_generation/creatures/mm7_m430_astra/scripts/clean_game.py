"""Unlink only this worker's verified, completed private game mirror."""
from pathlib import Path
import shutil
P=Path(__file__).resolve().parents[1]
g=P/'work/private_game'
assert g.resolve()==g and (g/'.complete').is_file()
assert (P/'ready/sha256.txt').is_file()
assert {x.name for x in g.iterdir()}=={'assets','settings.ini','run_game.py','openyamm','.complete'}
assert {x.name for x in (g/'assets').iterdir()}=={'worlds','engine'}
assert {x.name for x in (g/'assets/worlds').iterdir()}=={'mm6','mm7','mm8'}
actor=Path('worlds/mm7/models/actors.yml')
assert not (g/'assets'/actor).samefile(P.parents[2]/'assets_dev'/actor)
assert shutil.rmtree.avoids_symlink_attacks
shutil.rmtree(g)
assert not g.exists() and (P.parents[2]/'assets_dev'/actor).is_file()
print('Removed private game mirror')
