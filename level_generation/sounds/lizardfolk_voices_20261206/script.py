"""The Lizardfolk player-character voices: the four voices and the lines every voice speaks.

Slots follow engine/data_tables/character_voices.txt: the first column's sound ids 5000-5099 are the sound types of
one MM6-MM8 voice set (Disarmed 5000-5001, Closed 5002-5003, ...). A Lizardfolk set k plays from 9400 + 100 k + the
slot's offset. Slots without a line stay 0 there: the voice is silent for that reaction, as MM9's are for some.
Yes2 and Thanks2 are left out (no speech event plays Yes or Thanks for any voice; MM9_PC_VOICES.md).

Lines are written for the race: few words, prey and hunting, warm-bloods. The audio tags in [brackets] steer
eleven_v3 and are not spoken; `grunt` marks a wordless line, which the Whisper check skips.
"""

# Voice set id (character_voices.txt column), design job, portrait (character_data.txt row), voice description.
VOICES = [
    {
        'set': 97,
        'key': 'lzm1',
        'portrait': 79,
        'sex': 'male',
        'name': 'Lizardfolk Male A',
        'prompt': (
            'A reptilian humanoid warrior, male, a veteran hunter of the swamps: a low, dry, gravelly baritone '
            'with a throaty rasp, a slight hiss on the s sounds, slow and blunt, few words, calm menace, a cold '
            'patience. Clear diction, every word understandable, no accent. Close, dry studio recording.'),
    },
    {
        'set': 98,
        'key': 'lzm2',
        'portrait': 81,
        'sex': 'male',
        'name': 'Lizardfolk Male B',
        'prompt': (
            'A reptilian humanoid scout, male, young and quick: a lighter, wiry tenor with a dry scratchy edge, '
            'sibilant and a little hissing on the s sounds, clipped and alert, a sly grin in the voice. Clear '
            'diction, every word understandable, no accent. Close, dry studio recording.'),
    },
    {
        'set': 99,
        'key': 'lzf1',
        'portrait': 80,
        'sex': 'female',
        'name': 'Lizardfolk Female A',
        'prompt': (
            'A reptilian humanoid huntress, female, proud and fierce: a mid-low, husky alto with a dry rasp, a '
            'soft hiss on the s sounds, confident and terse, a predator\'s calm. Clear diction, every word '
            'understandable, no accent. Close, dry studio recording.'),
    },
    {
        'set': 100,
        'key': 'lzf2',
        'portrait': 82,
        'sex': 'female',
        'name': 'Lizardfolk Female B',
        'prompt': (
            'A reptilian humanoid swamp mystic, female, older and wry: a smooth, cool mezzo voice with a breathy, '
            'whispery edge, a lingering hiss on the s sounds, unhurried and knowing, dry humour. Clear diction, '
            'every word understandable, no accent. Close, dry studio recording.'),
    },
]

# The design preview text (100-1000 characters): the range of the set, calm to hurt.
DESIGN_TEXT = (
    'Greetings, warm-blood. My spear is yours. Small prey... easy meat. That one is big. Careful. '
    'Hsss! It bit me! I bleed. I need a healer. Locked. We need the key. Great prey falls! '
    'Not enough gold. This one is good.')

