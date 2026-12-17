"""The Summoner's builds for the solo and party simulations (SUMMONER=1 in gen_pool.py; SUMMONER_RESULTS.md).

Executed inside gen_pool.py after gen.py's builds, so build(), stats() and B are gen.py's. The Summoner class line is
the summoner layer's (Summoner, Conjurer, Archsummoner; every game and the harness load it). Both builds
train Summoning first, Fire for their own spells, Air a little, Meditation for the mana its pets reserve under MAW.
Both mental stats contribute equally to pet power. Mixed pairs start at Expert, twins at Grandmaster
or Master with Twin Bond.
"""

_gen_stats = stats


def stats(kind, Lc, P):
    """gen.py's stat kinds plus the two Summoner leanings (the caster's total, Intellect and Personality swapped)."""
    if kind == 'summoner_beast':
        s = _gen_stats('caster', Lc, P)
        s['intellect'], s['personality'] = s['personality'], s['intellect']
        return s
    return _gen_stats('summoner_fiend' == kind and 'caster' or kind, Lc, P)


_SUMMONER_WEIGHTS = {'Summoning': 1.0, 'FireMagic': 0.6, 'AirMagic': 0.3, 'Meditation': 0.5, 'LeatherArmor': 0.3,
                     'Bodybuilding': 0.3}
build('summoner_beast', 'Archsummoner, Beast', 'Archsummoner', 0, 'caster', dict(_SUMMONER_WEIGHTS),
      dict(main='Staff', two_handed=True, armor='LeatherArmor'), learn_school_spells=True,
      spells=['Fireball', 'Fire Bolt', 'Lightning Bolt'], summoner=True, stat_kind='summoner_beast',
      pets=['beast', 'beast'])
build('summoner_fiend', 'Archsummoner, Fiend', 'Archsummoner', 0, 'caster', dict(_SUMMONER_WEIGHTS),
      dict(main='Staff', two_handed=True, armor='LeatherArmor'), learn_school_spells=True,
      spells=['Fireball', 'Fire Bolt', 'Lightning Bolt'], summoner=True, stat_kind='summoner_fiend',
      pets=['fiend', 'fiend'])
build('summoner_mixed', 'Archsummoner, Beast and Fiend', 'Archsummoner', 0, 'caster', dict(_SUMMONER_WEIGHTS),
      dict(main='Staff', two_handed=True, armor='LeatherArmor'), learn_school_spells=True,
      spells=['Fireball', 'Fire Bolt', 'Lightning Bolt'], summoner=True, stat_kind='summoner_beast',
      pets=['beast', 'fiend'])
SUMMONER_LADDER = {'summoner_beast': ('Summoner', 'Conjurer'), 'summoner_fiend': ('Summoner', 'Conjurer'),
                   'summoner_mixed': ('Summoner', 'Conjurer')}
# The party of five with Summoners in it: one in place of the Arch Mage or of the Priest (the ±10 % bound; sorc_mixed
# keeps a Beast and a Fiend once Grandmaster, a Beast before), two and three as a stress case.
SUMMONER_PARTIES = {
    'sorc_beast': ['knight_sns', 'knight_2h', 'archer', 'priest', 'summoner_beast'],
    'sorc_fiend': ['knight_sns', 'knight_2h', 'archer', 'priest', 'summoner_fiend'],
    'sorc_mixed': ['knight_sns', 'knight_2h', 'archer', 'priest', 'summoner_mixed'],
    'cleric_beast': ['knight_sns', 'knight_2h', 'archer', 'summoner_beast', 'archmage'],
    'two': ['knight_sns', 'knight_2h', 'archer', 'summoner_beast', 'summoner_fiend'],
    'three': ['knight_sns', 'knight_2h', 'summoner_beast', 'summoner_fiend', 'summoner_mixed'],
}
