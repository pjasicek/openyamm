"""The Marksman's builds for the solo simulation (EXTRA_BUILDS=marksman_builds.py in gen_pool.py;
proposals/MARKSMAN_BLASTER_RESULTS.md, design in devdocs/hotn/CLASSES.md "The Marksman").

Executed inside gen_pool.py after gen.py's builds, so build(), mastery() and B are gen.py's. The class line is the
advanced_classes layer's (Marksman, Sharpshooter, Deadeye; every game and the harness load it): its HP and SP terms and
its MAW caps (layers/advanced_classes/class_skills.columns.txt and rulesets/maw/class_skills.txt: Bow
Master/Grandmaster/Grandmaster, no Blaster under MAW, Mana Shield Expert/Master/Master, Chain Master/Master/Grandmaster,
Bodybuilding Expert on all three, which Lone Discipline lifts to Master and Grandmaster in a solo run). A bow and chain
armour, no melee weapon and no shield, no school. The two passives are not in the harness: marksmanfight.py applies
them to the shots the harness measures, and the proposed blaster is the bow's arrow at a shorter delay (it uses the
Bow skill, so the Marksman trains no second weapon).

`marksman_probe` asks the harness for the bow's arrow through MAW's resolver (no blaster ids: the Marksman has no
Blaster skill under MAW, so today's blasters are no longer measured on him). The Archer reference (gen.py's `archer`)
gets the bow probe too, for the resolver-based bow beside realfight's.

Body Building variants (question c of the 2026-12-11 rerun), the same skill points as `marksman`, only the mastery
differs: `marksman_bbe` holds Bodybuilding at Expert at every stage (the class's own cap, as a Marksman has it without
Lone Discipline), `marksman_bbm` at Master at every stage (the class cap raised to Master, without Lone Discipline).
`mastery` below holds the case's mastery and its `cap_raise` (gen_pool's `lone`, which the harness clamps by) for them.
"""

_MARKSMAN_WEIGHTS = {'Bow': 1.0, 'ChainArmor': 0.6, 'Bodybuilding': 0.6, 'ManaShield': 0.5}
build('marksman', 'Deadeye (Marksman), bow', 'Deadeye', 0, 'melee', dict(_MARKSMAN_WEIGHTS),
      dict(bow=True, armor='ChainArmor'), case_extra={'marksman_probe': []})
build('marksman_bbe', 'Deadeye (Marksman), bow, Bodybuilding held at Expert', 'Deadeye', 0, 'melee',
      dict(_MARKSMAN_WEIGHTS), dict(bow=True, armor='ChainArmor'), case_extra={'marksman_probe': []})
build('marksman_bbm', 'Deadeye (Marksman), bow, Bodybuilding held at Master', 'Deadeye', 0, 'melee',
      dict(_MARKSMAN_WEIGHTS), dict(bow=True, armor='ChainArmor'), case_extra={'marksman_probe': []})
for _b in B:
    if _b['key'] == 'archer':
        _b['extra']['case_extra'] = {'marksman_probe': []}
EXTRA_LADDER = {key: ('Marksman', 'Sharpshooter') for key in ('marksman', 'marksman_bbe', 'marksman_bbm')}
EXTRA_MERIT = {key: 'bow' for key in EXTRA_LADDER}

_BODYBUILDING_HELD = {'marksman_bbe': 2, 'marksman_bbm': 3}
_gen_mastery = mastery


def mastery(skill, level, cap, mode):
    """gen.py's mastery; for the Body Building variants, Bodybuilding held at their mastery (gen_pool's loop globals
    `b` and `lone`: the build being written and the case's cap_raise)."""
    held = _BODYBUILDING_HELD.get(globals().get('b', {}).get('key')) if skill == 'Bodybuilding' else None
    if held:
        cap = held
        if globals().get('lone') is not None:
            globals()['lone']['Bodybuilding'] = held
    return _gen_mastery(skill, level, cap, mode)