# slot id (5000-5099): (sound type, prompt). The prompt may carry eleven_v3 audio tags.
LINES = {
    5000: ('Disarmed', 'The trap is dead.'),
    5001: ('Disarmed', 'Harmless now.'),
    5002: ('Closed', 'Closed. We come back later.'),
    5003: ('Closed', 'No one home.'),
    5004: ('FailedDisarm', '[hisses] It bit me!'),
    5005: ('FailedDisarm', 'Bad trap. Bad.'),
    5006: ('ChooseMe', 'Take me. I hunt well.'),
    5007: ('ChooseMe', 'My spear is yours.'),
    5008: ('BadItem', 'Junk.'),
    5009: ('BadItem', 'Not worth carrying.'),
    5010: ('GoodItem', 'Ah. Fine work.'),
    5011: ('GoodItem', 'This one is good.'),
    5012: ('CantIdent', 'I do not know this thing.'),
    5013: ('CantIdent', 'Strange. Ask a sage.'),
    5014: ('Repaired', 'Mended.'),
    5015: ('Repaired', 'Good as new.'),
    5016: ('CantRep', 'Too broken for my claws.'),
    5017: ('CantRep', 'I cannot fix this.'),
    5018: ('WeakMonster', 'Small prey.'),
    5019: ('WeakMonster', 'Easy meat.'),
    5020: ('BigMonster', 'Big one. Careful.'),
    5021: ('BigMonster', 'That one hunts us too.'),
    5022: ('CantIdMon', 'What is that thing?'),
    5023: ('CantIdMon', 'I do not know this beast.'),
    5024: ('QuickSpell', 'Ready.'),
    5025: ('QuickSpell', 'The spell waits.'),
    5026: ('Hungry', 'My belly is empty.'),
    5027: ('Hungry', 'We need meat.'),
    5028: ('SoftInjure', '[grunts in pain] Ngh!', 'grunt'),
    5029: ('SoftInjure', '[sharp hiss of pain] Hssk!', 'grunt'),
    5030: ('HardInjured', 'I bleed. I need a healer.'),
    5031: ('HardInjured', '[pained] My scales are torn. Get me healed.'),
    5032: ('Dying', '[gasping, fading] The swamp... calls me...'),
    5033: ('Dying', '[weak, dying] So... cold...'),
    5034: ('Drunk', '[slurring] The ground is... moving.'),
    5035: ('Drunk', '[slurring, hiccups] One more.'),
    5036: ('Insane', '[cackling madly] The scales! They whisper!'),
    5037: ('Insane', '[giggling] Eggs. So many eggs.'),
    5038: ('Poison', '[weak] Poison... in my blood.'),
    5039: ('Poison', '[coughing] Venom. Not mine.'),
    5040: ('Cursed', 'Cursed! Bad luck clings to me.'),
    5041: ('Cursed', 'Something dark follows me.'),
    5042: ('Fall', '[startled] Whoa!'),
    5043: ('Fall', '[startled yelp] Hah!', 'grunt'),
    5044: ('CantRestHere', 'Not here. Too many eyes.'),
    5045: ('CantRestHere', 'We cannot sleep here. Danger.'),
    5046: ('NeedMoreGold', 'Not enough gold.'),
    5047: ('NeedMoreGold', 'We need more coin.'),
    5048: ('InventoryFull', 'My pack is full.'),
    5049: ('InventoryFull', 'No room.'),
    5050: ('PotionMixed', 'It bubbles. Good.'),
    5051: ('PotionMixed', 'The brew is done.'),
    5052: ('FailMixing', '[coughs] Wrong mix!'),
    5053: ('FailMixing', 'Bah. Ruined.'),
    5054: ('NeedAKey', 'Locked. We need the key.'),
    5055: ('NeedAKey', 'No key, no door.'),
    5056: ('LearnSpell', 'I have learned it.'),
    5057: ('LearnSpell', 'New magic. Good.'),
    5058: ('CantLearn', 'This is beyond me.'),
    5059: ('CantLearn', 'I cannot learn this.'),
    5060: ('CantEquip', 'That is not for me.'),
    5061: ('CantEquip', 'My claws cannot hold that.'),
    5062: ('Hello', 'Greetings, warm-blood.'),
    5063: ('Hello', 'Speak.'),
    5064: ('Hello', 'Hello.'),
    5065: ('Hello', 'Well met.'),
    5066: ('Hello', 'Good evening.'),
    5067: ('Hello', 'The night is warm. Greetings.'),
    5072: ('Win!', 'Great prey falls!'),
    5073: ('Win!', 'A worthy kill!'),
    5074: ('Heh', 'Heh. Too easy.'),
    5075: ('Heh', '[chuckles] Weak.'),
    5076: ('LastStanding', 'Only I remain.'),
    5077: ('LastStanding', 'Alone. I fight on.'),
    5078: ('Leave', 'Farewell.'),
    5079: ('Leave', 'I go now.'),
    5080: ('Enter', 'Dark in here. Good.'),
    5081: ('Enter', 'Stay close. Watch the shadows.'),
    5082: ('Yes', 'Yes.'),
    5084: ('Thanks', 'My thanks.'),
    5086: ('Indignant', 'How rude!'),
    5087: ('Indignant', '[hisses] Insolent!'),
    5092: ('Move!', 'Out of my way!'),
    5093: ('Move!', 'Move!'),
}


def line(slot):
    entry = LINES[slot]
    return entry[0], entry[1], len(entry) > 2 and entry[2] == 'grunt'


def sound_id(voice, slot):
    return 9400 + 100 * (voice['set'] - 97) + (slot - 5000)
