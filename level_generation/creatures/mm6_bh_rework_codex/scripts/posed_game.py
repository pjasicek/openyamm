"""Hold simulation during the comparison, with the original five descriptors at explicit world yaw."""
from pathlib import Path
import math,yaml
P=Path(__file__).resolve().parents[1]
for world in ('mm6','xeen'):
    for version in ('before','after'):
        out=P/'review/game'/f'{world}_{version}'
        arena=yaml.safe_load((out/'display.arena.yml').read_text())
        for a in arena['monsters']:
            a['overrides']={'hold_post':'true','post_leash_radius':'0'}
        (out/'display.arena.yml').write_text(yaml.safe_dump(arena,sort_keys=False))
        party=arena['party']; shot=dict(name='tiers',position=party['position'],yaw=math.radians(party['yaw_degrees']),
            pitch=math.radians(4),commands=['render hud off','arena overlay off'])
        (out/'posed.yml').write_text(yaml.safe_dump(dict(output_dir=str(out),settle_seconds=.5,exit=True,shots=[shot]),sort_keys=False))
