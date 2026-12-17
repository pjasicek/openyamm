# Advanced classes sounds (2026-12-11)

Phase 6b of the advanced classes ([plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md)). Until phase 3
the Barbarian's Fury and the Jarl's Runes used other spells' cast sounds; these are their own. There are also three
sounds that play on blows. Made with ElevenLabs sound effects through `tools/run_elevenlabs.sh` (`jobs.yml`, three
takes each, `ledger.json`): 27 requests. 354 credits were charged, which is 1,284 committed at the docs rate, of the
brief's 10,000. The key is read at run time from the usual key file and is never printed.

Prompts name no game and ask for no voice. The picks are in `picks.yml`: the automatic score's pick, checked against
`review/spectra.png` (from `spectra.py`, every take's spectrogram). The first nine jobs needed no `choice:` override;
the two solo-page sounds have one each (below). Frenzy's v3 is
a row of heartbeat thumps and v2 has its burst late, so v1 stays. Thunderclap's v1 has the clearest crack over its
rumble. CLASSES.md asks for no sound when the bar fills (the bar only glows), so none was made.

Install: `python3 -I install.py` (`--check` only reports). It:

- copies each pick to `assets_dev/engine/audio/advanced_classes/` (16-bit PCM, 48 kHz, mono);
- writes the block `/Advanced classes sounds` in `engine/data_tables/sounds.txt` (ids 47201-47211 in `jobs.yml`
  order; 47200-47299 is the advanced classes' range);
- sets the Spell Sound ID (column 19) of spells 155-162 in `engine/layers/advanced_classes/spells.append.txt`
  (`SPELL_SOUNDS`: 158 Thunder Rune 47206, 159 Thunder Bolt 47204, 160 Thunderclap 47205, 161 Terrify 47210; 162
  Whirlwind 0, its loop starts with its first spin). Nothing else in that file changes. It never adds a row: if one of
  those spell rows is missing it stops before writing anything;
- removes a `.wav` in the target folder that no job installs any more (Fire Rune's two, 2026-12-11).

Files are written through a temporary file and a rename.

**Two casts are not ElevenLabs picks (user, 2026-12-11).** Cleave's cast plays the sound the game already has for
Cleave: the solo talent's `talent_cleave` (`engine/audio/solo_talents/`, the user's `CleaveTarget.ogg`); its row in
`sounds.txt` names that file, and `fury_cleave_cast.wav` is no longer installed (`REUSED` in `install.py`; the
ElevenLabs takes stay in `out/`). Thunderclap's cast is the user's supplied `supplied/ThunderclapCaster.wav`
(Warcraft III's), converted by `install.py` to 16-bit PCM at 48 kHz mono, one sound per cast (`SUPPLIED`).

**Thunder Bolt replaced Fire Rune; Frenzy and Whirlwind take supplied files (user and coordinator, 2026-12-11).**
The page change renumbered the Runes rows in place (158 Thunder Rune, 159 Thunder Bolt, 160 Thunderclap). Fire Rune's
two jobs keep their places in `jobs.yml`, so their ids, and now install Warcraft III recordings under new names
(`RENAMED` in `install.py`; the ElevenLabs takes keep the jobs' names in `out/`):

- 47204 `runes_thunder_bolt_launch`: `supplied/StormBoltLaunch.wav` (22 kHz stereo, 1.99 s). It holds no voice line
  (`review/supplied_spectra.png`, from `supplied_spectra.py`: one decaying noise burst with a crackle tail, no
  formants). Its first second is kept with a 0.3 s fade out, 7 dB up: it peaked at -7.6 dB where the casts peak near
  -1.
- 47207 `runes_thunder_bolt_impact`: `supplied/ThunderBoltMissileDeath.wav`, whole (2.24 s, peak -0.3 dB).
- 47203 `fury_frenzy_cast`: `supplied/BerzerkerCaster.wav` (the orc Berserk self-buff, 2.09 s). Its spectrum is flat
  sustained harmonics under a rising burst, a drone and no speech, and at 2.1 s it fits the cast (Frenzy's bar runs
  for seconds), so the fallback `BloodlustTarget.wav` (2.58 s, copied beside it) is not used. The ElevenLabs takes stay
  in `out/fury_frenzy_cast/`.
- 47211 `fury_whirlwind_spin`: `supplied/HeroBlademasterWhirlwind.wav` (22 kHz stereo, 0.85 s), which the game now
  LOOPS for the whole Whirlwind instead of a whoosh a spin. To loop without a click, `install.py`
  (`crossfaded_loop`, `loop_crossfade: 60`) fades the last 60 ms into the first 60 ms with equal-power curves and drops
  them. The loop is 0.79 s, and the step across its seam is 24 against a median step of 294 between samples (99th
  percentile 1,792). The ElevenLabs whoosh stays in `out/fury_whirlwind_spin/`.

How the loop plays (`WorldFxSystem::noteWhirlwindSpin`, `ClassAbilityLooks::WhirlwindLoopSoundId`): each spin's swirl,
shown in every game in a co-op session through the shared area look, starts the loop at the swirl, or keeps it going
one spin interval (0.5 s) longer. When that time runs out without another spin (the last spin over, the spins cut, or
the Barbarian unable to act: dead, unconscious, asleep, paralysed) it fades out over 80 ms and stops. The time runs by
the world's update, not the drawing. Real time: from the first spin to 0.5 s after the sixth, 3 s (eight spins, 4 s at
Grandmaster). Turn-based: every spin is struck at once as the one action, so there is one swirl and the loop sounds
for one spin interval (0.5 s, less than one 0.79 s pass), the length of that one action's look.

| Name | Id | When it plays |
|---|---|---|
| `talent_cleave`, `fury_second_wind_cast` ... `runes_thunder_rune_cast` | 47201-47206 | The casts in the jobs' order: Cleave (155), Second Wind (156), Frenzy (157, BerzerkerCaster), Thunder Bolt's launch (159, StormBoltLaunch), Thunderclap (160), Thunder Rune (158) (their spells.txt sound, played once by `GameplaySpellService`). Cleave reuses the solo Cleave talent's sound and Thunderclap is the user's supplied recording (below). |
| `runes_thunder_bolt_impact` | 47207 | Thunder Bolt's hammer striking its monster (`ClassAbilityLooks::ThunderBoltImpactSoundId`, the projectile's impact sound). |
| `rune_thunder_hit` | 47208 | A landed blow while Thunder Rune runs, at the contact point; its leap to the next monster is shown, not heard again. |
| `jarl_knockback` | 47209 | A Jarl's blow that shoves the monster back, at the monster, with the hit feedback setting (`KnockbackSoundId`). |
| `fury_terrify_cast` | 47210 | The cast of Terrify (161), the Barbarian's solo-page roar that makes the monsters around flee. |
| `fury_whirlwind_spin` | 47211 | Whirlwind (162): one loop from its first spin until its last ends (above); the ordinary hit sounds play per monster struck. |

**The Barbarian's solo page (Terrify, Whirlwind; added 2026-12-11).** Two more jobs at the end of `jobs.yml`, three
takes each: 6 requests, 63 credits charged (the study now stands at 417 charged, 1,512 committed of 10,000). Terrify
asks for a beast's snarling roar (raspy, wet, guttural, a growl bursting into a bellow) over one short ground-shaking
thud and a brief low rumble, 1.4 s, no words and no echo, so it stays apart from the Demoralizing Shout
(`talent_demoralizing_shout`, a long human war cry with a sub-bass wave and an echo). The pick is v1 by `choice:`
(the score preferred v3 only because v1's download had more clipped samples, which are repaired). v1 is 1.36 s. It is
the deepest and most animal take: a voiced growl at about 127 Hz with 11 % of its energy below 200 Hz. The Shout is a
cry at about 366 Hz with nothing below 200 Hz. v1's band shape correlates 0.66 with the Shout's, against 0.75 and 0.79
for v2 and v3; `review/solo_page_vs_shout.png` shows them side by side. The Whirlwind spin asks for one quick, gritty,
airy double whoosh of two greatswords in a full circle, with no impact and no tail, 0.5 s. Every take trimmed to
0.29-0.48 s. The pick is v1 by `choice:` (scores 78.5 against v2's 79.9). It is 0.30 s, the heaviest (11 % below
200 Hz, loud without a boost), and the only take with a second swell about 90 ms after the first, a hint of the second
blade. The double is subtle; it plays as one heavy swish. `review/whirlwind_six_spins.wav` is six spins at 0.5 s: each
spin ends 0.2 s before the next, so nothing smears.

The blow sounds play in the attacker's game, as the melee hit sounds do. A co-op host acting for a guest holds its
own sounds (`PlayerCommands`), so each player hears their own.
