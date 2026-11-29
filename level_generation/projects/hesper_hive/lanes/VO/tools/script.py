"""Lane VO: the Lantern's final script (round 2 `agreed`, round 3 2-of-3, directive.matriarch as the orchestrator
chose). One row per spoken or shown line. `make_final.py` writes FINAL_SCRIPT.md and the TTS jobs from it; the texts
go into world/source/directives.yml by hand (the source of truth for the game), and `check_twins.py` checks that
they match.

Fields: trigger, text (exact words on screen), clip (sound name; None = text only), id (sound id), note (delivery),
prompt (the TTS text when it differs from `text`: the same words, Ward numerals spelt out, <break/> tags for the
beats the delivery notes ask for), old (the text before, for the review page), old_clip.
"""

B = '<break time="{}s" />'.format


def pause(seconds):
    return ' ' + B(seconds) + ' '


LINES = [
    # --- The Web of Worlds, arrivals, returns, leaving --------------------------------------------------------------
    dict(trigger='web.first_open', clip='hh_lantern_wake', id=60100,
         text='Gate network online, what is left of it. One thread still holds. It leads to Hesper.',
         prompt='Gate network online,' + pause(0.4) + 'what is left of it. One thread still holds.' + pause(0.4)
         + 'It leads to Hesper.',
         note='Slow, distant; a pause after "online," and before "It leads".'),
    dict(trigger='arrival.hesper', clip='hh_lantern_arrival', id=60101,
         text='Lantern online. Welcome to Hesper, a Kreegan hive. I am the only thing here that is glad to see you.',
         prompt='Lantern online. Welcome to Hesper, a Kreegan hive.' + pause(0.4)
         + 'I am the only thing here that is glad to see you.',
         note='Polite and even; a beat before "I am"; state the last words, do not smile them.'),
    dict(trigger='arrival.return (first)', clip='hh_lantern_return_first', id=60400,
         text='Back on Hesper. The hive did not miss you. I did, somewhat.',
         prompt='Back on Hesper. The hive did not miss you.' + pause(0.4) + 'I did, somewhat.',
         note='Flat; the last four words quieter, as if regretted.'),
    dict(trigger='arrival.return (a)', clip='hh_lantern_return_a', id=60401,
         text='You are back. The hive has not improved while you were away.',
         note='Dry, slow on "improved".'),
    dict(trigger='arrival.return (b)', clip='hh_lantern_return_b', id=60402,
         text='Hesper again. The hive has not forgiven you. It does not know how.',
         prompt='Hesper again. The hive has not forgiven you.' + pause(0.4) + 'It does not know how.',
         note='Level; a beat before "It does not know how".'),
    dict(trigger='arrival.return_cleansed', clip='hh_lantern_return_cleansed', id=60403,
         text='Hesper is still quiet. I have been listening.',
         note='Soft, slightly pleased.'),
    dict(trigger='objective.cleansed_sky', clip='hh_lantern_sky', id=60406,
         text='Look up. The sky has a colour again. I had no record of which one.',
         prompt='Look up.' + pause(0.4) + 'The sky has a colour again. I had no record of which one.',
         note='Slow; wonder under the deadpan.'),
    dict(trigger='objective.leave_hesper', clip='hh_lantern_leave', id=60404,
         text='Go home and rest. The hive will not.',
         prompt='Go home and rest.' + pause(0.3) + 'The hive will not.',
         note='Plain; a beat after "rest".'),
    dict(trigger='objective.leave_hesper_cleansed', clip='hh_lantern_leave_cleansed', id=60405,
         text='Go. I will mind the quiet.',
         note='Gentle, short.'),
    dict(trigger='arrival.vharakesh', clip='hh_lantern_vharakesh', id=60120,
         text='Vharakesh. The red dome is the Crown; it holds while any ward does. I have lit a beacon, for quick exits.',
         note='Briefing voice; "for quick exits" deadpan.'),

    # --- First entry of each dungeon (after the map's own arrival narration) -----------------------------------------
    dict(trigger='enter.d01', clip='hh_lantern_enter_d01', id=60410,
         text='They pour imps here the way your smiths pour nails. Break the vents first. She does not run out.',
         note='Matter-of-fact; the last sentence a flat warning.'),
    dict(trigger='enter.d02', clip='hh_lantern_enter_d02', id=60411,
         text='The hounds are fed here. Judging by the bones, they are fed well.',
         note='Slow, observational.'),
    dict(trigger='enter.d03', clip='hh_lantern_enter_d03', id=60412,
         text="An Ancient ship. My makers' work, half eaten. I would like the rest of it back.",
         note='Lower, slower; dry but not light.'),
    dict(trigger='enter.d04', clip='hh_lantern_enter_d04', id=60413,
         text='A nursery. Do not linger by the eggs; they take it as an invitation.',
         note='Plain; dry on "invitation".'),
    dict(trigger='enter.d05', clip='hh_lantern_enter_d05', id=60414,
         text='A temple to four sins. The Kreegan were being modest; they have more. The first Ward Heart is at the '
              'altar.',
         note='Dry on "being modest"; practical on the Ward.'),
    dict(trigger='enter.d06', clip='hh_lantern_enter_d06', id=60415,
         text='We are inside something alive, and it is hungry. Keep moving. Standing still is what food does.',
         note='Low, unhurried, slightly uneasy.'),
    dict(trigger='enter.d07', clip='hh_lantern_enter_d07', id=60416,
         text='Something enormous died here. The Kreegan have been adding to it ever since. The second Ward Heart is '
              'at the far end.',
         note='Even; dry on "adding to it".'),
    dict(trigger='enter.d08', clip='hh_lantern_enter_d08', id=60417,
         text='Their war-forge. Most of what has been shooting at you was made here. The rest is being made now.',
         note='Brisk; the last sentence flat.'),
    dict(trigger='enter.d09', clip='hh_lantern_enter_d09', id=60418,
         text='Hellwyrm Roost. Something enormous is breathing below. I would suggest quiet, but I have met you.',
         prompt='Hellwyrm Roost. Something enormous is breathing below.' + pause(0.3)
         + 'I would suggest quiet, but I have met you.',
         note='Hushed, then dry.'),
    dict(trigger='enter.d10', clip='hh_lantern_enter_d10', id=60419,
         text='The storm over the Shelf is made here, on purpose. The third Ward Heart is at the top. So is the '
              'lightning.',
         prompt='The storm over the Shelf is made here, on purpose. The third Ward Heart is at the top.' + pause(0.4)
         + 'So is the lightning.',
         note='Even; "So is the lightning" after a beat.'),
    dict(trigger='enter.d11', clip='hh_lantern_enter_d11', id=60420,
         text='A Kreegan gate. My makers built theirs to join worlds; this one exists to empty them.',
         note='Cold, contemptuous; no humour; "My makers" a shade quieter.'),
    dict(trigger='enter.d12', clip='hh_lantern_enter_d12', id=60421,
         text='Their nobles keep court here: three lords, three thrones, no subjects left. They will be glad of '
              'visitors.',
         note='Courtly flatness; "glad of visitors" ominous.'),
    dict(trigger='enter.d13', clip='hh_lantern_enter_d13', id=60422,
         text='The ship that brought the brood here. It ate a world, and it is still not full.',
         note='Low, steady.'),
    dict(trigger='enter.d14', clip='hh_lantern_enter_d14', id=60423,
         text='This is the bottom of the hive. She knows you are coming. She has never needed to worry before.',
         prompt='This is the bottom of the hive.' + pause(0.3)
         + 'She knows you are coming. She has never needed to worry before.',
         note='Slow, hushed; the irony only in the words.'),

    # --- Directive completions ---------------------------------------------------------------------------------------
    dict(trigger='directive.beachhead', clip='hh_lantern_beachhead', id=60102,
         text='Gate secured. Four regions of Kreegan, one brood, and you. Start with the crucible in Ashgate.',
         prompt='Gate secured. Four regions of Kreegan, one brood,' + pause(0.3)
         + 'and you. Start with the crucible in Ashgate.',
         note='Briefing; a tiny pause before "and you".'),
    dict(trigger='directive.crucible', clip='hh_lantern_crucible', id=60103,
         text='The Crucible Mother is dead. Four of her embers survived, which is more than she did. Her hoard is open.',
         prompt='The Crucible Mother is dead. Four of her embers survived,' + pause(0.3)
         + 'which is more than she did. Her hoard is open.',
         note='Flat; a beat before "which is more".'),
    dict(trigger='directive.kennels', clip='hh_lantern_kennels', id=60104,
         text='Three-Jaws is dead. The packs on the roads have lost their alpha, and are now merely vicious.',
         note='Flat; do not lean on "merely".'),
    dict(trigger='directive.derelict', clip='hh_lantern_derelict', id=60105,
         text='An Ancient armoury, mostly empty. One blaster is whole, and its cell still holds. Do point it away '
              'from me.',
         note='Practical, then dry.'),
    dict(trigger='directive.ward1', clip='hh_lantern_ward1', id=60106,
         text="Ward Heart I is broken. Far off, the Crown's shield flickers. It is not used to that.",
         prompt="Ward Heart One is broken. Far off, the Crown's shield flickers. It is not used to that.",
         note='Satisfied, understated.'),
    dict(trigger='directive.pods', clip='hh_lantern_pods', id=60107,
         text='Last pod burned. Nothing new will hatch in Kreegfall. What has already hatched is still your problem.',
         note='Flat; the second sentence drier.'),
    dict(trigger='directive.raze', clip='hh_lantern_raze', id=60430,
         text='Ashgate burns. Its stores are open, and so is the Well of Fury. It will make you strong and very bad '
              'company.',
         note='Even; "very bad company" with a dry edge.'),
    dict(trigger='directive.clutch', clip='hh_lantern_clutch', id=60431,
         text='The Brood Mother is dead. A few thousand Kreegan will now never be born. Her hoard is open.',
         note='Calm arithmetic, no relish.'),
    dict(trigger='directive.gullet', clip='hh_lantern_gullet', id=60432,
         text='The Gullet Maw is dead, and the Pylorus has gone slack. The throat has stopped breathing. You may '
              'start again.',
         note='Report, then a small kindness.'),
    dict(trigger='directive.ward2', clip='hh_lantern_ward2', id=60433,
         text='Ward Heart II is broken. The Tyrant can be hurt now. He has never had to learn how.',
         prompt='Ward Heart Two is broken. The Tyrant can be hurt now.' + pause(0.3) + 'He has never had to learn how.',
         note='Practical, then the last sentence quietly.'),
    dict(trigger='directive.tyrant', clip='hh_lantern_tyrant', id=60434,
         text='The Ossuary Tyrant has joined his collection. The Tail Vault is open.',
         note='Deadpan, short.'),
    dict(trigger='directive.ashjaw', clip='hh_lantern_ashjaw', id=60108,
         text='Ashjaw is dead. Glassfall is still dark, still glass, and now a little quieter.',
         note='Light, unhurried.'),
    dict(trigger='directive.gapfort', clip='hh_lantern_gap', id=60121,
         text='The Gap fort is broken, and the jaw gate is open. Beyond it, the Brimstone Shelf. It is worse.',
         prompt='The Gap fort is broken, and the jaw gate is open. Beyond it, the Brimstone Shelf.' + pause(0.6)
         + 'It is worse.',
         note='"It is worse." after a full pause.'),
    dict(trigger='directive.guns', clip='hh_lantern_guns', id=60435,
         text='The gun ridges are silent. You may walk to the Crown now, instead of running.',
         note='Even; slight dryness on "walk".'),
    dict(trigger='directive.shelf_pods', clip='hh_lantern_shelf_pods', id=60436,
         text="The Shelf's last pod is ash. The Brimstone Shelf is purged. The hive is running out of places to grow.",
         note='Report; the last sentence quietly grim.'),
    dict(trigger='directive.ruins', clip='hh_lantern_ruins', id=60437,
         text="The Warden's core is cold. The hive had grown into it, as it grows into everything of ours. The "
              "spire's vault is open.",
         note='Quiet; the middle sentence slower.'),
    dict(trigger='directive.forge', clip='hh_lantern_forge', id=60122,
         text='The Forgemaster is dead, and his forge-locks are open. The Hellforge is cold, perhaps for the first '
              'time.',
         note='Even; the last clause slower.'),
    dict(trigger='directive.matriarch', clip='hh_lantern_matriarch', id=60123,
         text='The Cinder Matriarch is dead. I did not expect to say that. Her hoard lies open behind the crown '
              'ledge.',
         prompt='The Cinder Matriarch is dead.' + pause(0.3)
         + 'I did not expect to say that. Her hoard lies open behind the crown ledge.',
         note='Genuine surprise, held down; then back to business.'),
    dict(trigger='directive.ward3', clip='hh_lantern_ward3', id=60124,
         text='Ward Heart III is broken, and the storm breaks with it. Listen. That is the Shelf without thunder.',
         prompt='Ward Heart Three is broken, and the storm breaks with it.' + pause(0.5) + 'Listen.' + pause(0.5)
         + 'That is the Shelf without thunder.',
         note='Slow; "Listen." alone, then hushed.'),
    dict(trigger='directive.crown', clip='hh_lantern_crown', id=60125,
         text="That was the last ward. The Crown's shield is falling, and Hornholt has noticed.",
         note='Weight on "last"; "has noticed" ominous.'),
    dict(trigger='directive.gate', clip='hh_lantern_gate', id=60126,
         text='The Demon Gate is shut. Nothing more comes through; whatever waits on the other side can go on '
              'waiting.',
         note='Firm, then drier.'),
    dict(trigger='directive.court (carries Xith)', clip='hh_lantern_court', id=60127,
         text='Lord Xith is dead, and the court with him. I hope he was entertained. The treasury is open.',
         note='Flat courtesy on "I hope he was entertained".'),
    dict(trigger='directive.hornholt', clip='hh_lantern_hornholt', id=60128,
         text="Hornholt burns. It was the hive's last city on Hesper. Its treasury and its Hive Nectar are yours.",
         note='Slower; the second sentence weighed.'),
    dict(trigger='directive.ship', clip='hh_lantern_ship', id=60129,
         text='The reactor is dead, and the ship with it. The Descent is open. She is down there.',
         prompt='The reactor is dead, and the ship with it. The Descent is open.' + pause(0.4) + 'She is down there.',
         note='Slower; "She is down there" almost a whisper.'),
    dict(trigger='directive.brood (finale; the Hive Queen)', clip='hh_lantern_brood', id=60130,
         text='The Queen is dead and the hive is silent. I have nothing left to report. I find I do not mind.',
         prompt='The Queen is dead and the hive is silent.' + pause(0.7) + 'I have nothing left to report.'
         + pause(0.3) + 'I find I do not mind.',
         note='The slowest line; a long pause after "silent"; the last sentence soft.'),
    dict(trigger='directive.vreth', clip='hh_lantern_vreth', id=60438,
         text='Huntmaster Vreth is dead. He wanted a worthy hunt. He seems to have found one.',
         note='Neutral; "seems" dry.'),

    # --- Boss kills without a Directive ------------------------------------------------------------------------------
    dict(trigger='kill.custodian', clip='hh_lantern_custodian', id=60109,
         text='The Custodian has stopped. It guarded this ship long after there was a ship worth guarding. Its rifle '
              'is yours.',
         note='Quiet, respectful; no joke.'),
    dict(trigger='kill.high_pyre', clip='hh_lantern_high_pyre', id=60110,
         text='The High Pyre has gone out. I did not know they could. His reliquary is open.',
         note='Flat; mildly curious.'),
    dict(trigger='kill.sin_harvester', clip='hh_lantern_sin_harvester', id=60440,
         text='The Sin-Harvester is dead, and his borrowed limbs with him. The Archive stands open.',
         note='Even, slightly cold.'),
    dict(trigger='kill.conductor', clip='hh_lantern_conductor', id=60441,
         text='The Conductor is dead. The Grounding Rod will take you down. I would not look at the drop.',
         note='Practical; the advice drier.'),
    dict(trigger='kill.ssekh', clip='hh_lantern_ssekh', id=60442,
         text='Lady Ssekh is dead. She wanted a little blood first, and never said whose. Two thrones are left.',
         prompt='Lady Ssekh is dead. She wanted a little blood first,' + pause(0.2)
         + 'and never said whose. Two thrones are left.',
         note='Cool, courtly; a beat before "and never said whose".'),
    dict(trigger='kill.mraal', clip='hh_lantern_mraal', id=60443,
         text='Lord Mraal never said a word. He has kept that up. One throne left.',
         prompt='Lord Mraal never said a word.' + pause(0.4) + 'He has kept that up. One throne left.',
         note='Deadpan; a beat before "He has kept that up".'),
    dict(trigger='kill.hierarch', clip='hh_lantern_hierarch', id=60444,
         text="The Hierarch is dead. His ship is not, yet. The reactor's cage is open: break the core.",
         note='Urgent but calm.'),
    dict(trigger='kill.vharg', clip='hh_lantern_vharg', id=60445,
         text='Kennelmaster Vharg is dead. The hounds do not seem to miss him.',
         note='Flat.'),
    dict(trigger='kill.the_swollen (D07)', clip='hh_lantern_swollen', id=60446,
         text='The Swollen has burst. Most of it is now on you.',
         prompt='The Swollen has burst. Most of it is now' + pause(0.2) + 'on you.',
         note='Flat; a tiny pause before "on you".'),

    # --- Special objectives ------------------------------------------------------------------------------------------
    dict(trigger='new.pod_first (Kreegfall pod 1)', clip='hh_lantern_pod_first', id=60450,
         text='One pod burned. The other eleven have noticed.',
         note='Low, slightly ominous.'),
    dict(trigger='objective.hornholt_muster', clip='hh_lantern_muster', id=60451,
         text='Hornholt is mustering. Every defender of the city at once, which does at least save time.',
         note='Unbothered.'),
    dict(trigger='objective.hornholt_radar', clip='hh_lantern_radar', id=60452,
         text='Hornholt is nearly empty. I have marked the last of them. They are not hiding well.',
         note='Calm, slightly contemptuous.'),
    dict(trigger='objective.creep_beacon_lit', clip='hh_lantern_creep_beacon', id=60453,
         text='This pylon was ours once. It still knows me. The beacon is awake: a second gate on the web.',
         prompt='This pylon was ours once. It still knows me.' + pause(0.3)
         + 'The beacon is awake: a second gate on the web.',
         note='Soft on "It still knows me", then plain.'),
    dict(trigger='objective.relay', clip='hh_lantern_relay', id=60454,
         text='The relay is awake. It found your weakest point and improved it. It did not have to look far.',
         note='Dry, a hint of teasing.'),
    dict(trigger='objective.lectern (D05, first use)', clip='hh_lantern_lectern', id=60455,
         text='Ancient grafts. The hive collected them, as it collects everything. Wear them better than it did.',
         note='Serious, a touch protective.'),

    # --- Text only (no voice) ----------------------------------------------------------------------------------------
    dict(trigger='dialog.greeting', clip=None, text='The Lantern hums, as if it had been waiting. "Ask."',
         note='(text)'),
    dict(trigger='dialog.directives_done', clip=None,
         text='Every Directive on this world is complete. I have nothing left to ask of you.', note='(text)'),
    dict(trigger='dialog.signal_cleansed', clip=None,
         text='The second signal is clear now: a frozen moon, further out on the web.', note='(text, unchanged)'),
    dict(trigger='hint.beachhead', clip=None, text='The Gate Mesa, where you landed.', note='(text)'),
    dict(trigger='hint.ruins', clip=None,
         text='The Ruins of the Eaten stand east of the arrival; the Warden keeps the Archive spire.',
         note='(text, unchanged)'),
    dict(trigger='hint.* (the other 24)', clip=None, text='(unchanged)', note='(text)'),
    dict(trigger='counter.pod / counter.shelf_pod', clip=None,
         text='Pod destroyed. {count} of 12. / Pod destroyed. {count} of 8 on the Shelf.', note='(text, unchanged)'),
    dict(trigger='objective.hornholt_counter', clip=None, text='Hornholt: {defenders} defenders, {spires} spires left.',
         note='(text, unchanged)'),
    dict(trigger='objective.creep_beacon_refused', clip=None, text='Living creep chokes the pylon. Burn it away first.',
         note='(text, unchanged)'),
    dict(trigger='objective.relay (tag)', clip=None, text='+5 {stat} (permanent).',
         note='(text, its own line after the spoken relay line)'),
    dict(trigger='implant.suffix', clip=None, text='Implant: {item}.',
         note='(text, its own line after the spoken line; was appended to it in brackets)'),
    dict(trigger='implant.drop / implant.suffix_alone', clip=None,
         text='Cut from the {monster}: {implant}. / Implant: {item}.', note='(text, unchanged)'),
    dict(trigger='dialog topics, readouts, Directive list, web hints', clip=None, text='(unchanged)', note='(text)'),

    # --- Cut -------------------------------------------------------------------------------------------------------
    dict(trigger='kill.xith', clip=None, cut=True, text='(cut: directive.court speaks for him in the same event)',
         note=''),
    dict(trigger='counter.pod_half / new.pod_half', clip=None, cut=True, text='(cut, 3 of 3)', note=''),
    dict(trigger='objective.d11_gatekeeper', clip=None, cut=True, text='(cut: narration only)', note=''),
    dict(trigger='objective.d14_queen', clip=None, cut=True, text='(cut: narration only)', note=''),
    dict(trigger='map.cinder.62 / .130 / .158', clip=None, cut=True, text='(retired map; not shipped)', note=''),
    dict(trigger='boss-death map status texts (13 bosses) and the Ward II / Ward III map texts', clip=None, cut=True,
         text='(removed from the maps: the Lantern line carries their facts)', note=''),
]


def voiced():
    return [line for line in LINES if line.get('clip')]


def tts_text(line):
    return line.get('prompt') or line['text']
