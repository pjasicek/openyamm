#!/usr/bin/env python3
"""One-off edit of bindings_l8.py (lane L8, batch 3): the wave 2 T families' entries, and a spec key "attachments"
that replaces the base binding's (the Titan's emissive sword). Atomic write."""
import os
from pathlib import Path

p = Path(__file__).resolve().parent / 'bindings_l8.py'
t = p.read_text()
entries = """    'corrupted_angel': {'base': ('mm7', 'Angel A'), 'project': 'rob_corrupted_angel_claude', 'route': 'T on mm7_m150',
                        'note': 'One Maestro set (xm1002w) for 658-660: one skin.',
                        'tiers': [('Corrupted Angel', 658, 'rob_corrupted_angel_a'),
                                  ('Corrupted Angel (659)', 659, 'rob_corrupted_angel_a'),
                                  ('Corrupted Angel (660)', 660, 'rob_corrupted_angel_a')]},
    'skeleton': {'base': ('mm7', 'Skeleton Warrior A'), 'project': 'rob_skeleton_claude', 'route': 'T on mm7_m398',
                 'tiers': [('Blight Skeleton', 799, 'rob_skeleton_a'), ('Bone Knight', 800, 'rob_skeleton_b'),
                           ('Grave Knight', 801, 'rob_skeleton_c')]},
    'griffin': {'base': ('mm7', 'Griffin A'), 'project': 'rob_griffin_claude', 'route': 'T on mm7_m258',
                'tiers': [('Corrupted Griffin', 784, 'rob_griffin_a'), ('Razorclaw Griffin', 785, 'rob_griffin_b'),
                          ('Fallen Griffin', 786, 'rob_griffin_c')]},
    'harpy': {'base': ('mm7', 'Harpy A'), 'project': 'rob_harpy_claude', 'route': 'T on mm7_m262',
              'tiers': [('Plague Harpy', 787, 'rob_harpy_a'), ('Carrion Harpy', 788, 'rob_harpy_b'),
                        ('Evil Harpy', 789, 'rob_harpy_c')]},
    'roc': {'base': ('mm7', 'Roc A'), 'project': 'rob_roc_claude', 'route': 'T on mm7_m390',
            'tiers': [('Carrion Roc', 793, 'rob_roc_a'), ('Corrupted Roc', 794, 'rob_roc_b'),
                      ('Fallen Roc', 795, 'rob_roc_c')]},
    'hydra': {'base': ('mm7', 'Hydra A'), 'project': 'rob_hydra_claude', 'route': 'T on mm7_m266',
              'tiers': [('Plague Hydra', 790, 'rob_hydra_a'), ('Rotting Hydra', 791, 'rob_hydra_b'),
                        ('Doom Hydra', 792, 'rob_hydra_c')]},
    'djinn': {'base': ('mm6', 'BGenie A'), 'project': 'rob_djinn_claude', 'route': 'T on mm6_djn',
              'tiers': [('Corrupted Djinn', 766, 'rob_djinn_a'), ('Withered Djinn', 767, 'rob_djinn_b'),
                        ('Fallen Djinn', 768, 'rob_djinn_c')]},
    'titan': {'base': ('mm7', 'Titan A'), 'project': 'rob_titan_claude', 'route': 'T on mm7_m414',
              'attachments': [{'model': 'engine/models/rob_titan_sword.glb', 'node': 'Sword'}],
              'note': 'The sword is rob_titan_sword.glb, the MM7 titan\\'s sword with an emissive blade (ORCHESTRATOR.md §5).',
              'tiers': [('Corrupted Titan', 757, 'rob_titan_a'), ('Fallen Titan', 758, 'rob_titan_b'),
                        ('Doom Titan', 759, 'rob_titan_c')]},
    'drake': {'base': ('mm8', 'Wyvern A'), 'project': 'rob_drake_claude', 'route': 'T on mm8_m560',
              'tiers': [('Plague Drake', 751, 'rob_drake_a'), ('Venom Drake', 752, 'rob_drake_b'),
                        ('Black Drake', 753, 'rob_drake_c')]},
    'dragon': {'base': ('mm7', 'ADragon A'), 'project': 'rob_dragon_claude', 'route': 'T on mm7_m182',
               'tiers': [('Venom Dragon', 748, 'rob_dragon_a'), ('Frost Dragon', 749, 'rob_dragon_b'),
                         ('Inferno Dragon', 750, 'rob_dragon_c'), ('Rotting Dragon', 754, 'rob_dragon_d'),
                         ('Void Dragon', 755, 'rob_dragon_e'), ('Ashen Dragon', 756, 'rob_dragon_f')]},
    'earth_elemental': {'base': ('mm8', 'Earth Elemental A'), 'project': 'rob_earth_elemental_claude',
                        'route': 'T on mm8_m504',
                        'tiers': [('Cracked Elemental', 814, 'rob_earth_elemental_a'),
                                  ('Blight Terra Elemental', 815, 'rob_earth_elemental_b'),
                                  ('Magma Elemental', 816, 'rob_earth_elemental_c')]},
    'zombie': {"""
assert "    'zombie': {" in t and "'corrupted_angel'" not in t
t = t.replace("    'zombie': {", entries, 1)
old = """        if base.get('attachments'):
            e['attachments'] = copy.deepcopy(base['attachments'])"""
assert old in t
t = t.replace(old, """        if spec.get('attachments') or base.get('attachments'):
            e['attachments'] = copy.deepcopy(spec.get('attachments') or base['attachments'])""", 1)
tmp = p.with_name('.bindings_l8.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
