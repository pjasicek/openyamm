"""Mount the two private cooks with the other development assets, then prepare native actor captures."""
from pathlib import Path
import yaml
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
import subprocess
def replace_private(source, dest):
    temp=dest.parent/(dest.name+'.pilot-tmp')
    if temp.exists(): temp.unlink()
    temp.hardlink_to(source)
    temp.replace(dest)

for version in ('before','after'):
    root=P/'work/roots'/version
    root.parent.mkdir(parents=True,exist_ok=True)
    if not root.exists():
        subprocess.run(['cp','-al',str(repo/'assets_dev'),str(root)],check=True)
    for world,stem in [('mm7','mm7_m434'),('mm8','mm8_m560')]:
        local=root/f'worlds/{world}/models'
        if version=='before':
            replace_private(P/f'work/before_rework/{stem}_runtime.glb',local/f'{stem}.glb')
        else:
            cooked=P/f'work/cooked_final/worlds/{world}/models'
            replace_private(cooked/f'{stem}.glb',local/f'{stem}.glb')
            for tex in (cooked/'textures').iterdir():
                if tex.is_file() and not tex.is_symlink(): replace_private(tex,local/'textures'/tex.name)
        out=P/f'review/game/{world}_{version}'
        out.mkdir(exist_ok=True,parents=True)
        steps=[{'wait':.5},{'console':'render hud off'}]
        for offset,ident in zip([-410,0,410],range(424 if world=='mm7' else 121,427 if world=='mm7' else 124)):
            steps.extend([{'console':f'actor spawn {ident} 1 {-9728+offset} -10440 161 friendly'},
                          {'console':'actor immobile last on'}])
        steps.extend([{'wait':.3},{'console':'render freeze on'},{'wait':.15},{'capture':'tiers'}])
        (out/'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,steps=steps),sort_keys=False))


