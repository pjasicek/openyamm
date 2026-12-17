#!/usr/bin/env python3
"""Lane L8: the zombie row in viewer/families.json gains tier C, the Plague Zombie, installed 2026-12-11 as its own
model rob_plague_zombie.glb with the pickaxe attachment (atomic write). Run once; rerunning rewrites the same fields."""
import json
import os
from pathlib import Path

ROB = Path(__file__).resolve().parents[1]
PATH = ROB / 'viewer' / 'families.json'
data = json.loads(PATH.read_text())
row = next(r for r in data['families'] if r['id'] == 'zombie')
row['name'] = 'Infected Dead, Putrid Walker, Plague Zombie'
row['kind'] = 'T (A, B) + V (C)'
row['numbers'] = ('A/B: LOD0 7,407 triangles (the base\'s); 3 regions: trousers, skin (new), headband (new, drawn as '
                  'skin); covers 87 % of the front silhouette; new clip Rise (4.8 s, Death played backwards). '
                  'C (rob_plague_zombie.glb): LOD0 10,983 triangles (body 6,205, head 2,138, helmet with goggles '
                  'and strap 1,416, boot 1,224), LODs 5,621 / 2,745 / 1,371; pickaxe 516 / 256 / 160 / 122; '
                  'Meshy 30 credits (body 4K retexture, helmet, boot)')
row['tiers'] = [t for t in row['tiers'] if t['skin'] != 'rob_zombie_c'] + [{
    'skin': 'rob_zombie_c', 'label': 'Plague Zombie (774)', 'maestro': 'xm1231',
    'colours': 'Meshy 4K paint from the passed body masters: pale lavender-grey skin, mottled brown leather shirt, '
               'olive-brown trousers; dark steel cap with goggles; black leather boot',
    'stem': 'rob_plague_zombie', 'export': 'level_generation/creatures/rob_zombie_claude/tier_c/export/'
                                           'rob_plague_zombie.glb',
    'prop': ['assets_source/engine/models/rob_plague_zombie_pickaxe.glb', 'Sword_R']}]
row['summary'] = (
    'Installed in the engine: A/B 2026-12-10 as assets_source/engine/models/rob_zombie.glb (the MM7 zombie in '
    'Maestro\'s first two tiers, grey-olive and pale blue-grey skin, the headband gone); C 2026-12-11 as its own model '
    'rob_plague_zombie.glb (user: parts and repaint). The Plague Zombie keeps the rig and clip names: a 4K Meshy '
    'repaint from the passed body masters, a steel cap with goggles and a tall left boot built in Blender and painted '
    'by Meshy, a shirt shell over the torso, the right forearm and hand restored (the left mirrored) gripping a '
    'pickaxe built by script on a new Sword_R joint, and the Attack swung with the right arm. Rise is Death played '
    'backwards: it lies still, twitches, and stands.')
row['look'] = [
    'Maestro\'s Putrid Walker holds a cleaver and has a bone peg leg; ours carries MM7\'s severed forearm prop (an '
    'attachment the binding can drop) and two legs.',
    'MM7\'s white rope belt stays on A and B; Maestro\'s zombies wear a red belt.',
    'Plague Zombie: the attack is a horizontal slash (the base\'s, mirrored to the right arm); Maestro chops overhead.',
    'Plague Zombie: the pickaxe head follows the HD master (pick and adze), not Maestro\'s broad flat head; the boot '
    'is black and its top about 10 cm higher than Maestro\'s; the trousers are dark olive-brown with tears (Maestro: '
    'tan with dark blotches); the cap is dark steel with goggles (Maestro: a plain bright dome).',
    'Plague Zombie keeps the base\'s exposed red shin bones and red wrists, and a few light facets on the cheeks and '
    'boot (normal-map seams).',
    'Plague Zombie gates: the pickaxe touches the right calf\'s bones in two frames of the unbound Walking (2.5 cm); '
    'the bound walk (Walk2) is clean (0.3 cm); the boot pokes 0.6-0.8 cm in the run clips; the thumb sits 7 mm off '
    'the haft.']
pics = [p for p in row.get('pics', []) if not p[0].startswith('tier_c/')]
pics += [['tier_c/review/vs_maestro.png', 'Plague Zombie (C): Maestro\'s stand, attack and walk vs ours'],
         ['tier_c/review/shots/closeups_all.png', 'Plague Zombie (C): head, boot and hand close-ups'],
         ['tier_c/review/shots/all_a.png', 'Plague Zombie (C): Standing, Walking, Attack wind-up and blow'],
         ['tier_c/review/shots/all_b.png', 'Plague Zombie (C): Hit, Death, Dead, Fidget, Rise']]
row['pics'] = pics
tmp = PATH.with_name('.families.json.tmp')
tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, PATH)
print('ROW zombie', [t['skin'] for t in row['tiers']])
