#!/usr/bin/env python3
"""Writes icons.json: the nine Command talents of assets_dev/engine/data_tables/talents.yml (the Summoner's solo path)
with their effect texts, the tree colour identity and the subject to paint. Rerun after the table's texts change; the
subjects live here. Adapted from level_generation/ui/solo_talent_icons_20261114/scripts/make_icons_json.py."""
import json
import os

import yaml

STUDY = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
REPO = os.path.normpath(os.path.join(STUDY, '../../..'))

# Arms is steel and blood red, Archery wood and leaf green, Arcana violet and blue, Any gold and bone (the 2026-11-14
# set). Command: burnt amber and dark burnished bronze, with a teal spirit-bond light as the tree's mark.
PALETTE = {
    'command': 'COMMAND tree: burnt amber and dark burnished bronze (tawny fur, horn, aged bronze metal, a deep '
               'orange-amber ember glow behind the subject), with a TEAL spirit-bond light (blue-green, like a '
               'ghostly soul flame) as the tree\'s mark: every icon has some teal spirit light where the bond between '
               'master and pet shows. Not gold and bone (that is another tree), not leaf green, not violet.',
}

SUBJECTS = {
    'pack_leader': 'A grey WOLF head (left, in three-quarter view, snarling) and a red-skinned horned IMP head '
                   '(right, grinning) side by side, both looking out at the viewer, with ONE heavy bronze collar '
                   'ring like a crown arching above and behind both heads, a short teal glowing leash chain hanging '
                   'from it. The two heads under the ring are the whole shape: a pack under one master.',
    # Review retry (batch d): the first pick's dark brown brute was a muddy blob at 40 px.
    'mark_prey': 'ONE bright glowing teal hunter\'s mark (a round crosshair sigil: a ring with four inward '
                 'notches, no letters) hovering over the shoulders of a large LIT pale grey-green goblin-like brute '
                 'in side profile running to the right (strong upper-left light, a bright rim), filling most of the '
                 'square, with three bright amber claw-mark slashes across its back.',
    'feeding_frenzy': 'ONE pair of snarling beast jaws seen from the front (a wolf\'s open muzzle, wrinkled nose, '
                      'long fangs, drool), lunging forward with amber motion-blur streaks to both sides, inside a '
                      'thick bright amber-orange meter ring that is filled almost all the way round (a gauge arc, '
                      'not a frame), a teal spark where the ring is filling.',
    'bloodied_pact': 'ONE teal glowing spirit orb bursting apart in the centre, its glassy shards flying outward, '
                     'and from the shards a bright blood-red pact sigil (a circle with a jagged three-pointed star '
                     'inside, no letters) re-forming in the middle of the burst. Burst and re-forming sigil, '
                     'compact and round.',
    'swift_return': 'ONE ghostly teal-and-amber spirit wolf leaping up and out of a glowing amber summoning circle '
                    '(seen in perspective at the bottom), with ONE bold curved teal return arrow arcing over its '
                    'back from the right side back down toward the circle. The leaping wolf is the main shape.',
    'kinship': 'ONE human hand (from the left, palm open, bronze bracer at the wrist) and ONE large furry beast paw '
               'with claws (from the right) reaching toward each other, their palms joined by a bright glowing teal '
               'spirit thread that winds between them. Hand and paw are the whole shape.',
    'iron_hide': 'ONE thick beast-hide shield (a round shield made of a shaggy tawny beast pelt stretched over '
                 'riveted dark iron and grey stone plates), front view, with three wooden arrows glancing off and '
                 'snapping against it in small sparks, a faint teal sheen on the plates. The broad shield is the '
                 'main shape.',
    # Review retry (batch d): the first pick was a wide strip of two edge-on circles, two smudges at 40 px.
    'twin_bond': 'TWO glowing amber summoning circles seen from steeply above so each is nearly a full disc, one at '
                 'the upper left and one at the lower right, overlapping slightly like linked rings, a grey wolf in '
                 'one and a red horned imp in the other, joined by a bold teal spirit chain across the middle; it '
                 'fills the square.',
    'last_stand': 'ONE translucent teal-and-amber spirit beast (a wolf, side view facing left) leaping in front of '
                  'a battered round bronze shield lying on the ground behind it, and deflecting a downward steel '
                  'sword blade with its shoulder in a bright burst of sparks. The beast shielding the fallen '
                  'shield is the main read (no human figure).',
}


def main():
    with open(os.path.join(REPO, 'assets_dev/engine/data_tables/talents.yml')) as f:
        table = yaml.safe_load(f)
    entries = []
    for talent in table['talents']:
        if talent['tree'] != 'command':
            continue
        entries.append({'id': talent['id'], 'name': talent['name'], 'tree': talent['tree'], 'kind': talent['kind'],
                        'effect': talent['text'], 'palette': PALETTE[talent['tree']],
                        'subject': SUBJECTS[talent['id']]})
    with open(os.path.join(STUDY, 'icons.json'), 'w') as f:
        json.dump(entries, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for i, entry in enumerate(entries, 1):
        print(i, entry['id'], entry['tree'])


if __name__ == '__main__':
    main()
