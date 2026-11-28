"""Check Hesper's leap, claw and orb cues against the animation keys the game loads."""
from pathlib import Path
import sys

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO/'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model

ROOT = REPO/'output/hesper_hive/root'


def main():
    actors = yaml.safe_load((ROOT/'worlds/hesper/models/actors.yml').read_text())['actors']
    # All authored frames below are on the 30 fps source timeline.
    for family, attack_frame in (('cinderling', 22), ('pyregog', 40)):
        path = f'worlds/hesper/models/hh_{family}.glb'
        model = Model(Glb(ROOT/path))
        nodes = {n.get('name'): i for i, n in enumerate(model.glb.json['nodes'])}
        hands = [nodes['B_L_Hand']]
        if family == 'cinderling':
            hands.append(nodes['B_R_Hand'])
        times = model.clip_times('Attack')
        reach = [max(model.world(model.sample('Attack', t))[hands, 2, 3]) for t in times]
        markers = {'Attack': times[np.argmax(reach)]}
        assert abs(markers['Attack'] - attack_frame / 30) < .001, (family, markers)
        if family == 'pyregog':
            # The left arm strikes while the right hand holds its orb behind the claw.
            contact = model.world(model.sample('Attack', markers['Attack']))
            assert contact[nodes['B_L_Hand'], 2, 3] > contact[nodes['B_R_Hand'], 2, 3]
            orb = nodes['Socket_Orb']
            for clip, release_frame in (('Throw', 24), ('Cast', 56)):
                markers[clip] = next(t for t in model.clip_times(clip)
                                     if max(model.sample(clip, t).get(orb, model.rest[orb])[2]) < .01)
                assert abs(markers[clip] - release_frame / 30) < .001, (clip, markers[clip])
        rows = [actor for actor in actors if actor['model'] == path]
        assert len(rows) == 4, (path, len(rows))
        for actor in rows:
            anim = actor['animation']
            for role in ('attack_melee', 'attack_ranged', 'cast'):
                clip = anim['cast'] if role == 'cast' else actor['clips'][role]
                event = anim['events'][role]
                assert abs(event['impact'] - markers[clip]) < .001, (actor['descriptor'], role, event, markers[clip])
                if clip in ('Cast', 'Throw'):
                    assert anim['sockets'][event['release']] == 'Socket_Orb'
        print(f'{family}: {len(rows)} actor rows; ' + ', '.join(f'{k} {v:.3f} s' for k, v in markers.items()))


if __name__ == '__main__':
    main()
