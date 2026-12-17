# Summoner sounds (2026-12-11)

Phase 6 of the Summoner ([PHASE6_PRESENTATION.md](../../../devdocs/plans/summoner_implementation/PHASE6_PRESENTATION.md)).
Phase 3 lent the Summoning spells other schools' cast sounds; these are their own, with the sounds of the pets and the
Command path. Made with ElevenLabs sound effects through `tools/run_elevenlabs.sh` (`jobs.yml`, three takes each,
`ledger.json`): 54 requests, 813 credits charged (2,952 committed at the docs rate) of the brief's 5,000. The Bear's
four sounds followed the same day (five takes each, the cap raised to 20,000 at the user's "unlimited budget"): 20
requests, 310 credits charged (1,123 in all).

Prompts name no game. The picks are in `picks.yml` (`choice:` where the automatic score was overruled, written by
`set_choices.py`); `review/spectra.png` (from `spectra.py`) shows every take's spectrogram. Spirit Link was prompted
twice: the first takes were a bare noise burst and low thumps with no tone.

Since 2026-12-16 Empower Ally (47105) uses the unused rising tone from `out/summon_ward_cast/v2.wav`.
Ward Ally keeps its first take. The installer applies this choice after processing.

Install: `python3 -I install.py` (`--check` reports only). It copies each pick to `assets_dev/engine/audio/summoner/`
(16-bit PCM, 48 kHz, mono), writes the block `/Summoner sounds` in `engine/data_tables/sounds.txt` (ids 47101-47117;
47100-47199 is the Summoner's range) and sets the Spell Sound ID of spells 144-154 in
`engine/layers/summoner/spells.append.txt` (nothing else in that file changes). Files go through a temporary file and a
rename.

| Name | Id | When it plays |
|---|---|---|
| `summon_beast_cast` ... `summon_greater_cast` | 47101-47111 | The cast of spells 144-154, in spell order (their spells.txt sound, played once by `GameplaySpellService`). |
| `summon_appear` | 47112 | A new body appears on summon or map change, once per 0.3 s. Catch-up is silent and Recall has its own sound. |
| `summon_dismiss` | 47113 | A living pet's body is removed (dismissed, its time up, Sacrifice), at the body. |
| `pet_death` | 47114 | A pet dies, at its body. |
| `pet_recall` | 47115 | The Recall order is given and a pet comes (interface sound). |
| `bond_full` | 47116 | A solo summoner's bond meter becomes full. |
| `feeding_frenzy` | 47117 | Feeding Frenzy fires, at the party. |
| `bear_attack` | 47118 | The Bear (row 949, the Beast's Expert pet): its attack (`AttackSoundId` in `layers/summoner/monster_descriptors.append.txt`). |
| `bear_death` | 47119 | The Bear's death (`DeathSoundId`). |
| `bear_hit` | 47120 | The Bear struck (`WinceSoundId`). |
| `bear_aware` | 47121 | The Bear's idle and notice sound (`AwareSoundId`). |

The Bear's picks are the automatic ones, checked on `review/spectra.png` (now as wide as the most takes): the attack a
dense burst, the death a voiced groan fading over 2.3 s, the hurt a short grunt, the aware two huffs and a growl.

The other pet orders reuse sounds: every order given plays the interface click (`ClickIn`), and Attack adds the first
living pet's own monster attack sound at its body (a wolf growls, an imp hisses), so no credits were spent on them.
