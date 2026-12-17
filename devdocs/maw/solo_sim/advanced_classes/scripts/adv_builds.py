"""The advanced classes' builds for the solo simulation (EXTRA_BUILDS=../advanced_classes/scripts/adv_builds.py in
../../scripts/gen_pool.py; advanced_classes/RESULTS.md; design in devdocs/hotn/CLASSES.md).

Executed inside gen_pool.py after gen.py's builds, so build(), mastery() and B are gen.py's. The class lines are the
advanced_classes layer's (every game and the harness load it), with their MAW caps (the harness's "solo caps" dump,
appended to caps2.txt by setup_workdir.sh):

  barbarian  Barbarian -> Warmonger -> Chieftain, Human: a two-handed sword in each hand (the layer's 0.6 a hand),
             leather (his usual armour, the user), Fury for the page (advfight.py plays it); the gated build since
             2026-12-12 (the user: "barbarian should be using dual wield 2h swords")
  barbarian_axe  the same with a two-handed axe in each hand (the first calibration's build), a comparison
  jarl       Jarl -> Thane -> Warlord, Human: a mace in each hand, plate, Runes for the page
  marksman   Marksman -> Sharpshooter -> Deadeye, Human: a bow, chain, Mana Shield; the probe shoots the bow and the
             ladder's Blaster V and Blaster Rifle V at the bow's item power and enchantments (the harness copy's
             marksman_probe), the passives already inside MAW's resolver

Every one carries `class_probe` (the melee roll and its add-on part, the abilities' cast recovery). The party variants
(PARTY_VARIANTS=base,barb,jarl,mk) put each new class in the reference party in the place of the member it would
replace: the Barbarian and the Jarl for the Champion with the two-handed axe, the Marksman for the Archer.
"""

build('barbarian', 'Chieftain (Barbarian), two two-handed swords', 'Chieftain', 0, 'melee',
      {'Sword': 1.0, 'Armsmaster': 1.0, 'Fury': 0.5, 'LeatherArmor': 0.6, 'Bodybuilding': 0.8},
      dict(main='Sword', two_handed=True, off='Sword', off_two_handed=True, armor='LeatherArmor'),
      case_extra={'class_probe': True})
# The comparison: the same Barbarian with two two-handed axes (the first calibration's build; Axe stops at Master).
build('barbarian_axe', 'Chieftain (Barbarian), two two-handed axes', 'Chieftain', 0, 'melee',
      {'Axe': 1.0, 'Armsmaster': 1.0, 'Fury': 0.5, 'LeatherArmor': 0.6, 'Bodybuilding': 0.8},
      dict(main='Axe', two_handed=True, off='Axe', off_two_handed=True, armor='LeatherArmor'),
      case_extra={'class_probe': True})
# The Champion with a two-handed sword (Human, plate): the Knight line's build that matches the Barbarian's swords.
build('knight_2hs', 'Champion, two-handed sword', 'Champion', 0, 'melee',
      {'Sword': 1.0, 'Armsmaster': 1.0, 'PlateArmor': 0.7, 'Bodybuilding': 0.8},
      dict(main='Sword', two_handed=True, armor='PlateArmor'), case_extra={'class_probe': True})
build('jarl', 'Warlord (Jarl), two maces', 'Warlord', 0, 'melee',
      {'Mace': 1.0, 'Armsmaster': 1.0, 'Runes': 0.5, 'PlateArmor': 0.7, 'Bodybuilding': 0.7},
      dict(main='Mace', off='Mace', armor='PlateArmor'),
      case_extra={'class_probe': True})
build('marksman', 'Deadeye (Marksman), bow', 'Deadeye', 0, 'melee',
      {'Bow': 1.0, 'ChainArmor': 0.6, 'Bodybuilding': 0.6, 'ManaShield': 0.5},
      dict(bow=True, armor='ChainArmor'), case_extra={'marksman_probe': [13004, 13009]})
for _b in B:
    if _b['key'] in ('knight_sns', 'knight_2h', 'troll', 'minotaur_dual', 'dk_minotaur'):
        _b['extra'].setdefault('case_extra', {})['class_probe'] = True
    if _b['key'] == 'archer':
        _b['extra'].setdefault('case_extra', {})['marksman_probe'] = []
EXTRA_LADDER = {'barbarian': ('Barbarian', 'Warmonger'), 'barbarian_axe': ('Barbarian', 'Warmonger'),
                'knight_2hs': ('Knight', 'Cavalier'), 'jarl': ('Jarl', 'Thane'),
                'marksman': ('Marksman', 'Sharpshooter')}
EXTRA_MERIT = {'marksman': 'bow'}
_BASE_PARTY = ['knight_sns', 'knight_2h', 'archer', 'priest', 'archmage']
SUMMONER_PARTIES = {'barb': ['knight_sns', 'barbarian', 'archer', 'priest', 'archmage'],
                    'jarl': ['knight_sns', 'jarl', 'archer', 'priest', 'archmage'],
                    'mk': ['knight_sns', 'knight_2h', 'marksman', 'priest', 'archmage']}
